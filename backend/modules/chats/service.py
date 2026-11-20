from typing import List, Optional
from sqlalchemy.orm import Session

try:
    from backend.modules.users.models import Usuario
    from .models import Chat, ChatUsuario, Mensaje
except ImportError:
    from modules.users.models import Usuario
    from modules.chats.models import Chat, ChatUsuario, Mensaje

def create_or_get_chat(db: Session, participant_ids: List[int], title: Optional[str] = None) -> Chat:
    # Si son exactamente 2 participantes, verificar si ya existe un chat 1-a-1
    unique_ids = sorted(set(participant_ids))
    # Ordered row locks serialize simultaneous chat creation between the same users.
    db.query(Usuario).filter(Usuario.id.in_(unique_ids)).order_by(Usuario.id).with_for_update().all()
    if len(unique_ids) == 2:
        u1, u2 = unique_ids[0], unique_ids[1]
        c1_ids = [
            row[0] for row in
            db.query(ChatUsuario.chat_id).filter(ChatUsuario.usuario_id == u1).with_for_update().all()
        ]
        if c1_ids:
            candidates = (
                db.query(Chat)
                .join(ChatUsuario, ChatUsuario.chat_id == Chat.id)
                .filter(Chat.id.in_(c1_ids))
                .filter(ChatUsuario.usuario_id == u2)
                .with_for_update().all()
            )
            for existing_chat in candidates:
                members = db.query(ChatUsuario).filter_by(chat_id=existing_chat.id).with_for_update().all()
                if len(members) == 2:
                    db.commit()
                    db.refresh(existing_chat)
                    return existing_chat

    # Crear nuevo chat
    new_chat = Chat(titulo=title)
    db.add(new_chat)
    db.flush()

    for uid in unique_ids:
        # Verificar que el usuario exista
        user_exists = db.query(Usuario).filter(Usuario.id == uid).first()
        if user_exists:
            membership = ChatUsuario(chat_id=new_chat.id, usuario_id=uid)
            db.add(membership)

    db.commit()
    db.refresh(new_chat)
    return new_chat

def get_user_chats(db: Session, user_id: int) -> List[dict]:
    # Buscar todos los chat_id en los que participa el usuario
    memberships = db.query(ChatUsuario).filter(ChatUsuario.usuario_id == user_id).all()
    chat_ids = [m.chat_id for m in memberships]

    if not chat_ids:
        return []

    chats = db.query(Chat).filter(Chat.id.in_(chat_ids)).all()
    results = []

    for c in chats:
        # Encontrar al otro participante
        other_membership = (
            db.query(ChatUsuario)
            .filter(ChatUsuario.chat_id == c.id)
            .filter(ChatUsuario.usuario_id != user_id)
            .first()
        )
        other_user = other_membership.usuario if other_membership else None

        # Obtener el último mensaje ordenando por fecha_hora desc y id desc
        last_msg = (
            db.query(Mensaje)
            .filter(Mensaje.chat_id == c.id)
            .order_by(Mensaje.fecha_hora.desc(), Mensaje.id.desc())
            .first()
        )

        results.append({
            "id": c.id,
            "titulo": c.titulo or (f"{other_user.nombre} {other_user.apellido}" if other_user else "Conversación"),
            "otro_usuario_id": other_user.id if other_user else None,
            "otro_usuario_nombre": f"{other_user.nombre} {other_user.apellido}" if other_user else None,
            "otro_usuario_foto": other_user.foto if other_user else None,
            "ultimo_mensaje": last_msg.contenido if last_msg else None,
            "ultimo_mensaje_hora": last_msg.fecha_hora if last_msg else c.creado_en,
        })

    # Ordenar por el mensaje más reciente
    results.sort(key=lambda x: x["ultimo_mensaje_hora"] or c.creado_en, reverse=True)
    return results

def get_chat_messages(db: Session, chat_id: int, after_id: int = 0) -> List[dict]:
    messages = (
        db.query(Mensaje)
        .filter(Mensaje.chat_id == chat_id)
        .filter(Mensaje.id > after_id)
        .order_by(Mensaje.fecha_hora.asc(), Mensaje.id.asc())
        .all()
    )

    results = []
    for m in messages:
        sender_name = f"{m.remitente.nombre} {m.remitente.apellido}".strip() if m.remitente else None
        results.append({
            "id": m.id,
            "chat_id": m.chat_id,
            "remitente_id": m.remitente_id,
            "remitente_nombre": sender_name,
            "contenido": m.contenido,
            "fecha_hora": m.fecha_hora,
        })
    return results

def send_message(db: Session, chat_id: int, sender_id: int, content: str) -> dict:
    chat = db.query(Chat).filter(Chat.id == chat_id).first()
    if not chat:
        return None

    user = db.query(Usuario).filter(Usuario.id == sender_id).first()
    if not user:
        return None

    # Sending a message must never grant membership in a private conversation.
    membership = (
        db.query(ChatUsuario)
        .filter(ChatUsuario.chat_id == chat_id, ChatUsuario.usuario_id == sender_id)
        .first()
    )
    if not membership:
        return None

    msg = Mensaje(
        chat_id=chat_id,
        remitente_id=sender_id,
        contenido=content.strip(),
    )
    db.add(msg)
    db.commit()
    db.refresh(msg)

    return {
        "id": msg.id,
        "chat_id": msg.chat_id,
        "remitente_id": msg.remitente_id,
        "remitente_nombre": f"{user.nombre} {user.apellido}".strip(),
        "contenido": msg.contenido,
        "fecha_hora": msg.fecha_hora,
    }
