
import os

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Projenin kök dizinindeki .env dosyasını yükle
load_dotenv()

# Veritabanı bağlantı bilgileri
DATABASE_URL = (
    "postgresql+psycopg://"
    f"finagent_user:{os.getenv('DB_PASSWORD')}"
    "@localhost:5433/finagent"
)

# Veritabanı bağlantısını oluştur
engine = create_engine(DATABASE_URL)

# Veritabanı oturumlarını oluşturacak yapı
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


# API isteklerinde kullanılacak veritabanı oturumu
def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()
