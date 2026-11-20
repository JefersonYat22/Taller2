# ConectaUNI 🎓

Plataforma social y de conexión comunitaria para estudiantes de la **Universidad Nacional de Ingeniería (UNI)**, con foco en el campus de la **Facultad de Ingeniería Industrial y de Sistemas (FIIS)**.

Permite a los estudiantes registrarse, verificar su identidad mediante correo electrónico, encontrar compañeros con intereses afines, ver ubicaciones en tiempo real en el campus (Biblioteca, Pabellón S, Estadio, etc.), coordinar horarios de estudio en grupo, chatear y subir fotos de perfil almacenadas en la nube.

---

## 🛠️ Stack Tecnológico

* **Frontend:** React 19, TypeScript, Tailwind CSS v4, Vite.
* **Backend:** Python 3.11+ / 3.14+, FastAPI, SQLAlchemy, Uvicorn, Pydantic.
* **Base de Datos:** MySQL / MariaDB (puerto 3306).
* **Email Transaccional (OTP):** Brevo API (Sendinblue).
* **Almacenamiento de Archivos:** Cloudflare R2 (compatible con Amazon S3 vía `boto3`).

---

## 📋 Requisitos Previos

Antes de comenzar, asegúrate de tener instalado en tu computadora:

1. **Node.js** (v18 o superior) y **npm**: [Descargar Node.js](https://nodejs.org/)
2. **Python** (v3.10 o superior): [Descargar Python](https://www.python.org/) *(Asegúrate de marcar la casilla "Add Python to PATH" durante la instalación)*.
3. **XAMPP** (con módulo MySQL): [Descargar XAMPP](https://www.apachefriends.org/)
4. **Git**: [Descargar Git](https://git-scm.com/)

---

## 🚀 Guía de Instalación y Ejecución Paso a Paso

Sigue estos pasos en orden desde que descomprimes el archivo ZIP:

### Paso 1: Iniciar MySQL y crear la Base de Datos

1. Abre el **XAMPP Control Panel**.
2. Haz clic en **Start** al lado de **MySQL** (debe ponerse en color verde).
3. Abre una terminal de PowerShell en la carpeta raíz del proyecto y crea la base de datos ejecutando:
   ```powershell
   C:\xampp\mysql\bin\mysql.exe -u root -e "CREATE DATABASE IF NOT EXISTS conectauni CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
   ```

---

### Paso 2: Configurar las Variables de Entorno del Backend

Verifica o edita el archivo `backend/.env` (si no existe, puedes crearlo copiando `backend/.env.example`):

```env
PROJECT_NAME="ConectaUNI API"
VERSION="1.0.0"
DEBUG=True
HOST=0.0.0.0
PORT=8000
CORS_ORIGINS="http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000,http://127.0.0.1:3000,http://localhost:8443,http://127.0.0.1:8443"

# Base de datos MySQL local (XAMPP)
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=root
DB_PASSWORD=
DB_NAME=conectauni

# Correo transaccional con Brevo (para verificación OTP de 6 dígitos)
BREVO_API_KEY=xkeysib-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
BREVO_SENDER_EMAIL=tu_correo_verificado@gmail.com
BREVO_SENDER_NAME="ConectaUNI FIIS"
REQUIRE_EMAIL_VERIFICATION=True

# Almacenamiento en la nube (Cloudflare R2)
R2_ACCOUNT_ID=f8beee457cbf9bd3999c5734d2d5372f
R2_ACCESS_KEY_ID=8be37b85d3582c3ca697af0a1489ea0f
R2_SECRET_ACCESS_KEY=ffa7d3c699c9dd3dc573dc84ec6582a4c8dd9cf48fe220319ec00b156029feeb
R2_BUCKET_NAME=uniopencourse-storage
R2_PUBLIC_URL=https://pub-abc51d2cd637457c8276875c25601859.r2.dev
```

> 💡 **Nota sobre Brevo:** Si dejas `BREVO_API_KEY=` vacío, el sistema activará el **Modo Mock**, imprimiendo el código OTP directamente en la terminal para que puedas probar sin problemas.

---

### Paso 3: Configurar el Entorno Virtual de Python e Instalar Librerías

En la terminal de PowerShell en la raíz del proyecto, ejecuta:

```powershell
# 1. Crear el entorno virtual
python -m venv .venv

# 2. Instalar las dependencias del backend
.\.venv\Scripts\pip install -r backend\requirements.txt
```

---

### Paso 4: Poblar la Base de Datos con Datos Iniciales (Seed)

Ejecuta el script de siembra para crear las tablas y los estudiantes de demostración en el campus FIIS:

```powershell
.\.venv\Scripts\python backend\seed.py
```
*(Creará a los estudiantes demo: Valeria, Mateo, Lucía y Camila, además del catálogo base de intereses).*

---

### Paso 5: Instalar Dependencias del Frontend

En la misma terminal (o en una nueva), ejecuta:

```powershell
npm install
```

---

### Paso 6: Levantar la Aplicación

Necesitas **dos terminales abiertas al mismo tiempo**:

#### Terminal 1 — Backend (FastAPI):
```powershell
.\.venv\Scripts\python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```
* O haz doble clic al archivo: `iniciar-backend-red.cmd`
* Acceso API: `http://localhost:8000`
* Documentación Swagger: `http://localhost:8000/docs`

#### Terminal 2 — Frontend (React / Vite):
```powershell
npm run dev
```
* O haz doble clic al archivo: `iniciar-frontend-red.cmd`
* Acceso Aplicación Web: **`http://localhost:8443`**

---

## 👤 Cuentas de Acceso y Pruebas

### Opción A: Registrarte como nuevo usuario
1. Entra a `http://localhost:8443` y haz clic en **"Crear una cuenta"**.
2. Ingresa tus datos con cualquier correo (institucional `@uni.pe` o personal `@gmail.com`).
3. Te llegará un código de verificación de 6 dígitos a tu bandeja de entrada vía **Brevo** *(o impreso en la terminal si no configuraste API Key)*.
4. Ingresas el código, activas tu cuenta y podrás subir tu foto de perfil directamente a **Cloudflare R2**.

### Opción B: Iniciar sesión con un usuario de prueba existente
Los usuarios creados por el `seed.py` no tienen contraseña asignada inicialmente. Si deseas ingresar con alguno de ellos, asígnale una contraseña ejecutando en la terminal:
```powershell
.\.venv\Scripts\python -m backend.set_password vrojas@uni.edu.pe
```
*(Escribe la contraseña deseada, por ejemplo `12345678`, y ya podrás iniciar sesión con `vrojas@uni.edu.pe` en la web).*

---

## 📤 Guía para Subir este Proyecto a GitHub

Sigue estos pasos en tu terminal para publicar el proyecto en tu cuenta de GitHub de forma segura (sin subir claves secretas ni carpetas pesadas):

1. **Crea un repositorio vacío en GitHub:**
   * Entra a [github.com/new](https://github.com/new).
   * Nombre del repositorio: `ConectaUNI` (o el que prefieras).
   * Elige si es **Público** o **Privado**.
   * **IMPORTANTE:** No marques "Add README" ni ".gitignore" (ya los tenemos en local).
   * Haz clic en **Create repository**.

2. **Inicializar Git y subir el proyecto desde la terminal:**
   ```powershell
   # 1. Inicializar git en la carpeta
   git init

   # 2. Agregar todos los archivos permitidos por el .gitignore
   git add .

   # 3. Crear el primer commit
   git commit -m "feat: optimización de ConectaUNI con Brevo OTP y Cloudflare R2"

   # 4. Establecer la rama principal como main
   git branch -M main

   # 5. Conectar tu repositorio remoto (reemplaza con tu URL de GitHub)
   git remote add origin https://github.com/TU_USUARIO/ConectaUNI.git

   # 6. Subir el proyecto
   git push -u origin main
   ```

> 🛡️ **Seguridad Garantizada:** El archivo `.gitignore` del proyecto ya está configurado para excluir automáticamente tu carpeta `.venv/`, `node_modules/` y tus archivos `.env` con credenciales privadas, por lo que tus claves de Brevo y Cloudflare no se subirán públicamente.
