# Guía de Repositorio, Versionamiento y Configuración de ConectaUNI

**Responsable de Módulo:** Encargado de Documentación y Gestión de Configuración  
**Proyecto:** ConectaUNI (Plataforma Estudiantil Universitaria)  

---

## 1. Estructura y Creación del Repositorio en GitHub

Para rescatar el proyecto y permitir el trabajo en equipo, se procedió a crear el repositorio oficial en GitHub.

### Comandos de Inicialización y Flujo Git:
```bash
# 1. Inicializar git localmente
git init

# 2. Agregar origen remoto
git remote add origin https://github.com/TU_USUARIO/ConectaUNI.git

# 3. Asegurar la rama principal
git branch -M main

# 4. Confirmar cambios y enviar a GitHub
git add .
git commit -m "feat: Rescate de proyecto, corrección de dependencias y documentación"
git push -u origin main
```

---

## 2. Política de Seguridad y `.gitignore`

Uno de los errores más graves en proyectos de software es subir contraseñas o librerías pesadas al repositorio público. Se estructuró un `.gitignore` estricto que protege:

* **Secretos y Variables de Entorno:** `.env` y `backend/.env` (nunca se suben al repositorio).
* **Entornos Virtuales:** `.venv/`, `venv/`, `env/`.
* **Módulos de Dependencias:** `node_modules/`.
* **Archivos Compilados y Temporales:** `dist/`, `build/`, `__pycache__/`, `.pytest_cache/`.

---

## 3. Plantillas de Configuración: `.env.example`

Para que cualquier desarrollador o docente pueda clonar y correr el proyecto sin pedirnos nuestras contraseñas privadas, se crearon los archivos de plantilla:

* **Raíz (`.env.example`):**
  ```env
  VITE_API_URL=http://localhost:8000/api
  VITE_GOOGLE_CLIENT_ID=tu_google_client_id.apps.googleusercontent.com
  ```

* **Backend (`backend/.env.example`):**
  ```env
  PROJECT_NAME="ConectaUNI API"
  DB_HOST=127.0.0.1
  DB_PORT=3306
  DB_USER=root
  DB_PASSWORD=
  DB_NAME=conectauni

  # Brevo (Sendinblue)
  BREVO_API_KEY=tu_brevo_api_key
  BREVO_SENDER_EMAIL=tu_correo@gmail.com
  BREVO_SENDER_NAME="ConectaUNI Verificación"

  # Cloudflare R2 Storage
  CLOUDFLARE_R2_ACCOUNT_ID=tu_account_id
  CLOUDFLARE_R2_ACCESS_KEY_ID=tu_access_key
  CLOUDFLARE_R2_SECRET_ACCESS_KEY=tu_secret_key
  CLOUDFLARE_R2_BUCKET_NAME=uniopencourse-storage
  CLOUDFLARE_R2_PUBLIC_URL=https://pub-xxxxxx.r2.dev

  # Google OAuth
  GOOGLE_CLIENT_ID=tu_google_client_id.apps.googleusercontent.com
  GOOGLE_CLIENT_SECRET=GOCSPX-xxxxxx
  ```

---

## 4. Estructura General del Proyecto

```text
ConectaUNI/
├── backend/                  # Servidor de API REST (FastAPI)
│   ├── modules/              # Módulos de dominio (users, interests, chats, etc.)
│   ├── config.py             # Carga y validación de variables de entorno
│   ├── database.py           # Conexión SQLAlchemy a MySQL
│   ├── main.py               # Punto de entrada de la aplicación FastAPI
│   ├── seed.py               # Script para sembrar datos demo
│   └── requirements.txt      # Dependencias oficiales de Python
├── docs/                     # Documentación técnica y evidencias
│   ├── DIAGNOSTICO_INICIAL.md
│   ├── GUIA_DESPLIEGUE_Y_REPOSITORIO.md
│   └── tutoriales/           # Guías de integración externa
├── src/                      # Frontend SPA (React 19 + TypeScript + Vite)
│   ├── api/                  # Clientes de consumo HTTP hacia FastAPI
│   ├── screens/              # Vistas principales (SignIn, Map, Profile, etc.)
│   └── components/           # Componentes UI reutilizables
├── index.html                # Carga de SDKs (Google Identity Services)
├── package.json              # Dependencias de NodeJS
├── README.md                 # Manual oficial de puesta en marcha
└── vite.config.ts            # Configuración de proxy y puerto 8443
```
