from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

try:
    from backend.database import get_db
    from backend.modules.users.service import get_user_by_id
    from .schemas import (
        UbicacionCreate,
        UbicacionUpdate,
        UbicacionResponse,
        EstudianteUbicacionActiva,
    )
    from . import service
except ImportError:
    from database import get_db
    from modules.users.service import get_user_by_id
    from modules.locations.schemas import (
        UbicacionCreate,
        UbicacionUpdate,
        UbicacionResponse,
        EstudianteUbicacionActiva,
    )
    from modules.locations import service

router = APIRouter(prefix="/locations", tags=["locations"])
from .schemas import ModoSocialRequest
from .campus import CAMPUS_ZONES


@router.get("/campus")
def campus_zones():
    return CAMPUS_ZONES


@router.put("/user/{usuario_id}/social", response_model=UbicacionResponse)
def set_social_mode(usuario_id: int, payload: ModoSocialRequest, db: Session = Depends(get_db)):
    return service.set_social_mode(db, usuario_id, payload)

@router.post("", response_model=UbicacionResponse, status_code=status.HTTP_201_CREATED)
@router.post("/", response_model=UbicacionResponse, status_code=status.HTTP_201_CREATED, include_in_schema=False)
def save_location(
    payload: UbicacionCreate,
    db: Session = Depends(get_db)
):
    """Guarda o actualiza la ubicación de un estudiante."""
    user = get_user_by_id(db, user_id=payload.usuario_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Usuario con id {payload.usuario_id} no encontrado"
        )
    return service.save_or_update_location(
        db,
        usuario_id=payload.usuario_id,
        lugar=payload.lugar,
        latitud=payload.latitud,
        longitud=payload.longitud,
        activo=payload.activo,
    )

@router.put("/user/{usuario_id}", response_model=UbicacionResponse)
@router.post("/user/{usuario_id}", response_model=UbicacionResponse, include_in_schema=False)
def update_user_location(
    usuario_id: int,
    payload: UbicacionUpdate,
    db: Session = Depends(get_db)
):
    """Actualiza la ubicación de un estudiante por su ID de usuario."""
    user = get_user_by_id(db, user_id=usuario_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Usuario con id {usuario_id} no encontrado"
        )
    current_loc = service.get_user_location(db, usuario_id)
    current_lugar = payload.lugar or (current_loc.lugar if current_loc else "Campus FIIS")
    current_lat = payload.latitud if payload.latitud is not None else (current_loc.latitud if current_loc else None)
    current_lng = payload.longitud if payload.longitud is not None else (current_loc.longitud if current_loc else None)
    current_activo = payload.activo if payload.activo is not None else (current_loc.activo if current_loc else True)

    return service.save_or_update_location(
        db,
        usuario_id=usuario_id,
        lugar=current_lugar,
        latitud=current_lat,
        longitud=current_lng,
        activo=current_activo,
    )

@router.get("/user/{usuario_id}", response_model=UbicacionResponse | None)
def get_user_location(
    usuario_id: int,
    allow_missing: bool = False,
    db: Session = Depends(get_db)
):
    """Obtiene la ubicación registrada de un usuario."""
    loc = service.get_user_location(db, usuario_id=usuario_id)
    if not loc and not allow_missing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"El usuario con id {usuario_id} no tiene ubicación registrada"
        )
    return loc

@router.get("/active", response_model=List[EstudianteUbicacionActiva])
@router.get("/available-students", response_model=List[EstudianteUbicacionActiva], include_in_schema=False)
def get_active_locations(db: Session = Depends(get_db)):
    """Consulta las ubicaciones activas de los estudiantes actualmente disponibles."""
    return service.get_active_locations_of_available_students(db)
