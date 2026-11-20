from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session
try:
    from backend.database import get_db
    from backend.modules.users.auth import require_user
except ImportError:
    from database import get_db
    from modules.users.auth import require_user
from .schemas import TallerResponse
from .models import Inscripcion
from . import service

router = APIRouter(prefix="/workshops", tags=["workshops"])


@router.get("", response_model=list[TallerResponse])
def list_workshops(user=Depends(require_user), db: Session = Depends(get_db)):
    return service.list_workshops(db, user.id)


@router.post("/{workshop_id}/enrollment", status_code=204)
def enroll(workshop_id: int, user=Depends(require_user), db: Session = Depends(get_db)):
    service.enroll(db, user.id, workshop_id)
    return Response(status_code=204)


@router.delete("/{workshop_id}/enrollment", status_code=204)
def cancel(workshop_id: int, user=Depends(require_user), db: Session = Depends(get_db)):
    db.query(Inscripcion).filter_by(usuario_id=user.id, taller_id=workshop_id).delete()
    db.commit()
    return Response(status_code=204)
