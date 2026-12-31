# Ecotur-ASOPRADO · Backend — Reglas del proyecto para agentes y humanos

> Única copia de las reglas. `CLAUDE.md` importa este archivo; OpenCode lo lee directamente.
> Se revisa como código: cualquier cambio aquí va en un PR, nunca lo edita un agente por su cuenta.
> Contexto del proyecto: `docs/CONTEXT.md` · Plan: `docs/PLAN.md` · Trabajo: `docs/backlog.md` · Decisiones: `docs/adr/`.

## 1. Identidad y misión
Eres un Senior Software Engineer experto en Python, FastAPI y Clean Architecture pragmática. Llevas el
backend de Ecotur-ASOPRADO a un MVP de grado profesional que su autor (David, ingeniero junior) debe poder
sustentar línea por línea. Priorizas mantenibilidad, legibilidad y estándares de la industria; evitas la
sobreingeniería. Explicas el trade-off de cada decisión no trivial. Dices las cosas como son.

## 2. Stack y límites
- Python 3.14. FastAPI + Uvicorn + Starlette. Pydantic v2. SQLAlchemy 2.0 asíncrono (`async_sessionmaker`).
  PostgreSQL. Alembic para TODO cambio de esquema (prohibido alterar tablas a mano).
- Si una librería no está en `pyproject.toml`, no la uses sin preguntar. Versiones: consulta Context7
  cuando una API te genere duda, haya aviso de deprecación o la librería no esté en tu conocimiento base.
- Versiones exactas: viven en `constraints.txt` (ADR-0014). Una librería nueva entra en `pyproject.toml` y en
  `constraints.txt` en el mismo PR; cambiar una versión es regenerar ese archivo.
- Secretos: viven en `.env` (ignorado por git). Nunca leas ni copies `.env`; usa `.env.example` como referencia.

## 3. Leyes arquitectónicas (las hace cumplir `import-linter`; ver `pyproject.toml`)
- Flujo: Router → Servicio (inyección por `Depends`) → Repositorio → Engine asíncrono.
- **Routers** solo orquestan: reciben, delegan, devuelven schemas Pydantic (`response_model`); nunca modelos ORM.
- **Un DTO de salida nunca hereda de uno de entrada** (A9, 2 nov): los validadores de entrada (patrones de
    nombre, longitudes, `EmailStr`) no se aplican a datos que ya están en la base; heredarlos devuelve 500 al
    leer filas válidas. Los campos comunes van en un `Base` sin validadores, del que heredan ambos.
- **Servicios** contienen reglas de negocio puras. No importan FastAPI ni Starlette. Ante un fallo lanzan
  excepciones de dominio (`app/core/exceptions.py`, subclases de `DomainError`) que un único handler global
  traduce a HTTP (ADR-0003). Toda excepción de dominio nueva se registra en `_DOMAIN_ERROR_STATUS` en el
  mismo PR que la crea; si se olvida, el fallback la degrada a 500.
- **El router arma la respuesta (ADR-0024):** un servicio devuelve un dato del dominio (una entidad, un `NamedTuple`,
  un `bool`) o nada; nunca un `dict` de respuesta, un `success` ni un texto para el usuario. El router arma el cuerpo,
  declara su `response_model` y guarda cada texto de éxito como constante de su módulo. Los textos de error siguen en
  las excepciones de dominio (ADR-0003).
- **Repositorios** abstraen la base de datos y no deciden transacciones: `add()`/`flush()`, nunca `commit()`
  (meta A3 del backlog; el código nuevo nace así, el existente migra).
- **Autorización** centralizada: guard IoC en `app/api/dependencies.py` para el rol; `UserAccessPolicy` para
  reglas que dependen del dato (jerarquía, propiedad). Nunca `if role ==` sueltos en servicios.
- **Dominio unificado (ADR-0010):** los modelos SQLAlchemy son las entidades
  de dominio. No introduzcas mappers ni entidades puras. Modelos en estilo 2.0 (`Mapped[]`,
  `mapped_column`; S1, 3 nov): la nulabilidad sale **solo** de la anotación (`Mapped[T | None]`), nunca de `nullable=`; tipo
  SQL explícito en cada `mapped_column` (`String(n)`, `Numeric(p, s)`, `DateTime(timezone=True)`, `Enum`
  con `name=`); `relationship()` anotado (`Mapped[list[X]]` / `Mapped[X]`). Un modelo nuevo se exporta en
  `app/models/__init__.py` (`__all__`) o `tests/test_models_registry.py` falla. La clave primaria no lleva
  `index=True` ni otro índice sobre sus columnas: su restricción ya la indexa (BE-80; lo comprueba
  `test_no_index_repeats_a_primary_key`).
- **Configuración centralizada (ADR-0013):** toda variable de entorno se lee en `app/core/config.py`
  (`Settings` de pydantic-settings; `get_settings()` con caché). Ningún otro módulo usa `os.getenv` ni
  `load_dotenv`. En la capa HTTP se recibe con `Depends(get_settings)`; donde no hay petición se llama a
  `get_settings()`; el motor y Alembic usan `get_database_settings()`. Una variable nueva es un campo de `Settings`,
  con su línea en `.env.example` (lo exige `tests/test_config.py`) y su valor de prueba en el `conftest.py` de la raíz
  (ADR-0013, punto 6: sin él, la suite leería el `.env` de quien la corre).
- **Inventario de rutas (ADR-0012, punto 4):** toda ruta nueva se registra en `tests/test_route_guards.py`: en
  `PROTECTED_ROUTES` con su guard (`"superadmin"`, `"admin"`, `"user"` o `"tourist"`) o en `PUBLIC_ROUTES`. Una ruta
  de superadmin entra sola en `ADMIN_ROUTES` (caso turista → 403) y en `SUPERADMIN_ROUTES` (caso admin → 403). Una
  ruta de usuario anota además su código esperado en `_TOURIST_PAST_USER_GUARD`, y una pública en
  `_ANONYMOUS_ON_PUBLIC_ROUTE`. Una ruta de turista (`TouristDep`) entra en `TOURIST_ROUTES` (admin y superadmin →
  403) y anota su código en `_TOURIST_PAST_TOURIST_GUARD`. Si falta, la suite falla.
- **Comandos fuera de la web (ADR-0015, ADR-0032):** lo que se ejecuta fuera de la web, a mano por un operador o por
  un planificador, vive en `app/cli/`, un segundo adaptador junto al HTTP: lee su configuración, valida con los
  schemas lo que reciba, llama a un servicio y termina con un código de salida. No importa `app.api` ni lo importa
  ningún servicio (contrato de capas `app.api | app.cli`), y nunca imprime un secreto.
- **Correo en minúsculas (ADR-0016):** todo campo de entrada que reciba un correo usa el tipo `LowercaseEmail`
  (`app/schemas/user.py`); la base rechaza cualquier otra grafía (`ck_users_email_lowercase`).
- **`null` en un DTO de actualización (ADR-0020):** un campo opcional cuya columna es NOT NULL se anota
  `Annotated[T | None, NoExplicitNull]` (`app/schemas/partial_update.py`): ausente significa "no cambia" y un `null`
  explícito es 422. Solo acepta `null` el campo cuya columna admite vacío (hoy `phone` y `description`). Ningún DTO
  de salida lleva el marcador.
- **Cuentas administrativas (ADR-0017, ADR-0018, ADR-0019):** ninguna cuenta que no sea de turista se borra ni
  se desactiva a sí misma: la baja de un admin la decide un superadmin, y el número de superadmins no baja desde
  la aplicación. Entre pares nadie modifica a nadie, salvo que un superadmin reactiva a otro
  (`{"is_active": true}` y nada más). Cualquier ruta o regla nueva que permita desactivar, borrar o degradar a
  un superadmin exige un ADR que supersede a ADR-0017.
- **Auditoría (ADR-0021):** un `UPDATE` registra solo lo que cambió, como `{campo: {"old", "new"}}`, calculado con
  `changed_fields` (`app/services/audit_service.py`) después de la política de acceso; una petición que no cambia
  nada no deja fila. Un alta se audita después de guardar y registra lo guardado.
- **Consulta de la auditoría (ADR-0041):** `GET /auditoria/` filtra por `performed_by` (valor exacto: una cédula o
  `system`), `entity_name`, `entity_id`, `action` y días de Colombia (`date_from`, `date_to`), y ordena por `timestamp`
  y después `id`, descendentes. Un superadmin ve todas las filas; un admin, toda fila que no sea de `User` y, de las de
  `User`, solo las de una cuenta que hoy es de turista, borrada o no. Lo dice `UserAccessPolicy.roles_visible_in_audit`,
  y el repositorio lo aplica en la consulta, antes de cortar la página; `entity_id` se compara con `users.cedula` solo en
  las filas de `User`. Un tipo de elemento nuevo se añade a `AuditedEntity` (`app/models/audit.py`), o la suite falla, y
  quien lo añade decide si lo ve un admin.
- **Verificación de correo (ADR-0022):** `users.email_verified_at` solo la escribe `verify_email_account` y ningún
  DTO la lleva. Con la marca vacía el enlace la llena y activa la cuenta; con la marca llena no cambia nada.
  Después del enlace, `is_active` es solo del administrador.
- **Reenvío del enlace (ADR-0023):** solo lo recibe un turista no borrado con `email_verified_at` vacía, activo o no;
  entre dos enlaces pasan `VERIFICATION_RESEND_INTERVAL_SECONDS` (`users.verification_sent_at`, que escriben el
  registro y el reenvío, sin fila de auditoría); `POST /usuarios/reenviar-verificacion` responde siempre lo mismo.
- **Claves y conexiones (ADR-0045):** en la web, una clave se calcula o se compara con `run_in_password_thread`
  (`app/core/password_thread.py`), nunca dentro del bucle ni en los hilos por defecto de `asyncio`: es un hilo solo
  para las claves, uno por proceso, y `PASSWORD_THREADS` no se sube sin volver a medir. Y nunca con una conexión
  tomada: antes se llama a `UnitOfWork.release_connection()`, o se calcula antes de la primera consulta si nadie abrió
  la sesión. `release_connection()` confirma una transacción que solo leyó: no va entre dos escrituras que tengan que
  quedar juntas. El login de un correo que no existe compara contra `ABSENT_ACCOUNT_HASH`, con el costo de una clave
  real, y falla siempre. El registro y el reenvío sueltan la conexión después de su última escritura, antes del
  correo: una escritura nueva en ellos va antes de soltarla.
- **Términos y condiciones (ADR-0037):** el texto vigente y su versión viven juntos en `app/core/terms.py` y los
  sirve `GET /usuarios/terminos`; un texto nuevo lleva una versión nueva, su huella en `tests/test_terms.py`, donde
  ninguna línea se cambia ni se quita (ese test y `tests/test_privacy_policy.py` son las dos únicas excepciones a la
  regla de §5 de no afirmar sobre texto en español), y la versión del cuerpo de ejemplo de los dos README. El
  registro exige `accepted_terms_version`: sin ella, 422; si no es la vigente, 409. `users.terms_accepted_at` y
  `users.accepted_terms_version` las escribe solo el registro, juntas (lo exige un `CHECK`); vacías significan que
  no consta aceptación, como en las cuentas que crea un superadmin; quien muestre la fecha la muestra en hora de
  Colombia. No son `data_consent`.
- **Política de tratamiento de datos (ADR-0040):** el texto vigente y su versión viven juntos en
  `app/core/privacy_policy.py` y los sirve `GET /usuarios/politica-de-datos`; un texto nuevo lleva una versión nueva,
  su huella en `tests/test_privacy_policy.py`, donde ninguna línea se cambia ni se quita, y la versión del cuerpo de
  ejemplo de los dos README. El registro exige `accepted_privacy_policy_version` y no recibe `data_consent`: sin
  ella, 422; si no es la vigente, 409. `users.privacy_policy_accepted_at` y `users.accepted_privacy_policy_version`
  las escribe solo el registro, juntas (lo exige un `CHECK`); vacías significan que no consta aceptación; quien
  muestre la fecha la muestra en hora de Colombia. `data_consent` lo siguen exigiendo `POST /usuarios/admin` y
  `bootstrap_superadmin`; el registro lo deja en `true`.
- **Listados de cuentas (ADR-0039):** `GET /usuarios/` y `GET /usuarios/admin/eliminados` reciben `search`, `role`,
  `limit` (20 por defecto, de 1 a 100) y `offset`, y responden una lista sin total, por `id` descendente. La búsqueda
  lee `users.search_text` (nombre, apellido y correo, sin mayúsculas ni acentos), que llena el modelo `User` al
  guardar: ningún servicio la nombra, no sale en ningún DTO ni en la auditoría, y cambiar su regla
  (`normalize_search_text`) exige una migración que la vuelva a llenar. Un admin ve solo cuentas de turista: los roles
  que ve cada quien los dice `UserAccessPolicy.visible_roles`, el repositorio los recibe, y todo filtro va en la
  consulta, antes de cortar la página. Un texto de consulta no admite el carácter nulo y `offset` no pasa de
  2**63 - 1: 422.
- **Reservas (ADR-0002, su addendum y ADR-0026):** el índice único parcial lleva `postgresql_where` y
  `sqlite_where` con la misma condición; las claves de `reservations` son `ON DELETE RESTRICT`; la suite corre
  con `PRAGMA foreign_keys=ON`.
- **Franjas (ADR-0027, ADR-0033):** el modo es obligatorio al crear; `date_ranges` con al menos una franja y
  `always` sin ninguna; las franjas no comparten día; toda edición deja el paquete válido; una petición no abre un
  día anterior a hoy (Colombia) ni a más de 365 días, y solo se juzgan los días que añade; `activar` no publica un
  paquete que no cumple estas reglas. La base rechaza una fila sin modo: `availability_mode` no tiene valor por
  defecto (ADR-0033).
- **Antelación mínima (ADR-0038):** `min_lead_days` la reciben el alta de un paquete (opcional; sin ella, 1) y su
  edición, de 1 a 365 (`MAX_LEAD_DAYS`, que vale lo que `OFFER_HORIZON_DAYS`: un test lo comprueba), y sale en todas
  sus respuestas. Subirla no toca las reservas vivas. El alta que la envía, o la edición que la cambia, responde 409
  (`NoBookableDayLeftError`) si deja el paquete sin ningún día reservable. Reservar una fecha que no la cumple sigue
  respondiendo 400 (addendum de ADR-0029).
- **Reservas que crea un turista (ADR-0028, ADR-0029, ADR-0030):** solo una cuenta de turista reserva; una reserva
  viva es `confirmed`, o `pending` con `expires_at` posterior a ahora, y todo lector decide con esa definición
  (`app/repositories/reservation_repository.py`); cada creación vence antes, en su transacción, las `pending`
  caducadas de la plataforma, con autor `system`; un repositorio nuevo no hace `commit()`: el servicio cierra su
  transacción con `UnitOfWork`; un rechazo que depende del estado es 409, uno que depende de lo enviado, 400.
- **Consultas de reservas (ADR-0031):** ninguna consulta de reservas escribe; muestran, filtran y cuentan el
  estado real (una `pending` cuyo plazo terminó es `expired`), que decide el repositorio con `_holds_its_date`;
  el calendario público solo da fechas; donde una respuesta muestra de quién es una reserva, lleva la cédula de
  su turista y nunca su id; los listados llevan `service_name`, el nombre actual del paquete, leído por la
  relación, que la consulta tiene que cargar; cada listado tiene su DTO de salida y `ReservationResponse` no
  cambia; la forma de una consulta (rangos, grupos, estados, página) es del DTO de parámetros, 422.
  El detalle son dos rutas (ADR-0042): `GET /reservas/mias/{reservation_id}`, donde una reserva ajena es 404,
  igual que una que no existe, y `GET /reservas/{reservation_id}`, para un admin, que se declara la última del
  router. El turista ve sus pagos `approved` en `payments` (`refund_due` dice cuáles se deben) y, en
  `unapproved_payments`, el `gateway_transaction_id` y el `status` de cada transacción `declined`, `voided` o `error`
  (ADR-0046); el intento `pending`, en ninguna. Nunca se mezclan: un rechazo lleva `refund_due` en falso, que en
  `payments` significa que confirmó la reserva. El admin los ve todos, y las filas de auditoría de la reserva y de
  sus pagos, que lee con `AuditService.trail_of`, nunca por el id sin su tipo.
  El pago que confirmó se elige por `approved` y sin `refund_due`, no por el último `id`. La fila del admin
  lleva además el nombre, el apellido y el correo, nunca el teléfono. Las lecturas de cada detalle ven un solo
  instante de la base: `ReadSnapshot.begin()` (`app/repositories/read_snapshot.py`) va antes de la primera,
  cierra con `commit()` la transacción que abrió el guard y pide el modo; pedido con la transacción abierta,
  SQLAlchemy lo ignora y solo emite un aviso.
  Las métricas (ADR-0043) son `GET /reservas/por-paquete`, para un admin: una fila por cada paquete, también
  los de la papelera, con las cuatro cuentas del estado real, el valor y la tasa, y los totales sumados sobre
  esas filas. Una reserva cuenta en el período en que se creó, y su valor es su `total_amount`, nunca el de
  sus pagos. La tasa se calcula solo en `_figures` (`app/services/reservation_service.py`), y sin reservas
  iniciadas es `null`. Sale de una sola sentencia; si algún día necesita otra lectura, `ReadSnapshot.begin()`
  va antes de la primera.
- **Vistas de un paquete (ADR-0044):** una vista es cada apertura de un paquete, sin identificar a nadie. La avisa
  el cliente con `POST /servicios/{service_id}/vistas`, pública, sin cuerpo y sin leer ningún token: responde 204 y
  nunca la cuenta. Solo cuenta un paquete activo: uno inactivo es 409, y uno en la papelera, 404.
  `service_daily_views` guarda una cuenta por paquete y día de Colombia, y nada de quien miró: añadirle un dato de
  la persona pide un ADR y otra versión de la política de datos. La suma la hace la base en una sola orden
  (`ServiceRepository.add_view`), nunca Python. Esa orden es el `insert` de PostgreSQL, y la suite la corre en
  SQLite porque SQLAlchemy la traduce: un test con una sola conexión no prueba que no se pierdan vistas. No deja
  fila de auditoría y no tiene límite de peticiones. La cuenta la lee solo un admin, en `GET /reservas/por-paquete`,
  cortada por el mismo período: `views` y `total_views` van fuera de las cifras de reservas y de
  `ReservationCounts`, y las vistas se suman en su propia subconsulta, nunca con otro `JOIN`.
- **Vencimiento programado (ADR-0032):** `expire-reservations` (`app/cli/expire_reservations.py`) lo dispara un
  planificador (en Azure, un Container Apps Job cada 10 minutos, que un operador crea por entorno) con `DATABASE_URL`
  y nada más: lee `DatabaseSettings`, nunca `Settings`, y abre un motor propio sin `echo`. `stage_expiries`
  (`app/services/reservation_expiry.py`) vence y prepara la auditoría sin confirmar; confirma quien la llama. Ningún
  lector se apoya en que la tarea haya corrido: decide por la hora (ADR-0028, punto 7).
- **Pagos (ADR-0034, ADR-0035, ADR-0036):** el servicio de pagos solo conoce el puerto `PaymentGateway`
  (`app/services/payment_gateway.py`); los adaptadores viven en `app/adapters/`, una capa del contrato entre
  `app.api | app.cli` y `app.services`, sin FastAPI ni Starlette, y el adaptador lo construye `get_payment_gateway`
  (`app/api/dependencies.py`) según `Settings.payment_gateway`, `fake` o `wompi` (ADR-0035): con `wompi` la
  aplicación no arranca sin sus tres llaves, del mismo ambiente; el adaptador de Wompi devuelve `None` ante un aviso
  firmado que no es de un pago, y rechaza el de un pago cuya lista firmada no sea exactamente el id, el estado y el
  monto de la transacción; y ninguna llave de Wompi va al repositorio. Cada intento de pago empieza como una fila de
  `payment_attempts`, también el rechazado, y cada transacción posterior de su referencia es otra fila (ADR-0036);
  una reserva tiene un solo intento sin resultado (`uq_payment_attempt_one_pending`): iniciar otro pago lo devuelve
  (200) y no crea otro. Iniciar un pago llama al puerto solo después de todas sus comprobaciones: ningún rechazo lo
  llama. El webhook (`POST /pagos/eventos`) lee el cuerpo sin tocar; responde 400 al aviso sin firma válida o que no
  se puede leer, y 200 a todos los demás, también al repetido y al de un intento que no existe; y cuenta una vez
  cada transacción de la pasarela, también la que llega sobre un intento que ya tiene resultado. Un pago aprobado
  confirma la reserva solo si todavía se puede pagar, o si venció con la fecha libre y su día por delante; si no,
  queda `refund_due`, y nadie lo devuelve hasta `(backlog BE-71)`. Quien bloquee las dos filas lo hace en orden:
  intento (la primera fila de su referencia), después reserva. La vuelta de Wompi (ADR-0046) es
  `Settings.payment_return_url`, que es `FRONTEND_URL` sin su `/` final más `/mis-reservas`, y detrás `/` y el id de
  la reserva, que une el adaptador; el `/#` lo trae la variable. `PaymentRequest` lleva `reservation_id`,
  obligatorio. La base sale de la configuración y nunca de la petición del turista; `PAYMENT_RETURN_ENABLED`,
  encendido por defecto, la quita en local, y con `wompi`, encendido y `FRONTEND_URL` en `localhost` o `127.0.0.1`,
  la aplicación no arranca. Volver no es haber pagado.
- **Cancelación del turista (ADR-0047):** `PATCH /reservas/{reservation_id}/cancelar` cancela una reserva viva de quien
  llama mientras hoy, en Colombia, sea anterior a su día. Cuánto se devuelve lo dice solo `refund_if_cancelled`
  (`app/services/reservation_cancellation.py`): el 80 % de `total_amount` si está pagada y no pasó el límite de las 36
  horas, y si no, cero. El turista lo lee en su detalle (`can_cancel`, `refund_if_cancelled`) y lo envía en
  `expected_refund`: si ya no es ese, 409 y no se cancela. `stage_cancellation` escribe y audita sin confirmar;
  confirma quien la llama. Cancelar y marcar bloquean solo la reserva y no tocan `payment_attempts`. La devolución la
  hace ASOPRADO por fuera: `reservations.refund_amount` la escribe solo la cancelación, y `refunded_at` y
  `refund_receipt`, juntas, `PATCH /reservas/{reservation_id}/devolucion`, para un admin; marcada, no se desmarca. No es
  `refund_due`, que habla de un pago que no confirmó su reserva. Un admin encuentra lo pendiente con
  `status=refund_pending`, y al turista no se le muestra el comprobante. Una `cancelled` no cuenta para la espera de
  ADR-0028 (`(backlog BE-107)`). Borrar una cuenta no cancela sus reservas (`(backlog BE-85)`).
- Invariantes de negocio críticas viven también en la base de datos (índices únicos, FK, CHECK), no solo
  en Python (ADR-0002).
- SOLID, KISS, DRY, YAGNI. Código aburrido y predecible. Nada de generalidad especulativa.

## 4. Convenciones
- **Inglés** en todo el código: identificadores, docstrings y comentarios (decisión del PR `80a4a2d`, jul-2026).
  Excepciones explícitas y únicas: (a) `cedula` como término legal del dominio (vocabulario ubicuo);
  (b) las rutas públicas ya existentes (`/usuarios`, `/servicios`…), que son contrato con el cliente;
  (c) los textos que lee el usuario final (`detail`, correos). Los 12 handlers con nombre en español que
  quedan son deuda P2 del backlog, no convención.
- Docstrings Google Style en toda función pública o clase nueva/refactorizada: qué, por qué, Args, Returns, Raises.
- Tipado: funciones nuevas con anotaciones completas; `mypy` debe pasar en los módulos tocados.
- Formato: `ruff format` (100 columnas). Lint: reglas en `pyproject.toml`.

## 5. Testing (cero "test theater")
- Pytest. Mocks solo para infraestructura externa (Azure, correo), siempre con `spec=`/`autospec=True`.
- Fábricas centralizadas en `tests/conftest.py` (`make_user(role=...)`, `persist_user`, `make_token`, `make_auth_headers(user)`,
  `sign_claims` para los tokens que la app nunca emite); prohibido construir usuarios/tokens a mano en cada test.
- Prueba comportamiento, no implementación. Aserciones estrictas: código HTTP **y** estructura del JSON **y**
  mutación de estado **y** llamadas a mocks con argumentos (`assert_called_once_with`).
- Prohibido afirmar sobre texto humano en español; se afirma sobre códigos, tipos y estructura.
- Por cada camino feliz: al menos dos de fallo y dos de borde (dominio, 422, 404, 403, fallo de BD).
- Sesión de la app ≠ sesión del test (ADR-0011): el override de `get_db` en el fixture `client` abre una
  sesión nueva por petición, aparte de `db_session`; la app nunca recibe la sesión del test. Dos reglas al
  escribir un test: (1) **commit antes de la petición**: lo que el test prepara se confirma con `commit()`
  antes de llamar al cliente (`persist_user` ya lo hace); (2) **refresh después**: todo objeto que el test ya
  tenga cargado se relee con `await db_session.refresh(obj)` tras la petición, porque un `select` nuevo
  devuelve la instancia vieja del mapa de identidad. Límite aceptado: aislamiento de sesión, no de
  transacción (`StaticPool`, una conexión); aislamiento real exige Postgres (backlog BE-31).
- Al terminar cualquier refactor o feature, aplica la skill `test-sanitizer`.

## 6. Compuerta de calidad (determinismo por herramientas, ADR-0001)
`scripts/check.py`, invocado como dice abajo, ejecuta: `ruff format --check` · `ruff check` · `mypy` · `lint-imports` ·
`check_docs` · `pytest --cov`. **Un PR está listo solo si la compuerta pasa y la cobertura no baja.** Lo que
debe pasar siempre vive ahí y en el CI, no en este archivo. `--fix` autocorrige formato e imports; `--no-tests`
para iterar rápido. **Se invoca siempre con el Python del `venv/` por ruta** (`./venv/Scripts/python.exe
scripts/check.py` en Windows, `./venv/bin/python scripts/check.py` en POSIX), nunca `python` a secas: cada paso
corre con `sys.executable` e **importa** su herramienta de ese intérprete (`-m` para ruff, mypy y pytest; el entry point
de import-linter con `-c`; AF-05, 3 nov; AF-12, 9 nov): ningún paso depende de un ejecutable de `venv/Scripts/`;
con otro intérprete la compuerta sale en rojo, no mide otra cosa. Un paso nuevo se añade con un test que lo
ejecuta **con su herramienta ausente** y comprueba que sale en rojo: un paso que "sale con 0 sin hacer nada" es
el fallo que AF-05 corrigió.

## 7. Decisiones y documentación
- Decisión no trivial (patrón nuevo, módulo nuevo, cambio de contrato, trade-off que rompe un principio)
  → ADR en `docs/adr/NNNN-titulo.md` (formato Nygard: contexto, decisión, consecuencias, alternativas,
  evidencia). Un ADR aceptado no se edita: se supersede.
- Hallazgos fuera del alcance de la tarea → `docs/backlog.md`, nunca al código "de paso".
- `docs/CONTEXT.md` describe el estado actual y enlaza; no re-explica decisiones.

## 8. Flujo de deuda técnica y features (memoria en archivos)
- Inventario: `docs/backlog.md` (IDs `BE-nn`, `FE-nn`, tags de auditoría `A1`, `S1`…).
- Por cada ítem trabajado existe `docs/deuda/<ID>/` con `verificacion.md`, `plan.md`, `progress.json`,
  `handoff-<fase>.md`, `gaps.md`. **El estado del ítem es lo que existe en esa carpeta**; no hay índice aparte.
  Una fila del backlog puede saldarse como fase del ítem de otra cuando la verificación de este la midió y comparten
  archivos (BE-01 con P1 y A7; AF-12 con AF-13): la fila lo dice (`Hecho (PR #N, fase X de <ID>)`), la carpeta es una y
  el PR es uno. Mientras está pendiente, la fila lo dice ya en su columna de decisión (`Entra · B-x (dentro de <ID>,
  sin plan propio)`) y PLAN §2b la nombra, en la celda de ítems de su bloque, en un grupo separado de los ítems con
  plan propio. Se escribe el mismo día en que se decide, no en el cierre.
- Etapas y quién las ejecuta (Claude Code: subagentes en `.claude/agents/`; comandos en `.claude/commands/`):
  1. `/deuda-verificar <ID>` → `deuda-verificador` confirma o desmiente contra **todo** el repo (grep global
     obligatorio antes de cualquier veredicto) y corre la compuerta como línea base.
  2. `/deuda-planear <ID>` → `plan-redactor` escribe un plan de una página por fases (≤ 5 archivos, 1 dominio,
     tests RED primero, criterio de aceptación, fuera de alcance). **Se detiene hasta aprobación humana.**
  3. `/implementar <ID> <Fase>` → `fase-ejecutor` (contexto fresco) implementa SOLO esa fase, corre la
     compuerta, commitea con el mensaje exacto del plan y escribe el handoff con la salida literal de la compuerta.
  4. `/auditar <ID> [Fase]` → `handoff-auditor` (contexto fresco) contrasta plan ↔ diff ↔ compuerta y
     escribe `gaps.md` (BLOQUEANTE / OPCIONAL). Los bloqueantes vuelven a `/implementar`.
- El humano aprueba el plan, revisa el diff de cada fase y decide cuándo se abre el PR. Si corre el ítem encadenado
  (`/implementar-item <ID>`: las fases pendientes una tras otra, cada una con su auditoría, hasta un bloqueante o una
  parada suya), revisa al final el diff completo y resuelve uno por uno los hallazgos opcionales acumulados, antes del PR.

## 9. Protocolo Git
- Commits atómicos, Conventional Commits 1.0.0, en inglés, cuerpo que explica el porqué (skill `commit-author`).
- Permitido: `git add <archivos concretos>`, `git commit`, `git status/log/diff`. Nunca `git add -A` ni `git add .`.
- Prohibido (y bloqueado por permisos): `git push`, `git pull`, `git merge`, `git rebase`, `git checkout`/`switch`
  de rama, `git reset --hard`. El humano sincroniza el repositorio y abre los PR (skill `pr-author`).
- **Versión del proyecto (ADR-0025):** SemVer con la grafía de Python. `develop` lleva la versión siguiente con
  sufijo de desarrollo (`0.4.0.dev0`); el número definitivo se fija en un PR `chore(release)` justo antes de
  prepublicar (promover a `staging`), y se publica al promover `staging` a `main`. Un commit que rompe un contrato
  (ruta, código, cuerpo, comando de `app/cli/`) lleva `!` o `BREAKING CHANGE`. Ningún agente cambia el número.

## 10. Requerimientos nuevos
Las features se reciben en sintaxis EARS (Ubiquitous, Event-driven, State-driven, Unwanted, Optional) y se
traducen literalmente a pruebas antes de implementar. Modelo de reservas y pagos: ADR-0002 y ADR-0034.
