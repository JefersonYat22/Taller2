# Tutorial de Integración: Autenticación con Google OAuth 2.0

**Módulo:** Iniciar Sesión con Google (Google Identity Services)  
**Servicio Utilizado:** Google Cloud Platform (GCP) - OAuth 2.0  

---

## 1. ¿Qué es Google OAuth y por qué se implementó?
Es el protocolo estándar de autenticación federada de Google. Permite a los estudiantes registrarse e iniciar sesión con un solo clic utilizando su cuenta de Google existente, reduciendo la fricción y evitando que tengan que crear y recordar otra contraseña.

---

## 2. Configuración en Google Cloud Platform (GCP)
1. Entrar a [Google Cloud Console](https://console.cloud.google.com/).
2. Crear un proyecto llamado **ConectaUNI**.
3. En **Google Auth Platform** -> **Pantalla de consentimiento OAuth** (*OAuth consent screen*):
   - Tipo de usuario: **Externo**.
   - Nombre de la app: **ConectaUNI**.
   - Correo de contacto del desarrollador.
4. En **Audiencia** -> **Usuarios de prueba** (*Test users*):
   - Agregar los correos de prueba de los integrantes con los que se probará el login mientras la app esté en desarrollo.
5. En **Clientes** (*Clients*) -> **Crear cliente OAuth**:
   - Tipo de aplicación: **Aplicación web**.
   - **Orígenes de JavaScript autorizados:** `http://localhost:8443`
   - **URI de redireccionamiento autorizados:** `http://localhost:8443`
6. Obtener el **Client ID** y el **Client Secret** y colocarlos en:
   * En raíz `.env`:
     ```env
     VITE_GOOGLE_CLIENT_ID=454403570236-vor7b9tqrntjpng3difkh0tf7iousrlr.apps.googleusercontent.com
     ```
   * En `backend/.env`:
     ```env
     GOOGLE_CLIENT_ID=454403570236-vor7b9tqrntjpng3difkh0tf7iousrlr.apps.googleusercontent.com
     GOOGLE_CLIENT_SECRET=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
     ```

---

## 3. Implementación en ConectaUNI
* **Frontend:** Carga el SDK oficial de Google Identity Services en `index.html` y renderiza el botón en `src/screens/SignIn.tsx`.
* **Backend:** Valida el token oficial de Google en `backend/modules/users/service.py` llamando a `https://oauth2.googleapis.com/tokeninfo?id_token={token}`, valida el Client ID y registra o inicia sesión al alumno de forma inmediata.
