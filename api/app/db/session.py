from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import settings

# Engine (con pool_pre_ping para evitar conexiones muertas)
engine = create_engine(settings.DATABASE_URL, pool_pre_ping=True)

# Sesiones
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)