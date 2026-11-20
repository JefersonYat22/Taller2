from sqlalchemy import Column, Integer, String, Text, ForeignKey, UniqueConstraint
try:
    from backend.database import Base
except ImportError:
    from database import Base


class Taller(Base):
    __tablename__ = "talleres"
    id = Column(Integer, primary_key=True, autoincrement=True)
    slug = Column(String(80), unique=True, nullable=False)
    titulo = Column(String(150), nullable=False)
    categoria = Column(String(80), nullable=False)
    descripcion = Column(Text, nullable=False)
    imagen = Column(String(250), nullable=False)
    lugar = Column(String(150), nullable=False)
    horario = Column(String(150), nullable=False)


class Inscripcion(Base):
    __tablename__ = "inscripciones_talleres"
    id = Column(Integer, primary_key=True, autoincrement=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id", ondelete="CASCADE"), nullable=False)
    taller_id = Column(Integer, ForeignKey("talleres.id", ondelete="CASCADE"), nullable=False)
    __table_args__ = (UniqueConstraint("usuario_id", "taller_id", name="uq_inscripcion_taller"),)
