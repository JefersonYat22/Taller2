from fastapi import HTTPException
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from .models import Taller, Inscripcion

CATALOG = [
    ("python", "Python: de cero a tu primer proyecto", "PROGRAMACIÓN", "Aprende variables, funciones y estructuras de datos construyendo una herramienta para tu vida universitaria.", "programacion"),
    ("ia", "Inteligencia artificial en la práctica", "INTELIGENCIA ARTIFICIAL", "Explora modelos de aprendizaje automático, prepara datos y construye tu primer clasificador con Python.", "ia"),
    ("seguridad", "Ciberseguridad: protege tu mundo digital", "CIBERSEGURIDAD", "Practica buenas medidas de seguridad, detecta phishing y conoce las bases de un laboratorio de seguridad ético.", "ciberseguridad"),
    ("web", "Desarrollo web con React y FastAPI", "DESARROLLO WEB", "Conecta una interfaz React con una API, crea formularios y publica una aplicación que guarda datos reales.", "web"),
]


def ensure_catalog(db: Session):
    for slug, title, category, description, image in CATALOG:
        if not db.query(Taller.id).filter_by(slug=slug).first():
            db.add(Taller(slug=slug, titulo=title, categoria=category, descripcion=description,
                          imagen=f"/workshops/{image}.svg", lugar="Campus FIIS · UNI", horario="Fecha y hora por confirmar"))
    try:
        db.commit()
    except IntegrityError:
        db.rollback()  # Another worker may have initialized the same catalog.


def list_workshops(db: Session, user_id: int):
    enrolled = {row[0] for row in db.query(Inscripcion.taller_id).filter_by(usuario_id=user_id).all()}
    counts = dict(db.query(Inscripcion.taller_id, func.count(Inscripcion.id)).group_by(Inscripcion.taller_id).all())
    return [{"id": item.id, "titulo": item.titulo, "categoria": item.categoria,
             "descripcion": item.descripcion, "imagen": item.imagen, "lugar": item.lugar,
             "horario": item.horario, "inscrito": item.id in enrolled, "participantes": counts.get(item.id, 0)}
            for item in db.query(Taller).order_by(Taller.id).all()]


def enroll(db: Session, user_id: int, workshop_id: int):
    if not db.get(Taller, workshop_id):
        raise HTTPException(404, "Taller no encontrado")
    if not db.query(Inscripcion).filter_by(usuario_id=user_id, taller_id=workshop_id).first():
        db.add(Inscripcion(usuario_id=user_id, taller_id=workshop_id))
        try:
            db.commit()
        except IntegrityError:
            db.rollback()  # Repeated clicks are idempotent.
