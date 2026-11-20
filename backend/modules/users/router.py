from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, Request, Response, UploadFile, File
from sqlalchemy.orm import Session
from .schemas import (
    LoginRequest,
    LoginResponse,
    VerifyEmailRequest,
    ResendCodeRequest,
    VerifyEmailResponse,
    GoogleAuthRequest,
    ChangePasswordRequest,
)
from .auth import require_user, check_owner, verify_password, create_session, hash_password

try:
    from backend.database import get_db
    from backend.config import settings
    from .schemas import UsuarioCreate, UsuarioUpdate, UsuarioResponse
    from . import service
    from . import storage_service
except ImportError:
    from database import get_db
    from config import settings
    from modules.users.schemas import UsuarioCreate, UsuarioUpdate, UsuarioResponse
    from modules.users import service
    from modules.users import storage_service

router = APIRouter(prefix="/users", tags=["users"])


@router.post("/login", response_model=LoginResponse)
def login(payload: LoginRequest, response: Response, db: Session = Depends(get_db)):
    user = service.get_user_by_email(db, payload.correo_uni)
    if not verify_password(payload.password, user.password_hash if user else None):
        raise HTTPException(401, "Correo o contraseña incorrectos")
    if settings.REQUIRE_EMAIL_VERIFICATION and not user.verificado:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Debes verificar tu correo institucional antes de ingresar. Ingresa el código que te enviamos.",
        )
    response.headers["Cache-Control"] = "no-store"
    return {"access_token": create_session(db, user), "user": user}


@router.post("/google", response_model=LoginResponse)
def login_google(payload: GoogleAuthRequest, response: Response, db: Session = Depends(get_db)):
    """Inicia sesión o registra un usuario mediante Google OAuth 2.0."""
    user = service.authenticate_with_google(db, payload.credential)
    response.headers["Cache-Control"] = "no-store"
    return {"access_token": create_session(db, user), "user": user}


@router.post("/verify-email", response_model=VerifyEmailResponse)
def verify_email(payload: VerifyEmailRequest, db: Session = Depends(get_db)):
    """Verifica el código OTP enviado por correo electrónico con Brevo."""
    service.verify_user_code(db, payload.correo_uni, payload.codigo)
    return {"message": "Correo verificado exitosamente. Ya puedes iniciar sesión.", "verificado": True}


@router.post("/resend-code")
def resend_code(payload: ResendCodeRequest, db: Session = Depends(get_db)):
    """Reenvía un nuevo código de verificación por correo electrónico."""
    service.resend_code(db, payload.correo_uni)
    return {"message": "Se ha enviado un nuevo código a tu correo institucional."}


@router.get("/me", response_model=UsuarioResponse)
def current_user(response: Response, user=Depends(require_user)):
    response.headers["Cache-Control"] = "no-store"
    return user


@router.post("/me/avatar")
async def upload_avatar(
    file: UploadFile = File(...),
    user=Depends(require_user),
    db: Session = Depends(get_db),
):
    """Sube la foto de perfil del usuario autenticado a Cloudflare R2 y actualiza su registro."""
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El archivo debe ser una imagen válida (PNG, JPG, JPEG, WEBP)",
        )

    contents = await file.read()
    if len(contents) > 10 * 1024 * 1024:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="La imagen no puede superar 10 MB",
        )

    try:
        url = storage_service.upload_profile_photo(
            file_bytes=contents,
            filename=file.filename or "avatar.jpg",
            content_type=file.content_type,
        )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al subir archivo a Cloudflare R2: {exc}",
        )

    updated = service.update_user(db, user_id=user.id, user_in=UsuarioUpdate(foto=url))
    return {"url": url, "user": updated, "message": "Foto de perfil actualizada exitosamente"}


@router.post("/me/change-password")
def change_password(
    payload: ChangePasswordRequest,
    user=Depends(require_user),
    db: Session = Depends(get_db),
):
    """Permite al usuario autenticado cambiar su contraseña."""
    if user.password_hash:
        if not payload.current_password or not verify_password(payload.current_password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="La contraseña actual no es correcta",
            )
    user.password_hash = hash_password(payload.new_password)
    db.commit()
    return {"message": "Contraseña actualizada exitosamente"}


@router.post("/logout", status_code=204)
def logout(request: Request, user=Depends(require_user), db: Session = Depends(get_db)):
    db.delete(request.state.auth_session)
    db.commit()
    return Response(status_code=204)

@router.get("", response_model=List[UsuarioResponse])
@router.get("/", response_model=List[UsuarioResponse], include_in_schema=False)
def list_users(skip: int = 0, limit: int = 100, db: Session = Depends(get_db), user=Depends(require_user)):
    """Lista todos los usuarios registrados."""
    return service.get_users(db, skip=skip, limit=limit)

@router.get("/{id}", response_model=UsuarioResponse)
def get_user(id: int, db: Session = Depends(get_db), current=Depends(require_user)):
    """Obtiene un usuario por su ID."""
    user = service.get_user_by_id(db, user_id=id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Usuario con id {id} no encontrado"
        )
    return user

@router.post("", response_model=UsuarioResponse, status_code=status.HTTP_201_CREATED)
@router.post("/", response_model=UsuarioResponse, status_code=status.HTTP_201_CREATED, include_in_schema=False)
def create_user(user_in: UsuarioCreate, db: Session = Depends(get_db)):
    """Registra un nuevo usuario con correo institucional único."""
    existing = service.get_user_by_email(db, email=user_in.correo_uni)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Ya existe un usuario con el correo institucional {user_in.correo_uni}"
        )
    return service.create_user(db, user_in=user_in)

@router.put("/{id}", response_model=UsuarioResponse)
def update_user(id: int, user_in: UsuarioUpdate, db: Session = Depends(get_db), current=Depends(require_user)):
    """Actualiza los datos de un usuario existente."""
    check_owner(current, id)
    if user_in.correo_uni:
        existing = service.get_user_by_email(db, email=user_in.correo_uni)
        if existing and existing.id != id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"El correo {user_in.correo_uni} ya está en uso por otro usuario"
            )

    updated_user = service.update_user(db, user_id=id, user_in=user_in)
    if not updated_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Usuario con id {id} no encontrado"
        )
    return updated_user
