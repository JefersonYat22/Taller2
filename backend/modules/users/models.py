from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Boolean

try:
    from backend.database import Base
except ImportError:
    from database import Base

class Usuario(Base):
    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    nombre = Column(String(100), nullable=False)
    apellido = Column(String(100), nullable=False)
    correo_uni = Column(String(150), unique=True, index=True, nullable=False)
    carrera = Column(String(100), nullable=True)
    ciclo = Column(String(20), nullable=True)
    foto = Column(String(500), nullable=True)
    descripcion = Column(Text, nullable=True)
    password_hash = Column(String(255), nullable=True)
    verificado = Column(Boolean, default=False, nullable=False)

    def __repr__(self) -> str:
        return f"<Usuario(id={self.id}, nombre='{self.nombre}', correo_uni='{self.correo_uni}')>"


class Sesion(Base):
    __tablename__ = "sesiones"
    token_hash = Column(String(64), primary_key=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False, index=True)
    expira_en = Column(DateTime, nullable=False)


class CodigoVerificacion(Base):
    __tablename__ = "codigos_verificacion"

    id = Column(Integer, primary_key=True, autoincrement=True)
    correo_uni = Column(String(150), index=True, nullable=False)
    codigo = Column(String(6), nullable=False)
    creado_en = Column(DateTime, nullable=False)
    expira_en = Column(DateTime, nullable=False)
    usado = Column(Boolean, default=False, nullable=False)
