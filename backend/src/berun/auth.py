import hashlib
import os
import secrets
from datetime import UTC, datetime, timedelta
from typing import Annotated

from fastapi import Depends, Request, Response

from berun.db.connection import DB, Row
from berun.errors import fail

COOKIE = "berun_session"
SESSION_AGE = 30 * 24 * 60 * 60


def password_hash(password: str, salt: str | None = None) -> str:
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), 600_000)
    return f"{salt}:{digest.hex()}"


def token_hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def current_user(request: Request, db: DB) -> Row | None:
    token = request.cookies.get(COOKIE)
    if token:
        return db.execute(
            """SELECT u.id, u.email, u.name, u.role FROM sessions s JOIN users u ON u.id=s.user_id
               WHERE s.token=%s AND s.expires>now()""", (token_hash(token),),
        ).fetchone()
    return None


Viewer = Annotated[Row | None, Depends(current_user)]


def require_user(user: Viewer) -> Row:
    if user is None:
        fail(401, "Войдите в аккаунт, чтобы продолжить.")
    return user


User = Annotated[Row, Depends(require_user)]


def require_admin(user: User) -> Row:
    if user["role"] != "admin":
        fail(403, "Этот раздел доступен администраторам.")
    return user


Admin = Annotated[Row, Depends(require_admin)]


def start_session(db: DB, response: Response, user_id: int) -> dict:
    token = secrets.token_urlsafe(32)
    with db.transaction():
        db.execute("DELETE FROM sessions WHERE expires<=now()")
        db.execute("INSERT INTO sessions VALUES (%s, %s, %s)", (token_hash(token), user_id, datetime.now(UTC) + timedelta(seconds=SESSION_AGE)))
    response.set_cookie(
        COOKIE, token, max_age=SESSION_AGE, httponly=True, samesite="lax",
        secure=os.environ.get("BERUN_SECURE_COOKIE") == "1",
    )
    return dict(db.execute("SELECT id,email,name,role FROM users WHERE id=%s", (user_id,)).fetchone())
