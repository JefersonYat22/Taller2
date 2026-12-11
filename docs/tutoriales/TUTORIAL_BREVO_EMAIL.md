# Tutorial de Integración: Envío de Correos y Verificación con Brevo API

**Módulo:** Verificación de Cuentas y Códigos OTP  
**Servicio Utilizado:** Brevo (antes Sendinblue) - API v3  

---

## 1. ¿Qué es Brevo y por qué se eligió?
Brevo es una plataforma líder de envío de correos transaccionales (confirmaciones de cuenta, OTP, restablecimiento de contraseñas).  
Se eligió porque ofrece **300 correos diarios gratuitos**, entrega inmediata a bandejas de entrada sin ser bloqueado como spam y una API REST moderna basada en JSON.

---

## 2. Configuración en la Plataforma de Brevo
1. Registrarse en [https://www.brevo.com/](https://www.brevo.com/).
2. Ir a la sección **Senders & IP** y registrar el correo remitente (Sender Email).
3. Ir a **SMTP & API** -> pestaña **API Keys** -> hacer clic en **Generate a new API key**.
4. Copiar la clave generada y pegarla en el archivo `backend/.env`:
   ```env
   BREVO_API_KEY=xkeysib-xxxxxxxxxxxxxxxxx
   BREVO_SENDER_EMAIL=tu_correo_verificado@gmail.com
   BREVO_SENDER_NAME="ConectaUNI"
   ```

---

## 3. Implementación en ConectaUNI
El backend implementa el servicio en `backend/modules/users/email_service.py` utilizando la librería estándar de Python `urllib.request` para no requerir librerías externas pesadas.

* **Endpoint de envío:** `POST https://api.brevo.com/v3/smtp/email`
* **Código de verificación:** Número aleatorio de 6 dígitos con tiempo de caducidad (TTL) de 15 minutos.
* **Tabla de base de datos:** `codigos_verificacion` (`correo_uni`, `codigo`, `expira_en`, `usado`).
