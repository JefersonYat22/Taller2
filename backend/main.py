from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, Request
from fastapi.responses import JSONResponse
from sqlalchemy import inspect, text
from sqlalchemy.exc import OperationalError
from fastapi.middleware.cors import CORSMiddleware

try:
    from .config import settings
    from .database import engine, Base
    from .modules.users.router import router as users_router
    from .modules.interests.router import router as interests_router
    from .modules.availability.router import router as availability_router
    from .modules.locations.router import router as locations_router
    from .modules.matches.router import router as matches_router
    from .modules.chats.router import router as chats_router
    from .modules.schedules.router import router as schedules_router
    from .modules.workshops.router import router as workshops_router
    from .modules.workshops.service import ensure_catalog
    from .database import SessionLocal
except ImportError:
    from config import settings
    from database import engine, Base
    from modules.users.router import router as users_router
    from modules.interests.router import router as interests_router
    from modules.availability.router import router as availability_router
    from modules.locations.router import router as locations_router
    from modules.matches.router import router as matches_router
    from modules.chats.router import router as chats_router
    from modules.schedules.router import router as schedules_router
    from modules.workshops.router import router as workshops_router
    from modules.workshops.service import ensure_catalog
    from database import SessionLocal

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Crear tablas en MySQL automáticamente al arrancar
    Base.metadata.create_all(bind=engine)
    columns = {column["name"] for column in inspect(engine).get_columns("usuarios")}
    if "password_hash" not in columns:
        with engine.begin() as connection:
            connection.execute(text("ALTER TABLE usuarios ADD COLUMN password_hash VARCHAR(255) NULL"))
    if "verificado" not in columns:
        with engine.begin() as connection:
            connection.execute(text("ALTER TABLE usuarios ADD COLUMN verificado BOOLEAN NOT NULL DEFAULT FALSE"))
    with SessionLocal() as db:
        ensure_catalog(db)
    yield

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="Backend API para la plataforma social estudiantil ConectaUNI",
    lifespan=lifespan,
)

# CORS configuration - Vite frontend on localhost
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Registrar routers de módulos
app.include_router(users_router)
app.include_router(schedules_router)
app.include_router(workshops_router)
try:
    from .modules.users.auth import require_access
except ImportError:
    from modules.users.auth import require_access
for router in (interests_router, availability_router, locations_router, matches_router, chats_router):
    app.include_router(router, dependencies=[Depends(require_access)])


@app.exception_handler(OperationalError)
async def database_error(request: Request, exc: OperationalError):
    return JSONResponse(status_code=503, content={"detail": "No se pudo conectar con MySQL. Intenta nuevamente."})

@app.get("/")
def read_root():
    return {
        "status": "online",
        "app": settings.PROJECT_NAME,
        "version": settings.VERSION,
    }

@app.get("/health")
def health_check():
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))
    return {"status": "healthy"}
