from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey
from sqlalchemy.orm import relationship

try:
    from backend.database import Base
    from backend.modules.users.models import Usuario
except ImportError:
    from database import Base
    from modules.users.models import Usuario

class Ubicacion(Base):
    __tablename__ = "ubicaciones"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id", ondelete="CASCADE"), nullable=False, index=True)
    lugar = Column(String(150), nullable=False)
    latitud = Column(Float, nullable=True)
    longitud = Column(Float, nullable=True)
    activo = Column(Boolean, default=True, nullable=False)

    # Relación con el usuario
    usuario = relationship("Usuario", backref="ubicaciones")

    def __repr__(self) -> str:
        return f"<Ubicacion(id={self.id}, usuario_id={self.usuario_id}, lugar='{self.lugar}', activo={self.activo})>"
