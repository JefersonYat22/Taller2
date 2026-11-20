from datetime import time
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class ClaseCreate(BaseModel):
    curso: str = Field(min_length=1, max_length=120)
    dia: int = Field(ge=0, le=6)
    inicio: time
    fin: time
    aula: str = Field(min_length=1, max_length=100)

    @field_validator("curso", "aula", mode="before")
    @classmethod
    def trim(cls, value):
        return value.strip() if isinstance(value, str) else value

    @model_validator(mode="after")
    def ordered_times(self):
        if self.inicio.tzinfo or self.fin.tzinfo or self.inicio.second or self.fin.second or self.inicio.microsecond or self.fin.microsecond:
            raise ValueError("Usa horas locales con precisión de minutos")
        if self.fin <= self.inicio:
            raise ValueError("La hora de fin debe ser posterior a la de inicio")
        return self


class ClaseResponse(ClaseCreate):
    id: int
    usuario_id: int
    model_config = ConfigDict(from_attributes=True)
