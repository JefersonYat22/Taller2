# Tutorial de Integración: Almacenamiento en la Nube con Cloudflare R2

**Módulo:** Subida de Fotos de Perfil  
**Servicio Utilizado:** Cloudflare R2 (Compatible con Amazon S3)  

---

## 1. ¿Qué es Cloudflare R2 y por qué se eligió?
Cloudflare R2 es un servicio de almacenamiento de objetos en la nube compatible con la API de Amazon S3.  
**Ventaja fundamental:** **Cero costos por transferencia saliente (Zero Egress Fees)**. En AWS S3 cada vez que alguien ve una foto te cobran por el ancho de banda descargado; en Cloudflare R2 las descargas son completamente gratuitas.

---

## 2. Configuración en Cloudflare
1. En el panel de Cloudflare, entrar a **R2 Object Storage**.
2. Crear un bucket llamado `uniopencourse-storage` (o el nombre de tu proyecto).
3. Habilitar el **Public Development URL** o conectar un dominio personalizado para tener una URL de lectura pública (`https://pub-xxxxxx.r2.dev`).
4. Generar una **API Token de R2** con permisos de lectura y escritura (`Object Read & Write`).
5. Copiar las claves generadas en `backend/.env`:
   ```env
   R2_ACCOUNT_ID=tu_account_id_de_cloudflare
   R2_ACCESS_KEY_ID=tu_access_key_id_r2
   R2_SECRET_ACCESS_KEY=tu_secret_access_key_r2
   R2_BUCKET_NAME=uniopencourse-storage
   R2_PUBLIC_URL=https://pub-xxxxxxxxxxxxxxxx.r2.dev
   ```

---

## 3. Implementación en ConectaUNI
El backend utiliza la librería `boto3` en `backend/modules/users/storage_service.py` para subir los archivos binarios directamente a R2 y devolver la URL pública que se guarda en la columna `foto` de la tabla `usuarios`.
