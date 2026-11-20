"""Password hashing and revocable sessions for the existing users module."""
import hashlib
import hmac
import secrets
from datetime import datetime, timedelta, timezone
from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session
try:
    from backend.database import get_db
except ImportError:
    from database import get_db
from .models import Sesion, Usuario

bearer = HTTPBearer(auto_error=False)


def utcnow():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 600_000)
    return f"pbkdf2_sha256$600000${salt}${digest.hex()}"


def verify_password(password: str, encoded: str | None) -> bool:
    if not encoded:
        encoded = "pbkdf2_sha256$600000$unavailable$" + "0" * 64
    try:
        algorithm, rounds, salt, expected = encoded.split("$")
        if algorithm != "pbkdf2_sha256":
            return False
        actual = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), int(rounds))
        return hmac.compare_digest(actual.hex(), expected)
    except (ValueError, TypeError):
        return False


def token_hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def create_session(db: Session, user: Usuario) -> str:
    token = secrets.token_urlsafe(32)
    db.query(Sesion).filter(Sesion.expira_en <= utcnow()).delete()
    db.add(Sesion(token_hash=token_hash(token), usuario_id=user.id,
                  expira_en=utcnow() + timedelta(days=7)))
    db.commit()
    return token


def require_user(request: Request,
                 credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
                 db: Session = Depends(get_db)) -> Usuario:
    session = db.get(Sesion, token_hash(credentials.credentials)) if credentials else None
    if not session or session.expira_en <= utcnow():
        raise HTTPException(401, "Tu sesión no es válida o ha expirado. Inicia sesión nuevamente.",
                            headers={"WWW-Authenticate": "Bearer"})
    user = db.get(Usuario, session.usuario_id)
    if not user:
        raise HTTPException(401, "La cuenta ya no está disponible")
    request.state.auth_session = session
    return user


def check_owner(user: Usuario, user_id: int):
    if user.id != user_id:
        raise HTTPException(403, "No tienes permiso para modificar los datos de otra persona")


async def require_access(request: Request, user: Usuario = Depends(require_user),
                         db: Session = Depends(get_db)):
    """Protect the existing API, including ownership and chat membership."""
    try:
        path = {key: int(value) for key, value in request.path_params.items()}
    except (TypeError, ValueError):
        raise HTTPException(422, "El identificador debe ser un número entero")
    resource = request.url.path.strip("/").split("/")[0]
    write = request.method in {"POST", "PUT", "PATCH", "DELETE"}
    try:
        payload = await request.json() if write else {}
    except ValueError:
        raise HTTPException(422, "El cuerpo de la solicitud debe ser JSON válido")
    if not isinstance(payload, dict):
        raise HTTPException(422, "El cuerpo de la solicitud debe ser un objeto JSON")
    if resource == "chats":
        if "chat_id" in path:
            from ..chats.models import ChatUsuario
            member = db.query(ChatUsuario).filter_by(chat_id=int(path["chat_id"]), usuario_id=user.id).first()
            if not member:
                raise HTTPException(403, "No perteneces a esta conversación")
        if "user_id" in path:
            check_owner(user, int(path["user_id"]))
        if write and "remitente_id" in payload:
            check_owner(user, payload["remitente_id"])
        if write and "participantes_ids" in payload and user.id not in payload["participantes_ids"]:
            raise HTTPException(403, "Debes participar en la conversación")
    elif resource == "matches" and "user_id" in path:
        check_owner(user, int(path["user_id"]))
    elif write:
        owner_id = path.get("usuario_id", path.get("user_id", payload.get("usuario_id")))
        if owner_id is not None:
            check_owner(user, int(owner_id))
        if resource == "availability" and "id" in path:
            from ..availability.models import Disponibilidad
            record = db.get(Disponibilidad, int(path["id"]))
            if record:
                check_owner(user, record.usuario_id)
