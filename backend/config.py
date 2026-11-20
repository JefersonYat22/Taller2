import os
from pathlib import Path

# Load .env if available
try:
    from dotenv import load_dotenv
    env_path = Path(__file__).resolve().parent / ".env"
    load_dotenv(dotenv_path=env_path)
except ImportError:
    pass

class Settings:
    PROJECT_NAME: str = os.getenv("PROJECT_NAME", "ConectaUNI API")
    VERSION: str = os.getenv("VERSION", "1.0.0")
    DEBUG: bool = os.getenv("DEBUG", "True").lower() in ("true", "1", "t")

    # Server configuration
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8000"))

    # CORS configuration - Vite frontend on localhost
    CORS_ORIGINS: list[str] = [
        origin.strip()
        for origin in os.getenv(
            "CORS_ORIGINS",
            "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000,http://127.0.0.1:3000,http://localhost:8443,http://127.0.0.1:8443",
        ).split(",")
        if origin.strip()
    ]

    # Database configuration (for Step 3 MySQL connection)
    DB_HOST: str = os.getenv("DB_HOST", "127.0.0.1")
    DB_PORT: int = int(os.getenv("DB_PORT", "3306"))
    DB_USER: str = os.getenv("DB_USER", "root")
    DB_PASSWORD: str = os.getenv("DB_PASSWORD", "")
    DB_NAME: str = os.getenv("DB_NAME", "conectauni")

    # Brevo Email Configuration
    BREVO_API_KEY: str = os.getenv("BREVO_API_KEY", "")
    BREVO_SENDER_EMAIL: str = os.getenv("BREVO_SENDER_EMAIL", "notificaciones@conectauni.pe")
    BREVO_SENDER_NAME: str = os.getenv("BREVO_SENDER_NAME", "ConectaUNI FIIS")
    REQUIRE_EMAIL_VERIFICATION: bool = os.getenv("REQUIRE_EMAIL_VERIFICATION", "True").lower() in ("true", "1", "t")

    # Cloudflare R2 Storage Configuration
    R2_ACCOUNT_ID: str = os.getenv("R2_ACCOUNT_ID", "")
    R2_ACCESS_KEY_ID: str = os.getenv("R2_ACCESS_KEY_ID", "")
    R2_SECRET_ACCESS_KEY: str = os.getenv("R2_SECRET_ACCESS_KEY", "")
    R2_BUCKET_NAME: str = os.getenv("R2_BUCKET_NAME", "uniopencourse-storage")
    R2_PUBLIC_URL: str = os.getenv("R2_PUBLIC_URL", "https://pub-abc51d2cd637457c8276875c25601859.r2.dev").rstrip("/")

    # Google OAuth 2.0 Configuration
    GOOGLE_CLIENT_ID: str = os.getenv("GOOGLE_CLIENT_ID", "454403570236-vor7b9tqrntjpng3difkh0tf7iousrlr.apps.googleusercontent.com")
    GOOGLE_CLIENT_SECRET: str = os.getenv("GOOGLE_CLIENT_SECRET", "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")

    @property
    def DATABASE_URL(self):
        from sqlalchemy.engine import URL
        return URL.create("mysql+pymysql", username=self.DB_USER, password=self.DB_PASSWORD,
                          host=self.DB_HOST, port=self.DB_PORT, database=self.DB_NAME,
                          query={"charset": "utf8mb4"})

settings = Settings()
