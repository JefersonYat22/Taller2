"""Assign a password to an existing account without replacing any user data.

Run from the project root: .venv\Scripts\python -m backend.set_password correo@uni.edu.pe
The password is entered privately; existing sessions for that account are revoked.
"""
import argparse
from getpass import getpass

from .database import SessionLocal
from .modules.users.models import Sesion
from .modules.users.service import get_user_by_email
from .modules.users.auth import hash_password


def main():
    parser = argparse.ArgumentParser(description="Establecer contraseña de una cuenta existente")
    parser.add_argument("correo")
    args = parser.parse_args()
    password = getpass("Nueva contraseña (8 a 128 caracteres): ")
    if len(password) < 8 or len(password) > 128 or not password.strip():
        parser.error("La contraseña debe contener entre 8 y 128 caracteres")
    if password != getpass("Repetir contraseña: "):
        parser.error("Las contraseñas no coinciden")
    with SessionLocal() as db:
        user = get_user_by_email(db, args.correo.strip().lower())
        if not user:
            parser.error("No existe una cuenta con ese correo")
        user.password_hash = hash_password(password)
        db.query(Sesion).filter_by(usuario_id=user.id).delete()
        db.commit()
    print("Contraseña establecida. Ya puedes iniciar sesión.")


if __name__ == "__main__":
    main()
