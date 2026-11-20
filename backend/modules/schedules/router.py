from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session
try:
    from backend.database import get_db
    from backend.modules.users.auth import require_user
except ImportError:
    from database import get_db
    from modules.users.auth import require_user
from .schemas import ClaseCreate, ClaseResponse
from . import service

router = APIRouter(prefix="/schedules", tags=["schedules"])


@router.get("", response_model=list[ClaseResponse])
def list_classes(user=Depends(require_user), db: Session = Depends(get_db)):
    return service.list_classes(db, user.id)


@router.post("", response_model=ClaseResponse, status_code=201)
def add_class(payload: ClaseCreate, user=Depends(require_user), db: Session = Depends(get_db)):
    return service.save_class(db, user.id, payload)


@router.put("/{class_id}", response_model=ClaseResponse)
def edit_class(class_id: int, payload: ClaseCreate, user=Depends(require_user), db: Session = Depends(get_db)):
    return service.save_class(db, user.id, payload, class_id)


@router.delete("/{class_id}", status_code=204)
def delete_class(class_id: int, user=Depends(require_user), db: Session = Depends(get_db)):
    db.delete(service.owned_class(db, user.id, class_id))
    db.commit()
    return Response(status_code=204)
