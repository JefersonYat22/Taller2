import json
import random
import secrets
import urllib.request
import urllib.error
from datetime import datetime, timedelta, timezone
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException
from .auth import hash_password

try:
    from .models import Usuario, CodigoVerificacion
    from .schemas import UsuarioCreate, UsuarioUpdate
    from .email_service import send_verification_email
    from backend.config import settings
except ImportError:
    from modules.users.models import Usuario, CodigoVerificacion
    from modules.users.schemas import UsuarioCreate, UsuarioUpdate
    from modules.users.email_service import send_verification_email
    from config import settings

def utcnow():
    return datetime.now(timezone.utc).replace(tzinfo=None)

def get_users(db: Session, skip: int = 0, limit: int = 100) -> List[Usuario]:
    return db.query(Usuario).offset(skip).limit(limit).all()

def get_user_by_id(db: Session, user_id: int) -> Optional[Usuario]:
    return db.query(Usuario).filter(Usuario.id == user_id).first()

def get_user_by_email(db: Session, email: str) -> Optional[Usuario]:
    return db.query(Usuario).filter(Usuario.correo_uni == email).first()

def generate_otp() -> str:
    """Genera un código numérico aleatorio de 6 dígitos."""
    return "".join(secrets.choice("0123456789") for _ in range(6))

def create_and_send_code(db: Session, correo_uni: str, nombre: str) -> str:
    """Genera un nuevo código OTP, lo guarda en la BD e inicia el envío por Brevo."""
    codigo = generate_otp()
    ahora = utcnow()
    expira = ahora + timedelta(minutes=15)

    # Invalida códigos anteriores no usados
    db.query(CodigoVerificacion).filter(
        CodigoVerificacion.correo_uni == correo_uni,
        CodigoVerificacion.usado == False
    ).update({"usado": True})

    nuevo_codigo = CodigoVerificacion(
        correo_uni=correo_uni,
        codigo=codigo,
        creado_en=ahora,
        expira_en=expira,
        usado=False
    )
    db.add(nuevo_codigo)
    db.commit()

    # Envío asíncrono o síncrono del correo mediante Brevo
    send_verification_email(correo_uni=correo_uni, nombre=nombre, codigo=codigo)
    return codigo

def verify_user_code(db: Session, correo_uni: str, codigo: str) -> bool:
    """Valida el código de verificación e interactúa con el usuario."""
    ahora = utcnow()
    registro = db.query(CodigoVerificacion).filter(
        CodigoVerificacion.correo_uni == correo_uni,
        CodigoVerificacion.codigo == codigo,
        CodigoVerificacion.usado == False,
        CodigoVerificacion.expira_en >= ahora
    ).first()

    if not registro:
        raise HTTPException(status_code=400, detail="Código de verificación inválido o expirado")

    registro.usado = True
    user = get_user_by_email(db, correo_uni)
    if user:
        user.verificado = True
    db.commit()
    return True

def resend_code(db: Session, correo_uni: str) -> None:
    """Reenvía un nuevo código a un correo registrado y pendiente."""
    user = get_user_by_email(db, correo_uni)
    if not user:
        raise HTTPException(status_code=404, detail="No se encontró una cuenta con ese correo institucional")
    if user.verificado:
        raise HTTPException(status_code=400, detail="Esta cuenta ya se encuentra verificada")
    create_and_send_code(db, correo_uni, user.nombre)

def create_user(db: Session, user_in: UsuarioCreate) -> Usuario:
    # Si la verificación de correo está desactivada, se marca verificado = True
    is_auto_verified = not settings.REQUIRE_EMAIL_VERIFICATION

    db_user = Usuario(
        nombre=user_in.nombre,
        apellido=user_in.apellido,
        correo_uni=user_in.correo_uni,
        carrera=user_in.carrera,
        ciclo=user_in.ciclo,
        foto=user_in.foto,
        descripcion=user_in.descripcion,
        password_hash=hash_password(user_in.password),
        verificado=is_auto_verified,
    )
    db.add(db_user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Ya existe una cuenta con este correo institucional")
    db.refresh(db_user)

    # Generar y enviar el código de verificación con Brevo
    if settings.REQUIRE_EMAIL_VERIFICATION:
        try:
            create_and_send_code(db, correo_uni=db_user.correo_uni, nombre=db_user.nombre)
        except Exception as e:
            # No fallamos la creación de usuario si falla el transporte de email temporalmente
            pass

    return db_user

def update_user(db: Session, user_id: int, user_in: UsuarioUpdate) -> Optional[Usuario]:
    db_user = get_user_by_id(db, user_id)
    if not db_user:
        return None

    update_data = user_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_user, field, value)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "El correo institucional ya está en uso")
    db.refresh(db_user)
    return db_user

def verify_google_id_token(credential: str) -> dict:
    """Verifica el token de Google con los servidores oficiales de Google OAuth2."""
    url = f"https://oauth2.googleapis.com/tokeninfo?id_token={credential}"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "ConectaUNI-Backend/1.0"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            aud = data.get("aud")
            if aud != settings.GOOGLE_CLIENT_ID:
                raise HTTPException(400, "El token de Google no corresponde al Client ID de esta aplicación")
            return data
    except urllib.error.HTTPError as e:
        raise HTTPException(400, "Token de Google inválido o expirado")
    except Exception as e:
        if isinstance(e, HTTPException):
            raise e
        raise HTTPException(500, f"Error al verificar credenciales con Google: {e}")

def authenticate_with_google(db: Session, credential: str) -> Usuario:
    """Valida el token de Google y registra o inicia sesión con el usuario."""
    payload = verify_google_id_token(credential)
    email = (payload.get("email") or "").strip().lower()
    if not email:
        raise HTTPException(400, "Google no proporcionó un correo electrónico válido")

    user = get_user_by_email(db, email)
    if not user:
        nombre = payload.get("given_name") or payload.get("name") or "Estudiante"
        apellido = payload.get("family_name") or "UNI"
        foto = payload.get("picture")
        user = Usuario(
            nombre=nombre[:100],
            apellido=apellido[:100],
            correo_uni=email,
            foto=foto,
            verificado=True,
            password_hash=None,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    else:
        # Si ya existe, se marca como verificado automáticamente
        if not user.verificado:
            user.verificado = True
            db.commit()
            db.refresh(user)
    return user
