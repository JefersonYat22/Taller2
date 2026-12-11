# Informe de Diagnóstico Inicial: Proyecto Heredado ConectaUNI

**Curso:** Taller de Gestión de Proyectos / Monografía 02  
**Facultad:** Facultad de Ingeniería Industrial y de Sistemas (FIIS - UNI)  
**Proyecto:** ConectaUNI (Línea Base Recibida)  
**Fecha de Diagnóstico:** Noviembre 2026  

---

## 1. Resumen Ejecutivo del Estado Recibido

Al recibir el paquete del proyecto ConectaUNI del grupo anterior (archivo comprimido `.zip`), el equipo procedió a realizar un análisis técnico y de ejecución para verificar su operatividad en entornos locales.

**Resultado Global:** El proyecto se encontraba en un estado de **deuda técnica crítica e inoperatividad**. No era posible ejecutar ni el backend ni el frontend en una máquina diferente a la del autor original sin una reconstrucción profunda de configuración y corrección de base de datos.

---

## 2. Hallazgos y Deficiencias Críticas Encontradas

```mermaid
flowchart TD
    Zip["📦 Paquete ZIP Recibido"]
    
    subgraph DEFICIENCIAS ["Problemas Críticos Detectados"]
        P1["❌ 1. Entorno Virtual .venv Roto (Rutas fijas C:\Users\hp\...)"]
        P2["❌ 2. Ausencia total de Documentación (Sin README.md)"]
        P3["❌ 3. Corrupción de Base de Datos MariaDB (clases.frm huérfana)"]
        P4["❌ 4. Fallas de Red y Configuración (DB_HOST=localhost IPv6)"]
        P5["❌ 5. Validación de Usuarios Simulada (Solo regex cosmético)"]
        P6["❌ 6. Subida de Fotos Falsa (URLs de internet estáticas)"]
    end
    
    Zip --> P1
    Zip --> P2
    Zip --> P3
    Zip --> P4
    Zip --> P5
    Zip --> P6
```

---

### Hallazgo 1: Entorno Virtual `.venv` Roto y no portable
* **Condición encontrada:** La carpeta `.venv` vino incluida dentro del ZIP apuntando a rutas absolutas del usuario anterior:  
  `C:\Users\hp\AppData\Local\Programs\Python\Python311\python.exe`.
* **Impacto:** Cualquier intento de ejecutar comandos (`pip`, `uvicorn`, `python`) en otra computadora arrojaba un error fatal de ejecutable no encontrado.
* **Solución aplicada:** Se eliminó el `.venv` corrupto y se automatizó la recreación local con Python estándar (`python -m venv .venv`) instalando las dependencias de manera limpia.

---

### Hallazgo 2: Ausencia Total de Documentación y Guía de Despliegue
* **Condición encontrada:** No existía ningún archivo `README.md` ni especificación técnica de puertos, librerías requeridas ni requisitos previos.
* **Impacto:** Cero transferencia de conocimiento; no se indicaba que el backend requería FastAPI en el puerto `8000` y el frontend usaba el puerto no estándar `8443` en Vite.
* **Solución aplicada:** Redacción integral de un archivo `README.md` con prerrequisitos, guía de despliegue paso a paso y comandos rápidos de ejecución.

---

### Hallazgo 3: Base de Datos MariaDB Corrupta en XAMPP
* **Condición encontrada:** La base de datos local en XAMPP contenía tablas huérfanas (`clases.frm`) desalineadas de la definición de SQLAlchemy.
* **Impacto:** Al ejecutar la API, el motor de MariaDB colapsaba arrojando volcados de memoria (`mysqld.dmp`) y desconexiones abruptas (`PyMySQL EOF error`).
* **Solución aplicada:** Reestructuración de la base de datos `conectauni` con motor limpio InnoDB y creación de un script de siembra (`seed.py`) determinista.

---

### Hallazgo 4: Configuración Errática de Conexión (`DB_HOST=localhost`)
* **Condición encontrada:** En el archivo `backend/.env`, la conexión a la base de datos apuntaba a `localhost`.
* **Impacto:** En sistemas Windows modernos, `localhost` intenta resolver primero a IPv6 (`::1:3306`), provocando retardos de hasta 30 segundos o timeouts completos al intentar comunicarse con MariaDB (que escucha en IPv4).
* **Solución aplicada:** Estandarización a la dirección IPv4 directa `DB_HOST=127.0.0.1` en `backend/.env` y creación de `backend/.env.example`.

---

### Hallazgo 5: Registro y Validación de Alumnos Simulado
* **Condición encontrada:** El formulario de registro solo aplicaba una expresión regular en React que aceptaba cualquier texto con terminación `@uni.pe`.
* **Impacto:** Un usuario podía inventar correos ficticios (ej. `inexistente@uni.pe`) y el sistema le creaba una cuenta sin verificar su buzón real.
* **Solución propuesta:** Integración real con **Brevo API** para enviar un código OTP de 6 dígitos que bloquee el acceso hasta comprobar la autenticidad del estudiante.

---

### Hallazgo 6: Subida de Archivos y Fotos Inexistente
* **Condición encontrada:** El botón de la cámara para "Añadir una foto" no realizaba ninguna petición de carga binaria; la tabla de usuarios solo guardaba strings de URLs externas de Unsplash.
* **Impacto:** El estudiante no podía personalizar su perfil con una foto propia.
* **Solución propuesta:** Integración de almacenamiento de objetos en la nube con **Cloudflare R2** compatible con AWS S3 (`boto3`).

---

## 3. Matriz Comparativa: Estado Recibido vs. Estado Final

| Aspecto | Estado Recibido (Línea Base) | Estado Final Entregado |
| :--- | :--- | :--- |
| **Ejecución Local** | Rota (Rutas fijas a la PC de otro usuario). | 100% funcional y reproducible con un solo comando. |
| **Control de Versiones** | Archivo `.zip` suelto sin historial. | Repositorio formal en GitHub con flujo de ramas y `.gitignore` seguro. |
| **Documentación** | Inexistente (0 archivos). | `README.md`, `DIAGNOSTICO_INICIAL.md` y tutoriales paso a paso en `docs/`. |
| **Persistencia** | Tablas corruptas en MySQL local. | Esquema relacional íntegro con siembra de datos (`seed.py`). |
| **Validación de Identidad** | Falsa / Cosmética en frontend. | Verificación real mediante código OTP enviado con Brevo API v3. |
| **Almacenamiento Multimedia**| Enlaces web estáticos. | Subida y alojamiento en la nube con Cloudflare R2 (Cero costo de egress). |
| **Acceso Rápido** | Registro manual forzoso. | Autenticación con 1 clic mediante Google OAuth 2.0. |
| **Seguridad de Claves** | Sin política de cifrado formal. | Hasheo criptográfico PBKDF2-HMAC-SHA256 con Salt y 600,000 rondas. |
