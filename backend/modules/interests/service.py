from typing import List, Optional
from sqlalchemy.orm import Session

try:
    from backend.modules.users.models import Usuario
    from .models import Interes, UsuarioInteres
except ImportError:
    from modules.users.models import Usuario
    from modules.interests.models import Interes, UsuarioInteres

def get_interests(db: Session, skip: int = 0, limit: int = 100) -> List[Interes]:
    return db.query(Interes).order_by(Interes.nombre.asc()).offset(skip).limit(limit).all()

def get_interest_by_id(db: Session, interest_id: int) -> Optional[Interes]:
    return db.query(Interes).filter(Interes.id == interest_id).first()

def get_interest_by_name(db: Session, name: str) -> Optional[Interes]:
    cleaned_name = name.strip()
    return db.query(Interes).filter(Interes.nombre.ilike(cleaned_name)).first()

def create_interest(db: Session, name: str) -> Interes:
    cleaned_name = name.strip()
    interest = Interes(nombre=cleaned_name)
    db.add(interest)
    db.commit()
    db.refresh(interest)
    return interest

def get_or_create_interest(db: Session, name: str) -> Interes:
    existing = get_interest_by_name(db, name)
    if existing:
        return existing
    return create_interest(db, name)

def get_user_interests(db: Session, user_id: int) -> List[Interes]:
    user = db.query(Usuario).filter(Usuario.id == user_id).first()
    if not user:
        return []
    
    return (
        db.query(Interes)
        .join(UsuarioInteres, UsuarioInteres.interes_id == Interes.id)
        .filter(UsuarioInteres.usuario_id == user_id)
        .order_by(Interes.nombre.asc())
        .all()
    )

def assign_interests_to_user(
    db: Session,
    user_id: int,
    interest_ids: Optional[List[int]] = None,
    interest_names: Optional[List[str]] = None,
) -> List[Interes]:
    user = db.query(Usuario).filter(Usuario.id == user_id).first()
    if not user:
        return []

    target_interest_ids = set()

    if interest_ids:
        for i_id in interest_ids:
            found = get_interest_by_id(db, i_id)
            if found:
                target_interest_ids.add(found.id)

    if interest_names:
        for name in interest_names:
            if name and name.strip():
                interes = get_or_create_interest(db, name.strip())
                target_interest_ids.add(interes.id)

    # Reemplazar los intereses actuales del usuario
    db.query(UsuarioInteres).filter(UsuarioInteres.usuario_id == user_id).delete()
    db.flush()

    for i_id in target_interest_ids:
        db.add(UsuarioInteres(usuario_id=user_id, interes_id=i_id))

    db.commit()

    return get_user_interests(db, user_id)
