
from datetime import datetime, timedelta, timezone
from pathlib import Path
import hashlib
import os
import secrets

import jwt
from dotenv import load_dotenv
from pwdlib import PasswordHash


# Proje kökündeki .env dosyasını yükle
BASE_DIR = Path(__file__).resolve().parents[3]
load_dotenv(BASE_DIR / ".env")


# JWT ayarları
SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = "HS256"

ACCESS_TOKEN_EXPIRE_MINUTES = 30
REFRESH_TOKEN_EXPIRE_DAYS = 7

if not SECRET_KEY:
    raise RuntimeError("SECRET_KEY is not configured in .env")


# Parola hashleme altyapısı
password_hash = PasswordHash.recommended()


def hash_password(password: str) -> str:
    """Kullanıcı parolasını güvenli şekilde hash'ler."""
    return password_hash.hash(password)


def verify_password(
    plain_password: str,
    hashed_password: str
) -> bool:
    """Girilen parolayı kayıtlı hash ile karşılaştırır."""
    return password_hash.verify(plain_password, hashed_password)


def create_access_token(data: dict) -> str:
    """Kullanıcı için JWT erişim token'ı oluşturur."""
    to_encode = data.copy()

    expire = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    to_encode.update({"exp": expire})

    return jwt.encode(
        to_encode,
        SECRET_KEY,
        algorithm=ALGORITHM
    )


def decode_access_token(token: str) -> dict:
    """JWT token'ını doğrular ve içindeki verileri döndürür."""
    return jwt.decode(
        token,
        SECRET_KEY,
        algorithms=[ALGORITHM]
    )


def create_refresh_token() -> str:
    """Güvenli ve rastgele bir Refresh Token oluşturur."""
    return secrets.token_urlsafe(64)


def hash_refresh_token(token: str) -> str:
    """Refresh Token değerini SHA-256 ile hash'ler."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def get_refresh_token_expiry() -> datetime:
    """Refresh Token için 7 günlük son kullanma tarihi üretir."""
    return datetime.now(timezone.utc) + timedelta(
        days=REFRESH_TOKEN_EXPIRE_DAYS
    )
