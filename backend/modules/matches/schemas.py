from typing import List, Optional
from pydantic import BaseModel, ConfigDict

class MatchItem(BaseModel):
    id: int
    nombre: str
    apellido: Optional[str] = None
    carrera: Optional[str] = None
    ciclo: Optional[str] = None
    foto: Optional[str] = None
    descripcion: Optional[str] = None
    ubicacion: Optional[str] = None
    map_x: Optional[float] = None
    map_y: Optional[float] = None
    zona_cercana: bool = False
    intereses_comunes: List[str]
    cantidad_intereses_comunes: int

    model_config = ConfigDict(from_attributes=True)
