from sqlalchemy import Column, Integer, String, Time, ForeignKey, Index
try:
    from backend.database import Base
except ImportError:
    from database import Base


class Clase(Base):
    __tablename__ = "clases"
    id = Column(Integer, primary_key=True, autoincrement=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id", ondelete="CASCADE"), nullable=False)
    curso = Column(String(120), nullable=False)
    dia = Column(Integer, nullable=False)  # Monday=0, Sunday=6
    inicio = Column(Time, nullable=False)
    fin = Column(Time, nullable=False)
    aula = Column(String(100), nullable=False)
    __table_args__ = (Index("ix_clases_usuario_dia", "usuario_id", "dia"),)
