from datetime import datetime, timedelta, timezone
import hashlib
import uuid

import bcrypt
import jwt

from app.core.config import settings


def hash_password(password: str) -> str:
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode("utf-8"), salt).decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(
        plain_password.encode("utf-8"),
        hashed_password.encode("utf-8"),
    )


def _signing_key() -> str:
    # Ensure sufficient key entropy even for short dev fallback strings
    return hashlib.sha256(settings.jwt_secret_key.encode("utf-8")).hexdigest()


def create_access_token(
    user_id: uuid.UUID,
    email: str,
    full_name: str,
    is_demo: bool,
) -> str:
    now = datetime.now(timezone.utc)
    expire = now + timedelta(minutes=settings.jwt_expire_minutes)
    payload = {
        "sub": str(user_id),
        "email": email,
        "full_name": full_name,
        "is_demo": is_demo,
        "iat": now,
        "exp": expire,
    }
    return jwt.encode(payload, _signing_key(), algorithm=settings.jwt_algorithm)


def decode_access_token(token: str) -> dict:
    return jwt.decode(token, _signing_key(), algorithms=[settings.jwt_algorithm])
