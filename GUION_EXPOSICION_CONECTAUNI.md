# Guion Completo de Exposición — ConectaUNI (Monografía 02)

**Proyecto:** ConectaUNI (Plataforma Estudiantil Universitaria — FIIS UNI)  
**Duración total estimada:** ~16 a 17 minutos (margen de 3 minutos para preguntas del docente)  
**Integrantes:** 6 expositores  

---

## Orden y Distribución de Tiempos

| Orden | Bloque | Quién expone | Tema central | Tiempo aprox. |
| :-: | :--- | :--- | :--- | :-: |
| **1** | **Apertura** | **Jeferson** *(Parte 1)* | Diagnóstico inicial y Plan de mejoras | **2.5 min** |
| **2** | *Acceso y Seguridad* | **Compañero 1** | Verificación de correos con Brevo | **2.5 min** |
| **3** | *Acceso y Seguridad* | **Compañero 2** | Autenticación con Google OAuth | **2.5 min** |
| **4** | *Acceso y Seguridad* | **Compañero 3** | Seguridad y Hasheo de contraseñas | **2.0 min** |
| **5** | *Perfil y Nube* | **Compañero 4** | Perfil de Usuario y Personalización | **2.5 min** |
| **6** | *Perfil y Nube* | **Compañero 5** | Subida de fotos con Cloudflare R2 | **2.5 min** |
| **7** | **Cierre** | **Jeferson** *(Parte 2)* | GitHub, Documentación y Conclusiones | **2.5 min** |

---

## 1. JEFERSON — Apertura: Diagnóstico y Plan de Mejoras (~2.5 min)

### `[Lámina 01: Portada]`
> *"Buenas tardes profesor, buenas tardes compañeros. Somos el equipo encargado de la optimización y continuidad de **ConectaUNI**, una plataforma web pensada para ayudar a los estudiantes de la FIIS a conectarse según sus intereses y horarios en el campus.*
> *En esta presentación vamos a compartir cómo recibimos el proyecto base, qué mejoras acordamos implementar como grupo y las evidencias de cada módulo funcionando."*

### `[Lámina 02: ¿Cómo recibimos el proyecto? — Diagnóstico Inicial]`
> *"Nuestro primer paso fue hacer un diagnóstico técnico del proyecto tal como lo recibimos. Encontramos una **excelente base de partida** dejada por el equipo anterior: una arquitectura moderna con React en el frontend y FastAPI con MySQL en el backend, además de vistas ya bien planteadas como el inicio, el mapa del campus, los chats y los intereses.*
>
> *A partir de esa base, identificamos cuatro oportunidades concretas para llevar el prototipo hacia un sistema más completo y fácil de mantener:*
> * *Primero, el proyecto venía en un archivo `.zip` sin un manual `README.md` y con un entorno virtual configurado para una máquina específica, así que vimos necesario estandarizar su instalación.*
> * *Segundo, en el acceso de usuarios el registro solo revisaba el formato del texto `@uni.pe` sin comprobar si el correo existía realmente, y aún no contaba con inicio de sesión rápido con Google.*
> * *Tercero, en el perfil del estudiante faltaba habilitar la edición de datos personales, el cambio de contraseña y conectar la subida de fotos con un almacenamiento real en la nube.*
> * *Y cuarto, era clave pasar el código a un repositorio formal en GitHub para trabajar ordenadamente en equipo."*

### `[Lámina 03: ¿Qué decidimos implementar? — Hoja de Ruta]`
> *"Con ese diagnóstico claro, nos organizamos en **6 frentes de trabajo**, priorizando herramientas gratuitas en la nube para que el proyecto sea sostenible a **costo cero** después del curso:*
> * *En el primer bloque, **Acceso y Seguridad**, veremos la verificación real por correo con **Brevo**, el ingreso rápido con **Google OAuth** y la protección de claves mediante **hasheo seguro**.*
> * *En el segundo bloque, **Perfil y Nube**, veremos la ampliación del **Perfil de Usuario** y la subida real de fotos con **Cloudflare R2**.*
> * *Y al final cerraré mostrando cómo consolidamos todo esto en **GitHub** junto con la documentación del proyecto.*
>
> *Empecemos con el primer bloque: le doy el pase a mi compañero **[Nombre Comp. 1]**, quien explicará la verificación de correos con Brevo."*

---

## 2. COMPAÑERO 1 — Verificación de Correos con Brevo (~2.5 min)

### `[Diapo 1: El problema que encontramos]`
> *"Buenas tardes profesor, buenas tardes compañeros. Continuando con el plan de mejoras que mencionó Jeferson, a mí me tocó abordar uno de los problemas principales en el registro de usuarios: **la verificación de correos electrónicos**.*
>
> *Cuando probamos el proyecto que recibimos, notamos que el sistema no comprobaba si el correo era real. Básicamente solo revisaba que el texto terminara en `@uni.pe`, así que cualquier persona podía inventar un correo falso y crearse una cuenta sin ningún filtro. Para una app dirigida a estudiantes de la UNI, eso era una falla grande de seguridad y confianza."*

### `[Diapo 2: La solución — Brevo + captura del panel de Brevo y .env.example]`
> *"Como solución, decidimos implementar una verificación real por correo usando un código de 6 dígitos. Evaluamos opciones y elegimos **Brevo**, que es una plataforma especializada en envío de correos automáticos y además ofrece un plan gratuito de hasta 300 correos diarios, ideal para que el proyecto sea sostenible sin generar gastos.*
>
> *Para integrarlo, creamos nuestro espacio de trabajo en la plataforma web de Brevo, verificamos un correo remitente y generamos nuestra clave de acceso (API Key). Luego, como se ve aquí en la captura, conectamos esas credenciales en nuestro archivo de **variables de entorno (`.env`)** para que el sistema pueda comunicarse con Brevo sin dejar claves expuestas en el código."*

### `[Diapo 3: Evidencia funcionando — Registro → Correo en Gmail → Pantalla OTP]`
> *"Una vez conectado, pasamos a hacer las pruebas reales y aquí pueden ver las evidencias de que el flujo funciona de principio a fin:*
> *Primero, cuando un usuario se registra, la cuenta queda bloqueada hasta que confirme su correo. Automáticamente, Brevo le envía este mensaje a su bandeja de entrada real con el diseño de ConectaUNI y su **código único de 6 dígitos**, que tiene una validez de 15 minutos.*
> *Luego, el estudiante ingresa ese código en esta nueva pantalla de verificación y recién ahí el sistema activa su cuenta y le permite iniciar sesión.*
>
> *Incluso desde el propio panel de Brevo y nuestra base de datos pudimos confirmar que los correos se entregan correctamente y que cada usuario pasa a estado 'Verificado'. Con esto eliminamos los registros falsos y aseguramos que quienes entren a ConectaUNI sean personas reales.*
>
> *Pero también pensamos en hacer el ingreso aún más rápido y llegar a más estudiantes, así que ahora le doy el pase a mi compañero **[Nombre Comp. 2]**, quien explicará la autenticación con Google."*

### 💡 Mini-chuleta (Preguntas rápidas)
* **¿Por qué Brevo y no Gmail directo?** → *"Porque Gmail bloquea envíos automáticos desde sistemas externos como si fueran spam, mientras que Brevo está hecho para correos de verificación y nos da 300 envíos gratis al día."*
* **¿Y si al usuario no le llega el código?** → *"También agregamos un botón de 'Reenviar código' que genera uno nuevo e invalida el anterior."*

---

## 3. COMPAÑERO 2 — Autenticación con Google OAuth (~2.5 min)

### `[Diapo 1: El objetivo — Ampliar el alcance y facilitar el acceso]`
> *"Gracias **[Nombre Comp. 1]**. Buenas tardes profesor y compañeros. A mí me tocó la parte de **Autenticación con Google (Google OAuth)**.*
>
> *Como vimos antes, el proyecto originalmente solo permitía registrarse llenando un formulario manual con contraseña y pensando únicamente en correos `@uni.pe`. Pensando en que **el público objetivo de ConectaUNI pueda crecer** y que cualquier estudiante pueda ingresar sin perder tiempo creando ni recordando otra contraseña más, decidimos agregar la opción de iniciar sesión con Google en un solo clic.*
>
> *De forma sencilla, **Google OAuth** es el servicio oficial dentro de **Google Cloud** que permite a una aplicación validar la identidad del usuario usando su propia cuenta de Google. La gran ventaja es que nuestra plataforma nunca ve ni guarda la contraseña de Google del estudiante; Google hace esa verificación de manera segura y solo nos confirma quién es."*

### `[Diapo 2: Configuración en Google Cloud y variables de entorno (.env)]`
> *"Para conectarlo con nuestro proyecto, seguimos tres pasos principales:*
> *Primero, creamos un proyecto llamado **ConectaUNI** dentro de la consola de **Google Cloud** y configuramos la pantalla de acceso con los correos de prueba del equipo.*
> *Segundo, generamos las credenciales oficiales de tipo aplicación web —que son el **Client ID** y el **Client Secret**— autorizando nuestra dirección local (`localhost:8443`).*
> *Y tercero, como pueden ver en la captura, colocamos esas credenciales en nuestras **variables de entorno (`.env`)** tanto en el frontend como en el backend, igual que hicimos con Brevo, para mantener las claves separadas y ordenadas."*

### `[Diapo 3: Evidencia funcionando en la app + Pase al siguiente]`
> *"Finalmente, hicimos las pruebas directamente en la aplicación y aquí mostramos las evidencias:*
> *En la pantalla de inicio de sesión ya aparece el botón oficial **'Continuar con Google'**. Al hacer clic, se abre la ventana de Google para elegir tu cuenta, nuestro backend confirma que la credencial es auténtica y el usuario entra automáticamente a la plataforma con su nombre, correo y estado de **cuenta verificada** al instante.*
>
> *Ahora bien, con Google no manejamos contraseñas, pero ¿cómo protegemos las contraseñas de quienes sí se registran de forma tradicional? Para explicar esa parte le doy el pase a mi compañero **[Nombre Comp. 3]**."*

### 💡 Mini-chuleta (Preguntas rápidas)
* **¿Qué pasa si un alumno entra con Google por primera vez?** → *"El sistema detecta que es nuevo, le crea su cuenta automáticamente como verificada y lo deja pasar sin pedirle contraseña ni código extra."*
* **¿Por qué aparecen "Usuarios de prueba" en Google Cloud?** → *"Porque mientras la app está en modo de desarrollo local, Google pide registrar los correos autorizados para probar el inicio de sesión de forma segura."*

---

## 4. COMPAÑERO 3 — Seguridad y Hasheo de Contraseñas (~2.0 min)

### `[Diapo 1: Por qué nunca guardamos contraseñas reales y qué algoritmo usamos]`
> *"Gracias **[Nombre Comp. 2]**. Buenas tardes profesor y compañeros. A mí me tocó la parte de **seguridad de contraseñas** en el sistema.*
>
> *Cuando un estudiante se registra de forma tradicional, una regla básica de seguridad es que **su contraseña real nunca debe guardarse visible en la base de datos**. Esto lo pensamos también a futuro: aunque por tiempo en esta etapa no construimos un panel de administración (CMS) para gestionar usuarios, ya dejamos lista la base de seguridad para que ni en la base de datos ni en un futuro panel de administradores se pueda ver jamás la clave de un estudiante.*
>
> *Para lograrlo, usamos un algoritmo de hasheo seguro llamado **PBKDF2 con SHA-256**. De forma sencilla, lo que hace es convertir la contraseña en un código largo e irreversible, añadiéndole además un texto aleatorio único llamado **salt** y repitiendo el proceso 600 mil veces. Gracias a eso, incluso si dos estudiantes usaran exactamente la misma contraseña, en la base de datos quedarían guardados dos códigos totalmente distintos."*

### `[Diapo 2: Evidencia en la Base de Datos (MySQL) + Visión moderna con 2FA]`
> *"Aquí en la evidencia pueden ver directamente nuestra tabla de usuarios en la base de datos **MySQL (phpMyAdmin)**. Como se observa en la columna `password_hash`, en ningún lugar aparece la contraseña escrita por el alumno, sino únicamente el hash generado por el algoritmo; y además, nuestra API nunca envía ese campo hacia el navegador.*
>
> *Como punto adicional, vale mencionar que en la actualidad la contraseña por sí sola ya va pasando a un segundo plano: incluso si alguien lograra robar una contraseña, plataformas grandes como Google protegen las cuentas con **autenticación en dos pasos (2FA)**. Por eso, en ConectaUNI combinamos este hasheo seguro con la verificación por correo y el acceso con Google.*
>
> *Con toda la parte de acceso y seguridad cubierta, ahora veamos qué puede hacer el estudiante una vez que entra a la aplicación. Le doy el pase a mi compañero **[Nombre Comp. 4]**, quien explicará el nuevo Perfil de Usuario."*

### 💡 Mini-chuleta (Preguntas rápidas)
* **¿Si un usuario olvida su contraseña, ustedes pueden desencriptarla para decírsela?** → *"No, porque el hasheo es de un solo sentido (irreversible). En ese caso el usuario tiene que generar una contraseña nueva."*
* **¿Por qué no hicieron el panel de administradores ahora?** → *"Porque un panel administrativo requiere controles de roles y auditoría más estrictos que escapan al tiempo de esta entrega, pero dejamos las contraseñas blindadas desde ya para que el siguiente equipo pueda construirlo con seguridad."*

---

## 5. COMPAÑERO 4 — Perfil de Usuario y Personalización (~2.5 min)

### `[Diapo 1: Complementando el perfil social existente]`
> *"Gracias **[Nombre Comp. 3]**. Buenas tardes profesor y compañeros. A mí me tocó trabajar en la ampliación del **apartado del Perfil de Usuario**.*
>
> *En la versión base del proyecto, el equipo anterior ya había planteado muy bien la parte social del estudiante: elegir sus intereses en '¿Qué te mueve?' y escribir una frase para romper el hielo. Partiendo de esa buena base, nosotros quisimos complementarla para que el perfil también permita gestionar los datos de la propia cuenta, como en cualquier red social actual.*
>
> *Por eso mantuvimos intactas todas las secciones de intereses y la vista previa en la parte inferior, y añadimos en la parte superior un módulo completo de personalización."*

### `[Diapo 2: Identidad, Datos Personales y Cambio de Contraseña (Evidencias)]`
> *"Como pueden ver aquí en las capturas del sistema funcionando, esta ampliación aporta tres facilidades concretas para el estudiante:*
> * *Primero, en la cabecera ahora se muestra su foto, su correo y una insignia verde de **Cuenta Verificada**.*
> * *Segundo, agregamos el formulario de **Datos Personales**, para que pueda actualizar en cualquier momento sus **nombres, apellidos, carrera profesional y ciclo académico**. Al presionar 'Guardar datos', los cambios se reflejan al instante en toda la aplicación y quedan guardados en la base de datos MySQL.*
> * *Y tercero, incorporamos una opción desplegable para **cambiar la contraseña**, que primero confirma la clave actual por seguridad antes de guardar la nueva —y en caso de haber entrado con Google, le permite crear una contraseña si lo desea."*

### `[Diapo 3: Gestión visual de la foto + Intereses integrados + Pase al siguiente]`
> *"También le dimos una mejor experiencia a la foto de perfil: si el estudiante aún no tiene imagen, le muestra sus iniciales y lo invita a añadir una; y cuando ya cuenta con foto, le ofrece dos botones prácticos: **'Cambiar foto'** y **'Ver foto'**, que abre la imagen en grande en pantalla completa, como se ve en esta captura.*
>
> *Y justo debajo, siguen integrados sus intereses y la tarjeta de vista previa de cómo lo verán sus compañeros en el campus.*
>
> *Ahora bien, cuando el estudiante sube o cambia su foto desde esta pantalla, ¿dónde se almacena realmente ese archivo? Para explicar esa conexión con la nube, le doy el pase a mi compañero **[Nombre Comp. 5]**."*

### 💡 Mini-chuleta (Preguntas rápidas)
* **¿Cualquier persona podría editar el perfil de otro usuario?** → *"No, el sistema verifica que la sesión activa pertenezca exactamente al dueño del perfil antes de guardar cualquier cambio en la base de datos."*
* **¿Por qué conservaron los intereses debajo?** → *"Porque era una gran fortaleza del diseño original; nuestra idea fue sumar nuevas opciones de gestión de cuenta sin perder la esencia social que ya tenía la app."*

---

## 6. COMPAÑERO 5 — Subida de Fotos con Cloudflare R2 (~2.5 min)

### `[Diapo 1: De enlaces fijos a subida real de fotos en la nube]`
> *"Gracias **[Nombre Comp. 4]**. Buenas tardes profesor y compañeros. A mí me correspondió implementar la **subida real de archivos en la nube** para las fotos de perfil.*
>
> *En la versión inicial del proyecto ya existía visualmente el botón de la cámara en el perfil, y los usuarios de prueba funcionaban con enlaces externos de internet. Para completar esa experiencia y permitir que cualquier estudiante suba su propia foto desde su celular o computadora, decidimos conectar la app con un servicio de almacenamiento en la nube.*
>
> *Evitamos guardar las imágenes directamente dentro de la base de datos para no volverla pesada ni lenta, y elegimos **Cloudflare R2**. De forma sencilla, Cloudflare R2 es un servicio de almacenamiento en la nube muy parecido al conocido S3 de Amazon Web Services, pero con una gran ventaja para proyectos universitarios: **no cobra por el tráfico de descarga** cada vez que otros usuarios ven las fotos, manteniendo nuestra arquitectura a costo cero."*

### `[Diapo 2: Configuración del Bucket y variables de entorno (.env)]`
> *"Para integrarlo con nuestro backend seguimos un flujo igual de ordenado que con Brevo y Google:*
> *Primero, creamos nuestro contenedor o **bucket** en la plataforma web de Cloudflare R2 y habilitamos su URL pública de lectura.*
> *Segundo, generamos las llaves de acceso y, como se muestra en la captura, conectamos las **5 variables de entorno** en nuestro archivo `.env` (`R2_ACCOUNT_ID`, `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY`, `R2_BUCKET_NAME` y `R2_PUBLIC_URL`), dejándolas documentadas en el `.env.example`.*
> *Además, pusimos dos validaciones básicas de seguridad al recibir el archivo: que solo acepte formatos de imagen (PNG, JPG o WEBP) y que no supere los **10 MB**."*

### `[Diapo 3: Evidencia funcionando (App → Bucket R2 → MySQL) + Pase al Cierre]`
> *"En esta última lámina pueden ver la evidencia real de todo el recorrido funcionando:*
> *Cuando el estudiante elige una imagen desde el perfil, el sistema le asigna un nombre único para evitar duplicados y la sube automáticamente a nuestra carpeta `avatars/` dentro del bucket en **Cloudflare R2**, tal como se ve aquí en el panel de Cloudflare.*
> *Luego, Cloudflare nos devuelve el enlace público y en nuestra tabla de usuarios de **MySQL** únicamente guardamos esa dirección web, actualizando la foto en la app al instante.*
>
> *Con esto completamos todas las mejoras funcionales de la plataforma. Ahora le doy nuevamente el pase a **Jeferson**, quien cerrará mostrando cómo consolidamos todo en GitHub, la documentación final y nuestras conclusiones como equipo."*

### 💡 Mini-chuleta (Preguntas rápidas)
* **¿Por qué no guardaron las fotos en una carpeta normal dentro del proyecto?** → *"Porque al subir la aplicación a un servidor en la nube, los archivos locales se pueden perder al reiniciar el servidor; en cambio, en Cloudflare R2 quedan almacenados de forma permanente y se cargan rápido desde su red CDN."*
* **¿Qué pasa si dos usuarios suben un archivo llamado `foto.jpg`?** → *"No se sobrescriben, porque el sistema renombra automáticamente cada imagen con un identificador único aleatorio antes de guardarla en R2."*

---

## 7. JEFERSON — Cierre: GitHub, Documentación y Conclusiones (~2.5 min)

### `[Lámina Penúltima: Repositorio en GitHub y Documentación del Proyecto]`
> *"Gracias **[Nombre Comp. 5]**. Para cerrar, me tocó consolidar todo el trabajo del equipo en la parte de **control de versiones en GitHub y documentación técnica**.*
>
> *(Señalando las capturas del repositorio en GitHub, `.gitignore` y `.env.example`)*  
> *Como vieron a lo largo de la exposición, cada integrante integró servicios externos y realizó mejoras tanto en frontend como en backend. Para que todo conviva sin perder cambios ni volver a depender de archivos `.zip` sueltos, creamos nuestro **repositorio oficial en GitHub**, donde quedó registrado el avance de todo el equipo.*
>
> *Además, aplicamos dos buenas prácticas clave de ingeniería:*
> * *Configuramos un archivo `.gitignore` estricto para proteger las credenciales privadas (`.env`) y evitar subir carpetas pesadas o locales como `.venv` y `node_modules`.*
> * *Y dejamos sincronizadas las plantillas `.env.example` —tanto en la raíz como en el backend— indicando exactamente qué variables se necesitan para MySQL, Brevo, Google OAuth y Cloudflare R2, sin exponer ninguna clave real.*
>
> *(Señalando el `README.md` y la carpeta `docs/`)*  
> *Por último, redactamos toda la documentación dentro del propio repositorio: un `README.md` con los pasos exactos para levantar el proyecto desde cero en menos de cinco minutos, el informe de diagnóstico inicial, la guía de despliegue y tutoriales individuales de Brevo, Cloudflare R2 y Google OAuth."*

### `[Lámina Final: Conclusiones, Sostenibilidad (PMBOK) y Cierre]`
> *"En conclusión, más allá de sumar funciones técnicas, enfocamos esta optimización desde los principios de gestión del **PMBOK**:*
> * *En **Calidad y Seguridad**, logramos cuentas reales verificadas y contraseñas protegidas.*
> * *En **Integración**, conectamos el sistema con servicios profesionales en la nube.*
> * *En **Gestión de Cambios**, pasamos de un paquete aislado a un repositorio versionado y documentado en GitHub.*
> * *Y en **Sostenibilidad**, toda la arquitectura que incorporamos funciona en planes gratuitos (**costo cero**), acompañada de manuales claros para que cualquier equipo en futuros ciclos de la FIIS pueda retomar ConectaUNI sin fricción.*
>
> *Como grupo, este proyecto nos dejó un gran aprendizaje en coordinación, comunicación y resolución conjunta de problemas. Muchas gracias profesor y compañeros por su atención; quedamos atentos a cualquier pregunta."*

### 💡 Mini-chuleta (Preguntas rápidas)
* **¿Cómo se organizaron si no todos tenían el mismo nivel técnico?** → *"Justamente aplicamos gestión de recursos y trabajo en equipo: dividimos el proyecto en 6 módulos bien delimitados, hicimos reuniones de seguimiento donde coordinábamos los cruces entre módulos —como las variables de entorno y la base de datos— y nos apoyamos mutuamente con guías internas para que todos dominaran su aporte."*
* **¿Cuánto cuesta mantener esto corriendo en producción?** → *"Cero soles para el alcance universitario: Brevo da 300 correos diarios gratis, Cloudflare R2 ofrece 10 GB sin cobro por descargas, Google OAuth es gratuito y el frontend/backend pueden desplegarse en capas gratuitas como Vercel y Render."*
