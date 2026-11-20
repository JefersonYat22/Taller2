from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

try:
    from backend.database import get_db
    from backend.modules.users.service import get_user_by_id
    from .schemas import (
        ChatCreate,
        MensajeCreate,
        MensajeResponse,
        ChatListItem,
        ChatDetailResponse,
    )
    from . import service
except ImportError:
    from database import get_db
    from modules.users.service import get_user_by_id
    from modules.chats.schemas import (
        ChatCreate,
        MensajeCreate,
        MensajeResponse,
        ChatListItem,
        ChatDetailResponse,
    )
    from modules.chats import service

router = APIRouter(prefix="/chats", tags=["chats"])
try:
    from backend.modules.users.auth import require_user
except ImportError:
    from modules.users.auth import require_user

@router.post("", response_model=ChatListItem, status_code=status.HTTP_201_CREATED)
@router.post("/", response_model=ChatListItem, status_code=status.HTTP_201_CREATED, include_in_schema=False)
def create_chat(payload: ChatCreate, db: Session = Depends(get_db), current=Depends(require_user)):
    """Crea una nueva conversación o retorna la existente entre los participantes."""
    if len(set(payload.participantes_ids)) < 2:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Se requieren al menos 2 participantes para iniciar un chat"
        )
    for uid in payload.participantes_ids:
        if not get_user_by_id(db, uid):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Participante con id {uid} no encontrado"
            )

    chat = service.create_or_get_chat(
        db, participant_ids=payload.participantes_ids, title=payload.titulo
    )
    # Formatear respuesta como ChatListItem
    user_chats = service.get_user_chats(db, user_id=current.id)
    for item in user_chats:
        if item["id"] == chat.id:
            return item

    return {
        "id": chat.id,
        "titulo": chat.titulo or "Nueva conversación",
        "otro_usuario_id": payload.participantes_ids[1],
        "otro_usuario_nombre": "Participante",
        "otro_usuario_foto": None,
        "ultimo_mensaje": None,
        "ultimo_mensaje_hora": chat.creado_en,
    }

@router.get("/user/{user_id}", response_model=List[ChatListItem])
def list_user_chats(user_id: int, db: Session = Depends(get_db)):
    """Lista todas las conversaciones en las que participa un usuario con su último mensaje."""
    user = get_user_by_id(db, user_id=user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Usuario con id {user_id} no encontrado"
        )
    return service.get_user_chats(db, user_id=user_id)

@router.get("/{chat_id}/messages", response_model=List[MensajeResponse])
def get_chat_messages(chat_id: int, after_id: int = Query(0, ge=0), db: Session = Depends(get_db)):
    """Obtiene el historial de mensajes de una conversación ordenados por fecha y hora."""
    return service.get_chat_messages(db, chat_id=chat_id, after_id=after_id)

@router.post("/{chat_id}/messages", response_model=MensajeResponse, status_code=status.HTTP_201_CREATED)
def send_chat_message(
    chat_id: int,
    payload: MensajeCreate,
    db: Session = Depends(get_db)
):
    """Envía un nuevo mensaje en la conversación."""
    if not payload.contenido or not payload.contenido.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El contenido del mensaje no puede estar vacío"
        )

    msg = service.send_message(
        db,
        chat_id=chat_id,
        sender_id=payload.remitente_id,
        content=payload.contenido
    )
    if not msg:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat o remitente no encontrado"
        )
    return msg
