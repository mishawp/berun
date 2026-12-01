import hmac

from fastapi import APIRouter, Request, Response
from psycopg.errors import UniqueViolation

from berun.auth import COOKIE, User, Viewer, password_hash, start_session, token_hash
from berun.catalog import CATEGORIES, CITIES
from berun.db.connection import DB
from berun.errors import fail, read_row
from berun.schemas.auth import Login, Profile, PublicAccount, Registration, SessionAccount
from .messages import unread_count

router = APIRouter()


@router.post("/register", response_model=SessionAccount, status_code=201)
def register(data: Registration, db: DB, response: Response) -> dict:
    if data.email.lower().endswith("@demo.invalid"):
        fail(422, "Укажите свой адрес электронной почты.")
    hashed = password_hash(data.password)
    try:
        with db.transaction():
            user_id = db.execute(
                "INSERT INTO users(email,name,password) VALUES (%s, %s, %s) RETURNING id",
                (data.email.lower(), data.name, hashed),
            ).fetchone()["id"]
            return start_session(db, response, user_id)
    except UniqueViolation:
        fail(409, "Этот email уже зарегистрирован.")


@router.post("/login", response_model=SessionAccount)
def login(data: Login, db: DB, response: Response) -> dict:
    user = db.execute("SELECT id,password FROM users WHERE email=%s", (data.email.lower(),)).fetchone()
    hashed = user["password"] if user else None
    candidate = password_hash(data.password, hashed.split(":")[0] if hashed else "0" * 32)
    if not hashed or not hmac.compare_digest(candidate, hashed):
        fail(401, "Проверьте email и пароль.")
    return start_session(db, response, user["id"])


@router.post("/logout")
def logout(request: Request, response: Response, db: DB) -> dict:
    if token := request.cookies.get(COOKIE):
        with db.transaction():
            db.execute("DELETE FROM sessions WHERE token=%s", (token_hash(token),))
    response.delete_cookie(COOKIE)
    return {"ok": True}


@router.patch("/profile", response_model=SessionAccount)
def update_profile(data: Profile, user: User, db: DB) -> dict:
    with db.transaction():
        db.execute("UPDATE users SET name=%s WHERE id=%s", (data.name, user["id"]))
    return dict(user) | {"name": data.name}


@router.get("/bootstrap")
def bootstrap(db: DB, user: Viewer) -> dict:
    return {
        "user": dict(user) if user else None,
        "categories": CATEGORIES,
        "cities": CITIES,
        "favorites": [row["listing_id"] for row in db.execute("SELECT listing_id FROM favorites WHERE user_id=%s", (user["id"],))] if user else [],
        "unread": unread_count(db, user["id"]) if user else 0,
    }


@router.get("/unread")
def unread(user: User, db: DB) -> dict:
    return {"count": unread_count(db, user["id"])}


@router.get("/users/{user_id}", response_model=PublicAccount)
def public_profile(user_id: int, db: DB) -> dict:
    return dict(read_row(db, "SELECT id,name FROM users WHERE id=%s", (user_id,), "Пользователь не найден."))
