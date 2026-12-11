"""
Script de inicialización (Seed) para ConectaUNI.
Puebla la base de datos MySQL con los usuarios de demostración (Valeria, Mateo, Lucía, Camila),
sus intereses, disponibilidad activa, ubicaciones en campus FIIS y conversaciones de prueba.
"""

from datetime import date, time
from sqlalchemy import text as sql_text
from sqlalchemy.orm import Session
from database import engine, SessionLocal, Base
from modules.users.models import Usuario
from modules.users.auth import hash_password
from modules.interests.models import Interes, UsuarioInteres
from modules.availability.models import Disponibilidad
from modules.locations.models import Ubicacion
from modules.chats.models import Chat, ChatUsuario, Mensaje

# Catálogo base de intereses
DEFAULT_INTERESTS = [
    "Comida",
    "Fútbol",
    "Café",
    "Estudiar en grupo",
    "Programación",
    "Anime",
    "Música",
    "Emprendimiento",
]

# Usuarios de demostración de ConectaUNI
DEMO_USERS = [
    {
        "nombre": "Valeria",
        "apellido": "Rojas Mendoza",
        "correo_uni": "vrojas@uni.edu.pe",
        "carrera": "Ingeniería de Sistemas",
        "ciclo": "2023-2",
        "foto": "https://images.unsplash.com/photo-1765650113773-0752556dcea0?crop=entropy&cs=tinysrgb&fit=crop&fm=jpg&q=85&w=600",
        "descripcion": "El proyecto que harías si tuvieras un mes libre.",
        "intereses": ["Café", "Programación", "Estudiar en grupo"],
        "ubicacion": "Biblioteca FIIS",
        "latitud": -12.0181,
        "longitud": -77.0523,
    },
    {
        "nombre": "Mateo",
        "apellido": "Sánchez",
        "correo_uni": "msanchez@uni.edu.pe",
        "carrera": "Ingeniería de Sistemas",
        "ciclo": "2023-2",
        "foto": "https://images.unsplash.com/photo-1763860134810-d86ad4d4f7fc?crop=entropy&cs=tinysrgb&fit=crop&fm=jpg&q=85&w=600",
        "descripcion": "Me gustan los proyectos que mezclan tecnología y comunidad. Siempre digo que sí a un café después de clase.",
        "intereses": ["Programación", "Café", "Estudiar en grupo"],
        "ubicacion": "Estadio FIIS",
        "latitud": -12.0175,
        "longitud": -77.0515,
    },
    {
        "nombre": "Lucía",
        "apellido": "Paredes",
        "correo_uni": "lparedes@uni.edu.pe",
        "carrera": "Ingeniería Industrial",
        "ciclo": "2023-1",
        "foto": "https://images.unsplash.com/photo-1765650113773-0752556dcea0?crop=entropy&cs=tinysrgb&fit=crop&fm=jpg&q=85&w=600",
        "descripcion": "Estudio IO y me apasiona la innovación de procesos y optimización.",
        "intereses": ["Programación", "Comida", "Fútbol"],
        "ubicacion": "Pabellón S",
        "latitud": -12.0190,
        "longitud": -77.0530,
    },
    {
        "nombre": "Camila",
        "apellido": "Torres",
        "correo_uni": "ctorres@uni.edu.pe",
        "carrera": "Ingeniería de Sistemas",
        "ciclo": "2024-1",
        "foto": "https://images.unsplash.com/photo-1770235622269-bf3124d85032?crop=entropy&cs=tinysrgb&fit=crop&fm=jpg&q=85&w=600",
        "descripcion": "Diseño de interfaces, frontend y música. Buscando partner para hackathons.",
        "intereses": ["Programación", "Música", "Emprendimiento"],
        "ubicacion": "Alameda FIIS",
        "latitud": -12.0185,
        "longitud": -77.0520,
    },
]

def seed():
    print("Iniciando seed de base de datos MySQL para ConectaUNI...")
    Base.metadata.create_all(bind=engine)
    db: Session = SessionLocal()

    try:
        # Limpiar datos previos para garantizar IDs deterministas (1: Valeria, 2: Mateo, 3: Lucía, 4: Camila)
        db.execute(sql_text("SET FOREIGN_KEY_CHECKS = 0;"))
        db.execute(sql_text("TRUNCATE TABLE mensajes;"))
        db.execute(sql_text("TRUNCATE TABLE chat_usuarios;"))
        db.execute(sql_text("TRUNCATE TABLE chats;"))
        db.execute(sql_text("TRUNCATE TABLE ubicaciones;"))
        db.execute(sql_text("TRUNCATE TABLE disponibilidades;"))
        db.execute(sql_text("TRUNCATE TABLE usuario_intereses;"))
        db.execute(sql_text("TRUNCATE TABLE intereses;"))
        db.execute(sql_text("TRUNCATE TABLE usuarios;"))
        db.execute(sql_text("SET FOREIGN_KEY_CHECKS = 1;"))
        db.commit()

        # 1. Poblar catálogo de intereses
        interest_objects = {}
        for name in DEFAULT_INTERESTS:
            cleaned = name.strip()
            existing = db.query(Interes).filter(Interes.nombre.ilike(cleaned)).first()
            if not existing:
                existing = Interes(nombre=cleaned)
                db.add(existing)
                db.flush()
            interest_objects[cleaned.lower()] = existing
        db.commit()
        print(f"[OK] Catalogo de intereses verificado ({len(interest_objects)} disponibles).")

        # 2. Poblar usuarios de demostración
        user_records = {}
        for data in DEMO_USERS:
            user = Usuario(
                nombre=data["nombre"],
                apellido=data["apellido"],
                correo_uni=data["correo_uni"],
                carrera=data["carrera"],
                ciclo=data["ciclo"],
                foto=data["foto"],
                descripcion=data["descripcion"],
                verificado=True,
                password_hash=hash_password("ConectaUNI2026!"),
            )
            db.add(user)
            db.flush()
            user_records[data["nombre"].lower()] = user

            # Asignar intereses al usuario
            for int_name in data["intereses"]:
                int_obj = interest_objects.get(int_name.strip().lower())
                if int_obj:
                    db.add(UsuarioInteres(usuario_id=user.id, interes_id=int_obj.id))

            # Asignar disponibilidad activa
            avail = Disponibilidad(
                usuario_id=user.id,
                disponible=True,
                fecha=date.today(),
                hora_inicio=time(9, 0),
                hora_fin=time(18, 0),
                activo=True,
            )
            db.add(avail)

            # Asignar ubicación en campus
            loc = Ubicacion(
                usuario_id=user.id,
                lugar=data["ubicacion"],
                latitud=data["latitud"],
                longitud=data["longitud"],
                activo=True,
            )
            db.add(loc)

        db.commit()
        print(f"[OK] {len(user_records)} usuarios de demostracion creados con IDs 1 a 4.")

        valeria = user_records.get("valeria")
        mateo = user_records.get("mateo")
        lucia = user_records.get("lucia")

        # 3. Conversación de demostración: Valeria (ID 1) y Mateo (ID 2)
        if valeria and mateo:
            chat1 = Chat(titulo=f"{mateo.nombre} {mateo.apellido}")
            db.add(chat1)
            db.flush()
            db.add(ChatUsuario(chat_id=chat1.id, usuario_id=valeria.id))
            db.add(ChatUsuario(chat_id=chat1.id, usuario_id=mateo.id))
            db.flush()

            msgs = [
                (mateo.id, "¡Hola, Valeria! Vi que también te gusta crear proyectos. ¿En qué estás trabajando?"),
                (valeria.id, "¡Hola! Estoy armando una app para encontrar grupos de estudio en la UNI."),
                (mateo.id, "Suena genial. Te puedo contar una idea tomando un café."),
                (valeria.id, "¡Perfecto! Nos vemos en la cafetería FIIS."),
            ]
            for sender_id, msg_content in msgs:
                db.add(Mensaje(chat_id=chat1.id, remitente_id=sender_id, contenido=msg_content))
            db.commit()
            print("[OK] Chat Valeria - Mateo configurado con mensajes iniciales.")

        # 4. Conversación de demostración: Valeria (ID 1) y Lucía (ID 3)
        if valeria and lucia:
            chat2 = Chat(titulo=f"{lucia.nombre} {lucia.apellido}")
            db.add(chat2)
            db.flush()
            db.add(ChatUsuario(chat_id=chat2.id, usuario_id=valeria.id))
            db.add(ChatUsuario(chat_id=chat2.id, usuario_id=lucia.id))
            db.flush()

            msgs2 = [
                (lucia.id, "¿Estudiamos para IO el jueves?"),
                (valeria.id, "¡De todas maneras! En la biblioteca FIIS a las 3."),
            ]
            for sender_id, msg_content in msgs2:
                db.add(Mensaje(chat_id=chat2.id, remitente_id=sender_id, contenido=msg_content))
            db.commit()
            print("[OK] Chat Valeria - Lucia configurado con mensajes iniciales.")

        print("\n=== ¡SEED COMPLETADO CON EXITO! ===")
        print("Usuarios disponibles:")
        for name, u in user_records.items():
            print(f"  - ID {u.id}: {u.nombre} {u.apellido} ({u.correo_uni}) - {u.carrera}")

    except Exception as e:
        db.rollback()
        print(f"Error durante el seed: {e}")
        raise e
    finally:
        db.close()

if __name__ == "__main__":
    seed()
