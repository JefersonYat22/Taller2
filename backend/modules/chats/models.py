from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, UniqueConstraint, func
from sqlalchemy.orm import relationship

try:
    from backend.database import Base
    from backend.modules.users.models import Usuario
except ImportError:
    from database import Base
    from modules.users.models import Usuario

class Chat(Base):
    __tablename__ = "chats"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    titulo = Column(String(150), nullable=True)
    creado_en = Column(DateTime, default=func.now(), nullable=False)

    # Relaciones
    participantes_rel = relationship("ChatUsuario", back_populates="chat", cascade="all, delete-orphan")
    mensajes = relationship("Mensaje", back_populates="chat", cascade="all, delete-orphan", order_by="Mensaje.fecha_hora.asc()")

    def __repr__(self) -> str:
        return f"<Chat(id={self.id}, titulo='{self.titulo}')>"

class ChatUsuario(Base):
    __tablename__ = "chat_usuarios"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    chat_id = Column(Integer, ForeignKey("chats.id", ondelete="CASCADE"), nullable=False, index=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id", ondelete="CASCADE"), nullable=False, index=True)
    unido_en = Column(DateTime, default=func.now(), nullable=False)

    __table_args__ = (
        UniqueConstraint("chat_id", "usuario_id", name="uq_chat_usuario"),
    )

    # Relaciones
    chat = relationship("Chat", back_populates="participantes_rel")
    usuario = relationship("Usuario", backref="chat_membresias")

    def __repr__(self) -> str:
        return f"<ChatUsuario(chat_id={self.chat_id}, usuario_id={self.usuario_id})>"

class Mensaje(Base):
    __tablename__ = "mensajes"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    chat_id = Column(Integer, ForeignKey("chats.id", ondelete="CASCADE"), nullable=False, index=True)
    remitente_id = Column(Integer, ForeignKey("usuarios.id", ondelete="CASCADE"), nullable=False, index=True)
    contenido = Column(Text, nullable=False)
    fecha_hora = Column(DateTime, default=func.now(), nullable=False)

    # Relaciones
    chat = relationship("Chat", back_populates="mensajes")
    remitente = relationship("Usuario", backref="mensajes_enviados")

    def __repr__(self) -> str:
        return f"<Mensaje(id={self.id}, chat_id={self.chat_id}, remitente_id={self.remitente_id}, fecha_hora={self.fecha_hora})>"
