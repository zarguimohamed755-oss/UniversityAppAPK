
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# بيانات الاتصال بقاعدة البيانات
DATABASE_URL = "postgresql+psycopg://postgres:mooh22@localhost:5432/university_library"

# إنشاء الاتصال
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True
)

# إدارة جلسات قاعدة البيانات
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# إنشاء قاعدة النماذج
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
