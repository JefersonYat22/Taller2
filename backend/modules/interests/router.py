from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

try:
    from backend.database import get_db
    from backend.modules.users.service import get_user_by_id
    from .schemas import (
        InteresCreate,
        InteresResponse,
        AsignarInteresesRequest,
        UsuarioInteresesResponse,
    )
    from . import service
except ImportError:
    from database import get_db
    from modules.users.service import get_user_by_id
    from modules.interests.schemas import (
        InteresCreate,
        InteresResponse,
        AsignarInteresesRequest,
        UsuarioInteresesResponse,
    )
    from modules.interests import service

router = APIRouter(prefix="/interests", tags=["interests"])

@router.get("", response_model=List[InteresResponse])
@router.get("/", response_model=List[InteresResponse], include_in_schema=False)
def list_interests(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Lista todos los intereses disponibles."""
    return service.get_interests(db, skip=skip, limit=limit)

@router.post("", response_model=InteresResponse, status_code=status.HTTP_201_CREATED)
@router.post("/", response_model=InteresResponse, status_code=status.HTTP_201_CREATED, include_in_schema=False)
def create_interest(interest_in: InteresCreate, db: Session = Depends(get_db)):
    """Crea un nuevo interés en el catálogo si no existe."""
    existing = service.get_interest_by_name(db, name=interest_in.nombre)
    if existing:
        return existing
    return service.create_interest(db, name=interest_in.nombre)

@router.get("/user/{user_id}", response_model=List[InteresResponse])
@router.get("/users/{user_id}", response_model=List[InteresResponse], include_in_schema=False)
def get_user_interests(user_id: int, db: Session = Depends(get_db)):
    """Obtiene todos los intereses asociados a un usuario específico."""
    user = get_user_by_id(db, user_id=user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Usuario con id {user_id} no encontrado"
        )
    return service.get_user_interests(db, user_id=user_id)

@router.post("/user/{user_id}", response_model=List[InteresResponse])
@router.put("/user/{user_id}", response_model=List[InteresResponse])
@router.post("/users/{user_id}", response_model=List[InteresResponse], include_in_schema=False)
@router.put("/users/{user_id}", response_model=List[InteresResponse], include_in_schema=False)
def assign_user_interests(
    user_id: int,
    payload: AsignarInteresesRequest,
    db: Session = Depends(get_db)
):
    """Asigna o actualiza la lista de intereses de un usuario (por IDs o nombres)."""
    user = get_user_by_id(db, user_id=user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Usuario con id {user_id} no encontrado"
        )
    return service.assign_interests_to_user(
        db,
        user_id=user_id,
        interest_ids=payload.intereses_ids,
        interest_names=payload.intereses_nombres
    )
