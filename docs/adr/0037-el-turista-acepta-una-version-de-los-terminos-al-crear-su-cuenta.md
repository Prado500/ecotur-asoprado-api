# ADR-0037 — El turista acepta una versión concreta de los términos al crear su cuenta, y el backend sirve el texto

- **Estado:** aceptado (David, 23 dic 2026, al aprobar el plan de BE-74). **Superado parcialmente por ADR-0040**
  (26 dic 2026): el registro ya no recibe `data_consent` (punto 7), la huella de los términos no es la única excepción a
  AGENTS §5 (punto 3) y la fila `CREATE` lleva también la versión de la política (punto 8). El resto sigue vigente.
- **Propuesta:** Claude, `plan-redactor` (23 dic 2026), sobre las decisiones de David del 30 nov (qué contiene, cuándo
  se acepta, las cuentas que ya existen) y del 23 dic: 09:25 (B1 a B4 de la adenda de la verificación) y 10:04 y 10:09
  (la segunda adenda, sobre las propuestas C1 a C13 del plan)
- **Ubicación en el repo:** `docs/adr/0037-el-turista-acepta-una-version-de-los-terminos-al-crear-su-cuenta.md`
- **Origen:** backlog BE-74; `docs/deuda/BE-74/verificacion.md` (y sus adendas); `docs/deuda/BE-74/plan.md`. No supersede
  ningún ADR. Relación: ADR-0002 (las reglas críticas viven también en la base), ADR-0012 (inventario de rutas),
  ADR-0013 (qué es configuración), ADR-0021 (auditoría), ADR-0022 (una fecha vacía significa "no ocurrió"), ADR-0024
  (quién arma la respuesta), ADR-0025 (el commit que rompe un contrato) y ADR-0029 (409 o 400).

## Contexto

La aplicación va a cancelar reservas y a devolver dinero con reglas que el turista tiene que haber aceptado (`(backlog
BE-71)` y `(backlog BE-72)`), y no guardaba ninguna aceptación. El registro guarda `data_consent`, la autorización de
datos personales de la Ley 1581, que es otra cosa: un booleano sin fecha ni versión. El texto definitivo lo da ASOPRADO
y no existe; el cliente es web y Android, y una aplicación sin actualizar mostraría un texto viejo si lo llevara dentro.

## Decisión

1. **De cada aceptación se guarda cuándo y qué versión** (David, B1), en dos columnas de `users`: `terms_accepted_at`
   (con zona, la hora del servidor) y `accepted_terms_version` (40 caracteres). Se escriben en el mismo `INSERT` que la
   cuenta, y solo en el registro. Un `CHECK`, `ck_users_terms_accepted_with_version`, impide que una fila tenga la una
   sin la otra. **La columna guarda un instante, y toda respuesta o consulta que muestre `terms_accepted_at` la muestra
   en hora de Colombia** (UTC−5; `COLOMBIA_TZ`, `app/services/availability_rules.py:15`; David, 23 dic). La primera será
   la de `(backlog BE-77)`.
2. **Las dos vacías significan "no consta aceptación".** Así quedan las cuentas que ya existían (la migración
   `b74c5e1d8a30` no toca ninguna fila), y las que no pasan por el registro: `POST /usuarios/admin`, el cambio de rol y
   `bootstrap_superadmin` (David, B3: se deja declarado). Qué se hace con ellas lo deciden BE-71 y BE-72.
3. **El texto y su versión viven juntos en el código,** en `app/core/terms.py` (`CURRENT_TERMS`). No son configuración
   (ADR-0013): los tres entornos sirven lo mismo, y cambiarlos es un commit revisado y un despliegue. Un borrador se
   llama `borrador-N`; un texto definitivo, por el día en que empieza a regir (`2027-02-01`). `tests/test_terms.py`
   guarda la huella (SHA-256) del texto de cada versión que se ha servido: cambiar el texto sin la versión, o la versión
   sin el texto, rompe la suite. Una línea de esa tabla no se cambia ni se quita; el texto de una versión anterior se
   lee en la historia de git de `app/core/terms.py`. Ese test afirma sobre un texto en español, que AGENTS §5 prohíbe:
   es una excepción deliberada a esa regla, y la única, porque su fin es que el texto no cambie sin su versión.
4. **`GET /usuarios/terminos`, pública, devuelve `{"version", "text"}`** (David, B2), en texto plano con una línea en
   blanco entre párrafos. La ruta va junto a las demás del registro. El router devuelve `CURRENT_TERMS` bajo
   `response_model=TermsResponse`: es un dato, no una regla ni un texto de éxito, y no hay servicio que lo intermedie.
5. **`POST /usuarios/registro` exige `accepted_terms_version`,** la versión que el cliente mostró (David, B4). Un solo
   campo: enviarlo es aceptar esa versión. Ausente, `null`, `false` o vacío es 422.
   El campo está en `TouristRegistration`, que hereda de `UserCreate`; `UserCreateByAdmin` sigue heredando de
   `UserCreate` y no lo recibe.
6. **Una versión que no es la vigente se rechaza con 409** (`TermsVersionNotCurrentError`), antes de leer la base y sin
   crear la cuenta. La misma petición vale mientras su versión es la vigente, así que el rechazo depende del estado
   (ADR-0029, punto 1). El cliente vuelve a pedir el texto, lo muestra y registra con la versión nueva.
7. **`data_consent` no cambia,** ni su regla ni su significado. Cambia su nombre en los 422, que lo llamaba "aceptación
   de términos": ahora es "tratamiento de datos personales", y el campo nuevo, "términos y condiciones".
8. **La fila `CREATE` del registro dice que la cuenta aceptó los términos y qué versión** (David, 23 dic): su `changes`
   es `{"accepted_terms_version": "borrador-1"}`, y nada más del alta. Es un valor guardado, sin `old`/`new` (ADR-0021,
   punto 6), con la forma que ya usa la fila de una cuenta que crea un superadmin, `{"role": …}`, que no cambia.
   Ninguna ruta modifica después las dos columnas, y ninguna respuesta de una cuenta las muestra; la versión se lee en
   esa fila, en `GET /auditoria/`, que es de administradores.

## Consecuencias

- **Rompe el contrato de `POST /usuarios/registro`** (ADR-0025: el commit lleva `!`). El cliente desplegado no registra
  cuentas hasta que envíe el campo; David lo aceptó para `develop`.
- Lo que se sirve hoy es un borrador, y el texto no lo dice (David, 23 dic): lo dicen su versión, este ADR y el docstring
  de `app/core/terms.py`. Quien se registre con él queda con `borrador-1`, que se distingue del texto que dé ASOPRADO.
- **Hasta que existan `(backlog BE-72)`, `(backlog BE-71)` y `(backlog BE-85)`, el texto describe cancelaciones que la
  aplicación todavía no hace.** Aceptado por David (23 dic); pasa solo en `develop`.
- Cambiar el texto pide tres líneas en un mismo commit (texto, versión y huella) y un despliegue. Quien tenga la
  pantalla abierta en ese momento recibe un 409 y vuelve a leer.
- **Sin decidir:** si se vuelve a pedir la aceptación a quien aceptó una versión anterior.
- Bajar la migración borra las aceptaciones guardadas.
- El registro puede responder también el 409 de la base, cuando dos registros con el mismo correo o la misma cédula
  llegan a la vez (el manejador global de `IntegrityError`). Los dos llevan `{"detail"}`; el cliente los distingue
  pidiendo otra vez la versión vigente.

## Alternativas consideradas

1. **Una tabla de aceptaciones.** No elegida: hoy una cuenta acepta una vez. Escrita después de la cuenta, en otro
   `commit()`, podría faltar con la cuenta ya creada (el registro no es una sola transacción, `(backlog A3)`). Si se
   decide volver a pedir la aceptación, guardar la historia será una razón para crearla.
2. **Una casilla y la versión, dos campos.** No elegida: la casilla solo podría valer `true`, y no diría nada que la
   versión no diga.
3. **El campo en `UserCreate`.** No elegida: `UserCreateByAdmin` lo heredaría, y un superadmin aceptaría por otra
   persona; además rompería el comando `bootstrap_superadmin`.
4. **400 para la versión que no es la vigente.** No elegida: ese 400 sería igual que el de un correo ya registrado, y el
   rechazo depende de qué versión rige.
5. **El texto en una variable de entorno o en una tabla.** No elegida: cada entorno podría servir uno distinto, y el
   cambio no pasaría por una revisión.
6. **La versión calculada con la huella del texto.** No elegida: no podría cambiar el uno sin la otra, pero
   `3f9c2a…` no dice a nadie que lo que aceptó era un borrador.
7. **La fila `CREATE` del registro sin `changes`, como estaba, o con todos los campos del alta.** No elegidas (David, 23
   dic): sin `changes`, la auditoría no dice que la cuenta aceptó los términos; y lo que tiene que decir es eso, no el
   alta entera.

Ninguna alternativa se midió: la medición de este ítem es ligera.

## Evidencia

- La verificación de BE-74 (23 dic 2026) y sus adendas, leídas enteras: no existía nada de los términos en `app/`,
  `tests/` ni `alembic/`.
- El plan de BE-74, "Qué medí y qué no": la suite con los casos de este ADR y la migración en SQLite.
- ADR-0013, ADR-0021, ADR-0024 y ADR-0029, leídos el 23 dic 2026. Ninguna página externa se consultó.
- Los pasos de David contra su PostgreSQL, en la bitácora del día en que los corre.
