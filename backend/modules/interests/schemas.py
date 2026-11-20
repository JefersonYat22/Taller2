from typing import List, Optional
from pydantic import BaseModel, ConfigDict

class InteresBase(BaseModel):
    nombre: str

class InteresCreate(InteresBase):
    pass

class InteresResponse(InteresBase):
    id: int

    model_config = ConfigDict(from_attributes=True)

class AsignarInteresesRequest(BaseModel):
    intereses_ids: Optional[List[int]] = None
    intereses_nombres: Optional[List[str]] = None

class UsuarioInteresesResponse(BaseModel):
    usuario_id: int
    intereses: List[InteresResponse]
