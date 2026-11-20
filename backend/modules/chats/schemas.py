from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field, field_validator

class ChatCreate(BaseModel):
    participantes_ids: List[int] = Field(min_length=2, max_length=50)
    titulo: Optional[str] = Field(default=None, max_length=150)

class MensajeCreate(BaseModel):
    remitente_id: int
    contenido: str = Field(min_length=1, max_length=5000)

    @field_validator("contenido", mode="before")
    @classmethod
    def trim_content(cls, value):
        return value.strip() if isinstance(value, str) else value

class MensajeResponse(BaseModel):
    id: int
    chat_id: int
    remitente_id: int
    remitente_nombre: Optional[str] = None
    contenido: str
    fecha_hora: datetime

    model_config = ConfigDict(from_attributes=True)

class ChatListItem(BaseModel):
    id: int
    titulo: Optional[str] = None
    otro_usuario_id: Optional[int] = None
    otro_usuario_nombre: Optional[str] = None
    otro_usuario_foto: Optional[str] = None
    ultimo_mensaje: Optional[str] = None
    ultimo_mensaje_hora: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)

class ChatDetailResponse(BaseModel):
    id: int
    titulo: Optional[str] = None
    creado_en: datetime
    participantes: List[int]
    mensajes: List[MensajeResponse] = []

    model_config = ConfigDict(from_attributes=True)
