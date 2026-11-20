from typing import Generator
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker, Session

try:
    from .config import settings
except ImportError:
    from config import settings

# Engine SQLAlchemy configurado con la URL de MySQL desde variables de entorno
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
    pool_recycle=3600,
)

# Fábrica de sesiones de base de datos
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Clase base declarativa para los modelos ORM
Base = declarative_base()

def get_db() -> Generator[Session, None, None]:
    """
    Dependencia reutilizable para FastAPI que inyecta una sesión de base de datos
    y garantiza que se cierre al terminar la petición HTTP.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
