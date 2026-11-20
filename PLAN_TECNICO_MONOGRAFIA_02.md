# ESPECIFICACIÓN TÉCNICA Y PLAN DE IMPLEMENTACIÓN: PROYECTO CONECTAUNI

**Curso:** Gestión de Proyectos / Monografía 02  
**Proyecto:** ConectaUNI (Plataforma Estudiantil Universitaria - FIIS UNI)  
**Marco de Gestión:** Guía del PMBOK® / Metodologías Ágiles  
**Arquitectura del Sistema:** Desacoplada (Frontend SPA en React 19 + Backend REST en FastAPI + Base de Datos Relacional MySQL + Servicios Cloud Serverless)  
**Distribución del Equipo:** 6 Roles / Responsables Técnicos

---

## 1. Diagrama de Arquitectura Global e Integraciones

```mermaid
flowchart TD
    subgraph FRONTEND ["Frontend (React 19 / Vite :8443)"]
        UI_AUTH["Módulo de Autenticación & OTP (SignIn.tsx)"]
        UI_PROFILE["Módulo de Perfil & Autoservicio (SocialProfileSetup.tsx)"]
        UI_GOOGLE["Google Identity Services SDK"]
    end

    subgraph BACKEND ["Backend API (FastAPI :8000)"]
        API_AUTH["/api/users/login & /google"]
        API_OTP["/api/users/verify-email & /resend-code"]
        API_PROFILE["/api/users/me & /me/password"]
        API_STORAGE["/api/users/me/avatar"]
        SEC["Criptografía & Hasheo Seguro (bcrypt/PBKDF2)"]
    end

    subgraph CLOUD ["Servicios Cloud & Externos"]
        BREVO["Brevo API v3 (Email Transaccional)"]
        R2["Cloudflare R2 (S3 Compatible Storage)"]
        GCP["Google Cloud Platform (OAuth 2.0)"]
        GITHUB["GitHub (Control de Versiones & Configuración)"]
    end

    subgraph DB ["Capa de Persistencia"]
        MYSQL[("MySQL / MariaDB (conectauni)")]
    end

    UI_AUTH -->|Credenciales| API_AUTH
    UI_AUTH -->|Token ID Google| API_AUTH
    UI_AUTH -->|Código OTP| API_OTP
    UI_PROFILE -->|Datos Personales & Clave| API_PROFILE
    UI_PROFILE -->|Multipart/Form-Data Foto| API_STORAGE
    UI_GOOGLE -.->|SDK Script| UI_AUTH

    API_AUTH --> SEC
    API_PROFILE --> SEC
    API_OTP -->|Envío de Códigos| BREVO
    API_STORAGE -->|boto3 S3 Client| R2
    API_AUTH -->|Validación tokeninfo| GCP

    API_AUTH --> MYSQL
    API_OTP --> MYSQL
    API_PROFILE --> MYSQL
    API_STORAGE --> MYSQL
```

---

## 2. Especificación Detallada de Módulos por Integrante (6 Roles)

---

### Módulo 1: Verificación de Identidad y Envío de Correo Transaccional (Brevo API)

- **Responsable Técnico:** Integrante 01
- **Áreas PMBOK:** Gestión de los Interesados (Stakeholders) y Gestión de la Integración

#### Alcance Técnico y Objetivo

Implementar un mecanismo de validación de identidad estudiantil mediante el despacho de códigos temporales de un solo uso (OTP - _One-Time Password_) de 6 dígitos enviados por correo electrónico real, mitigando el riesgo de cuentas suplantadas y registros sintéticos no autorizados.

#### Componentes y Arquitectura Afectada

- **Servicio Externo:** API REST v3 de Brevo (`POST https://api.brevo.com/v3/smtp/email`).
- **Backend:**
  - `backend/modules/users/email_service.py`: Módulo cliente HTTP desacoplado que interactúa con Brevo mediante la librería estándar `urllib.request` (cero dependencias externas vulnerables).
  - `backend/modules/users/models.py`: Tabla `codigos_verificacion` (`id`, `correo_uni`, `codigo`, `expira_en`, `usado`) y campo booleano `verificado` en la entidad `Usuario`.
  - `backend/modules/users/router.py`: Endpoints `POST /api/users/verify-email` y `POST /api/users/resend-code`.
- **Frontend:**
  - `src/screens/SignIn.tsx`: Interfaz de captura de OTP con campo numérico de 6 dígitos, validación en tiempo real, bloqueo de sesión hasta verificación exitosa y temporizador para reenvío de código.

#### Flujo de Operación

1. El usuario se registra en la plataforma ingresando sus datos.
2. El backend crea el registro con `verificado = False`, genera un token criptográfico numérico de 6 dígitos con expiración de 15 minutos y lo envía al buzón a través de Brevo.
3. El frontend pasa al estado de verificación OTP.
4. El usuario introduce el código; el backend valida vigencia y coincidencia, cambiando el estado a `verificado = True` y desbloqueando el inicio de sesión.

#### Criterios de Aceptación

1. Tras el registro (`POST /api/users`), el sistema genera un código numérico aleatorio de 6 dígitos con tiempo de vida (TTL) de 15 minutos y despacha el correo mediante la API de Brevo.
2. El usuario no puede iniciar sesión (`403 Forbidden`) hasta que confirme el código enviado a su buzón.
3. La verificación exitosa conmuta el campo `verificado = True` en la base de datos y permite el acceso inmediato a la plataforma.

---

### Módulo 2: Almacenamiento de Multimedia en la Nube con Cloudflare R2

- **Responsable Técnico:** Integrante 02
- **Áreas PMBOK:** Gestión de la Integración y Evaluación de Sostenibilidad

#### Alcance Técnico y Objetivo

Desacoplar la persistencia de archivos estáticos del servidor de aplicaciones mediante un sistema de almacenamiento de objetos en la nube compatible con la API AWS S3 (Cloudflare R2), garantizando alta disponibilidad de fotos de perfil con cero costos por transferencia saliente (_Zero Egress Fees_).

#### Componentes y Arquitectura Afectada

- **Servicio Cloud:** Bucket `uniopencourse-storage` en Cloudflare R2 provisto con dominio público y distribución CDN (`r2.dev`).
- **Backend:**
  - `backend/modules/users/storage_service.py`: Inicialización del cliente `boto3.client('s3')` autenticado vía `ACCESS_KEY_ID` y `SECRET_ACCESS_KEY`.
  - Generación de claves de objeto únicas mediante UUIDv4 para prevenir colisiones (`avatars/{uuid}.{ext}`).
  - Validación de seguridad: filtrado estricto de tipos MIME (`image/jpeg`, `image/png`, `image/webp`) y restricción de tamaño máximo de carga (10 MB).
  - `backend/modules/users/router.py`: Endpoint `POST /api/users/me/avatar` bajo consumo `multipart/form-data` con autenticación Bearer Token.
- **Frontend:**
  - `src/screens/SocialProfileSetup.tsx`: Conexión del botón de cámara (`photo-add`) hacia un input de tipo archivo oculto, previsualización instantánea y gestión de estados de carga (`Uploading...`).

#### Criterios de Aceptación

1. La carga de un archivo binario válido sube el objeto a Cloudflare R2 y actualiza automáticamente la columna `foto` en la tabla `usuarios`.
2. Las peticiones sin token o con archivos que no sean imágenes son rechazadas con códigos HTTP `401 Unauthorized` o `400 Bad Request`.
3. El frontend renderiza de inmediato el avatar alojado en la URL pública devuelta por el servicio R2.

---

### Módulo 3: Autenticación Federada con Google OAuth 2.0 (Google Identity Services)

- **Responsable Técnico:** Integrante 03
- **Áreas PMBOK:** Gestión de la Calidad y Gestión de los Interesados

#### Alcance Técnico y Objetivo

Reducir la fricción de onboarding e inicio de sesión integrando el estándar OpenID Connect / OAuth 2.0 de Google Cloud Platform (Google Identity Services), permitiendo autenticación segura en un clic.

#### Componentes y Arquitectura Afectada

- **Consola GCP:** Creación de credenciales OAuth Client ID para Aplicación Web con origen y redirección autorizados en `http://localhost:8443`.
- **Backend:**
  - `backend/modules/users/service.py` (`verify_google_id_token`): Validación criptográfica del JWT (`id_token`) emitido por Google consultando los endpoints oficiales `https://oauth2.googleapis.com/tokeninfo?id_token={token}` y verificando que el claim de audiencia (`aud`) coincida estrictamente con el `GOOGLE_CLIENT_ID`.
  - `backend/modules/users/router.py`: Endpoint `POST /api/users/google` que implementa la lógica de aprovisionamiento Just-in-Time (si el usuario no existe, se crea con `verificado = True`; si existe, se actualiza y emite el token de sesión de ConectaUNI).
- **Frontend:**
  - `index.html`: Carga asíncrona del SDK `https://accounts.google.com/gsi/client`.
  - `src/screens/SignIn.tsx`: Montaje y ciclo de vida del botón nativo de Google (`window.google.accounts.id.renderButton`) con adaptación según el estado del formulario (Iniciar sesión / Crear cuenta).

#### Criterios de Aceptación

1. Al autenticarse en Google, el frontend obtiene el token de credencial y lo transfiere vía POST al backend.
2. El backend valida la firma de Google y emite un token Bearer local con el que el usuario navega en la plataforma sin requerir contraseña manual.
3. Se protegen los entornos de prueba vinculando a los usuarios en la sección _Test Users_ de la consola de Google.

---

### Módulo 4: Gestión de Configuración, Control de Versiones y Documentación del Proyecto

- **Responsable Técnico:** Integrante 04
- **Áreas PMBOK:** Gestión de la Integración y Gestión de Cambios

#### Alcance Técnico y Objetivo

Gobernar la trazabilidad del código, la reproducibilidad del entorno de desarrollo entre colaboradores y la transferencia de conocimiento mediante un control estricto de repositorios en GitHub y documentación técnica integral.

#### Componentes y Arquitectura Afectada

- **Línea Base y Diagnóstico:** Levantamiento formal de la deuda técnica heredada (entornos `.venv` con rutas absolutas ajenas, base de datos MariaDB con fallos de consistencia, latencias por `DB_HOST=localhost`).
- **Versionamiento y Repositorio:**
  - Inicialización y configuración del repositorio oficial en GitHub.
  - Implementación de políticas de exclusión de seguridad mediante `.gitignore` para aislar secretos (`.env`), paquetes pesados (`node_modules/`, `.venv/`) y binarios compilados (`dist/`).
  - Creación de archivos `.env.example` sincronizados en la raíz y en `backend/` documentando cada clave requerida (Brevo, Cloudflare R2, Google OAuth, Base de datos).
- **Documentación Técnica:**
  - Redacción integral del `README.md` en la raíz con el diagrama de arquitectura, guía de instalación paso a paso, puertos del sistema (`8000` para FastAPI, `8443` para Vite) y comandos Git estandarizados para trabajo en ramas.

#### Criterios de Aceptación

1. El repositorio en GitHub está libre de secretos, contraseñas o rutas personales hardcodeadas.
2. Un nuevo desarrollador puede clonar el repositorio, seguir el `README.md` y levantar frontend y backend en su máquina local sin errores.
3. Existe trazabilidad de commits descriptivos que documentan la evolución del proyecto.

---

### Módulo 5: Módulo de Gestión de Perfil de Usuario y Autoservicio de Cuenta

- **Responsable Técnico:** Integrante 05
- **Áreas PMBOK:** Gestión del Alcance y Gestión de la Calidad

#### Alcance Técnico y Objetivo

Dotar al estudiante de autonomía y control sobre su información de identidad y presencia dentro de la comunidad, permitiendo actualizar datos personales, credenciales de acceso y preferencias académicas.

#### Componentes y Arquitectura Afectada

- **Backend:**
  - `backend/modules/users/schemas.py`: Modelos Pydantic `UsuarioUpdate` (nombre, apellido, carrera, ciclo, descripción/biografía) y `ChangePasswordRequest` (validación de contraseña actual y nueva contraseña con longitud mínima).
  - `backend/modules/users/router.py`: Endpoints REST `PUT /api/users/me` y `PUT /api/users/me/password` protegidos bajo inyección de dependencia `require_user`.
  - Verificación de no colisión de correo y sanitización de campos de texto contra inyecciones.
- **Frontend:**
  - Vistas `src/screens/UserProfile.tsx` y `src/screens/SocialProfileSetup.tsx`.
  - Componentes de formulario reactivos con validación de campos, confirmación de contraseña, indicadores de guardado y manejo de errores.
  - Actualización reactiva del contexto de autenticación (`useAuth`) para reflejar los cambios en la barra superior y mapa del campus sin recargar la página.

#### Criterios de Aceptación

1. El usuario puede modificar su nombre, apellidos, ciclo académico y biografía, persistiendo los datos de inmediato en la BD.
2. El cambio de contraseña exige ingresar la clave actual correcta; de ser válida, calcula el nuevo hash seguro y actualiza el registro.
3. La interfaz emite alertas visuales claras de éxito o error ante datos no válidos.

---

### Módulo 6: Refactorización Criptográfica y Arquitectura de Contraseñas (Preparación para CMS / Panel de Administración)

- **Responsable Técnico:** Integrante 06
- **Áreas PMBOK:** Gestión de la Calidad y Gestión de Riesgos

#### Alcance Técnico y Objetivo

Blindar la seguridad de las credenciales de acceso implementando algoritmos de derivación de claves basados en funciones hash unidireccionales con sal (_salt_) criptográfica adaptativa. Este módulo sienta la base arquitectónica para un futuro panel CMS de administración multi-rol (Estudiante / Moderador / Administrador), garantizando que jamás se expongan contraseñas en claro.

#### Componentes y Arquitectura Afectada

- **Capa Criptográfica:**
  - `backend/modules/users/auth.py`: Funciones de derivación de claves `hash_password(password)` y verificación en tiempo constante `verify_password(plain_password, hashed_password)`.
  - Empleo de funciones robustas con coste computacional configurable (bcrypt con rondas de salado o PBKDF2-HMAC-SHA256 con más de 100,000 iteraciones).
- **Diseño Arquitectónico _Zero-Knowledge_:**
  - La base de datos almacena exclusivamente el hash en la columna `password_hash VARCHAR(255)`.
  - Exclusión sistemática del campo `password_hash` en todos los esquemas de respuesta Pydantic (`UsuarioResponse`, `LoginResponse`). Ni la API pública, ni los logs de auditoría, ni las vistas de un futuro panel de administración tendrán acceso a la contraseña original.
- **Preparación para CMS / Roles:**
  - Diseño de la entidad de usuario preparada para extensión de roles (`rol = Column(String(20), default="alumno")`), estableciendo los cimientos para que un administrador gestione altas, bajas o bloqueos de cuentas sin vulnerar la privacidad de las credenciales de los alumnos.

#### Criterios de Aceptación

1. Es imposible reconstruir la contraseña en texto claro a partir del valor almacenado en la base de datos (resistencia a ataques por diccionario y tablas rainbow).
2. Ningún endpoint serializa o expone el campo `password_hash` hacia los clientes web o respuestas JSON.
3. El sistema valida correctamente las contraseñas legítimas y rechaza intentos inválidos mediante comparaciones en tiempo constante resistentes a ataques de temporización (_timing attacks_).

---

## 3. Matriz de Asignación y Tecnologías por Integrante

|   #   | Integrante / Rol | Módulo Técnico                          | Tecnologías Principales                    | Entregable Clave                                 |
| :---: | :--------------- | :-------------------------------------- | :----------------------------------------- | :----------------------------------------------- |
| **1** | Integrante 01    | Verificación OTP y Envío de Correo      | Brevo API, Python urllib, React OTP UI     | Endpoint `/verify-email` y flujo de código en UI |
| **2** | Integrante 02    | Subida de Fotos y Storage Cloud         | Cloudflare R2, Boto3 S3, Multipart Form    | Endpoint `/avatar` y botón de cámara funcional   |
| **3** | Integrante 03    | Autenticación Google OAuth 2.0          | Google Identity Services, Google Cloud API | Endpoint `/google` y botón nativo Google en UI   |
| **4** | Integrante 04    | Documentación, GitHub y Configuración   | Git, GitHub, README.md, .env.example       | Repositorio limpio y guía de inicio en 1 paso    |
| **5** | Integrante 05    | Perfil de Usuario y Autoservicio        | React Form State, REST API (PUT /users/me) | Pantalla de edición de datos y cambio de clave   |
| **6** | Integrante 06    | Seguridad Criptográfica y Base para CMS | bcrypt/PBKDF2, Pydantic DTOs, RBAC Base    | Capa de hasheo seguro y aislamiento de hashes    |
