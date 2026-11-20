from datetime import date, time
from typing import Optional
from pydantic import BaseModel, ConfigDict

try:
    from backend.modules.users.schemas import UsuarioResponse
except ImportError:
    from modules.users.schemas import UsuarioResponse

class DisponibilidadBase(BaseModel):
    disponible: bool = True
    fecha: Optional[date] = None
    hora_inicio: Optional[time] = None
    hora_fin: Optional[time] = None
    activo: bool = True

class DisponibilidadCreate(DisponibilidadBase):
    usuario_id: int

class DisponibilidadUpdate(BaseModel):
    disponible: Optional[bool] = None
    fecha: Optional[date] = None
    hora_inicio: Optional[time] = None
    hora_fin: Optional[time] = None
    activo: Optional[bool] = None

class DisponibilidadResponse(DisponibilidadBase):
    id: int
    usuario_id: int

    model_config = ConfigDict(from_attributes=True)

class UsuarioDisponibleItem(BaseModel):
    id: int
    nombre: str
    apellido: str
    correo_uni: str
    carrera: Optional[str] = None
    ciclo: Optional[str] = None
    foto: Optional[str] = None
    descripcion: Optional[str] = None
    disponibilidad: DisponibilidadResponse

    model_config = ConfigDict(from_attributes=True)
