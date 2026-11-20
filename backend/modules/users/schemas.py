from typing import Optional
from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

class UsuarioBase(BaseModel):
    nombre: str = Field(min_length=1, max_length=100)
    apellido: str = Field(min_length=1, max_length=100)
    correo_uni: EmailStr = Field(max_length=150)
    carrera: Optional[str] = Field(default=None, max_length=100)
    ciclo: Optional[str] = Field(default=None, max_length=20)
    foto: Optional[str] = Field(default=None, max_length=500)
    descripcion: Optional[str] = None

    @field_validator("nombre", "apellido", "correo_uni", mode="before")
    @classmethod
    def normalize(cls, value, info):
        if isinstance(value, str):
            return value.strip().lower() if info.field_name == "correo_uni" else value.strip()
        return value

class UsuarioCreate(UsuarioBase):
    password: str = Field(min_length=8, max_length=128)

    @field_validator("correo_uni")
    @classmethod
    def institutional_email(cls, value):
        parts = value.strip().lower().split("@")
        if len(parts) != 2 or not parts[0] or "." not in parts[1]:
            raise ValueError("Ingresa un correo electrónico válido")
        return value.strip().lower()

    @field_validator("password")
    @classmethod
    def password_not_blank(cls, value):
        if not value.strip():
            raise ValueError("La contraseña no puede estar vacía")
        return value

class UsuarioUpdate(BaseModel):
    nombre: Optional[str] = Field(default=None, min_length=1, max_length=100)
    apellido: Optional[str] = Field(default=None, min_length=1, max_length=100)
    correo_uni: Optional[EmailStr] = Field(default=None, max_length=150)
    carrera: Optional[str] = Field(default=None, max_length=100)
    ciclo: Optional[str] = Field(default=None, max_length=20)
    foto: Optional[str] = Field(default=None, max_length=500)
    descripcion: Optional[str] = None

    @field_validator("nombre", "apellido", "correo_uni", mode="before")
    @classmethod
    def required_value(cls, value, info):
        if value is None or (isinstance(value, str) and not value.strip()):
            raise ValueError("Este campo no puede estar vacío")
        if isinstance(value, str):
            return value.strip().lower() if info.field_name == "correo_uni" else value.strip()
        return value

    @field_validator("correo_uni")
    @classmethod
    def institutional_email(cls, value):
        return UsuarioCreate.institutional_email(value)

class UsuarioResponse(UsuarioBase):
    id: int
    verificado: bool = False

    model_config = ConfigDict(from_attributes=True)


class LoginRequest(BaseModel):
    correo_uni: str = Field(min_length=1, max_length=150)
    password: str = Field(min_length=1, max_length=128)

    @field_validator("correo_uni", mode="before")
    @classmethod
    def normalize(cls, value):
        return value.strip().lower() if isinstance(value, str) else value


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UsuarioResponse


class VerifyEmailRequest(BaseModel):
    correo_uni: str = Field(min_length=1, max_length=150)
    codigo: str = Field(min_length=6, max_length=6)

    @field_validator("correo_uni", mode="before")
    @classmethod
    def normalize_email(cls, value):
        return value.strip().lower() if isinstance(value, str) else value

    @field_validator("codigo", mode="before")
    @classmethod
    def normalize_code(cls, value):
        return value.strip() if isinstance(value, str) else value


class ResendCodeRequest(BaseModel):
    correo_uni: str = Field(min_length=1, max_length=150)

    @field_validator("correo_uni", mode="before")
    @classmethod
    def normalize_email(cls, value):
        return value.strip().lower() if isinstance(value, str) else value


class VerifyEmailResponse(BaseModel):
    message: str
    verificado: bool = True


class GoogleAuthRequest(BaseModel):
    credential: str = Field(min_length=10)


class ChangePasswordRequest(BaseModel):
    current_password: Optional[str] = None
    new_password: str = Field(min_length=8, max_length=128)
