from fastapi import HTTPException
from sqlalchemy.orm import Session
from .models import Clase
try:
    from backend.modules.users.models import Usuario
except ImportError:
    from modules.users.models import Usuario


def list_classes(db: Session, user_id: int):
    return db.query(Clase).filter_by(usuario_id=user_id).order_by(Clase.dia, Clase.inicio).all()


def owned_class(db: Session, user_id: int, class_id: int):
    record = db.query(Clase).filter_by(id=class_id, usuario_id=user_id).with_for_update().first()
    if not record:
        raise HTTPException(404, "Clase no encontrada en tu horario")
    return record


def save_class(db: Session, user_id: int, payload, class_id: int | None = None):
    # Serialize changes per student so simultaneous requests cannot create overlaps.
    db.query(Usuario).filter_by(id=user_id).with_for_update().first()
    record = owned_class(db, user_id, class_id) if class_id else None
    query = db.query(Clase).filter(Clase.usuario_id == user_id, Clase.dia == payload.dia,
                                  Clase.inicio < payload.fin, Clase.fin > payload.inicio)
    if class_id:
        query = query.filter(Clase.id != class_id)
    if query.with_for_update().first():
        raise HTTPException(409, "Ya tienes una clase en ese intervalo. Revisa tu horario.")
    if not record:
        record = Clase(usuario_id=user_id)
        db.add(record)
    for field, value in payload.model_dump().items():
        setattr(record, field, value)
    db.commit()
    db.refresh(record)
    return record
