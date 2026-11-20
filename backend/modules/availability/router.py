from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

try:
    from backend.database import get_db
    from backend.modules.users.service import get_user_by_id
    from .schemas import (
        DisponibilidadCreate,
        DisponibilidadUpdate,
        DisponibilidadResponse,
        UsuarioDisponibleItem,
    )
    from . import service
except ImportError:
    from database import get_db
    from modules.users.service import get_user_by_id
    from modules.availability.schemas import (
        DisponibilidadCreate,
        DisponibilidadUpdate,
        DisponibilidadResponse,
        UsuarioDisponibleItem,
    )
    from modules.availability import service

router = APIRouter(prefix="/availability", tags=["availability"])

@router.post("", response_model=DisponibilidadResponse, status_code=status.HTTP_201_CREATED)
@router.post("/", response_model=DisponibilidadResponse, status_code=status.HTTP_201_CREATED, include_in_schema=False)
def register_availability(
    payload: DisponibilidadCreate,
    db: Session = Depends(get_db)
):
    """Registra la disponibilidad de un usuario."""
    user = get_user_by_id(db, user_id=payload.usuario_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Usuario con id {payload.usuario_id} no encontrado"
        )
    return service.register_or_update_user_availability(
        db, usuario_id=payload.usuario_id, data=payload
    )

@router.put("/user/{usuario_id}", response_model=DisponibilidadResponse)
@router.post("/user/{usuario_id}", response_model=DisponibilidadResponse, include_in_schema=False)
def set_user_availability(
    usuario_id: int,
    payload: DisponibilidadUpdate,
    db: Session = Depends(get_db)
):
    """Registra o actualiza la disponibilidad directamente por ID de usuario."""
    user = get_user_by_id(db, user_id=usuario_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Usuario con id {usuario_id} no encontrado"
        )
    return service.register_or_update_user_availability(
        db, usuario_id=usuario_id, data=payload
    )

@router.put("/{id}", response_model=DisponibilidadResponse)
def update_availability(
    id: int,
    payload: DisponibilidadUpdate,
    db: Session = Depends(get_db)
):
    """Actualiza un registro de disponibilidad por su ID."""
    updated = service.update_availability_by_id(db, availability_id=id, data=payload)
    if not updated:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Registro de disponibilidad {id} no encontrado"
        )
    return updated

@router.get("/user/{usuario_id}", response_model=DisponibilidadResponse | None)
def get_user_availability(
    usuario_id: int,
    allow_missing: bool = False,
    db: Session = Depends(get_db)
):
    """Consulta la disponibilidad actual de un usuario."""
    avail = service.get_user_availability(db, usuario_id=usuario_id)
    if not avail and not allow_missing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"El usuario {usuario_id} no tiene registro de disponibilidad"
        )
    return avail

@router.get("/currently-available", response_model=List[UsuarioDisponibleItem])
@router.get("/available-users", response_model=List[UsuarioDisponibleItem], include_in_schema=False)
def list_currently_available_users(db: Session = Depends(get_db)):
    """Consulta los estudiantes que están actualmente disponibles (disponible=true y activo=true)."""
    return service.get_currently_available_users(db)
