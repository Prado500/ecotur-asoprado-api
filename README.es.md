#  Ecotur-ASOPRADO API - Arquitectura Backend (v0.3.0)

##  Contexto del Proyecto

Este repositorio aloja el backend transaccional para **Ecotur-ASOPRADO**, un ecosistema digital web y móvil desarrollado como trabajo de grado para diversificar y gestionar la oferta turística del distrito de adecuación de tierras de Prado, Tolima. La arquitectura fue diseñada bajo el estándar de **Clean Architecture** (Arquitectura Limpia), priorizando la escalabilidad, el rendimiento asíncrono y la seguridad de la información.

###  Alcance y Evolución: De v0.2.0 a v0.3.0 (28 nov 2026)

Versión menor según [Semantic Versioning](https://semver.org/), prepublicada en `staging` el 28 nov 2026 y aún sin publicar en `main`; `develop` lleva ya la siguiente, `0.4.0.dev0` (ADR-0025). El proyecto sigue en desarrollo inicial (`0.y.z`), así que la cifra del medio sube con cada versión que añade funcionalidad o cambia un contrato. Cada decisión de abajo tiene su registro en `docs/adr/`.

**Nuevo**

* **`POST /usuarios/reenviar-verificacion`** (pública): un turista que no ha verificado su correo pide otro enlace. Responde siempre 200 con el mismo cuerpo, salga o no un correo, y entre dos enlaces pasan al menos 60 segundos (ADR-0023).
* **Primer superadmin por comando de operador:** `python -m app.cli.bootstrap_superadmin`, una vez por entorno. No es una ruta HTTP ni corre al arrancar (ADR-0015).
* **Configuración validada al arrancar:** una clase `Settings` lee todas las variables de entorno. Seis son obligatorias (`DATABASE_URL`, `JWT_SECRET_KEY`, `MAIL_USERNAME`, `MAIL_PASSWORD`, `AZURE_STORAGE_CONNECTION_STRING`, `PAYMENT_EVENTS_SECRET`); si falta una, la aplicación no arranca (ADR-0013). Con `PAYMENT_GATEWAY=wompi`, también lo son las tres llaves de Wompi (ADR-0035).
* **Toda ruta de los enrutadores declara su schema de respuesta** en el OpenAPI. Los servicios devuelven datos del dominio y los enrutadores arman la respuesta (ADR-0024).

**Contratos que cambiaron**

* **Verificación de correo:** la tabla `users` tiene una columna nueva, `email_verified_at`, que guarda la fecha y la hora en que el turista verificó su correo; está vacía hasta que abre el enlace. Al abrirlo por primera vez, la API llena esa columna, activa la cuenta y responde 200 con "Cuenta verificada exitosamente. Ya puede iniciar sesión.". Si el mismo enlace se abre de nuevo antes de que caduque (15 minutos), la API encuentra la columna llena, no modifica la cuenta y responde 200 con "Su correo ya fue verificado.". Antes de v0.3.0, ese segundo clic volvía a activar la cuenta, aunque un administrador la hubiera desactivado después del primero (ADR-0022).
* **Auditoría:** una modificación registra solo los campos que cambiaron, como `{"campo": {"old": ..., "new": ...}}`, y una petición que no cambia nada no deja fila. Las filas anteriores conservan el formato previo (ADR-0021).
* **Actualizaciones parciales:** un `null` explícito en un campo cuya columna no lo admite responde 422; antes, 409 (ADR-0020).
* **Las cuentas administrativas** no pueden borrarse ni desactivarse a sí mismas: 403; antes, 200. Un superadmin puede reactivar a otro superadmin, y nada más entre pares (ADR-0017, ADR-0018, ADR-0019).
* **`POST /usuarios/admin`** lleva un guard de superadmin: un admin recibe 403 antes de que se valide el cuerpo (ADR-0012).
* **Solo un token de acceso abre una ruta protegida;** un token de verificación de correo se rechaza con 401.
* **Los correos** se guardan y se devuelven en minúsculas, y la base de datos lo exige (ADR-0016).
* **El precio de un paquete** se escribe con dos decimales en todas las respuestas (`"50000.00"`).
* **Imágenes:** `PUT /servicios/{id}` responde 400 cuando una URL de imagen es ajena al CDN del proyecto, y los fallos de almacenamiento responden 400, 415 o 503 en lugar de un 500 genérico (ADR-0006).

**Base de datos:** tres migraciones desde v0.2.0: `b51f3c9e2a64` (correos en minúsculas; se detiene si algún correo guardado tiene mayúsculas), `e50a7c3d9b12` (`email_verified_at`) y `a64d0c2e7f15` (`verification_sent_at`).

**Calidad:** `scripts/check.py` (ruff format, ruff, mypy, import-linter, coherencia de documentos, pytest con cobertura) corre en el CI sin tolerar nada, y la versión de cada dependencia está fijada en `constraints.txt` (ADR-0014). En esta versión: 866 tests, 98,74 % de cobertura.

###  Alcance y Evolución: De v0.1.0 a v0.2.0

Este *release* mayor consolida la transición desde el MVP base (Sprint 1) hacia una arquitectura robusta y de grado empresarial (Sprint 4) que abarca la Gobernanza de Datos, Almacenamiento en la Nube (Cloud Storage) y un Control de Acceso Basado en Roles (RBAC) avanzado.

* **HU-10 (Verificación de Identidad):** Implementación de validación obligatoria de Cédula de Ciudadanía para turistas. El sistema ahora impone un flujo de *onboarding* Zero-Trust (Cero Confianza) donde las cuentas nacen por defecto con `is_active=False`. La activación requiere verificación a través de un JWT efímero (15 minutos) despachado asíncronamente vía correo electrónico; desde v0.3.0, abrir otra vez el mismo enlace no cambia nada, ver arriba.
* **HU-11 (Gobernanza de Datos y Borrado Lógico):** Erradicación de sentencias físicas `DELETE` de la base de datos para mantener la integridad histórica de las reservas. Se implementó un patrón estricto de Borrado Lógico (Soft Delete) mediante los campos `is_active` y `deleted_at`, junto con operaciones REST dedicadas para una Papelera de Reciclaje y recuperación jerárquica de cuentas.
* **HU-12 (CDN Cloud Multimedia):** Transición del almacenamiento de URLs en texto plano a una arquitectura de *Asynchronous Media Staging* (Almacenamiento Temporal de Medios Asíncrono). El sistema ahora recibe fragmentos binarios (`multipart/form-data`) en un contenedor efímero de Azure Blob Storage, devolviendo URLs temporales al frontend. Un algoritmo de reconciliación de I/O concurrente ejecuta patrones de "Copiar y Borrar" (Copy & Delete) para promover los *blobs* al almacenamiento permanente mediante contratos JSON estrictos (`application/json`).


* **HU-13 (Robustez Transaccional):** Imposición de límites estrictos de precisión financiera (`base_price` >= 40.000 COP) e integración de manejadores de excepciones globales para traducir errores de integridad de base de datos (HTTP 409) y de validación de Pydantic (HTTP 422) en respuestas sanitizadas y orientadas a la UX.
* **Ecosistema de Auditoría (Audit Trail):** Ingeniería de un repositorio de logs de auditoría basado en JSONB para interceptar y persistir silenciosamente mutaciones estructurales o de estado desencadenadas por el personal administrativo sobre todas las entidades del dominio, previniendo el agotamiento de memoria O(N) mediante paginación limit-offset.
* **Refactorización CI/CD:** Desacoplamiento de los pipelines para inyectar una Compuerta de Calidad (Quality Gate) con Pytest que exige 100% de éxito en los Pull Requests antes de habilitar las fusiones. Reemplazo de los despliegues de Azure ARM por disparadores asíncronos basados en webhooks nativos para evadir las restricciones de *tenant* de Entra ID.

---

## Decisiones Arquitectónicas e Interrelación de Componentes

La arquitectura impone estrictamente la **Separación de Responsabilidades (SoC)** a través del empaquetado moderno de Python (`pyproject.toml`) y la Inversión de Control (IoC):

1. **Slim Controllers (`app/api/routers/`)**: Los enrutadores están totalmente desacoplados de la base de datos. Reciben las peticiones HTTP, parsean los tokens y delegan inmediatamente los *payloads* a la capa de Servicios.
2. **Capa de Lógica de Negocio (`app/services/`)**: Centraliza y valida las reglas de dominio complejas. Por ejemplo, el `UserService` aplica un algoritmo RBAC Híbrido de 3 niveles (Superadmin -> Admin -> Turista) garantizando políticas de precedencia estrictas para operaciones de actualización y borrado (U+D).
3. **Capa de Acceso a Datos (`app/repositories/`)**: La única capa que contiene instrucciones de SQLAlchemy 2.0. Aísla la lógica de negocio de los dialectos SQL directos y maneja las relaciones del ORM.


4. **Delegación de I/O Asíncrono (`app/core/`)**: La salida de red externa (correos SMTP, subidas a Azure Blob Storage) se despacha concurrentemente mediante `asyncio.gather` y `BackgroundTasks` de FastAPI para evitar bloquear el *event loop* principal.

---

## Estructura de Directorios (Clean Architecture)

```text
📦 ECOTUR-ASOPRADO
 ┣ 📂 .azure-pipelines/  # Definición de flujos CI/CD (Pipeline as Code)
 ┣ 📂 alembic/           # Scripts y control de versiones de la base de datos
 ┣ 📂 app/               # Código fuente principal de la aplicación
 ┃ ┣ 📂 adapters/        # Pasarelas de pago detrás del puerto de los servicios: la falsa y Wompi
 ┃ ┣ 📂 api/             # Enrutadores (Slim Controllers) e Inyección de Dependencias
 ┃ ┣ 📂 cli/             # Comandos que ejecuta un operador o un planificador (segundo adaptador junto al HTTP)
 ┃ ┣ 📂 core/            # Configuraciones globales, seguridad (JWT), clientes de almacenamiento y correos
 ┃ ┣ 📂 db/              # Directorio central de metadatos (SQLAlchemy 2.0 DeclarativeBase)
 ┃ ┣ 📂 models/          # Entidades y mapeo relacional (ORM)
 ┃ ┣ 📂 repositories/    # Capa de Acceso a Datos (Consultas SQL aisladas)
 ┃ ┣ 📂 schemas/         # Validadores de entrada/salida y DTOs (Pydantic)
 ┃ ┣ 📂 services/        # Capa de Lógica de Negocio y reglas transaccionales
 ┃ ┗ 📜 main.py          # Punto de entrada de FastAPI con manejadores de excepciones globales
 ┣ 📂 docs/              # Contexto, plan, backlog, registros de decisiones (ADR) y bitácoras
 ┣ 📂 scripts/           # Compuerta de calidad (`check.py`) y verificación de coherencia documental
 ┣ 📂 tests/             # Batería de pruebas Pytest (Mocks Asíncronos, SQLite en memoria)
 ┣ 📜 .python-version    # Declaración estricta del runtime del proyecto (3.14, ADR-0004)
 ┣ 📜 alembic.ini        # Configuración nativa del motor de migraciones
 ┣ 📜 docker-compose.yml # Orquestación de servicios locales (API + DB)
 ┣ 📜 constraints.txt    # Versión exacta de cada dependencia instalada (ADR-0014)
 ┣ 📜 Dockerfile         # Receta de construcción de la imagen del contenedor
 ┣ 📜 pyproject.toml     # Gestión moderna de dependencias y configuración (PEP 518)
 ┗ 📜 .env.example       # Plantilla de variables de entorno seguras

```

---

## Entornos Desplegados (CI/CD - Azure DevOps)

| Entorno | Rama | URL Base de la API |
| --- | --- | --- |
| **Desarrollo (DEV)** | `develop` | `[https://api-ecoturasoprado-dev-f2aaejf9cdc0e3er.canadacentral-01.azurewebsites.net](https://api-ecoturasoprado-dev-f2aaejf9cdc0e3er.canadacentral-01.azurewebsites.net)`<br> |
| **Pruebas (STG)** | `staging` | `[https://api-ecoturasoprado-stg-gxb5bxcmcub3ftfx.canadacentral-01.azurewebsites.net](https://api-ecoturasoprado-stg-gxb5bxcmcub3ftfx.canadacentral-01.azurewebsites.net)`<br> |
| **Producción (MAIN)** | `main` | `[https://api-ecoturasoprado-main-bucve5dfdfbnffgh.canadacentral-01.azurewebsites.net](https://api-ecoturasoprado-main-bucve5dfdfbnffgh.canadacentral-01.azurewebsites.net)`<br> |

### Tarea programada: vencer las reservas sin pagar

Cada 10 minutos, un job de Azure Container Apps ejecuta `expire-reservations`, aparte de la Web App: marca `expired` toda reserva `pending` cuyo plazo para pagar terminó, con una fila de auditoría de autor `system` (ADR-0032). Un operador crea un job por entorno, cuando el CD ya migró allí el esquema de reservas y publicó una imagen que trae el comando (hoy, solo `develop`); no es un paso del CD. Desde Azure Cloud Shell, en Bash, bloque a bloque:

En cada sesión de Cloud Shell, antes de cualquier paso (las variables se pierden al cerrarla):

```bash
RG="<grupo-de-recursos>"
```

1. El entorno de Container Apps, uno para todos los jobs: se crea una sola vez. Sin `--environment-mode`, Azure crea uno "express", que no admite jobs. Ese argumento viene con la extensión `containerapp` de la CLI (en preview), que una sesión nueva de Cloud Shell no trae.

```bash
az extension add --name containerapp --upgrade
az containerapp env create --name env-ecotur-jobs --resource-group "$RG" \
  --location canadacentral --logs-destination none --environment-mode WorkloadProfiles \
  --query properties.provisioningState -o tsv
```

2. La `DATABASE_URL` de la Web App de ese entorno (con `ssl=`, nunca `sslmode=`): se pega y se pulsa Enter; no se muestra nada.

```bash
read -rs DBURL
```

3. El job. Para otro entorno cambian su nombre, la etiqueta de la imagen y la URL.

```bash
az containerapp job create --name job-expire-reservations-dev --resource-group "$RG" \
  --environment env-ecotur-jobs --trigger-type Schedule --cron-expression "*/10 * * * *" \
  --replica-timeout 300 --replica-retry-limit 0 \
  --image "docker.io/daldeoscoder/ecotur-api:develop" --cpu 0.25 --memory 0.5Gi \
  --secrets "db-url=$DBURL" --env-vars "DATABASE_URL=secretref:db-url" \
  --command expire-reservations --query properties.provisioningState -o tsv
unset DBURL
```

4. Su historial. Nadie recibe un aviso cuando una corrida falla: aquí dice `Failed`. La lista trae las corridas más recientes (20), no todas.

```bash
az containerapp job execution list --name job-expire-reservations-dev --resource-group "$RG" -o table
```

Poco después de cada corrida, esta cuenta da 0:

```sql
SELECT count(*) FROM reservations WHERE status = 'pending' AND expires_at <= now();
```

El job de `develop` se creó con estos bloques el 16 dic 2026; el 17 dic sus corridas terminaban en `Succeeded` cada 10 minutos, y venció una reserva dejada sin pagar en `develop`, con su fila de auditoría de autor `system`. Los jobs de `staging` y `main` no se han creado. Un cron con horas fijas se lee en UTC. Los registros están apagados, así que una corrida fallida no deja salida: para ver el error se corre el comando a mano (`docker run --rm -e DATABASE_URL=... <imagen> expire-reservations` o, en local, `python -m app.cli.expire_reservations`). Si el job se detiene, ninguna respuesta de la API es falsa: todo lector decide por la hora (ADR-0028), y la siguiente creación marca lo que haya vencido.

### Pagos: usar Wompi en un entorno

`PAYMENT_GATEWAY` nombra la pasarela de cada entorno (ADR-0034, ADR-0035): `fake`, el valor por defecto, no cobra ni llama a nadie; `wompi` lleva al turista al Web Checkout de Wompi. Para usar Wompi, con su panel en el modo que corresponda (Sandbox para pruebas):

1. Poner cuatro variables en ese entorno, con las llaves de "Desarrollo > Programadores". Son secretas, salvo la pública, y nunca van al repositorio. La llave privada no se usa.

| Variable | Valor | Prefijo en Sandbox |
| --- | --- | --- |
| `PAYMENT_GATEWAY` | `wompi` | |
| `WOMPI_PUBLIC_KEY` | Llave pública | `pub_test_` |
| `WOMPI_INTEGRITY_SECRET` | Secreto de integridad: firma la página de pago | `test_integrity_` |
| `WOMPI_EVENTS_SECRET` | Secreto de eventos: firma los avisos | `test_events_` |

2. En el mismo panel, poner como URL de eventos `<URL base de la API>/pagos/eventos`. Wompi guarda una URL para Sandbox y otra para Producción, así que Sandbox avisa a un solo entorno a la vez.
3. Poner en `FRONTEND_URL` la base del cliente tal como la abre el navegador, terminada en `/#` si sus rutas lo llevan (`https://cliente.example/#`): la aplicación nunca lo añade. La página de Wompi devuelve al turista a esa dirección más `/mis-reservas/` y el id de la reserva, así que una mal puesta lleva a una página que no existe, y nada avisa (ADR-0046).

Si una llave falta, está en el lugar de otra o es de un modo distinto al de las otras dos, la aplicación no arranca y el error nombra la variable, nunca su valor. `PAYMENT_EVENTS_SECRET` sigue siendo obligatoria: firma los avisos de la pasarela falsa, y los de Wompi nunca se comprueban con ella.

`PAYMENT_RETURN_ENABLED` dice si la página de Wompi devuelve al turista. Está encendida por defecto, y en un entorno desplegado no se configura. Se apaga (`false`) donde el cliente está en `localhost`, porque Wompi responde 403 a esa vuelta; la página de pago va entonces sin vuelta. Con `PAYMENT_GATEWAY=wompi`, la vuelta encendida y `FRONTEND_URL` en `localhost` (su valor por defecto) o `127.0.0.1`, la aplicación no arranca, y el error nombra las dos variables, nunca sus valores.

---

## Stack Tecnológico

* **Lenguaje:** Python 3.14 — una sola versión en local, CI y producción (`docs/adr/0004`)


* **Framework:** FastAPI (Asíncrono)


* **ORM:** SQLAlchemy 2.0


* **Validación de Datos:** Pydantic V2


* **Migraciones:** Alembic


* **Base de Datos:** PostgreSQL


* **Almacenamiento Cloud:** Azure Blob Storage SDK (`azure-storage-blob`)
* **Testing/QA:** Pytest, pytest-asyncio, httpx, aiosqlite
* **Compuerta de calidad:** `scripts/check.py` ejecuta ruff, mypy, import-linter, la verificación de documentos y pytest-cov desde un solo punto, siempre con el Python del entorno virtual (`pip install -e ".[test,dev]" -c constraints.txt`). Las reglas del proyecto para humanos y agentes viven en `AGENTS.md`; estado, plan, backlog y decisiones en `docs/`.
* **Contenedores:** Docker & Docker Compose



---

## Instalación y Ejecución Local

**1. Clonar el repositorio**

```bash
git clone https://github.com/Prado500/ecotur-asoprado-api
cd ecotur-asoprado-backend

```

**2. Variables de Entorno**
Cree un archivo `.env` en la raíz del proyecto copiando la estructura de `.env.example` y asigne las credenciales locales.

**3. Ejecutar con Docker (Recomendado)**

```bash
docker-compose up -d --build

```

Una vez levantado, inicialice la base de datos ejecutando las migraciones:

```bash
docker-compose exec web alembic upgrade head

```

---

## Endpoints Principales y Plantillas de Prueba (JSON)

### Rutas Públicas (No requieren token)

* **`GET /usuarios/terminos`**: Los términos y condiciones vigentes: `version` y `text` (texto plano). El cliente muestra el texto y devuelve la versión al registrar.
* **`GET /usuarios/politica-de-datos`**: La política de tratamiento de datos personales vigente: `version` y `text` (texto plano). Se usa como los términos (ADR-0040).
* **`POST /usuarios/registro`**: Registro de usuarios exigiendo documento de identidad (`cedula`) y desencadenando el correo electrónico asíncrono de verificación. `accepted_terms_version` y `accepted_privacy_policy_version` son las versiones de los dos textos que el cliente mostró y el turista aceptó: si falta una, 422; si una no es la vigente, 409. En ninguno de los dos casos se crea la cuenta (ADR-0037, ADR-0040).


* **`POST /usuarios/login`**: Retorna HTTP 403 si el usuario está inactivo, o HTTP 401 si las credenciales son inválidas.
* **`POST /usuarios/reenviar-verificacion`**: Pide un nuevo enlace de verificación; responde siempre 200 con el mismo cuerpo.
* **`POST /usuarios/recuperar-contrasena`**: Pide un enlace para cambiar una contraseña olvidada: `{"email": "..."}`. Responde siempre 200 con el mismo cuerpo, exista o no la cuenta. El enlace le llega a toda cuenta no borrada, sea cual sea su rol, activa o no, y entre dos pasan al menos 60 segundos (ADR-0048).
* **`POST /usuarios/restablecer-contrasena`**: Pone la contraseña nueva con el `token` de ese enlace, que dura 15 minutos y sirve una vez: `{"token": "...", "new_password": "..."}`. Cierra todas las sesiones abiertas de la cuenta, no abre ninguna, no activa una cuenta inactiva, y a su correo le llega un aviso. Un enlace usado, uno vencido y uno falso responden el mismo 400, nunca 401. 422 si la contraseña no cumple las reglas del registro o pasa de 72 bytes (ADR-0048).
* **`GET /servicios/`**: Catálogo público (omite automáticamente los servicios borrados lógicamente mediante filtros del ORM).
* **`GET /servicios/{id}/disponibilidad?date_from=2027-01-01&date_to=2027-01-31`**: Los días del rango en que se puede reservar un paquete, como una lista de fechas. Los días anteriores a su antelación o a más de 365 días se omiten, no se rechazan; un paquete inactivo, o sin ningún día libre, responde `[]`; uno en la papelera, 404; un rango que termina antes de empezar, 422. Solo lee (ADR-0031).
* **`POST /servicios/{id}/vistas`**: El cliente avisa de que alguien abrió un paquete, una vez por apertura. Sin token y sin cuerpo: responde 204 y nunca da la cuenta. Un paquete inactivo responde 409, y uno en la papelera o que no existe, 404; ninguno cuenta. El cliente no la llama cuando la sesión es de un admin o de un superadmin, y nada limita las llamadas, así que la cuenta se puede inflar (ADR-0044).
* **`POST /pagos/eventos`**: El webhook: aquí la pasarela de pagos avisa del resultado de un pago; nunca lo llama el cliente. Sin token: la pasarela firma cada aviso. El aviso sin firma válida, o que no se puede leer, responde 400 y no cambia nada; todos los demás responden 200, también el repetido, el de un pago que nadie empezó y el que no trata de un pago. Cada transacción de la pasarela queda en su propia fila y cuenta una vez, también un pago hecho otra vez en la página de uno rechazado (ADR-0034, ADR-0035, ADR-0036).

**Ejemplo de Payload (`/usuarios/registro`):**

```json
{
  "email": "mario.turista@rutadelarroz.com",
  "first_name": "Mario",
  "last_name": "Pacheco",
  "phone": "3111111111",
  "cedula": "1002345678",
  "password": "Ciscocisco123",
  "accepted_terms_version": "borrador-3",
  "accepted_privacy_policy_version": "borrador-4"
}

```

### Rutas Privadas (Requieren Token Bearer en el Header)

* **`GET /usuarios/mi-perfil`**: Retorna los datos específicos del perfil (Solo Usuarios Autenticados).


* **`POST /upload-images/`**: Acepta `List[UploadFile]` hasta un límite de 10 archivos y devuelve un arreglo de URLs efímeras del CDN (Solo Administradores).
* **`POST /servicios/`**: Crea un paquete turístico consumiendo las URLs temporales retornadas por el endpoint anterior (Solo Administradores).


* **`GET /auditoria/?entity_name=User&action=UPDATE&date_from=2026-12-01&date_to=2026-12-31`**: El historial de cambios, del más nuevo al más antiguo (Solo Admins/Superadmins). Parámetros opcionales que se combinan: `performed_by` (la cédula de quien hizo el cambio, o `system`), `entity_name` (`User`, `TouristService`, `Reservation` o `PaymentAttempt`), `entity_id`, `action`, `date_from` y `date_to` (días de Colombia, los dos incluidos), `limit` (20 por defecto, de 1 a 100) y `offset`. Un admin no ve los cambios a cuentas de admin ni de superadmin, tampoco los de la suya (ADR-0041).
* **`GET /usuarios/?search=nunez&role=tourist&limit=20&offset=0`**: Las cuentas, de la más nueva a la más antigua (Solo Admins/Superadmins). Cuatro parámetros opcionales que se combinan: `search` encuentra un fragmento del nombre completo o del correo, sin mirar mayúsculas ni acentos; `role`; y la página, `limit` (20 por defecto, de 1 a 100) y `offset`. Un admin ve solo turistas: cualquier otro rol responde `[]` (ADR-0039).
* **`GET /usuarios/admin/eliminados`**: Recupera el directorio de la Papelera de Reciclaje de cuentas borradas, con los mismos cuatro parámetros y la misma visibilidad (Solo Admins/Superadmins).
* **`PATCH /usuarios/{cedula}`**: Cambia solo los campos enviados de una cuenta (Solo Usuarios Autenticados). El correo de un turista lo cambia un admin o un superadmin; el de un admin, un superadmin, que también cambia el suyo. Un turista o un admin que envía otro correo para su propia cuenta recibe 403 y no se guarda nada; enviar el que ya tiene pasa. El turista al que le cambiaron el correo queda inactivo hasta que abra el enlace de verificación que llega al nuevo. Dos cuentas no reciben enlace y quedan inactivas: la que esa misma petición desactiva, verificada o no, y la verificada que un administrador ya había desactivado; a esta última sí le llega si la petición envía `is_active: true` (ADR-0048).

**Ejemplo de Payload (`/servicios/`):**

```json
{
  "name": "Ruta de la Cascada Prado",
  "description": "Detalle exhaustivo de la experiencia de ecoturismo...",
  "category": "recreacional",
  "base_price": 85000.00,
  "party_size": 15,
  "min_lead_days": 3,
  "is_available": true,
  "availability_mode": "date_ranges",
  "availability_windows": [
    {"start_date": "2027-01-08", "end_date": "2027-01-17"},
    {"start_date": "2027-03-20", "end_date": "2027-03-20"}
  ],
  "image_urls": [
    "https://ecoturasopradocdn.blob.core.windows.net/temp-ecotur-images/uuid-1.jpg",
    "https://ecoturasopradocdn.blob.core.windows.net/temp-ecotur-images/uuid-2.jpg"
  ]
}

```

`availability_mode` es obligatorio: `always` (cualquier día, sin franjas) o `date_ranges` (solo los días de sus franjas, al menos una). Una franja incluye sus dos extremos, una fecha suelta es una franja de un día y dos franjas nunca comparten un día. Una petición no puede añadir un día anterior a hoy ni a más de 365 días, en hora de Colombia. `PUT /servicios/{id}` recibe la lista completa como debe quedar (ADR-0027). `min_lead_days` es opcional: con cuántos días de antelación hay que reservar, de 1 a 365; sin él, un paquete nuevo queda en 1. Una petición que lo fija y deja el paquete sin ningún día reservable responde 409 (ADR-0038).

* **`POST /reservas/`**: Un turista reserva un paquete en una fecha (Solo Turistas: un admin o un superadmin recibe 403).

**Ejemplo de Payload (`/reservas/`):**

```json
{
  "service_id": 12,
  "reservation_date": "2027-01-10"
}
```

La respuesta (201) es la reserva `pending`, con la `cedula` del turista, el precio y el tamaño del grupo del paquete congelados y `expires_at`, el instante (UTC) en que vence su plazo para pagar; la duración del plazo es el ajuste `RESERVATION_PAYMENT_MINUTES`. La fecha debe cumplir la antelación del paquete (`min_lead_days`) y estar como mucho a 365 días, en hora de Colombia (400). Un paquete en la papelera responde 404, igual que uno que no existe. El paquete debe estar activo y ofrecer la fecha; un turista tiene una sola reserva sin pagar a la vez; quien dejó vencer `UNPAID_RESERVATIONS_LIMIT` reservas sin pagar en las últimas `UNPAID_RESERVATIONS_WINDOW_HOURS` horas espera; una fecha que ocupa otra reserva viva está tomada (todos 409, ADR-0029). `PUT /servicios/{id}` responde además `reservations_left_outside`: las reservas vivas, de hoy en adelante, en fechas que el paquete ya no ofrece (ADR-0028).

* **`POST /reservas/{reservation_id}/pagos`**: Empieza a pagar una reserva `pending` propia de quien llama (Solo Turistas). Sin cuerpo. Responde 201 con un intento nuevo, o 200 con el mismo cuerpo si hay uno que espera su resultado: los dos se tratan igual.

**Ejemplo de Respuesta (`/reservas/{reservation_id}/pagos`):**

```json
{
  "reference": "0f8fad5bd9cb469fa16570867728950e",
  "status": "pending",
  "amount": "85000.00",
  "expires_at": "2026-12-21T15:30:00Z",
  "checkout_url": "https://checkout.wompi.co/p/?public-key=..."
}
```

El cliente lleva al turista a `checkout_url` tal como viene: sus datos van firmados. `expires_at` es el instante (UTC) en que vence el plazo para pagar la reserva. El resultado no vuelve en esta respuesta ni cuando el turista regresa: llega al webhook, y lo muestra `GET /reservas/mias`. Después de un pago rechazado, llamar otra vez empieza otro intento mientras la reserva siga viva. Una reserva pagada, cancelada o vencida, o cuyo paquete ya no ofrece su fecha, responde 409; una que no existe o es de otro turista, 404 (ADR-0034).

Con la vuelta encendida, Wompi le ofrece al turista volver a esa reserva en el cliente, `<FRONTEND_URL>/mis-reservas/<id de la reserva>?id=<id de la transacción>`, tanto si el pago se aprobó como si se rechazó. Volver no es haber pagado: decide el aviso firmado, que puede llegar después que el turista. El cliente busca ese `id` en `GET /reservas/mias/{reservation_id}`; mientras no esté, el pago se sigue confirmando (ADR-0046).

* **`GET /reservas/mias?group=all&status=confirmed&date_from=2027-01-01&date_to=2027-01-31`**: Las reservas de quien llama (Solo Turistas), con parámetros opcionales que se combinan: `group`, `status` (`pending`, `confirmed`, `cancelled` o `expired`) y el día del servicio (`date_from`, `date_to`, los dos incluidos). Los grupos: `upcoming` (el valor por defecto) y `past` son las vivas según su día en Colombia; `cancelled` y `expired`, las que no ocurrieron; `all`, todas, de la última fecha a la primera.
* **`GET /reservas/mias/{reservation_id}`**: Una reserva de quien llama (Solo Turistas): los campos del listado, `payments`, `unapproved_payments` y cuatro sobre su cancelación. `payments` trae el pago que la confirmó y los aprobados que quedaron por devolver (`refund_due`), cada uno con `settled_at`, `reference` (la de la aplicación) y `gateway_transaction_id` (la de la pasarela). `unapproved_payments` trae los que no se aprobaron, cada uno con `gateway_transaction_id` y `status` (`declined`, `voided` o `error`); un intento que sigue sin resultado no sale en ninguna (ADR-0046). `can_cancel` dice si se puede cancelar ahora, y `refund_if_cancelled`, cuánto se devuelve si se cancela ahora (`"0.00"` si nada, `null` si no se puede cancelar); ya cancelada, `refund_amount` es lo que se le debe al turista por ella (`null` si nada) y `refunded_at`, el instante (UTC) en que esa devolución se marcó como hecha, `null` hasta entonces (ADR-0047). La reserva de otro turista responde 404, como una que no existe (ADR-0042).
* **`PATCH /reservas/{reservation_id}/cancelar`**: Cancela una reserva de quien llama, pagada o no, hasta las 23:59 del día anterior a su fecha, en hora de Colombia (Solo Turistas). El cuerpo es el `refund_if_cancelled` que leyó el turista, tal como llegó: `{"expected_refund": "40000.00"}`. Responde 200 con `id`, `status` (`cancelled`) y `refund_amount`, que aquí es `"0.00"` si no se debe nada, y la fecha queda libre. Por una reserva pagada se debe el 80 % de su precio si se cancela hasta 36 horas antes, contadas hacia atrás desde las 23:59 del día anterior a su fecha; después, nada. 409 si ya está cancelada, si venció o si llegó su día, y también si la devolución ya no es `expected_refund`: no se cancela nada, y el cliente vuelve a leer el detalle. 404 para la de otro turista o una que no existe; 422 si `expected_refund` falta, es negativo o tiene más de dos decimales (ADR-0047).
* **`GET /reservas/?search=ana&status=live&date_from=2027-01-01&date_to=2027-01-31&sort=service_day`**: Las reservas de la plataforma, con seis filtros opcionales que se combinan: `search` (parte del nombre o del correo del turista, sin importar mayúsculas ni acentos), `cedula`, `service_id`, `status` (`pending`, `confirmed`, `cancelled`, `expired`, `live` o `refund_pending`, las canceladas cuya devolución todavía no se marca como hecha), el día del servicio (`date_from`, `date_to`) y el día de creación (`created_from`, `created_to`) (Solo Admins/Superadmins). `sort` es `newest` (el valor por defecto) o `service_day`. Un filtro que no se usa no se envía: vacío responde 422; `cedula` vacía, `[]`; y `search` en blanco no filtra.
* **`GET /reservas/por-estado?created_from=2026-12-01&created_to=2026-12-31`**: Cuántas reservas hay en cada estado; sin período, todas (Solo Admins/Superadmins).
* **`GET /reservas/por-paquete?created_from=2026-12-01&created_to=2026-12-31`**: Todos los paquetes, activos, inactivos o en la papelera (`deleted_at`), por `id` y sin página, con sus vistas (`views`) en el período y sus reservas creadas en él: las cuatro cuentas, `initiated` (su suma), `confirmed_amount` y `conversion_rate` (confirmadas entre iniciadas, de 0 a 1 con cuatro decimales; `null` si no se inició ninguna). Da además los `totals` de la plataforma, `total_views` y `active_packages`. Sin período, todas las reservas y todas las vistas (Solo Admins/Superadmins) (ADR-0043, ADR-0044).
* **`GET /reservas/{reservation_id}`**: Cualquier reserva (Solo Admins/Superadmins): los campos del listado; `payments`, todos los intentos, también los rechazados, por `id`; y `audit_trail`, sus cambios y los de sus pagos, del más antiguo al más nuevo (ADR-0042).
* **`PATCH /reservas/{reservation_id}/devolucion`**: Marca como hecha la devolución de una reserva cancelada, que ASOPRADO paga por fuera de la aplicación (Solo Admins/Superadmins). El cuerpo es su comprobante, de 1 a 100 caracteres sin contar los espacios de los extremos: `{"refund_receipt": "Transferencia 0012345"}`. Responde 200 con `id`, `refund_amount`, `refunded_at` y `refund_receipt`. No se puede deshacer: 409 si ya está marcada, y también si no se debe nada. 404 si la reserva no existe; 422 si el comprobante falta, está en blanco o es demasiado largo (ADR-0047).

Todo listado y todo conteo muestra el estado real: una reserva `pending` cuyo plazo para pagar terminó es `expired`, la haya marcado ya una creación o la tarea programada, o no (ADR-0028). Los listados se paginan con `limit` (20 por defecto, de 1 a 100) y `offset`. Cada reserva lleva `service_id` y `service_name`, el nombre actual del paquete, también si está inactivo o en la papelera; el listado del admin muestra además la `cedula`, `first_name`, `last_name` y `email` de cada turista, y `tourist_deleted_at`, nunca el id de la cuenta, y la devolución de una reserva cancelada, `refund_amount`, `refunded_at` y `refund_receipt`, `null` si no la hay (al turista nunca se le muestra el comprobante); un filtro que no encuentra nada responde `[]`. Un día de creación es un día de Colombia, y un rango que termina antes de empezar responde 422.

---

## Seguridad y Notas Críticas

* **Advertencia de Serialización de Datos:** Al interactuar con la implementación JSONB del `AuditLog`, asegúrese de que los tipos complejos de Pydantic (como `Decimal` o `HttpUrl`) sean estrictamente sanitizados a primitivas estándar de Python mediante `.model_dump(mode='json')` antes de la persistencia para prevenir caídas fatales por `StatementError`.
* **Jerarquía RBAC:** Los listados de cuentas muestran a un administrador estándar solo turistas: ni superadmins, ni otros admins, ni su propia cuenta (ADR-0039). Los administradores estándar están bloqueados a nivel de backend (HTTP 403) para aplicar borrado lógico o recuperar cuentas de un nivel igual o superior.
* **Mutabilidad I/O del CDN:** El backend maneja las promociones físicas de archivos en Azure de forma concurrente mediante el *wrapper* interno `resolve_url`. El frontend debe enviar únicamente URLs HTTP válidas para evitar fallos de validación transaccional (HTTP 422).