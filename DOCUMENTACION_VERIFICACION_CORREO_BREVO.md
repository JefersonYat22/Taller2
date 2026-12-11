# Verificacion de correo con Brevo

Este documento describe el sistema de verificacion de correo electronico implementado en ConectaUNI. El sistema genera un codigo OTP de 6 digitos, lo envia mediante la API transaccional de Brevo y exige el codigo antes de permitir el inicio de sesion cuando `REQUIRE_EMAIL_VERIFICATION=True`.

## Componentes

| Componente | Archivo | Responsabilidad |
|---|---|---|
| Configuracion | [backend/config.py](backend/config.py) | Carga las variables de Brevo y la opcion que activa o desactiva la verificacion |
| Servicio de correo | [backend/modules/users/email_service.py](backend/modules/users/email_service.py) | Construye la plantilla HTML y envia el OTP mediante Brevo |
| Logica de negocio | [backend/modules/users/service.py](backend/modules/users/service.py) | Genera, guarda, invalida, reenvia y valida los codigos |
| Endpoints HTTP | [backend/modules/users/router.py](backend/modules/users/router.py) | Expone registro, inicio de sesion, verificacion y reenvio |
| Esquemas | [backend/modules/users/schemas.py](backend/modules/users/schemas.py) | Normaliza datos y valida los cuerpos de las solicitudes |
| Modelo de datos | [backend/modules/users/models.py](backend/modules/users/models.py) | Define los estados de usuario y los registros OTP |
| Interfaz web | [src/screens/SignIn.tsx](src/screens/SignIn.tsx) | Solicita el codigo y permite reenviarlo |
| Cliente API | [src/api/users.ts](src/api/users.ts) | Invoca los endpoints de verificacion y reenvio |

## Configuracion

El archivo [backend/.env.example](backend/.env.example) contiene las variables requeridas:

```env
BREVO_API_KEY=xkeysib-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
BREVO_SENDER_EMAIL=notificaciones@conectauni.pe
BREVO_SENDER_NAME="ConectaUNI FIIS"
REQUIRE_EMAIL_VERIFICATION=True
```

### Variables

| Variable | Valor predeterminado | Uso |
|---|---|---|
| `BREVO_API_KEY` | Cadena vacia | Credencial API usada en el encabezado `api-key` |
| `BREVO_SENDER_EMAIL` | `notificaciones@conectauni.pe` | Remitente que aparece en el correo |
| `BREVO_SENDER_NAME` | `ConectaUNI FIIS` | Nombre visible del remitente |
| `REQUIRE_EMAIL_VERIFICATION` | `True` | Habilita el flujo OTP y bloquea el inicio de sesion hasta verificar |

El remitente configurado debe estar autorizado o verificarse en Brevo. En produccion no se debe utilizar un remitente inexistente o no validado.

## Modos de operacion

### Modo Brevo real

Si `BREVO_API_KEY` tiene un valor, `send_verification_email` realiza una solicitud `POST` a:

```text
https://api.brevo.com/v3/smtp/email
```

La solicitud JSON contiene:

- `sender`: nombre y correo remitente.
- `to`: correo y nombre del destinatario.
- `subject`: codigo y nombre de ConectaUNI.
- `htmlContent`: plantilla HTML responsive creada por `build_verification_html`.

Se usan los encabezados `accept: application/json`, `api-key` y `content-type: application/json`. La solicitud tiene un timeout de 10 segundos.

Brevo se considera exitoso ante respuestas HTTP `200`, `201` o `202`. Los errores HTTP y de conexion se registran en el log y en consola, y la funcion devuelve `False`.

### Modo mock

Si `BREVO_API_KEY` esta vacia, no se realiza ninguna llamada externa. El codigo se imprime en la consola del backend con un bloque identificado como `[BREVO DEV MOCK]`.

Este modo sirve para desarrollo y pruebas locales. No simula el acceso a bandejas de correo ni entrega digital real.

## Flujo completo

### 1. Registro

El frontend envia `POST /users` con nombre, apellido, correo y contraseña.

En el backend:

1. Se normaliza el correo a minusculas.
2. Pydantic valida la direccion como `EmailStr`.
3. El servicio comprueba si el correo ya existe.
4. Se crea el usuario con `verificado=False` cuando `REQUIRE_EMAIL_VERIFICATION=True`.
5. Si la verificacion esta habilitada, se genera y guarda un OTP.
6. Se intenta enviar el OTP mediante Brevo.

La validacion actual acepta dominios de correo electronico generales siempre que tengan un formato valido; no restringe exclusivamente a `@uni.pe`.

Si el transporte de correo falla, el usuario puede haberse creado correctamente igual. El frontend muestra el formulario OTP para que el usuario pueda solicitar un nuevo codigo.

### 2. Generacion del OTP

`generate_otp()` usa `secrets.choice()` para crear una cadena numerica aleatoria de 6 digitos.

El codigo se relaciona con el correo y tiene una vigencia de 15 minutos:

```text
creado_en  = fecha y hora actual
expira_en  = creado_en + 15 minutos
```

Cuando se solicita un nuevo codigo, el backend marca como usados todos los codigos activos anteriores del mismo correo. Esto evita que varios OTP validos funcionen al mismo tiempo.

### 3. Inicio de sesion pendiente

Si el usuario existe pero `REQUIRE_EMAIL_VERIFICATION=True` y `verificado=False`, `POST /users/login` devuelve HTTP `403` con el mensaje:

```text
Debes verificar tu correo institucional antes de ingresar. Ingresa el codigo que te enviamos.
```

Al detectar ese mensaje, el frontend cambia automaticamente a la pantalla de ingreso del OTP.

### 4. Verificacion

El frontend envia:

```http
POST /users/verify-email
Content-Type: application/json

{
  "correo_uni": "estudiante@example.com",
  "codigo": "123456"
}
```

El backend valida que exista un registro que cumpla simultaneamente:

- correo normalizado;
- codigo exactamente igual;
- estado `usado=False`;
- fecha de expiracion mayor o igual al instante actual.

Si pasa la validacion:

1. El registro OTP se marca como `usado=True`.
2. El usuario se marca como `verificado=True`.
3. Los cambios se guardan en la base de datos.
4. El frontend permite continuar con el inicio de sesion.

Un codigo incorrecto, expirado o ya usado devuelve HTTP `400` con:

```text
Codigo de verificacion invalido o expirado
```

### 5. Reenvio

El frontend puede llamar:

```http
POST /users/resend-code
Content-Type: application/json

{
  "correo_uni": "estudiante@example.com"
}
```

El reenvio:

- falla con HTTP `404` si el correo no pertenece a una cuenta;
- falla con HTTP `400` si la cuenta ya esta verificada;
- genera un OTP nuevo e invalida los anteriores si el correo sigue pendiente.

El frontend solo habilita esta accion si conoce el correo que se esta verificando.

## Datos persistidos

### Usuario

La tabla `usuarios` contiene el campo:

```text
verificado  BOOLEAN  NOT NULL  DEFAULT FALSE
```

Su valor indica si el usuario puede iniciar sesion cuando la verificacion esta habilitada.

### Codigo OTP

La tabla `codigos_verificacion` contiene:

| Campo | Tipo | Uso |
|---|---|---|
| `id` | Integer | Identificador primario |
| `correo_uni` | String(150) | Correo asociado al codigo |
| `codigo` | String(6) | Codigo numerico generado |
| `creado_en` | DateTime | Momento de creacion |
| `expira_en` | DateTime | Momento de expiracion |
| `usado` | Boolean | Indica si el codigo fue consumido o invalidado |

Los codigos se invalidan al reexpedir un OTP y al verificar un codigo correctamente.

## Desactivacion de la verificacion

Si `REQUIRE_EMAIL_VERIFICATION=False`:

- los usuarios nuevos se crean con `verificado=True`;
- no se genera ni envia el OTP durante el registro;
- el bloqueo de inicio de sesion no se aplica;
- el backend no usa el flujo OTP para ese tipo de registro.

Google OAuth es un flujo independiente: al autenticar por Google se crea o actualiza el usuario con `verificado=True`, sin pasar por el codigo OTP de Brevo.

## Consideraciones de seguridad

- `BREVO_API_KEY` debe mantenerse fuera del control de versiones y cargarse desde `backend/.env`.
- El API key nunca debe exponerse al frontend ni en archivos JavaScript.
- El remitente debe estar autorizado en Brevo antes de habilitar el modo real.
- El correo se normaliza a minusculas antes de buscarlo y verificarlo.
- El OTP usa una longitud fija de 6 digitos y expira a los 15 minutos.
- Cada reenvio invalida los codigos pendientes anteriores.
- El codigo exitoso se marca como usado y no puede reutilizarse.
- El envio real puede fallar por clave invalida, remitente no autorizado, cuota agotada o falta de conectividad.
- El sistema actual no aplica limite de intentos ni un cooldown de reenvio; no se debe documentar como una medida implementada.

## Prueba local

1. Crear `backend/.env` con `BREVO_API_KEY=` para usar el modo mock.
2. Establecer `REQUIRE_EMAIL_VERIFICATION=True`.
3. Iniciar el backend y registrar un usuario nuevo.
4. Copiar el codigo impreso por el backend en `[BREVO DEV MOCK]`.
5. Introducir el codigo de 6 digitos en la pantalla de verificacion.
6. Iniciar sesion con correo y contraseña.

Para probar el envio real, configurar una clave activa de Brevo y un remitente autorizado:

```env
BREVO_API_KEY=xkeysib-...
BREVO_SENDER_EMAIL=correo@dominio-verificado.com
BREVO_SENDER_NAME="ConectaUNI FIIS"
REQUIRE_EMAIL_VERIFICATION=True
```

## Endpoints relacionados

| Metodo | Ruta | Funcion |
|---|---|---|
| `POST` | `/users` | Crea la cuenta y dispara el OTP |
| `POST` | `/users/login` | Rechaza cuentas pendientes de verificacion |
| `POST` | `/users/verify-email` | Valida el OTP y marca el correo como verificado |
| `POST` | `/users/resend-code` | Invalida el OTP anterior y envia uno nuevo |

## Diagnostico

| Sintoma | Causa probable | Accion |
|---|---|---|
| El codigo solo aparece en consola | `BREVO_API_KEY` vacia | Configurar una clave activa para envio real |
| HTTP `403` al iniciar sesion | Usuario aun no verificado | Completar la verificacion o reenviar el OTP |
| HTTP `400` al verificar | Codigo equivocado, expirado o usado | Solicitar un nuevo codigo |
| HTTP `404` al reenviar | No existe una cuenta con ese correo | Revisar el correo ingresado |
| HTTP `400` al reenviar | La cuenta ya esta verificada | Iniciar sesion normalmente |
| Error HTTP de Brevo en consola | API key, remitente o solicitud invalidos | Revisar la configuracion y el log detallado de Brevo |
