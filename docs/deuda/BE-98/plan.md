# PLAN — BE-98: Servir la política de tratamiento de datos personales y guardar qué versión acepta cada turista al registrarse

> Fuente: `docs/deuda/BE-98/verificacion.md` (confirmada; **rige su adenda del 26 dic** sobre las preguntas y la conclusión).
> Base: `d82cf3d`, rama `item/be98` (el código es el de `1e51669`, la línea base).
> **Estado: aprobado por David el 26 dic 2026 (11:57; lo confirma a las 12:00), con las enmiendas E1 y E2** (al final: sus retoques al texto de la política, sus decisiones sobre el plan y la aprobación; con él acepta ADR-0040). Qué fases están ejecutadas lo dice `progress.json`. **Las seis fases, en PASS; E3 cierra el único opcional.**
> Calibre medio, medición ligera (adenda, E): el plan sale de leer el código; no se corrió nada de él.

## Donde la adenda y el código no coinciden

El plan sigue la adenda en los tres casos.

1. **ADR-0040 supera tres frases de ADR-0037, no solo su punto 7** (B2). También la del punto 3 que llama "la única" a la
   excepción de `tests/test_terms.py` (C4), y la del punto 8 que dice que la fila `CREATE` lleva la versión de los términos "y
   nada más del alta" (C5). El ADR nombra las tres.
2. **`data_consent` está en `UserCreate`, la clase común del registro y de `POST /usuarios/admin`** (`app/schemas/user.py:95`).
   Para que salga del registro (B2), el campo y su validador pasan a `UserCreateByAdmin`. Esa ruta y el comando no cambian.
3. **Los tres casos de `data_consent` que pasan al campo nuevo (C6) son los únicos que prueban que el booleano se exige.** Sin
   ellos, la línea que lo rechaza (`app/schemas/user.py:127`) queda sin cubrir y la cobertura baja. La fase E añade tres
   casos iguales sobre `POST /usuarios/admin`.

**Tests que cambian** (ninguno se borra y ninguna aserción se debilita):

- `tests/test_auth.py`: el cuerpo común cambia `data_consent` por la versión de la política; los tres casos de `:120-141` pasan
  al campo nuevo; y el del turista que crea un superadmin (`:176`) comprueba también las dos columnas nuevas.
- `tests/test_user_service.py`: el cuerpo común, y la aserción exacta de la fila `CREATE` (`:130`), que gana la versión.
- `tests/test_email_case.py`, `tests/test_user_response.py`, `tests/test_user_search_text.py` y `tests/test_verification_resend.py`:
  una línea en el cuerpo del registro.
- `tests/test_superadmin_bootstrap.py`: el caso feliz comprueba también las columnas vacías.
- `tests/test_migration_terms_acceptance.py:122`: deja de exigir un solo `CHECK` en `users`; exige que falte el suyo y sigan los demás.
- `tests/test_models_schema.py`, `tests/test_route_guards.py` y `tests/test_domain_error_handler.py`: ganan sus filas.
- `tests/test_terms.py`: solo su docstring ("the only one").

## Resumen para aprobación

Una ruta pública nueva, `GET /usuarios/politica-de-datos`, da el texto de la política y su versión. `POST /usuarios/registro` deja
de pedir `data_consent` y exige `accepted_privacy_policy_version`. La cuenta guarda la fecha y la versión en dos columnas nuevas
de `users`. Seis fases, 27 archivos: el error 409, la migración, el texto y su ruta, los tests, el registro y los documentos.
**Una parada tuya: después de la fase B,** contra tu PostgreSQL.
**Riesgo principal:** la fase E rompe el contrato del registro; desde que llegue a `develop`, el cliente desplegado ahí no crea
cuentas hasta que envíe el campo nuevo. **No se toca:** los términos ni su versión, las cuentas que ya existen, `POST
/usuarios/admin`, el comando `bootstrap_superadmin`, `echo=True` ni el borrado de cuentas.

**Lo que decides o confirmas al aprobar:**

1. **El texto de la política,** entero (abajo). En él: que el correo de quejas y reclamos atiende también las peticiones sobre datos
   (párrafo 9) y la frase de la vigencia (párrafo 10).
2. **El domicilio de ASOPRADO** (municipio y departamento): si lo das, entra en el párrafo 1; si no, va solo la dirección. El
   horario tampoco dice qué días.
3. **Lo que el texto calla, a propósito:** que los correos y los hashes salen en el log del servidor `(backlog A5)` y que el
   correo de verificación pasa por un proveedor. Por eso no dice que "solo" los administradores ven los datos.
4. **El párrafo 8 dice que el turista corrige sus datos y borra su cuenta "en la aplicación".** La API lo permite; no comprobé que el
   cliente tenga esas pantallas.
5. **El texto de ADR-0040** (abajo) y las consecuencias C1 a C9 de la adenda.
6. **Los nombres:** la ruta, el campo y las columnas `privacy_policy_accepted_at` y `accepted_privacy_policy_version`.
7. **Si las dos versiones están vencidas, el 409 habla de los términos** (C9): es la comprobación que ya existe y sigue
   primera. El cliente vuelve a pedir los dos textos en cualquier caso.
8. **Un registro que envíe `data_consent: false` junto a la versión crea la cuenta** (C6): el booleano se descarta, valga lo que valga.

## Objetivo y decisiones bloqueadas

Que el turista pueda leer la política vigente, que no pueda crear su cuenta sin aceptarla, y que quede guardado cuándo la aceptó y
qué versión (RNF-01, `docs/ERS.md:336-338`).

1. El backend sirve el texto y su versión por una ruta propia; `GET /usuarios/terminos` no cambia (A1, B4).
2. Un campo por aceptación: en el registro, la versión reemplaza al booleano, y el servicio deja `data_consent` en `true` (B2).
3. El registro exige la versión vigente: ausente, `null`, `false` o vacía, 422; otra, 409 sin leer la base (C2).
4. Dos columnas que admiten nulo, llenas o vacías las dos; las escribe solo el registro (C3). La migración no toca filas (B3).
5. Las cuentas que crea un superadmin y la del comando quedan vacías, con su booleano como hoy (C7).
6. La fila `CREATE` del registro lleva las dos versiones y nada más (C5).
7. El 409 es `{"detail"}`; el `detail` dice cuál venció (B5). El texto no dice que es un borrador (C8).

## Análisis del redactor

- **Orden.** A crea el 409 que lanza E. B abre el esquema. C necesita B (un test mide la versión contra su columna) y da la versión
  que usan D y E. D prepara los cuerpos de los tests mientras la aplicación todavía descarta el campo: sin ella, E pasaría de cinco
  archivos. E es la única que rompe algo. F describe lo que queda. Hasta E todo es aditivo.
- **El límite de cinco archivos se cumple sin excepción,** y el cambio de contrato va entero en un commit, el de E.
- **Los docstrings citan ADR-0040, que se escribe en F:** las seis fases van en el mismo PR, como en BE-97.
- **Dos cuerpos de tests** (`tests/test_user_response.py` y `tests/test_verification_resend.py`) **siguen enviando `data_consent`**
  después de E. Es lo que hará el cliente viejo, y no falla. No se limpian: sería otra fase.
- **Tests que congelan algo:** los de la lista de arriba. `tests/test_unit_of_work.py:77` construye `UserCreate` con
  `data_consent`: sigue en verde, porque un campo de más se descarta (comprobado que `mypy`, con el plugin de Pydantic, lo acepta).
- **Despliegue:** el CD migra y después cambia la imagen (`.azure-pipelines/cd-pipeline.yml:59-70`). La versión vieja escribe con
  las dos columnas vacías, y el `CHECK` lo admite.
- **Riesgo del texto:** quien se registre acepta un borrador sin revisión legal. Su versión lo dice.

## Regla de alcance

**Sí:** lo que nombran las seis fases. **No:** lo que la adenda deja fuera ("Fuera de este ítem"); cambiar o prohibir los campos de
más; una fábrica común para los cuerpos de registro; `AGENTS.md`, `docs/CONTEXT.md`, `docs/PLAN.md` y `docs/backlog.md`.

## Texto de la política (versión `borrador-1`)

Literal, con una línea en blanco entre párrafos. Dice lo que la aplicación hace, leído en el código, y los datos que diste el 26 dic.

```text
1. El responsable del tratamiento de sus datos personales es la Asociación de Usuarios del Distrito de Adecuación de Tierras de Mediana Escala Río Prado "ASOPRADO". Dirección: Km 1 vía Prado - Purificación. Correo electrónico: asoprado2008@yahoo.es. Celulares: 318 390 25 25 y 318 415 20 37. Horario de atención: de 7:00 a. m. a 12:30 p. m. y de 2:00 p. m. a 6:00 p. m.

2. De su cuenta se guardan su cédula, su nombre, su apellido, su correo electrónico, su celular, si usted lo escribe, y un código calculado a partir de su contraseña, no la contraseña. También se guarda qué versión de esta política y de los términos y condiciones aceptó, y cuándo.

3. De su actividad se guardan sus reservas y los pagos de esas reservas, con su valor, sus fechas, su estado y el medio de pago. También se guarda un historial de lo que pasa con su cuenta, sus reservas y sus pagos, que lleva su cédula y, cuando un dato cambia, el valor anterior y el nuevo.

4. Esos datos se usan para crear su cuenta, para que usted inicie sesión, para enviarle a su correo el enlace que la verifica y para gestionar sus reservas y sus pagos. El enlace se envía por un servicio de correo externo, que recibe su dirección de correo.

5. Los administradores de la aplicación pueden ver y modificar los datos de su cuenta, y pueden ver sus reservas, con su cédula, y el historial. No ven su contraseña.

6. Los pagos se hacen en la página de la pasarela de pagos. La aplicación envía a la pasarela la referencia, el valor y el plazo del pago, y ningún dato personal suyo. Lo que usted escriba en esa página lo recibe la pasarela.

7. Usted tiene derecho a conocer, actualizar, rectificar y suprimir sus datos personales, y a revocar la autorización que da al aceptar esta política. También tiene derecho a pedir prueba de esa autorización, a saber qué uso se les ha dado a sus datos y a consultarlos sin costo.

8. En la aplicación puede ver los datos de su cuenta, corregir su nombre, su apellido, su correo electrónico y su celular, y borrar su cuenta. Borrar la cuenta no suprime sus datos: quedan guardados.

9. ASOPRADO atiende las peticiones, las consultas y los reclamos sobre sus datos en el correo atencionalciudadanoasoprado@gmail.com. Escriba a ese correo para suprimir sus datos, para revocar la autorización o para ejercer cualquiera de los derechos del punto 7.

10. Esta política rige desde que se publica en esta aplicación. La base de datos no tiene una fecha de terminación definida.
```

Huella (SHA-256, UTF-8, párrafos unidos por `\n\n`, sin salto final): `a0a2200f3c3a00a98481cea74f14fc7f6790f214b108318c5f6bb6a49ce35480`.
**Si cambias una palabra, cambia la huella:** se recalcula aquí y en el comando 4 antes de la fase C.

## Fases

En orden, un commit por fase, con la compuerta en 0. A cada mensaje se le añade la línea `Co-Authored-By` que dicte el sistema.

### Fase A — El 409 de la política y su nombre en el 422 (la más pequeña)
- **Parada de David: no**
- **Archivos (3):** `app/core/exceptions.py`, `app/main.py`, `tests/test_domain_error_handler.py`
- **Cambios exactos:**
  - `PrivacyPolicyVersionNotCurrentError(DomainError)`, junto a `TermsVersionNotCurrentError` y con su forma; en
    `_DOMAIN_ERROR_STATUS`, 409.
  - `field_dict`: `"accepted_privacy_policy_version": "política de tratamiento de datos personales"`. La de `data_consent` se queda:
    `POST /usuarios/admin` lo sigue pidiendo.
- **Tests (RED primero):** un caso nuevo en la tabla de códigos: la excepción da 409 y `{"detail"}`.
- **Criterio de aceptación:** el caso falló antes y pasa después; compuerta en verde.
- **Fuera de alcance de esta fase:** quién la lanza (E).
- **Commit:** `feat(auth): add the 409 for a data policy that is not the current one`
  ```text
  A registration will accept the personal data policy by its version, as
  it does with the terms (BE-98, ADR-0040). A version that was current
  yesterday and is not today depends on the state: 409 (ADR-0029).

  - core/exceptions: PrivacyPolicyVersionNotCurrentError, apart from the
    one of the terms, so the detail says which text changed.
  - main: its status, and the name of the new field in the 422.

  Nothing raises it yet.
  ```

### Fase B — `users` guarda cuándo se aceptó la política y qué versión
- **Parada de David: sí** (los pasos, abajo)
- **Archivos (5):** `alembic/versions/b98d4f1a7c63_users_privacy_policy_acceptance.py` (nuevo), `app/models/user.py`,
  `tests/test_migration_privacy_policy_acceptance.py` (nuevo), `tests/test_models_schema.py`,
  `tests/test_migration_terms_acceptance.py`
- **Cambios exactos:**
  - Modelo: `privacy_policy_accepted_at` (`DateTime(timezone=True)`) y `accepted_privacy_policy_version` (`String(40)`), las dos
    `Mapped[... | None]`; el `CHECK` `ck_users_privacy_policy_accepted_with_version`, con la forma del de los términos; y un
    comentario que diga quién las escribe y qué significa vacías.
  - Migración `b98d4f1a7c63`, hija de `b97e2c5a1d40`, con la forma de `b74c5e1d8a30`: añade las dos columnas y el `CHECK`, sin tocar
    ninguna fila; `downgrade` quita las tres cosas. Primera línea de su docstring:
    `users: when each account accepted the personal data policy and which version (BE-98)`.
  - `tests/test_migration_terms_acceptance.py:122`: compara los `CHECK` de antes y de después de bajar; falta el suyo y no falta otro.
- **Tests (RED primero),** con la forma de `tests/test_migration_terms_acceptance.py`:
  - Con cuentas ya guardadas (un turista pendiente, uno verificado que aceptó los términos y un admin): tras `upgrade`, las dos
    columnas admiten nulo, están vacías en todas y lo demás de cada fila es igual, también su aceptación de los términos.
  - Una fecha sin versión y una versión sin fecha: la base las rechaza, y el error nombra el `CHECK` nuevo (2 casos).
  - `downgrade` con una aceptación guardada: quita solo lo suyo, siguen los demás `CHECK` y todas las filas.
  - Las dos columnas y el `CHECK` en `EXPECTED` y `EXPECTED_CHECKS`.
- **Criterio de aceptación:** una sola cabeza, `b98d4f1a7c63`; ningún archivo de `app/services/` cambia; compuerta en verde; y la
  ronda de David sale como está escrita.
- **Fuera de alcance de esta fase:** quién las escribe (E).
- **Commit:** `feat(db): store when an account accepted the data policy, and which one`
  ```text
  An account only has data_consent, a boolean that says neither when nor
  what was accepted (BE-98, ADR-0040).

  - migration: two nullable columns on users and a CHECK that keeps them
    together. No row changes: nobody accepted a text that did not exist.
  - models/user: the same columns and CHECK.
  - tests: the migration on a table with accounts and the frozen schema.
    The test of the terms migration expected users to be left with one
    CHECK; now it expects to lose only its own.

  Nothing writes the columns yet.
  ```

### Fase C — El texto vigente y su ruta pública
- **Parada de David: no**
- **Archivos (5):** `app/core/privacy_policy.py` (nuevo), `app/schemas/privacy_policy.py` (nuevo), `app/api/routers/user.py`,
  `tests/test_privacy_policy.py` (nuevo), `tests/test_route_guards.py`
- **Cambios exactos:**
  - `PrivacyPolicy(NamedTuple)`, con `version` y `text`, y `CURRENT_PRIVACY_POLICY`, versión `borrador-1`, con el texto de arriba. El
    docstring del módulo dice que es un borrador hasta que ASOPRADO entregue el suyo, y que el texto no lo dice.
  - `PrivacyPolicyResponse(BaseModel)`: `version` y `text`, sin validadores.
  - `GET /usuarios/politica-de-datos`, en `public_router`, junto a `/terminos`: devuelve la constante bajo su `response_model`.
- **Tests (RED primero):**
  - La huella del texto es la de su versión; dos versiones no comparten texto; la versión cabe en su columna. El docstring del archivo
    declara la excepción a AGENTS §5.
  - La ruta, sin token: 200 y exactamente las dos claves, con el texto de la constante.
  - Inventario: en `PUBLIC_ROUTES` y, con 200, en `_ANONYMOUS_ON_PUBLIC_ROUTE`.
- **Criterio de aceptación:** el texto es, letra por letra, el de este plan (la huella lo comprueba); `app/core/terms.py`,
  `app/schemas/terms.py` y la respuesta de `GET /usuarios/terminos` no cambian; compuerta en verde.
- **Fuera de alcance de esta fase:** el registro (E).
- **Commit:** `feat(auth): serve the personal data policy and its version`
  ```text
  Registering asks to accept the personal data policy, and no route gave
  its text (BE-98, ADR-0040). The backend serves it as it does with the
  terms, on a route of its own: one text can change without the other.

  - core/privacy_policy: the text and its version, together. It is a draft
    until ASOPRADO delivers its own; its version says so, not the text.
  - schemas/privacy_policy and routers/user: GET /usuarios/politica-de-datos.
  - tests: the fingerprint of each version, so the text cannot change
    without its version, and the route in the inventory.
  ```

### Fase D — Los tests del registro envían la versión de la política
- **Parada de David: no**
- **Archivos (5):** `tests/test_email_case.py`, `tests/test_user_response.py`, `tests/test_user_search_text.py`,
  `tests/test_verification_resend.py`, `tests/test_superadmin_bootstrap.py`
- **Cambios exactos:** en los cuatro primeros, `accepted_privacy_policy_version` en el cuerpo del registro, leída de
  `CURRENT_PRIVACY_POLICY`. En el quinto, el caso feliz comprueba que la cuenta del comando tiene vacías las dos columnas.
- **Tests (RED primero):** no hay RED: es preparación, y la aplicación todavía descarta el campo. La aserción de
  `tests/test_superadmin_bootstrap.py` pasa desde el principio: protege lo que E no debe cambiar.
- **Criterio de aceptación:** ningún archivo de `app/` cambia; el número de tests es el de C; compuerta en verde.
- **Fuera de alcance de esta fase:** casos nuevos; `tests/test_auth.py` y `tests/test_user_service.py`, que cambian en E.
- **Commit:** `test(auth): send the accepted data policy version when registering`
  ```text
  The registration is about to require it (BE-98, ADR-0040). Until then the
  app drops the field, so the suite stays green and the commit that breaks
  the contract carries only its own change.

  The test of the bootstrap also checks that the first superadmin has no
  acceptance on record: nobody showed it the text.
  ```

### Fase E — El registro exige la versión de la política y la guarda (rompe el contrato)
- **Parada de David: no**
- **Archivos (5):** `app/schemas/user.py`, `app/services/user_service.py`, `app/api/routers/user.py`, `tests/test_auth.py`,
  `tests/test_user_service.py`
- **Cambios exactos:**
  - `TouristRegistration` gana `accepted_privacy_policy_version`, con la forma de `accepted_terms_version`. `data_consent` y
    `check_consent` pasan, sin cambios, de `UserCreate` a `UserCreateByAdmin`.
  - `register_tourist`: después de comparar la versión de los términos y antes de leer la base, compara la de la política y lanza
    `PrivacyPolicyVersionNotCurrentError` con este `detail`: "La política de tratamiento de datos personales que aceptó no es la
    vigente. Léala de nuevo y acéptela para crear su cuenta." En el mismo `INSERT` escribe las dos columnas, con el mismo `now` que
    `terms_accepted_at`, y `data_consent=True`. La fila `CREATE` lleva las dos versiones.
  - `app/api/routers/user.py`: solo el docstring de `registrar_turista`, que nombra las dos versiones.
- **Tests (RED primero),** por la ruta salvo donde se dice:
  - Con la versión que sirve la ruta pública y sin `data_consent`: 201; las dos columnas llenas, con la misma hora que los términos;
    `data_consent` en `true`; la fila `CREATE` con las dos versiones y nada más; la respuesta no lleva ninguna de las dos columnas.
  - Lo mismo, enviando además `data_consent` en `true` y en `false`: igual (2 casos).
  - Sin el campo, con `null` y con `false`: 422 que nombra el campo, sin cuenta ni correo (los 3 casos que eran de `data_consent`).
    Vacío y de solo espacios: 422.
  - Con una versión que no es la vigente: 409 y solo `{"detail"}`; ni cuenta, ni auditoría, ni correo.
  - Por el servicio: la versión que era la vigente cuando el cliente la mostró se rechaza sin leer la base; y con las dos vencidas
    sale `TermsVersionNotCurrentError`.
  - `POST /usuarios/admin`: sin las versiones, 201 y las cuatro columnas vacías; enviándolas de más, igual. Sin `data_consent`, con
    `null` y con `false`: 422 que nombra `data_consent`, sin cuenta (3 casos nuevos).
- **Criterio de aceptación:** `UserCreateByAdmin` sigue exigiendo el booleano y no recibe la versión;
  `tests/test_bootstrap_superadmin_command.py`, `tests/test_superadmin_bootstrap.py`, `tests/test_config.py`,
  `tests/test_unit_of_work.py` y `tests/test_user_access_policy.py`, sin tocar y en verde; compuerta en verde, con 1713 tests o más y
  99,48 % o más.
- **Fuera de alcance de esta fase:** `create_administrative_account`, `app/cli/` y que el booleano admita `1` o `"yes"`.
- **Commit:** `feat(auth)!: require the accepted data policy version to register`
  ```text
  A registration accepted the personal data policy with a boolean, and
  nothing said which text. Now it sends the version it showed, one field
  per acceptance, as with the terms (BE-98, ADR-0040).

  - schemas/user: TouristRegistration takes accepted_privacy_policy_version.
    data_consent moves to UserCreateByAdmin, so POST /usuarios/admin and
    bootstrap_superadmin keep it as it was.
  - services/user_service: refuses a version that is not the current one
    before reading the database, and stores the version and the server's
    time in the same INSERT as the account, with data_consent true. The
    CREATE audit row carries the two versions.
  - routers/user: the docstring names both.
  - tests: the cases that refused a registration without data_consent now
    refuse it without the version; the boolean gets its own on
    POST /usuarios/admin, where nothing checked it.

  BREAKING CHANGE: POST /usuarios/registro answers 422 without
  accepted_privacy_policy_version, and 409 when it is not the version that
  GET /usuarios/politica-de-datos serves. It no longer reads data_consent.
  ```

### Fase F — Los documentos dicen lo que la API hace
- **Parada de David: no**
- **Archivos (5):** `docs/adr/0040-el-turista-acepta-una-version-de-la-politica-de-datos-en-lugar-de-un-booleano.md` (nuevo),
  `docs/adr/0037-el-turista-acepta-una-version-de-los-terminos-al-crear-su-cuenta.md`, `README.md`, `README.es.md`,
  `tests/test_terms.py`
- **Cambios exactos:**
  - ADR-0040, con el texto de abajo y `<fecha>` por la de aprobación (`D mmm AAAA`).
  - ADR-0037, solo su línea "Estado", como se hizo con los demás ADR superados en parte (el texto en negrita, sin partirlo en dos
    líneas: lo busca el comando 6). Después de "al aprobar el plan de BE-74)":
    ". **Superado parcialmente por ADR-0040** (<fecha>): el registro ya no recibe `data_consent` (punto 7), la huella de los
    términos no es la única excepción a AGENTS §5 (punto 3) y la fila `CREATE` lleva también la versión de la política (punto 8). El
    resto sigue vigente."
  - En cada README, una línea nueva después de la de `GET /usuarios/terminos`:
    - EN: ``* **`GET /usuarios/politica-de-datos`**: The current personal data policy: `version` and `text` (plain text), used like the terms (ADR-0040).``
    - ES: ``* **`GET /usuarios/politica-de-datos`**: La política de tratamiento de datos personales vigente: `version` y `text` (texto plano). Se usa como los términos (ADR-0040).``
  - En la de `POST /usuarios/registro`, lo que sigue a la primera frase pasa a:
    - EN: ``` `accepted_terms_version` and `accepted_privacy_policy_version` are the versions of the two texts the client showed and the tourist accepted: without either of them, 422; with one that is not the current one, 409. No account is created in either case (ADR-0037, ADR-0040).```
    - ES: ``` `accepted_terms_version` y `accepted_privacy_policy_version` son las versiones de los dos textos que el cliente mostró y el turista aceptó: si falta una, 422; si una no es la vigente, 409. En ninguno de los dos casos se crea la cuenta (ADR-0037, ADR-0040).```
  - En el cuerpo de ejemplo de los dos: sale `"data_consent": true` y entra `"accepted_privacy_policy_version": "borrador-1"`.
  - `tests/test_terms.py`, solo el docstring: la excepción ya no es "the only one"; la otra es `tests/test_privacy_policy.py` (ADR-0040).
- **Tests:** ninguno; la comprueban los comandos 5 a 7.
- **Criterio de aceptación:** los textos son los de este plan; "Verificación final" completa; compuerta en verde.
- **Fuera de alcance de esta fase:** `AGENTS.md` (residual 1); el resto de ADR-0037; `docs/ERS.md`.
- **Commit:** `docs(auth): record the acceptance of the data policy in ADR-0040`
  ```text
  ADR-0040 owns the acceptance of the personal data policy: its text, its
  version, what the registration refuses and what stays undecided. It
  supersedes three sentences of ADR-0037, whose status line says so.

  Both READMEs list the new route and the new body; the example they had
  would answer 422. The docstring of test_terms.py no longer calls its
  exception to AGENTS §5 the only one.
  ```

## Pasos de David (`cmd`, después de la auditoría de la fase B y antes de la C)

Una ventana, en `C:\projects\ecotur-asoprado`, con el contenedor `ecotur_postgres` encendido. Un comando por bloque. No corrí estos
pasos. **Detiene la ronda lo que va en negrita.**

**1. La ventana es `cmd` y la base es la del contenedor:**
```cmd
echo %OS%
```
Esperado: `Windows_NT`. **Si sale `%OS%`, es PowerShell: abre `cmd`.**
```cmd
chcp 65001
```
```cmd
doskey Q=docker exec ecotur_postgres psql -U postgres -d ecotur_db -c $*
```
```cmd
venv\Scripts\python.exe -m alembic current
```
```cmd
Q "SELECT version_num FROM alembic_version;"
```
Esperado: los dos dicen `b97e2c5a1d40`. **Si no coinciden, se detiene.**

**2. Tus cuentas antes de migrar.** Anota los tres números:
```cmd
Q "SELECT count(*) AS cuentas, count(*) FILTER (WHERE data_consent) AS con_booleano, count(accepted_terms_version) AS con_terminos FROM users;"
```

**3. La migración:**
```cmd
venv\Scripts\python.exe -m alembic upgrade head
```
Esperado: una línea `Running upgrade b97e2c5a1d40 -> b98d4f1a7c63`. **Si da un error, se detiene.**

**4. Las dos columnas:**
```cmd
Q "SELECT column_name, data_type, character_maximum_length, is_nullable FROM information_schema.columns WHERE table_name = 'users' AND column_name IN ('privacy_policy_accepted_at', 'accepted_privacy_policy_version');"
```
Esperado: dos filas; la fecha, `timestamp with time zone`; la versión, `character varying` de 40; las dos con `YES`. **Si no, se detiene.**
```cmd
Q "SELECT count(*) AS cuentas, count(*) FILTER (WHERE data_consent) AS con_booleano, count(accepted_terms_version) AS con_terminos, count(privacy_policy_accepted_at) AS con_fecha, count(accepted_privacy_policy_version) AS con_version FROM users;"
```
Esperado: los tres números del paso 2, y `0` y `0`. **Si no, se detiene.**

**5. La base rechaza una fecha sin versión** (la orden se deshace sola si no la rechazara):
```cmd
Q "BEGIN; UPDATE users SET privacy_policy_accepted_at = now() WHERE id = (SELECT min(id) FROM users); ROLLBACK;"
```
Esperado: un `ERROR` que nombra `ck_users_privacy_policy_accepted_with_version`. **Si no sale el error, se detiene.**

**6. El modelo y la base dicen lo mismo:**
```cmd
venv\Scripts\python.exe -m alembic check
```
Esperado: `No new upgrade operations detected.` **Si dice otra cosa, se detiene.**

**Si vuelves a una rama sin esta migración,** antes, desde esta: `venv\Scripts\python.exe -m alembic downgrade -1`. Quita las dos
columnas y lo que guarden.

## Texto de ADR-0040
```markdown
# ADR-0040 — El turista acepta una versión concreta de la política de tratamiento de datos, y esa versión reemplaza al booleano en el registro

- **Estado:** aceptado (David, <fecha>, al aprobar el plan de BE-98)
- **Propuesta:** Claude, `plan-redactor` (26 dic 2026), sobre las decisiones de David del 25 dic (la política la sirve el
  backend, con su versión) y del 26 dic (la adenda de la verificación de BE-98)
- **Ubicación en el repo:**
  `docs/adr/0040-el-turista-acepta-una-version-de-la-politica-de-datos-en-lugar-de-un-booleano.md`
- **Supersede parcialmente:** ADR-0037, en tres frases:
  1. punto 7, "**`data_consent` no cambia,** ni su regla ni su significado": el registro ya no lo recibe (punto 4);
  2. punto 3, "y la única": la huella de la política es la segunda excepción a AGENTS §5 (punto 2);
  3. punto 8, "y nada más del alta": la fila `CREATE` lleva también la versión de la política (punto 7).

  El resto de ADR-0037 sigue vigente: los términos, su versión, su ruta y sus columnas no cambian.
- **Origen:** backlog BE-98; RNF-01 (`docs/ERS.md`); `docs/deuda/BE-98/verificacion.md` y `docs/deuda/BE-98/plan.md`.
  Relación: ADR-0002 (las reglas críticas viven también en la base), ADR-0009 (invertir un punto es un ADR nuevo),
  ADR-0012 (inventario de rutas), ADR-0015 (el comando fija el booleano), ADR-0021 (auditoría), ADR-0025 (el commit que
  rompe un contrato) y ADR-0029 (409 o 400).

## Contexto

El registro obligaba a aceptar la política de tratamiento de datos personales con un booleano, `data_consent`. Ninguna
ruta servía el texto que se aceptaba, y la cuenta no guardaba cuándo ni qué. El mismo booleano lo lleva en `true` toda
cuenta que crea un superadmin, que lo envía por otra persona, y la del comando `bootstrap_superadmin`, que lo fija. Los
términos y condiciones ya tenían texto, versión y constancia (ADR-0037). RNF-01 pide un apartado visible que adapte los
manuales físicos de ASOPRADO; ningún documento del repositorio los trae, y el texto definitivo es de la asociación.

## Decisión

1. **`GET /usuarios/politica-de-datos`, pública, devuelve `{"version", "text"}`,** en texto plano con una línea en blanco
   entre párrafos. Es una ruta propia: `GET /usuarios/terminos` no cambia, y un texto cambia sin el otro.
2. **El texto y su versión viven juntos en el código,** en `app/core/privacy_policy.py`, con las reglas que ADR-0037
   (punto 3) puso a los términos: `borrador-N` para un borrador; un texto nuevo lleva una versión nueva y su huella, y una
   huella ya escrita no se cambia ni se quita. La huella está en `tests/test_privacy_policy.py`, que afirma sobre un texto en
   español: es la segunda excepción deliberada a AGENTS §5, con la misma razón que la primera, y no hay más.
3. **De cada aceptación se guarda cuándo y qué versión,** en dos columnas de `users`: `privacy_policy_accepted_at` (con
   zona, la hora del servidor, la misma que `terms_accepted_at`) y `accepted_privacy_policy_version` (40 caracteres). Las
   escribe solo el registro, en el `INSERT` de la cuenta. Un `CHECK`, `ck_users_privacy_policy_accepted_with_version`,
   impide la una sin la otra. Ninguna respuesta las muestra; quien muestre la fecha la muestra en hora de Colombia.
4. **Un campo por aceptación:** `POST /usuarios/registro` exige `accepted_privacy_policy_version` y deja de recibir
   `data_consent`. Enviar la versión es aceptarla, y el servicio deja la columna `data_consent` en `true`. El campo está en
   `TouristRegistration`; el booleano pasa a `UserCreateByAdmin`. Un cliente que siga enviando el booleano al registro no
   falla: se descarta, valga lo que valga.
5. **Ausente, `null`, `false` o vacía es 422. Una versión que no es la vigente es 409**
   (`PrivacyPolicyVersionNotCurrentError`), antes de leer la base y sin crear la cuenta. El cuerpo es `{"detail"}`, y su
   texto dice cuál de los dos venció. Con los dos vencidos responde el de los términos, que ya era la primera
   comprobación. En los dos casos el cliente vuelve a pedir los dos textos.
6. **Las dos columnas vacías significan "no consta aceptación".** Así quedan las cuentas que ya existían (la migración
   `b98d4f1a7c63` no toca ninguna fila), las que crea un superadmin y la del comando. `POST /usuarios/admin` y
   `bootstrap_superadmin` no cambian: siguen con el booleano (ADR-0015, punto 5).
7. **La fila `CREATE` del registro lleva las dos versiones,** la de los términos y la de la política, y nada más del alta.

## Consecuencias

- **Rompe el contrato de `POST /usuarios/registro` por segunda vez** (ADR-0025: el commit lleva `!`): un cliente que no
  envíe el campo no registra cuentas. `staging` y `main` recibirán juntos este cambio y el de ADR-0037.
- **Lo que se sirve es un borrador sin revisión legal,** y el texto no lo dice: lo dicen su versión, este ADR y el
  docstring del módulo. Lleva los datos de ASOPRADO y lo que la aplicación hace. No adapta los manuales físicos que pide
  RNF-01: eso lo hará el texto definitivo `(backlog BE-93)`.
- **El texto no promete suprimir los datos desde la aplicación,** porque borrar una cuenta es un borrado lógico
  `(backlog BE-10)`: la supresión se pide a ASOPRADO por correo. Tampoco promete plazos ni medidas de seguridad.
- **Se declara, sin resolverlo, que un superadmin acepta por otra persona:** `POST /usuarios/admin` le exige
  `data_consent: true` por el dueño de la cuenta. Esa cuenta tiene el booleano y ninguna versión.
- **`data_consent` en `true` no dice qué se aceptó ni quién lo hizo;** la constancia son las dos columnas nuevas.
- **Sin decidir:** si se vuelve a pedir la aceptación a quien no la tiene o aceptó una versión anterior
  `(backlog BE-93)`.
- Bajar la migración borra las aceptaciones guardadas.

## Alternativas consideradas

1. **Esperar el texto de ASOPRADO.** No elegida: detenía el ítem sin fecha.
2. **Rellenar las cuentas que ya existen con una versión "anterior al texto", o volver a pedirles la aceptación.** No
   elegidas: lo primero daría por aceptado lo que no consta, también en las cuentas que creó un superadmin; lo segundo
   necesita una ruta, una regla y una pantalla nuevas.
3. **Guardar cualquier versión que llegue, o que el campo sea opcional.** No elegidas: la cuenta podría decir que aceptó
   un texto que nunca se sirvió, o no decir nada.
4. **Decir cuál venció en un campo nuevo del 409.** No elegida: sería una forma de error nueva en esta API, y el cliente
   vuelve a pedir los dos textos de todos modos.
5. **Dejar `data_consent` junto a la versión en el registro.** No elegida: son dos campos para una aceptación, y el
   booleano solo podría valer `true` (ADR-0037, alternativa 2).
6. **Servir los dos textos en `GET /usuarios/terminos`.** No elegida: rompía su respuesta. RNF-01 pide un solo apartado, y
   eso es la pantalla.
7. **Dejar de pedir el booleano en `POST /usuarios/admin`.** No elegida: cambiaba el contrato de esa ruta, el comando y
   ADR-0015.
8. **El campo en `UserCreate`.** No elegida: lo heredaría `UserCreateByAdmin`, y rompería esa ruta y el comando.

## Evidencia

- `docs/deuda/BE-98/verificacion.md`: no existía nada de la política, y las cuatro sondas (exigir la versión en
  `UserCreate` rompe 55 tests; en `TouristRegistration`, 22). Las demás alternativas no se midieron.
- El contenido mínimo del texto, en la adenda de esa verificación (artículo 13 del Decreto 1377 de 2013, compilado en el
  Decreto 1074 de 2015), leído por la sesión Mentor y sin revisión legal.
```

## Lo que este ítem le pide al cliente

Rige cuando el PR de BE-98 esté en `develop`.

- **Ruta nueva, pública:** `GET /usuarios/politica-de-datos` responde 200 `{"version": "borrador-1", "text": "…"}`, en texto plano
  con una línea en blanco entre párrafos. `GET /usuarios/terminos` no cambia.
- **El cuerpo de `POST /usuarios/registro`:**
  - Antes: `cedula`, `email`, `first_name`, `last_name`, `phone` (opcional), `password`, `data_consent`, `accepted_terms_version`.
  - Después: sale `data_consent` y entra `accepted_privacy_policy_version`, la `version` del texto que la pantalla mostró. Lo demás es
    igual, y la respuesta 201 también. Si `data_consent` se sigue enviando, se ignora.
- **La casilla sigue en la pantalla y no viaja.** Sin marcarla, no se envía el registro: enviar la versión es aceptar. La versión
  se lee de la ruta, no se escribe fija, y no se le muestra al turista.
- **422** con `"raw_field": "accepted_privacy_policy_version"`: falta, es `null`, es `false` o está vacía. Se marca esa casilla.
- **409** `{"detail"}`: uno de los dos textos cambió y la cuenta no se creó. Se muestra el `detail`, que dice cuál; se vuelven a pedir
  **los dos** textos; se desmarca la casilla del que cambió; y se registra con las versiones nuevas. Si ninguna cambió, el 409 es
  el de dos registros a la vez con el mismo correo o cédula: se trata como el 400.

## Verificación final

En la raíz, con Git Bash, tras la fase F. Los números cuentan el texto que este plan dicta. No se corrieron: el código no existe.

```bash
# 1. Una sola migración nueva, y una cabeza → b98d4f1a7c63_users_privacy_policy_acceptance.py; b98d4f1a7c63 (head)
git diff --name-only --diff-filter=A d82cf3d HEAD -- alembic
./venv/Scripts/python.exe -m alembic heads
# 2. Quién escribe las columnas → 2 líneas, las dos en app/services/user_service.py
grep -rnE "(privacy_policy_accepted_at|accepted_privacy_policy_version)=" app --include=*.py
# 3. No llegan al comando, al bootstrap, a los repositorios ni a los adaptadores → sin salida
grep -rnE "privacy_policy" app/cli app/services/superadmin_bootstrap.py app/repositories app/adapters --include=*.py
# 4. La huella del texto aprobado → 1 línea, en tests/test_privacy_policy.py
grep -rn "a0a2200f3c3a00a98481cea74f14fc7f6790f214b108318c5f6bb6a49ce35480" tests --include=*.py
# 5. Los README → 2 y 2 (el campo); 1 y 1 (la ruta); y sin salida (el booleano)
grep -c "accepted_privacy_policy_version" README.md README.es.md
grep -c "GET /usuarios/politica-de-datos" README.md README.es.md
grep -n "data_consent" README.md README.es.md
# 6. Los ADR → el archivo; 1; y sin salida (ninguna fecha sin poner)
ls docs/adr/0040-*.md
grep -c "Superado parcialmente por ADR-0040" docs/adr/0037-*.md
grep -n "<fecha>" docs/adr/0037-*.md docs/adr/0040-*.md
# 7. La excepción de los términos ya no es la única → sin salida
grep -n "the only one" tests/test_terms.py
# 8. Lo que no se toca → sin salida
git diff --name-only d82cf3d HEAD -- app/core/terms.py app/schemas/terms.py app/cli app/services/superadmin_bootstrap.py app/repositories app/adapters app/db app/core/config.py tests/conftest.py tests/test_unit_of_work.py tests/test_bootstrap_superadmin_command.py tests/test_config.py tests/test_user_access_policy.py pyproject.toml constraints.txt .env.example AGENTS.md docs/ERS.md
# 9. Los archivos del ítem → 27
git diff --name-only d82cf3d HEAD -- app alembic tests README.md README.es.md docs/adr | wc -l
# 10. Un solo commit rompe un contrato → feat(auth)!: require the accepted data policy version to register
git log --format=%s d82cf3d..HEAD | grep -E "^[a-z]+(\([^)]*\))?!:"
# 11. Compuerta → código 0; 1713 tests o más; cobertura de 99,48 % o más; 4 contratos KEPT
./venv/Scripts/python.exe scripts/check.py
```

## Residuales

1. **`AGENTS.md` §3** (David lo lee; lo coloca la sesión Mentor por PR). En la viñeta de los términos, "(ese test es la única excepción
   a la regla de §5 de no afirmar sobre texto en español)" pasa a "(ese test y `tests/test_privacy_policy.py` son las dos únicas
   excepciones a la regla de §5 de no afirmar sobre texto en español)". Y después de ella, una viñeta nueva:
   > **Política de tratamiento de datos (ADR-0040):** el texto vigente y su versión viven juntos en `app/core/privacy_policy.py` y
   > los sirve `GET /usuarios/politica-de-datos`; un texto nuevo lleva una versión nueva, su huella en
   > `tests/test_privacy_policy.py`, donde ninguna línea se cambia ni se quita, y la versión del cuerpo de ejemplo de los dos README.
   > El registro exige `accepted_privacy_policy_version` y no recibe `data_consent`: sin ella, 422; si no es la vigente, 409.
   > `users.privacy_policy_accepted_at` y `users.accepted_privacy_policy_version` las escribe solo el registro, juntas (lo exige un
   > `CHECK`); vacías significan que no consta aceptación; quien muestre la fecha la muestra en hora de Colombia. `data_consent` lo
   > siguen exigiendo `POST /usuarios/admin` y `bootstrap_superadmin`; el registro lo deja en `true`.
2. **Un superadmin acepta la política por otra persona** en `POST /usuarios/admin` (`app/schemas/user.py`, el booleano). Destino: nota
   en la fila BE-98 del backlog.
3. **Las cuentas sin versión:** si se les vuelve a pedir la aceptación. Destino: nota en `(backlog BE-93)`.
4. **El texto definitivo,** con los manuales físicos de ASOPRADO (RNF-01), el domicilio y su revisión legal. Destino: `(backlog BE-93)`.
5. **`staging` y `main` recibirán juntos este cambio de contrato y el de BE-74:** no conviene promover sin un cliente que envíe las
   dos versiones. Destino: el texto del PR.
6. **Los correos y los hashes salen en el log del servidor** (`app/db/database.py:7`). Ya es `(backlog A5)`; nota: desde este ítem, la
   política publicada describe quién ve los datos.

## Referencias

Context7 no se consultó: no conectó en esta sesión. No hay enlaces. Cada API que el plan usa tiene precedente en el repositorio, con las
versiones de `constraints.txt`:

- Alembic · `batch_alter_table`, `create_check_constraint`: `alembic/versions/b74c5e1d8a30_users_terms_acceptance.py`.
- SQLAlchemy · `CheckConstraint`, `mapped_column`: `app/models/user.py`.
- Pydantic · herencia de modelos, `Field(min_length=1)` y campos de más descartados: `app/schemas/user.py`.
- FastAPI · `response_model` sobre un `NamedTuple`: `app/api/routers/user.py:72-82`.

## Enmiendas aprobadas

> Esta sección la escribe la sesión Mentor, al final del plan tal como lo entregó el planificador (11:39, hora del archivo;
> `md5` `c4934ac7046313f5339dbc09e0dac89d`). Cada enmienda rige sobre el cuerpo del plan y sobre la adenda de la verificación
> donde difieran.

### E1 — Retoques de David al texto de la política, y sus decisiones sobre el plan (26 dic 2026, 11:57; escrita por la sesión Mentor a las 11:59)

**No vuelve al planificador.** Cambia el cuerpo del plan en cinco líneas, y en ninguna más (medido: `diff` del archivo que
llegó contra este, sin contar esta sección): la línea de estado de la cabecera; los párrafos 4 y 7 del "Texto de la política";
la línea de la huella; y el comando 4 de la "Verificación final". Se cambian en su sitio, y no solo aquí, para que quien ejecute
la fase C lea un solo texto.

**Texto de David, literal:**

~~~~
(11:57) ok, si al texto, y a tus recomendaciones sobr eel,  y sobre 2, si, s edescarta.

sobre3,4 hagamos lo que recomiendas

sobre 5 ok
~~~~

Respondía a los cinco puntos que la sesión Mentor le llevó, con el texto de la política entero delante: (1) el texto, con dos
frases que la sesión recomendaba añadir; (2) qué pasa con `data_consent: false` junto a la versión; (3) cuál responde con las dos
versiones vencidas; (4) los nombres; y (5) ADR-0040.

1. **El párrafo 4 gana una frase,** al final: "El enlace se envía por un servicio de correo externo, que recibe su dirección de
   correo." El correo sale por el servidor SMTP configurado (`app/core/config.py:86`, según la verificación). **Corrige el punto 3
   del "Resumen para aprobación":** el texto ya nombra a ese proveedor; sigue sin nombrar el log del servidor `(backlog A5)`.
2. **El párrafo 7 gana una frase,** al final: "También tiene derecho a pedir prueba de esa autorización, a saber qué uso se les ha
   dado a sus datos y a consultarlos sin costo." Son derechos del artículo 8 de la Ley 1581 de 2012 que el plan no listaba; la
   sesión Mentor los leyó el 26 dic en
   `https://encolombia.com/derecho/leyes/ley-habeas-data/legalidad-tratamiento-datos/` y en
   `https://sedeelectronica.sic.gov.co/sites/default/files/normatividad/Concepto_13-55869.pdf`, **sin revisión legal.**
3. **La huella del texto es otra:** `a0a2200f3c3a00a98481cea74f14fc7f6790f214b108318c5f6bb6a49ce35480` (era `1ced70846033d248c33a3fd7a41258f6a709fd9761b77c840757a1cb1730f2b8`). Medida por la sesión Mentor con CPython 3.14.6 sobre el
   bloque de este archivo, como dice su línea: SHA-256, UTF-8, diez párrafos unidos por `\n\n`, sin salto final. Antes del
   cambio, la misma medición daba la huella del planificador.
4. **Lo demás del texto se queda como lo entregó el plan.** El párrafo 1 lleva solo la dirección: David no dio el municipio ni
   el departamento, preguntado dos veces. El párrafo 8 se queda. David confirma que el correo de quejas y reclamos atiende las
   peticiones sobre datos (párrafo 9) y la frase de la vigencia (párrafo 10).
5. **Un registro que envía `data_consent: false` junto a la versión crea la cuenta:** el booleano se descarta (punto 8 del
   resumen).
6. **Con las dos versiones vencidas responde el 409 de los términos** (punto 7 del resumen).
7. **Los nombres, como los propone el plan** (punto 6 del resumen).
8. **ADR-0040: "ok".** La sesión lo leyó entero, le dijo que coincide con sus decisiones y con C1 a C9 de la adenda, y le llevó
   tres cosas: que supera tres frases de ADR-0037 y no una, que declara sin resolver que un superadmin acepta por otra persona,
   y que el borrador no adapta los manuales físicos de RNF-01.

**Contraste de la sesión Mentor, de lectura** (calibre medio; el plan no trae parches y no se corrió nada de él): la huella del
planificador, recalculada, coincide; las seis fases suman 27 archivos distintos, ninguna pasa de cinco, y solo la E lleva `!`;
`app/cli/bootstrap_superadmin.py:83` construye `UserCreateByAdmin`, así que el comando conserva el booleano; la línea "Estado" de
un ADR superado en parte tiene precedente (ADR-0017, ADR-0026, ADR-0027 y ADR-0028, en su línea 3); y lo que el texto afirma
coincide con `app/models/user.py:68-73`, el modelo de pagos (`payment_method`), `app/adapters/wompi_payment_gateway.py:152-162`
y `app/schemas/user.py:201-216`. **No comprobado:** qué puede modificar un admin de la cuenta de un turista (párrafo 5), que el
cliente tenga las pantallas del párrafo 8, y los pasos de David, que no ejecutó nadie.

**Falta la aprobación del plan,** que David da con su palabra: su mensaje de las 11:57 responde a los cinco puntos y no la
nombra. La registra la enmienda siguiente.

**Para quien ejecuta.** La fase C usa el texto del cuerpo tal como queda después de esta enmienda, y su huella. La fase F
sustituye `<fecha>` por la de la aprobación.

### E2 — Aprobación de David (26 dic 2026, 11:57, confirmada a las 12:00; escrita por la sesión Mentor a las 12:01)

**No vuelve al planificador:** cambia solo la línea de estado de la cabecera.

**Texto de David, literal:**

~~~~
(12:00) dios mio por que  me preguntas que si apruebo el plan, acaso no te repsondi ya todo_
~~~~

**Qué aprueba.** El plan de las 11:39 con E1: las seis fases; el texto de la política, que leyó entero, con sus dos frases
nuevas y la huella de E1; las consecuencias C1 a C9 de la adenda de la verificación; los ocho puntos del "Resumen para
aprobación", con el 3 corregido por E1; y **ADR-0040,** que la fase F escribe con `26 dic 2026` en el lugar de `<fecha>`, también
en la línea "Estado" de ADR-0037.

**La aprobación es su mensaje de las 11:57,** que respondió uno por uno los cinco puntos que la sesión le llevó. La sesión lo
leyó más estrecho de lo que era, porque no traía la palabra, y se lo volvió a preguntar; la frase de E1 "Falta la aprobación
del plan" quedó escrita en ese minuto y esta enmienda la corrige.

**Para quien ejecuta.** La aprobación se da también en la sesión de Claude Code, remitiendo a la línea de estado de la cabecera
y a esta enmienda. El orquestador relee `plan.md` del disco: la sesión Mentor lo editó después de que el planificador lo
entregara (E1: los párrafos 4 y 7 del texto, la huella y el comando 4).

### E3 — El único opcional, cerrado: la ronda de David consta en el repositorio; y el destino de los residuales (26 dic 2026, 14:07; escrita por la sesión Mentor a las 14:14)

**No vuelve al planificador:** del cuerpo cambia solo la línea de estado de la cabecera. Las seis auditorías están en PASS
(`gaps.md`), con un solo opcional, el de la auditoría de la fase C.

**Texto de David, literal:**

~~~~
(12:22) a ver, create el ejecutable para que yo coi´pie y pegue y tu vesas el resultado
(12:24) lsito
(14:07) ok, acabo.
~~~~

1. **El opcional (auditoría de la fase C): la ronda de David no constaba en el repositorio.** David la corrió a las 12:24, entre
   la auditoría de la fase B (12:20) y la fase C (12:30), con un guion de la sesión Mentor, y pasó entera. La sesión no escribió
   entonces en el repositorio, para que el ejecutor de la fase C no hallara el árbol sucio; por eso el auditor no la encontró.
   **`docs/deuda/BE-98/ronda-postgres.md` trae la salida literal,** y cubre lo que el auditor dejó "sin comprobar": los tres
   números del paso 2 no cambiaron al migrar (38, 38 y 2), la base rechaza una fecha sin versión nombrando el `CHECK` (paso 5), y
   `alembic check` no halla diferencias (paso 6). El ítem queda sin opcionales abiertos.
2. **Residual 1, el texto de `AGENTS.md` §3:** la sesión se lo lleva a David, que lo lee; lo coloca la sesión cuando él lo
   autorice. Al escribir esto, sin autorizar.
3. **Residual 2** (un superadmin acepta la política por otra persona): nota en la fila BE-98 del backlog. **Residuales 3 y 4**
   (las cuentas sin versión; el texto definitivo, con los manuales físicos, el domicilio y su revisión legal): nota en
   `(backlog BE-93)`. **Residual 5** (`staging` y `main` recibirán juntos este cambio y el de BE-74): va en el texto del PR.
   **Residual 6** (el log del servidor): nota en `(backlog A5)`.
4. **Un desliz del plan, sin efecto, que halló el auditor de la fase D:** son cuatro, y no dos (`plan.md:79`), los cuerpos de tests
   que siguen enviando `data_consent` al registro después de la fase E.
5. **Lo que le falta al bloque para el cliente** ("Lo que este ítem le pide al cliente"): nada; vale como está, y lo lleva David
   a la sesión del cliente.

**Nota de la sesión Mentor (26 dic 2026, 14:15), sobre el punto 2:** David leyó el texto del residual 1 y lo autorizó a las 14:14
(literal: "si, autorizo. ve a ello"). La sesión lo colocó en `AGENTS.md` §3: la viñeta de los términos nombra las dos excepciones
a la regla de §5, y después de ella va la viñeta de ADR-0040. Medido antes en una copia: `scripts/check_docs.py`, exit 0.
