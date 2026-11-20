"""
Servicio de envío de correos transaccionales con Brevo (Sendinblue).
Maneja el envío de códigos de verificación OTP para validar correos institucionales @uni.pe.
Usa la biblioteca estándar de Python (urllib) para cero dependencias adicionales.
"""
import json
import logging
import urllib.request
import urllib.error

try:
    from backend.config import settings
except ImportError:
    from config import settings

logger = logging.getLogger("conectauni.brevo")
BREVO_API_URL = "https://api.brevo.com/v3/smtp/email"


def build_verification_html(nombre: str, codigo: str) -> str:
    """Genera la plantilla HTML responsive para el código de verificación."""
    return f"""
    <!DOCTYPE html>
    <html lang="es">
    <head>
      <meta charset="UTF-8">
      <title>Código de verificación - ConectaUNI</title>
      <style>
        body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #f7f6f1; margin: 0; padding: 20px; }}
        .card {{ max-width: 500px; margin: 0 auto; background: #ffffff; border-radius: 12px; padding: 32px; border: 1px solid #e5e8ed; box-shadow: 0 4px 16px rgba(0,0,0,0.05); }}
        .header {{ text-align: center; border-bottom: 2px solid #eaf0fb; padding-bottom: 16px; margin-bottom: 24px; }}
        .header h1 {{ color: #0c2e70; margin: 0; font-size: 24px; font-weight: 800; }}
        .header p {{ color: #657188; font-size: 14px; margin-top: 4px; }}
        .content {{ color: #10233f; line-height: 1.6; font-size: 15px; }}
        .code-box {{ text-align: center; margin: 28px 0; }}
        .code {{ display: inline-block; font-size: 36px; font-weight: 800; letter-spacing: 8px; color: #1646a3; background: #eaf0fb; padding: 16px 28px; border-radius: 10px; border: 1px dashed #1646a3; }}
        .footer {{ text-align: center; font-size: 12px; color: #657188; margin-top: 32px; border-top: 1px solid #e5e8ed; padding-top: 16px; }}
      </style>
    </head>
    <body>
      <div class="card">
        <div class="header">
          <h1>ConectaUNI</h1>
          <p>Facultad de Ingeniería Industrial y de Sistemas (FIIS - UNI)</p>
        </div>
        <div class="content">
          <p>Hola <strong>{nombre}</strong>,</p>
          <p>Gracias por registrarte en ConectaUNI. Para activar tu cuenta y verificar que eres estudiante de la UNI, ingresa este código de verificación en la aplicación:</p>
          <div class="code-box">
            <span class="code">{codigo}</span>
          </div>
          <p>Este código expira en <strong>15 minutos</strong>. Si tú no solicitaste crear esta cuenta, puedes ignorar este mensaje.</p>
        </div>
        <div class="footer">
          <p>ConectaUNI — Tu vida universitaria, más simple.</p>
        </div>
      </div>
    </body>
    </html>
    """


def send_verification_email(correo_uni: str, nombre: str, codigo: str) -> bool:
    """
    Envía el código de verificación OTP a través de Brevo.
    Si BREVO_API_KEY no está configurada, imprime el código en consola para pruebas de desarrollo.
    """
    api_key = (getattr(settings, "BREVO_API_KEY", "") or "").strip()

    # Modo de desarrollo / Sin API Key de Brevo: imprimimos el código en la consola
    if not api_key:
        print("\n" + "=" * 60)
        print("📧 [BREVO DEV MOCK] Simulador de Correo")
        print(f"Para: {nombre} <{correo_uni}>")
        print(f"Código OTP generado: {codigo}")
        print("👉 Puedes copiar este código para verificar tu cuenta en la web.")
        print("💡 Para envíos reales, coloca tu BREVO_API_KEY en backend/.env")
        print("=" * 60 + "\n")
        return True

    # Modo Real: Envío mediante la API REST v3 de Brevo con urllib estándar
    payload = {
        "sender": {
            "name": getattr(settings, "BREVO_SENDER_NAME", "ConectaUNI FIIS"),
            "email": getattr(settings, "BREVO_SENDER_EMAIL", "notificaciones@conectauni.pe"),
        },
        "to": [
            {
                "email": correo_uni,
                "name": nombre,
            }
        ],
        "subject": f"{codigo} es tu código de verificación de ConectaUNI",
        "htmlContent": build_verification_html(nombre, codigo),
    }

    headers = {
        "accept": "application/json",
        "api-key": api_key,
        "content-type": "application/json",
        "User-Agent": "ConectaUNI-App/1.0",
    }

    try:
        data_bytes = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(BREVO_API_URL, data=data_bytes, headers=headers, method="POST")
        with urllib.request.urlopen(req, timeout=10) as response:
            if response.status in (200, 201, 202):
                logger.info(f"Correo de verificación enviado exitosamente a {correo_uni}")
                return True
            return False
    except urllib.error.HTTPError as http_err:
        err_body = http_err.read().decode("utf-8", errors="ignore")
        logger.error(f"Error Brevo ({http_err.code}): {err_body}")
        print(f"⚠️ Error Brevo al enviar a {correo_uni}: {http_err.code} - {err_body}")
        return False
    except Exception as exc:
        logger.error(f"Excepción al conectar con Brevo: {exc}")
        print(f"⚠️ Error de conexión con Brevo: {exc}")
        return False
