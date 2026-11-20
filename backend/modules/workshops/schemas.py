from pydantic import BaseModel


class TallerResponse(BaseModel):
    id: int
    titulo: str
    categoria: str
    descripcion: str
    imagen: str
    lugar: str
    horario: str
    inscrito: bool
    participantes: int
