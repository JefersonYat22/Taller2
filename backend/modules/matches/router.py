from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

try:
    from backend.database import get_db
    from .schemas import MatchItem
    from . import service
except ImportError:
    from database import get_db
    from modules.matches.schemas import MatchItem
    from modules.matches import service

router = APIRouter(prefix="/matches", tags=["matches"])

@router.get("/{user_id}", response_model=List[MatchItem])
def get_user_matches(user_id: int, db: Session = Depends(get_db)):
    """
    Obtiene los estudiantes disponibles ordenados de mayor a menor por
    la cantidad de intereses que comparten con el usuario especificado.
    """
    matches = service.get_matches_for_user(db, user_id=user_id)
    if matches is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Usuario con id {user_id} no encontrado"
        )
    return matches
