"""
Servicio de almacenamiento de archivos en Cloudflare R2 (compatible con Amazon S3).
Maneja la subida de fotos de perfil y archivos multimedia para ConectaUNI.
"""
import uuid
import logging
from pathlib import Path
from typing import Optional
import boto3
from botocore.config import Config

try:
    from backend.config import settings
except ImportError:
    from config import settings

logger = logging.getLogger("conectauni.storage")


def get_s3_client():
    """Inicializa el cliente de S3 para Cloudflare R2."""
    if not (settings.R2_ACCOUNT_ID and settings.R2_ACCESS_KEY_ID and settings.R2_SECRET_ACCESS_KEY):
        return None
    endpoint_url = f"https://{settings.R2_ACCOUNT_ID}.r2.cloudflarestorage.com"
    return boto3.client(
        "s3",
        endpoint_url=endpoint_url,
        aws_access_key_id=settings.R2_ACCESS_KEY_ID,
        aws_secret_access_key=settings.R2_SECRET_ACCESS_KEY,
        config=Config(signature_version="s3v4"),
        region_name="auto",
    )


def upload_profile_photo(file_bytes: bytes, filename: str, content_type: str = "image/jpeg") -> str:
    """
    Sube una foto de perfil al bucket de Cloudflare R2 y retorna la URL pública accesible.
    """
    s3 = get_s3_client()
    ext = Path(filename).suffix.lower() or ".jpg"
    if ext not in [".jpg", ".jpeg", ".png", ".webp", ".gif"]:
        ext = ".jpg"
    key = f"avatars/{uuid.uuid4().hex}{ext}"

    if s3 and settings.R2_BUCKET_NAME:
        s3.put_object(
            Bucket=settings.R2_BUCKET_NAME,
            Key=key,
            Body=file_bytes,
            ContentType=content_type,
        )
        if settings.R2_PUBLIC_URL:
            public_url = f"{settings.R2_PUBLIC_URL}/{key}"
        else:
            public_url = f"https://{settings.R2_BUCKET_NAME}.r2.cloudflarestorage.com/{key}"
        logger.info(f"Foto subida a Cloudflare R2: {public_url}")
        print(f"✅ Foto subida exitosamente a Cloudflare R2: {public_url}")
        return public_url
    else:
        # Modo local de respaldo si no hay credenciales de R2
        upload_dir = Path("public/uploads")
        upload_dir.mkdir(parents=True, exist_ok=True)
        local_path = upload_dir / f"{uuid.uuid4().hex}{ext}"
        local_path.write_bytes(file_bytes)
        logger.warning(f"R2 no configurado, guardando localmente: {local_path}")
        return f"/uploads/{local_path.name}"
