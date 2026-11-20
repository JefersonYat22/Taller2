from .models import Ubicacion
from .schemas import (
    UbicacionBase,
    UbicacionCreate,
    UbicacionUpdate,
    UbicacionResponse,
    EstudianteUbicacionActiva,
)
from .router import router

__all__ = [
    "Ubicacion",
    "UbicacionBase",
    "UbicacionCreate",
    "UbicacionUpdate",
    "UbicacionResponse",
    "EstudianteUbicacionActiva",
    "router",
]
