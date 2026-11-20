from sqlalchemy import Column, Integer, String, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship

try:
    from backend.database import Base
    from backend.modules.users.models import Usuario
except ImportError:
    from database import Base
    from modules.users.models import Usuario

class Interes(Base):
    __tablename__ = "intereses"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    nombre = Column(String(100), unique=True, nullable=False, index=True)

    # Relación directa con la tabla asociativa
    usuarios_rel = relationship("UsuarioInteres", back_populates="interes", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<Interes(id={self.id}, nombre='{self.nombre}')>"

class UsuarioInteres(Base):
    __tablename__ = "usuario_intereses"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id", ondelete="CASCADE"), nullable=False, index=True)
    interes_id = Column(Integer, ForeignKey("intereses.id", ondelete="CASCADE"), nullable=False, index=True)

    __table_args__ = (
        UniqueConstraint("usuario_id", "interes_id", name="uq_usuario_interes"),
    )

    # Relaciones ORM
    usuario = relationship("Usuario", backref="usuario_intereses")
    interes = relationship("Interes", back_populates="usuarios_rel")

    def __repr__(self) -> str:
        return f"<UsuarioInteres(usuario_id={self.usuario_id}, interes_id={self.interes_id})>"
