from datetime import date
from typing import List, Optional
from sqlalchemy.orm import Session

try:
    from backend.modules.users.models import Usuario
    from .models import Disponibilidad
    from .schemas import DisponibilidadCreate, DisponibilidadUpdate
except ImportError:
    from modules.users.models import Usuario
    from modules.availability.models import Disponibilidad
    from modules.availability.schemas import DisponibilidadCreate, DisponibilidadUpdate

def get_availability_by_id(db: Session, availability_id: int) -> Optional[Disponibilidad]:
    return db.query(Disponibilidad).filter(Disponibilidad.id == availability_id).first()

def get_user_availability(db: Session, usuario_id: int) -> Optional[Disponibilidad]:
    return (
        db.query(Disponibilidad)
        .filter(Disponibilidad.usuario_id == usuario_id)
        .order_by(Disponibilidad.id.desc())
        .first()
    )

def register_or_update_user_availability(
    db: Session,
    usuario_id: int,
    data: DisponibilidadCreate | DisponibilidadUpdate
) -> Disponibilidad:
    existing = get_user_availability(db, usuario_id)
    if existing:
        update_data = data.model_dump(exclude_unset=True)
        # No sobreescribir usuario_id si viene en data
        update_data.pop("usuario_id", None)
        for field, value in update_data.items():
            setattr(existing, field, value)
        db.commit()
        db.refresh(existing)
        return existing

    new_avail = Disponibilidad(
        usuario_id=usuario_id,
        disponible=getattr(data, "disponible", True),
        fecha=getattr(data, "fecha", None) or date.today(),
        hora_inicio=getattr(data, "hora_inicio", None),
        hora_fin=getattr(data, "hora_fin", None),
        activo=getattr(data, "activo", True),
    )
    db.add(new_avail)
    db.commit()
    db.refresh(new_avail)
    return new_avail

def update_availability_by_id(
    db: Session,
    availability_id: int,
    data: DisponibilidadUpdate
) -> Optional[Disponibilidad]:
    existing = get_availability_by_id(db, availability_id)
    if not existing:
        return None

    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(existing, field, value)

    db.commit()
    db.refresh(existing)
    return existing

def get_currently_available_users(db: Session) -> List[dict]:
    """
    Retorna usuarios que tienen estado disponible == True y activo == True.
    """
    records = (
        db.query(Usuario, Disponibilidad)
        .join(Disponibilidad, Disponibilidad.usuario_id == Usuario.id)
        .filter(Disponibilidad.disponible.is_(True))
        .filter(Disponibilidad.activo.is_(True))
        .all()
    )

    results = []
    seen_users = set()
    for user, avail in records:
        if user.id in seen_users:
            continue
        seen_users.add(user.id)
        results.append({
            "id": user.id,
            "nombre": user.nombre,
            "apellido": user.apellido,
            "correo_uni": user.correo_uni,
            "carrera": user.carrera,
            "ciclo": user.ciclo,
            "foto": user.foto,
            "descripcion": user.descripcion,
            "disponibilidad": avail,
        })

    return results
