from typing import Optional
from pydantic import BaseModel, ConfigDict, Field

class UbicacionBase(BaseModel):
    lugar: str = Field(min_length=1, max_length=150)
    latitud: Optional[float] = Field(default=None, ge=-90, le=90)
    longitud: Optional[float] = Field(default=None, ge=-180, le=180)
    activo: bool = True

class UbicacionCreate(UbicacionBase):
    usuario_id: int

class UbicacionUpdate(BaseModel):
    lugar: Optional[str] = Field(default=None, min_length=1, max_length=150)
    latitud: Optional[float] = Field(default=None, ge=-90, le=90)
    longitud: Optional[float] = Field(default=None, ge=-180, le=180)
    activo: Optional[bool] = None


class ModoSocialRequest(BaseModel):
    activo: bool
    lugar: Optional[str] = Field(default=None, max_length=150)

class UbicacionResponse(UbicacionBase):
    id: int
    usuario_id: int

    model_config = ConfigDict(from_attributes=True)

class EstudianteUbicacionActiva(BaseModel):
    usuario_id: int
    nombre: str
    apellido: str
    carrera: Optional[str] = None
    ciclo: Optional[str] = None
    foto: Optional[str] = None
    descripcion: Optional[str] = None
    lugar: str
    latitud: Optional[float] = None
    longitud: Optional[float] = None
    activo: bool = True
    disponible: bool = True

    model_config = ConfigDict(from_attributes=True)
