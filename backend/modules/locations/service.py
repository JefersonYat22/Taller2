from typing import List, Optional
from sqlalchemy.orm import Session
from fastapi import HTTPException
from .campus import BY_NAME

try:
    from backend.modules.users.models import Usuario
    from backend.modules.availability.models import Disponibilidad
    from .models import Ubicacion
    from .schemas import UbicacionCreate, UbicacionUpdate
except ImportError:
    from modules.users.models import Usuario
    from modules.availability.models import Disponibilidad
    from modules.locations.models import Ubicacion
    from modules.locations.schemas import UbicacionCreate, UbicacionUpdate

def get_user_location(db: Session, usuario_id: int) -> Optional[Ubicacion]:
    return (
        db.query(Ubicacion)
        .filter(Ubicacion.usuario_id == usuario_id)
        .order_by(Ubicacion.id.desc())
        .first()
    )


def set_social_mode(db: Session, user_id: int, payload):
    db.query(Usuario).filter_by(id=user_id).with_for_update().first()
    location = get_user_location(db, user_id)
    place = payload.lugar or (location.lugar if location else None)
    if payload.activo and place not in BY_NAME:
        raise HTTPException(422, "Selecciona primero una zona del campus para activar el Modo Social")
    if not location:
        location = Ubicacion(usuario_id=user_id, lugar=place or "Campus FIIS", activo=False)
        db.add(location)
    location.lugar = place or location.lugar
    location.activo = payload.activo
    availability = (db.query(Disponibilidad).filter_by(usuario_id=user_id)
                    .order_by(Disponibilidad.id.desc()).first())
    if not availability:
        availability = Disponibilidad(usuario_id=user_id)
        db.add(availability)
    availability.disponible = payload.activo
    availability.activo = payload.activo
    db.commit()
    db.refresh(location)
    return location

def save_or_update_location(
    db: Session,
    usuario_id: int,
    lugar: str,
    latitud: Optional[float] = None,
    longitud: Optional[float] = None,
    activo: bool = True,
) -> Ubicacion:
    existing = get_user_location(db, usuario_id)
    if existing:
        existing.lugar = lugar
        if latitud is not None:
            existing.latitud = latitud
        if longitud is not None:
            existing.longitud = longitud
        existing.activo = activo
        db.commit()
        db.refresh(existing)
        return existing

    new_location = Ubicacion(
        usuario_id=usuario_id,
        lugar=lugar,
        latitud=latitud,
        longitud=longitud,
        activo=activo,
    )
    db.add(new_location)
    db.commit()
    db.refresh(new_location)
    return new_location

def get_active_locations_of_available_students(db: Session) -> List[dict]:
    """
    Retorna las ubicaciones activas (activo=True) de estudiantes
    que se encuentren disponibles (disponible=True y activo=True en Disponibilidad).
    """
    query = (
        db.query(Usuario, Ubicacion, Disponibilidad)
        .join(Ubicacion, Ubicacion.usuario_id == Usuario.id)
        .join(Disponibilidad, Disponibilidad.usuario_id == Usuario.id)
        .filter(Ubicacion.activo.is_(True))
        .filter(Disponibilidad.disponible.is_(True))
        .filter(Disponibilidad.activo.is_(True))
    )

    results = []
    seen_users = set()
    for user, loc, avail in query.all():
        if user.id in seen_users:
            continue
        seen_users.add(user.id)
        results.append({
            "usuario_id": user.id,
            "nombre": user.nombre,
            "apellido": user.apellido,
            "carrera": user.carrera,
            "ciclo": user.ciclo,
            "foto": user.foto,
            "descripcion": user.descripcion,
            "lugar": loc.lugar,
            "latitud": loc.latitud,
            "longitud": loc.longitud,
            "activo": loc.activo,
            "disponible": avail.disponible,
        })
    return results
