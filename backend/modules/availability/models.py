from datetime import date, time
from sqlalchemy import Column, Integer, Boolean, Date, Time, ForeignKey
from sqlalchemy.orm import relationship

try:
    from backend.database import Base
    from backend.modules.users.models import Usuario
except ImportError:
    from database import Base
    from modules.users.models import Usuario

class Disponibilidad(Base):
    __tablename__ = "disponibilidades"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id", ondelete="CASCADE"), nullable=False, index=True)
    disponible = Column(Boolean, default=True, nullable=False)
    fecha = Column(Date, nullable=True)
    hora_inicio = Column(Time, nullable=True)
    hora_fin = Column(Time, nullable=True)
    activo = Column(Boolean, default=True, nullable=False)

    # Relación con el usuario
    usuario = relationship("Usuario", backref="disponibilidades")

    def __repr__(self) -> str:
        return f"<Disponibilidad(id={self.id}, usuario_id={self.usuario_id}, disponible={self.disponible}, activo={self.activo})>"
