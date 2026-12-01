import binascii
import io
import re
import secrets
from base64 import b64decode
from typing import Annotated, Literal

from fastapi import APIRouter, Query, Response
from PIL import Image, ImageOps

from berun.auth import User, Viewer, require_admin, require_user
from berun.catalog import CATEGORIES, CITIES
from berun.db.connection import DB, Row
from berun.errors import fail, read_row
from berun.schemas.listings import ListingDetail, ListingInput, ListingStatus, ListingsResponse

CATEGORY_IDS = {key for key, _, _ in CATEGORIES}

router = APIRouter()


LISTING_FIELDS = """l.id,l.owner_id,l.title,l.description,l.category,l.budget,l.city,l.lat,l.lon,
                    
                    COALESCE('/api/photos/' || l.photo_id, l.demo_image) AS image,
                    l.status,trunc(extract(epoch FROM l.created))::bigint AS created,u.name AS author,
                    (l.phone IS NOT NULL) AS has_phone, (u.password IS NULL) AS demo"""
LISTING_FROM = " FROM listings l JOIN users u ON u.id=l.owner_id"


@router.get("/listings", response_model=ListingsResponse)
def listings(
    db: DB,
    user: Viewer,
    q: Annotated[str, Query(max_length=120)] = "",
    category: str = "",
    city: str = "",
    sort: Literal["latest", "budget-high", "budget-low"] = "latest",
    budget: Annotated[int | None, Query(ge=1)] = None,
    scope: Literal["public", "mine", "saved", "admin"] = "public",
    owner: int | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 24,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> dict:
    conditions, args = [], []
    if scope == "admin":
        require_admin(require_user(user))
    elif scope == "mine":
        conditions.append("l.owner_id=%s")
        args.append(require_user(user)["id"])
    else:
        conditions.append("l.status='active'")
        if scope == "saved":
            conditions.append("l.id IN (SELECT listing_id FROM favorites WHERE user_id=%s)")
            args.append(require_user(user)["id"])
    for field, value in (("category", category), ("city", city), ("owner_id", owner)):
        if value:
            conditions.append(f"l.{field}=%s")
            args.append(value)
    if budget is not None:
        conditions.append("l.budget<=%s")
        args.append(budget)
    synonyms = {
        "iphone": "айфон", "велосипед": "велик", "камера": "фотоаппарат",
        "игровая приставка": "консоль", "книга": "книги",
    }
    query = q.lower().strip()
    if query:
        text = "lower(l.title || ' ' || l.description)"
        alt = synonyms.get(query) or next((k for k, v in synonyms.items() if v == query), query)
        conditions.append(f"(strpos({text}, %s) > 0 OR strpos({text}, %s) > 0)")
        args.extend((query, alt))
    where = " WHERE " + " AND ".join(conditions) if conditions else ""
    ordering = {"latest": "l.created DESC", "budget-high": "l.budget DESC", "budget-low": "l.budget ASC"}
    total = db.execute("SELECT count(*) AS total FROM listings l" + where, args).fetchone()["total"]
    rows = db.execute(
        "SELECT " + LISTING_FIELDS + LISTING_FROM + where +
        f" ORDER BY {ordering[sort]}, l.id DESC LIMIT %s OFFSET %s", (*args, limit, offset),
    )
    return {"items": [dict(row) for row in rows], "total": total}


def visible_listing(db: DB, listing_id: int, user: Viewer, *, lock: bool = False) -> Row:
    row = read_row(
        db, "SELECT " + LISTING_FIELDS + LISTING_FROM + " WHERE l.id=%s" + (" FOR SHARE OF l" if lock else ""),
        (listing_id,), "Заявка не найдена.",
    )
    if row["status"] == "hidden" and not (user and (user["id"] == row["owner_id"] or user["role"] == "admin")):
        fail(404, "Заявка не найдена.")
    return row


@router.get("/listings/{listing_id}", response_model=ListingDetail, response_model_exclude_unset=True)
def listing(listing_id: int, user: Viewer, db: DB) -> dict:
    row = visible_listing(db, listing_id, user)
    result = dict(row)
    if user and user["id"] == row["owner_id"]:
        result["phone"] = db.execute("SELECT phone FROM listings WHERE id=%s", (listing_id,)).fetchone()["phone"]
    return result


@router.get("/listings/{listing_id}/phone")
def phone(listing_id: int, user: User, db: DB) -> dict:
    return read_row(
        db, "SELECT phone FROM listings WHERE id=%s AND status='active' AND phone IS NOT NULL",
        (listing_id,), "Телефон недоступен.",
    )


def decode_photo(encoded: str) -> bytes:
    try:
        raw = b64decode(encoded, validate=True)
        with Image.open(io.BytesIO(raw), formats=["JPEG", "PNG", "WEBP"]) as image:
            if image.width * image.height > 24_000_000:
                fail(422, "Уменьшите разрешение фотографии.")
            resized = ImageOps.exif_transpose(image).convert("RGB")
            resized.thumbnail((1440, 1440))
            output = io.BytesIO()
            resized.save(output, "WEBP", quality=84)
    except (OSError, ValueError, Image.DecompressionBombError, binascii.Error):
        fail(422, "Загрузите фотографию JPEG, PNG или WebP.")
    return output.getvalue()


@router.get("/photos/{photo_id}")
def photo(photo_id: str, user: Viewer, db: DB) -> Response:
    row = read_row(
        db, """SELECT content FROM photos p JOIN listings l ON l.photo_id=p.id
               WHERE p.id=%s AND (l.status<>'hidden' OR l.owner_id=%s OR %s='admin')""",
        (photo_id, user["id"] if user else None, user["role"] if user else None), "Фото не найдено.",
    )
    return Response(row["content"], media_type="image/webp", headers={"Cache-Control": "private, no-cache"})


def save_listing(db: DB, user: User, data: ListingInput, listing_id: int | None = None) -> int:
    if data.category not in CATEGORY_IDS:
        fail(422, "Выберите категорию из списка.")
    if data.city not in CITIES:
        fail(422, "Выберите город из списка.")
    if (data.lat is None) != (data.lon is None):
        fail(422, "Укажите точку на карте.")
    lat, lon = (data.lat, data.lon) if data.lat is not None else CITIES[data.city]
    if data.phone and not 10 <= len(re.sub(r"\D", "", data.phone)) <= 15:
        fail(422, "Проверьте номер телефона.")
    content = decode_photo(data.photo) if data.photo else None
    with db.transaction():
        previous = None
        demo_image = None
        if listing_id is not None:
            existing = read_row(
                db, "SELECT photo_id,demo_image FROM listings WHERE id=%s AND owner_id=%s FOR UPDATE",
                (listing_id, user["id"]), "Заявка не найдена.",
            )
            previous = existing["photo_id"]
            demo_image = existing["demo_image"]
        photo_id = previous
        if content is not None:
            photo_id = secrets.token_hex(24)
            db.execute("INSERT INTO photos(id,owner_id,content) VALUES (%s,%s,%s)", (photo_id, user["id"], content))
            demo_image = None
        elif data.remove_photo:
            photo_id = demo_image = None
        values = (data.title, data.description, data.category, data.budget, data.city, lat, lon,
                  data.phone, photo_id, demo_image)
        if listing_id is None:
            listing_id = db.execute(
                """INSERT INTO listings(title,description,category,budget,city,lat,lon,phone,photo_id,demo_image,owner_id)
                   VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) RETURNING id""", (*values, user["id"]),
            ).fetchone()["id"]
        else:
            db.execute(
                """UPDATE listings SET title=%s,description=%s,category=%s,budget=%s,city=%s,
                   lat=%s,lon=%s,phone=%s,photo_id=%s,demo_image=%s WHERE id=%s""", (*values, listing_id),
            )
        if previous and previous != photo_id:
            db.execute("DELETE FROM photos WHERE id=%s", (previous,))
    return listing_id


@router.post("/listings", status_code=201)
def create_listing(data: ListingInput, user: User, db: DB) -> dict:
    return {"id": save_listing(db, user, data)}


@router.put("/listings/{listing_id}")
def edit_listing(listing_id: int, data: ListingInput, user: User, db: DB) -> dict:
    return {"id": save_listing(db, user, data, listing_id)}


@router.patch("/listings/{listing_id}/status")
def listing_status(listing_id: int, data: ListingStatus, user: User, db: DB) -> dict:
    with db.transaction():
        result = db.execute(
            "UPDATE listings SET status=%s WHERE id=%s AND owner_id=%s AND status<>'hidden'",
            (data.status, listing_id, user["id"]),
        )
        if not result.rowcount:
            fail(404, "Заявка недоступна для изменения.")
    return {"status": data.status}


@router.put("/favorites/{listing_id}")
def favorite(listing_id: int, user: User, db: DB) -> dict:
    with db.transaction():
        row = visible_listing(db, listing_id, user, lock=True)
        if row["status"] != "active":
            fail(409, "Эта заявка больше не активна.")
        db.execute(
            "INSERT INTO favorites(user_id,listing_id) VALUES (%s,%s) ON CONFLICT DO NOTHING",
            (user["id"], listing_id),
        )
    return {"saved": True}


@router.delete("/favorites/{listing_id}")
def unfavorite(listing_id: int, user: User, db: DB) -> dict:
    with db.transaction():
        db.execute("DELETE FROM favorites WHERE user_id=%s AND listing_id=%s", (user["id"], listing_id))
    return {"saved": False}
