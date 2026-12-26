# PLAN — BE-97: Buscar, filtrar y paginar los dos listados de cuentas

> Fuente: `docs/deuda/BE-97/verificacion.md` (confirmada; **rige su adenda del 25 dic**, y sobre la conclusión de arriba).
> Base: `5879fa0`, rama `item/be97`. **Estado: aprobado por David el 25 dic 2026 (10:32), con la enmienda E1** (al final). Se ejecuta encadenado. **Las fases A a E están ejecutadas; la fase F, que añade E2, la aprobó David el 26 dic 2026 (09:03), con E3, y está ejecutada. Las seis fases, en PASS; E4 cierra los opcionales.**
> Calibre medio (adenda, E). Lo medido aquí es una sonda del mecanismo, fuera del repositorio; el plan no se ha corrido.

## Aviso: el encargo de este plan contradecía a la adenda

El encargo decía que David no había contestado las cuatro decisiones de la verificación y pedía planear sobre cuatro
propuestas. **Sí las contestó** (adenda, B; `docs/bitacora/2026-12-25.md`; las dos en el commit `5879fa0`). El plan sigue sus
respuestas, y las propuestas no se usan:

| Punto | Propuesta del encargo | Lo que decidió David el 25 dic | Qué cambiaría del plan con la propuesta |
|---|---|---|---|
| 1 | No paginar | "paginacion va" (08:39) | D pierde `limit` y `offset`, y deja de llevar `!` |
| 2 | Sin tilde no encuentra con tilde | La encuentra, con una columna de búsqueda (08:39, 08:49) | Desaparece B entera, con la migración y la parada; C buscaría sobre tres columnas |
| 3 | Un admin ve a los demás admins | "un admin no ve a los demas admins" (09:41) | Desaparece casi toda A: `visible_roles` conservaría la regla de hoy |
| 4 | La papelera no recibe los filtros | "si la papelera recibe" lo mismo (09:41) | D toca una sola ruta |

## Resumen para aprobación

`GET /usuarios/` y la papelera reciben `search`, `role`, `limit` y `offset`. La búsqueda encuentra un fragmento del nombre
completo o del correo sin mirar mayúsculas, acentos ni la "ñ", en una columna nueva que el modelo mantiene al día. Sin
`limit` llegan 20 cuentas. Un admin ve solo turistas; un superadmin, todo. Cinco fases: visibilidad, columna con su
migración, consulta, rutas y documentos. **Una parada tuya: después de la B,** contra tu PostgreSQL.
**Riesgo principal:** rompe el contrato de las dos rutas; el cliente que hoy lee la lista completa verá 20 cuentas y, si es de
un admin, ningún admin. **No se toca:** quién puede modificar, borrar o recuperar a quién; `UserResponse`; los guards.

**Lo que confirmas al aprobar:**

1. Las seis consecuencias de la adenda (C). Las dos que más se notan: la cuenta del propio admin no sale en su listado, y
   `(backlog A8)` se salda aquí.
2. El texto de ADR-0039 (abajo).
3. La fase A también lleva `!`: el cuerpo tiene la misma forma, pero un admin deja de recibir filas que recibía.
4. La frase de los README sobre lo que un admin no ve ("Jerarquía RBAC") cambia: hoy solo nombra a los superadmins.

## Objetivo y decisiones bloqueadas

Que un admin o un superadmin encuentre una cuenta por nombre, correo o rol, en el listado y en la papelera (HU-11, criterio 1).

1. La búsqueda, el rol, la visibilidad, el estado borrado y la página se resuelven en una sola consulta SQL.
2. **Nombre completo:** `jose nunez` encuentra a "José Núñez Pérez": la columna guarda nombre, apellido y correo seguidos.
3. **Búsqueda vacía o de solo espacios:** equivale a no enviar `search`.
4. **Un admin que filtra por `admin` o `superadmin`** recibe 200 y `[]`, no un error.
5. Los comodines se buscan como letras. Se compara con `LIKE` sobre textos ya normalizados, no con `ILIKE`. Sin extensión.
6. Ningún servicio nombra la columna. No sale en ningún DTO ni en la auditoría.
7. Orden: `id` descendente. La respuesta sigue siendo una lista de `UserResponse`, sin total.

## Análisis del redactor

- **La columna la llena el modelo al guardar,** con un evento de SQLAlchemy (`before_insert` y `before_update` sobre `User`).
  Se descartan `onupdate=`, que en una edición solo ve los campos que cambian, y una columna generada, porque quitar acentos
  no se escribe igual en SQLite y en PostgreSQL. **Sonda** (SQLAlchemy 2.0.48, SQLite): los seis casos de la tabla D responden
  lo esperado; cambiar el apellido actualiza la columna en el mismo `UPDATE`; cambiar solo el teléfono no la toca.
- **La política pasa de comparar dos roles a decir cuáles se ven:** `can_see` desaparece y entra `visible_roles`. Para un
  turista da ninguno; hoy `can_see` le diría que sí, pero ninguna ruta lo pregunta, porque el guard lo rechaza antes.
- **Orden:** A no depende de nada y es la menor en código. C necesita la columna (B) y los roles (A). D necesita la consulta
  (C). E describe lo que dejan. Los docstrings citan ADR-0039, que se escribe en E: las cinco fases van en el mismo PR.
- **Tests que congelan algo:** `tests/test_auth.py:606-616` y `tests/test_user_response.py:90-108` esperan al admin en su propio
  listado; `TestCanSee`, en `tests/test_user_access_policy.py`, fija la regla vieja; `tests/test_models_schema.py` fija las columnas.
  Los tests con mocks de `tests/test_user_service.py` no llaman a los listados.
- **ADR:** ninguno aceptado afirma que un admin vea a otros admins; no hace falta ningún addendum.
- **Riesgo del despliegue:** el CD migra y después cambia la imagen (`.azure-pipelines/cd-pipeline.yml:60-70`). En ese
  intervalo la versión vieja no llena la columna obligatoria: un registro respondería 409, y habría que repetirlo.
- **Etiquetas del 422:** `role` también cambia el mensaje de un rol inválido en el alta y en la edición de cuentas; `raw_field` no
  cambia. La de `search` la muestra el 422 de una búsqueda de más de 150 caracteres (E1).

## Regla de alcance

**Sí:** lo que nombran las cinco fases.
**No:** errores de tecleo, orden por parecido, índices, el total, filtrar por estado, `(backlog BE-94)`, `(backlog D2)`,
`(backlog BE-31)`, mover `PageQuery` de módulo, `AGENTS.md`, `docs/CONTEXT.md`, `docs/PLAN.md` y `docs/backlog.md`.

## Fases

### Fase A — Un admin ve solo cuentas de turista
- **Parada de David: no**
- **Archivos (5):** `app/services/user_access_policy.py`, `app/services/user_service.py`, `tests/test_user_access_policy.py`,
  `tests/test_auth.py`, `tests/test_user_response.py`
- **Cambios exactos:**
  - `visible_roles(self, viewer_role: UserRole) -> frozenset[UserRole]` sustituye a `can_see`: todos los roles para un
    superadmin; para los demás, los de rango estrictamente menor según `_ROLE_RANK`.
  - Los dos listados del servicio filtran con ella, todavía en memoria. Se corrigen sus docstrings.
- **Tests (RED primero):**
  - Unitarios, en lugar de `TestCanSee`: superadmin, los tres roles; admin, solo turista; turista, ninguno.
  - Listado de un admin, con un turista, otro admin, un superadmin y él mismo: solo el turista. Listado de un superadmin: los
    cuatro. Papelera de un admin, con un turista, un admin y un superadmin borrados: solo el turista.
  - Ajuste: `test_user_directory_survives_one_off_rule_record` deja de esperar la cédula del admin.
- **Criterio de aceptación:** los tests nuevos fallaron antes y pasan después; `can_see` no existe; compuerta en verde.
- **Fuera de alcance de esta fase:** la consulta SQL; las reglas `assert_can_*`.
- **Commit:** `feat(users)!: show admins only tourist accounts in the listings`
  ```text
  An admin listed the other admins and their own account, although an admin
  only manages tourists (HU-11). David decided on 25 Dec that the listing
  and the recycle bin show an admin tourist accounts only.

  - user_access_policy: visible_roles says which roles a viewer lists, and
    replaces can_see, which compared one pair of roles.
  - user_service: both listings use it.

  BREAKING CHANGE: GET /usuarios/ and GET /usuarios/admin/eliminados no
  longer return admin accounts to an admin, their own included.
  ```

### Fase B — Cada cuenta guarda su texto de búsqueda
- **Parada de David: sí** (los pasos, abajo)
- **Archivos (5):** `app/models/user.py`, `alembic/versions/b97e2c5a1d40_users_search_text.py`,
  `tests/test_migration_search_text.py`, `tests/test_models_schema.py`, `tests/test_user_search_text.py`
- **Cambios exactos:**
  - `normalize_search_text(text: str) -> str`, en el módulo del modelo: `casefold`, `NFD`, quitar la categoría `Mn` y dejar un
    espacio entre palabras.
  - `search_text: Mapped[str] = mapped_column(Text)`, sin tope de largo (E1) y sin índice, y el evento que la llena con nombre, apellido y correo.
  - Migración `b97e2c5a1d40`, después de `b74c5e1d8a30`: añade la columna vacía, la rellena fila por fila (también las borradas) y
    la deja obligatoria. Lleva su propia copia de la regla: una migración no importa código que puede cambiar. `downgrade` la
    quita. Primera línea de su docstring: `users: the normalized text the account search reads (BE-97)`. Como lee filas, no
    funciona con `alembic --sql`.
- **Tests (RED primero):**
  - Regla: "José", "Núñez Pérez" y `jose.nunez@correo.com` dan `jose nunez perez jose.nunez@correo.com`; espacios de sobra;
    vacío y solo espacios dan `""`.
  - La columna queda bien tras el registro, el alta de un admin y `bootstrap_superadmin`; y tras un `PATCH` del nombre y otro
    del correo. Un `PATCH` del teléfono la deja igual. Ni la respuesta ni la fila de auditoría de la edición la llevan.
  - Migración, con la forma de `tests/test_migration_terms_acceptance.py`: tres cuentas con acentos, una borrada; tras `upgrade`,
    cada texto esperado escrito como literal, la columna no admite vacío y lo demás no cambia; una tabla sin filas también
    sube; `downgrade` quita solo la columna.
  - `"search_text": FrozenColumn("TEXT")` en `EXPECTED` (E1).
- **Criterio de aceptación:** ningún archivo de `app/services/` cambia; la cadena de migraciones tiene una sola cabeza; compuerta
  en verde; y la ronda de David sale como está escrita.
- **Fuera de alcance de esta fase:** consultar la columna.
- **Commit:** `feat(users): keep a normalized search text on every account`
  ```text
  Searching an account by name has to ignore case and accents. ILIKE keeps
  the accents, and unaccent is an extension the three databases would need;
  ADR-0016 already refused one for that reason.

  - models/user: search_text holds the name, the surname and the email
    without case or accents. The model fills it on every insert and update,
    so no service names it.
  - migration: adds the column, fills every account, deleted ones included,
    with its own copy of the rule, and makes it NOT NULL.
  ```

### Fase C — Una sola consulta para los dos listados
- **Parada de David: no**
- **Archivos (3):** `app/repositories/user_repository.py`, `app/services/user_service.py`, `tests/test_user_repository.py`
- **Cambios exactos:**
  - `list_users(self, *, roles: Collection[UserRole], deleted: bool, search: str | None = None, limit: int | None = None,
    offset: int = 0) -> list[User]` sustituye a `get_all_users`. Normaliza `search` con la regla del modelo y, si queda algo,
    compara con `contains(..., autoescape=True)`.
  - Los dos listados del servicio le pasan los roles visibles y `deleted`; desaparecen sus filtros en memoria (`(backlog A8)`).
    La API responde lo mismo que tras la fase A.
- **Tests (RED primero),** sobre el repositorio: solo las borradas o solo las que no lo están; solo los roles pedidos; sin
  roles, lista vacía; `ana_p` no encuentra `anaxp@…`, y `%` no encuentra nada; `search` y `roles` se combinan; `limit` y `offset`
  recorren la lista en `id` descendente sin repetir ni saltar.
- **Criterio de aceptación:** los tests HTTP de los dos listados pasan sin cambiarlos; `get_all_users` no existe; compuerta en verde.
- **Fuera de alcance de esta fase:** los parámetros HTTP.
- **Commit:** `refactor(users): read both account listings with one filtered query`
  ```text
  The listing and the recycle bin read every account and dropped rows in
  Python: the roles the viewer may not see and, in the bin, the accounts
  that are not deleted (backlog A8). A page cut in SQL before that would
  come out incomplete.

  - user_repository: list_users takes the visible roles, the deleted state,
    the search and the page. It receives the roles and does not know the
    rule, which stays in the policy (ADR-0012).
  - user_service: both listings call it. The API answers the same.
  ```

### Fase D — Las dos rutas reciben la búsqueda, el rol y la página
- **Parada de David: no**
- **Archivos (5):** `app/schemas/user.py`, `app/main.py`, `app/services/user_service.py`, `app/api/routers/user.py`,
  `tests/test_user_directory.py`
- **Cambios exactos:**
  - `UserDirectoryQuery(PageQuery)`: `search: str | None = Field(None, max_length=150)` (E1) y `role: UserRole | None = None`. `PageQuery` se importa de
    `app/schemas/reservation.py`.
  - Las dos rutas la reciben como `query: Annotated[UserDirectoryQuery, Query()]` y la pasan a su método del servicio. Con `role`,
    los roles pedidos son la intersección con los visibles; el rol del schema se convierte al del modelo por su valor.
  - `field_dict`: `"search": "búsqueda"` y `"role": "rol"`.
- **Tests (RED primero),** cada uno sobre las dos rutas (en la papelera, con cuentas borradas):
  - Cada fila de la tabla D de la adenda, con sus variantes; y los comodines `ana_p` y `%`.
  - `search` y `role` juntos. Un admin con `role=admin` o `role=superadmin`: 200 y `[]`. Un superadmin, con cada rol, las de ese rol.
  - `role=nope`, `role=` vacío, `limit=0`, `limit=101`, `offset=-1` y un `search` de 151 caracteres (E1): 422, y `raw_field` es
    el parámetro. Un `search` de 150 caracteres, 200.
  - Sin parámetros, con 21 turistas: los 20 más nuevos, en orden. `limit` y `offset` recorren todos sin repetir ni saltar.
  - **La página de un admin sale completa** aunque entre los turistas haya admins y superadmins más nuevos.
  - El listado no trae ninguna cuenta borrada, y la papelera solo trae borradas, también al buscar.
- **Criterio de aceptación:** cada caso comprueba el código y las cédulas exactas; `tests/test_route_guards.py` no cambia; compuerta
  en verde y cobertura de 99,39 % o más.
- **Fuera de alcance de esta fase:** el total de cuentas; la auditoría.
- **Commit:** `feat(users)!: search, filter and page the account listings`
  ```text
  GET /usuarios/ ignored every query parameter and returned all accounts;
  HU-11 asks to search by name or email and to filter by role.

  - schemas: UserDirectoryQuery adds search and role to the page of
    PageQuery; an unknown role, a search over 150 characters or a page
    out of bounds is a 422.
  - user_service: a role the viewer may not see leaves no role to ask for,
    so the answer is an empty list and not an error.
  - router and main: both listings take the same query, and the 422 names
    the new fields in Spanish.

  BREAKING CHANGE: GET /usuarios/ and GET /usuarios/admin/eliminados return
  20 accounts unless limit says otherwise, 100 at most; offset gives the
  rest.
  ```

### Fase E — Los documentos dicen lo que la API hace
- **Parada de David: no**
- **Archivos (3):** `docs/adr/0039-los-listados-de-cuentas-se-buscan-paginan-y-muestran-a-un-admin-solo-turistas.md`,
  `README.md`, `README.es.md`
- **Cambios exactos:** ADR-0039 con el texto de abajo y `<fecha>` por la de aprobación. En cada README, tres líneas:
  - Antes de la línea de `GET /usuarios/admin/eliminados`, una nueva:
    - EN: ``* **`GET /usuarios/?search=nunez&role=tourist&limit=20&offset=0`**: The accounts, newest first (Admins/Superadmins Only). Four optional parameters that combine: `search` finds a fragment of the full name or the email, whatever the case and the accents; `role`; and the page, `limit` (20 by default, 1 to 100) and `offset`. An admin sees only tourists, so any other role answers `[]` (ADR-0039).``
    - ES: ``* **`GET /usuarios/?search=nunez&role=tourist&limit=20&offset=0`**: Las cuentas, de la más nueva a la más antigua (Solo Admins/Superadmins). Cuatro parámetros opcionales que se combinan: `search` encuentra un fragmento del nombre completo o del correo, sin mirar mayúsculas ni acentos; `role`; y la página, `limit` (20 por defecto, de 1 a 100) y `offset`. Un admin ve solo turistas: cualquier otro rol responde `[]` (ADR-0039).``
  - En la de `GET /usuarios/admin/eliminados`, antes del paréntesis final: ", with the same four parameters and the same
    visibility" y ", con los mismos cuatro parámetros y la misma visibilidad".
  - La primera frase de "RBAC Hierarchy" (`README.md:341`) pasa a "The account listings show a standard admin only tourists: no
    superadmin, no other admin and not their own account (ADR-0039)."; la de "Jerarquía RBAC" (`README.es.md:338`), a "Los listados
    de cuentas muestran a un administrador estándar solo turistas: ni superadmins, ni otros admins, ni su propia cuenta (ADR-0039)."
- **Tests:** ninguno; es solo documentación. La comprueban los comandos 8 y 9.
- **Criterio de aceptación:** los textos son los de este plan; compuerta en verde.
- **Fuera de alcance de esta fase:** los demás ADR y `docs/ERS.md`.
- **Commit:** `docs(users): record the account search and visibility in ADR-0039`
  ```text
  ADR-0039 owns three rules: how an account is searched and why with a
  column instead of an extension, that both listings page, and that an
  admin sees only tourists. The READMEs list the parameters and stop saying
  that only superadmins are hidden from an admin.
  ```

### Fase F — Un valor que PostgreSQL rechaza responde 422, y dos docstrings al día (E2)
- **Parada de David: no**
- **Archivos (4):** `app/schemas/reservation.py`, `app/schemas/user.py`, `app/api/routers/user.py`,
  `tests/test_query_parameter_limits.py` (nuevo)
- **Cambios exactos:**
  - `app/schemas/reservation.py`, dos líneas y nada más:
    ```python
        offset: int = Field(0, ge=0, le=2**63 - 1)  # the largest integer PostgreSQL takes
        cedula: str | None = Field(None, pattern=r"^[^\x00]*$")  # no NUL, which PostgreSQL refuses
    ```
    La primera, en `PageQuery`, vale para las cuatro rutas que la usan; la segunda, en `ReservationFilters`.
  - `UserDirectoryQuery.search`, en `app/schemas/user.py`: `Field(None, max_length=150, pattern=r"^[^\x00]*$")`. Su docstring
    añade, tras "the email.": "It takes no null character, which PostgreSQL refuses."
  - `app/api/routers/user.py`: las dos frases que empiezan por "Delegates hierarchical visibility rules to UserService so" pasan
    a los dos textos de E2 (O1), tal cual. Nada más en ese archivo.
- **Tests (RED primero),** los 16 casos en el archivo nuevo, porque tocan rutas de dos routers y repartirlos en los tres archivos de test
  que ya existen pasaría de cinco:
  - Carácter nulo, solo (`"\x00"`) y en medio (`"a\x00b"`), en `search` de las dos rutas de cuentas y en `cedula` de
    `GET /reservas/`: 422, y `raw_field` es el parámetro (6 casos).
  - `offset=9223372036854775808` en las cuatro rutas: 422, y `raw_field` es `offset` (4).
  - `offset=9223372036854775807` en las cuatro, cada una con una fila que sin `offset` sí sale: 200 y `[]` (4).
  - `search="jose\nnunez"` en las dos de cuentas, con "José Núñez" y otra cuenta: 200 y solo la cédula de José (2).
  - **Sonda** (copia de `c2a2591` fuera del repositorio, SQLite): sin el código, `10 failed, 6 passed`; los seis que pasan son los de
    200, que fijan lo que no debe cambiar. En SQLite el carácter nulo da 200 y no 500, y el `offset` de más sale como
    `OverflowError`, no como respuesta. Con el código, los 16 pasan y la suite entera da `1713 passed`, 99,48 %.
- **Criterio de aceptación:** los diez casos de 422 fallaron antes y pasan después; ningún test existente cambia; compuerta en
  verde y cobertura de 99,48 % o más; los comandos 1 a 14 de la "Verificación final" dan lo esperado.
- **Fuera de alcance de esta fase:** `GET /auditoria/` `(backlog BE-94)`; el carácter nulo en los cuerpos JSON; mover `PageQuery` de
  módulo; los README.
- **ADR-0039 no necesita addendum:** su punto 4 ya da 422 a "una página fuera de rango", y rechazar el carácter nulo no cambia ni
  contradice ninguna de sus decisiones.
- **Commit:** `fix(schemas): answer 422 to a query value PostgreSQL refuses`
  ```text
  A null character in a search or in a cedula, and an offset over
  2**63 - 1, reached the query, and PostgreSQL refused them: the API
  answered 500. Both were reproduced on 25 Dec.

  - schemas/reservation: PageQuery caps offset, so the four listings that
    use it answer 422; the cedula filter takes no null character.
  - schemas/user: neither does the search of the account listings.
  - routers/user: the docstrings of those two listings say what an admin
    retrieves since ADR-0039, tourist accounts only.

  GET /auditoria/ has the same two gaps, which stay in backlog BE-94.
  ```

## Pasos de David (`cmd`, después de la auditoría de la fase B y antes de la C)

En `C:\projects\ecotur-asoprado`, con el contenedor `ecotur_postgres` encendido. Un comando por bloque. No corrí estos pasos.
**Detiene la ronda lo que va en negrita.**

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
Esperado: los dos dicen `b74c5e1d8a30`. **Si no coinciden, se detiene.**

**2. Tus cuentas antes de migrar.** Anota los dos números:
```cmd
Q "SELECT count(*) AS cuentas, count(deleted_at) AS borradas FROM users;"
```

**3. La migración:**
```cmd
venv\Scripts\python.exe -m alembic upgrade head
```
Esperado: una línea `Running upgrade b74c5e1d8a30 -> b97e2c5a1d40`. **Si da un error, se detiene;** PostgreSQL la deshace entera.

**4. La columna:**
```cmd
Q "SELECT id, first_name, last_name, email, search_text, deleted_at IS NOT NULL AS borrada FROM users ORDER BY id;"
```
Esperado: en cada fila, también en las borradas, `search_text` es el nombre, el apellido y el correo, en minúsculas, sin acentos y
con "n" por "ñ". **Si una no lo es, se detiene.**
```cmd
Q "SELECT count(*) AS cuentas, count(deleted_at) AS borradas, count(search_text) AS con_texto FROM users;"
```
Esperado: los dos números del paso 2, y `con_texto` igual a `cuentas`. **Si no, se detiene.**

**5. El modelo y la base dicen lo mismo:**
```cmd
venv\Scripts\python.exe -m alembic check
```
Esperado: `No new upgrade operations detected.` **Si dice otra cosa, se detiene.**

**Si vuelves a una rama sin esta migración,** antes, desde esta: `venv\Scripts\python.exe -m alembic downgrade -1`. Solo quita la
columna. Sin ese paso, el código viejo no puede crear cuentas en tu base.

## Texto de ADR-0039
```markdown
# ADR-0039 — Los listados de cuentas se buscan en una columna normalizada, se paginan y muestran a un admin solo turistas

- **Estado:** aceptado (David, <fecha>, al aprobar el plan de BE-97)
- **Propuesta:** Claude, `plan-redactor` (25 dic 2026), sobre las decisiones de David en la adenda de la verificación de
  BE-97 (25 dic)
- **Ubicación en el repo:** `docs/adr/0039-los-listados-de-cuentas-se-buscan-paginan-y-muestran-a-un-admin-solo-turistas.md`
- **Origen:** backlog BE-97 y A8; HU-11, criterio 1 (`docs/ERS.md`). Relación: ADR-0012 (la política decide lo que depende
  del dato), ADR-0016 (el correo en minúsculas y el precedente de no usar una extensión), ADR-0021 (auditoría), ADR-0031
  (la paginación de las reservas).

## Contexto

`GET /usuarios/` devolvía todas las cuentas e ignoraba cualquier parámetro. El ERS pide buscar por nombre o correo y
filtrar por rol. Los nombres se guardan con acentos, y quien busca no siempre los escribe: `ILIKE` no los iguala, y en
SQLite, donde corre la suite, tampoco iguala "Á" con "á". Además, un admin veía a los demás admins, aunque solo puede
gestionar turistas, y esa regla se aplicaba en Python después de traer todas las filas: una página cortada en SQL
habría salido incompleta.

## Decisión

1. **Cada cuenta guarda su texto de búsqueda en `users.search_text`:** el nombre, el apellido y el correo, en ese orden y
   separados por un espacio, en minúsculas, sin acentos (la "ñ" queda como "n") y con un solo espacio entre palabras.
2. **La columna la llena el modelo `User` al guardar.** Ningún servicio la nombra, no sale en ninguna respuesta ni en la
   auditoría, y una cuenta borrada la conserva.
3. **Una búsqueda encuentra la cuenta si lo buscado, pasado por la misma regla, es un fragmento de ese texto.** `%` y `_` se
   buscan como letras. Una búsqueda vacía o de solo espacios equivale a no buscar.
4. **`GET /usuarios/` y `GET /usuarios/admin/eliminados` reciben lo mismo:** `search`, `role`, `limit` (20 por defecto, de 1 a
   100) y `offset`, todos opcionales y combinables. Un rol desconocido, una búsqueda de más de 150 caracteres o una página
   fuera de rango es 422. El orden es `id` descendente y la respuesta no trae el total.
5. **Un admin ve solo cuentas de turista en los dos listados:** ni superadmins, ni otros admins, ni la suya, que sigue en
   `GET /usuarios/mi-perfil`. Un superadmin ve los tres roles. Quien filtra por un rol que no ve recibe 200 y una lista vacía.
6. **La política dice qué roles se ven y el repositorio los recibe.** La visibilidad, el estado borrado, la búsqueda y la
   página van en la misma consulta.

## Consecuencias

- Rompe el contrato de las dos rutas: sin `limit` llegan 20 cuentas y no todas, y un admin deja de recibir admins.
- **En el despliegue que lleva esta migración,** entre que la base migra y la aplicación cambia de imagen, la versión
  anterior no llena `search_text`, que es obligatoria: crear una cuenta falla en ese intervalo y se repite después. Se
  prefiere eso a darle a la columna un valor vacío por defecto, que dejaría cuentas que ninguna búsqueda encuentra.
- SQLite y PostgreSQL comparan dos textos ya normalizados, así que la suite prueba la misma búsqueda que corre en
  producción.
- **Límites declarados.** No hay índice: cada búsqueda lee la tabla entera. Quien escriba el nombre o el correo por SQL,
  fuera del modelo, deja la columna sin poner al día. Un fragmento puede coincidir entre dos campos: `perez jose` encuentra
  a José Pérez, `jose@correo.com`. No se corrigen errores de tecleo.
- Cambiar la regla de normalización exige una migración que vuelva a llenar la columna.

## Alternativas consideradas

1. **`unaccent`, `citext` o `pg_trgm`.** No elegida por David: son extensiones que habría que habilitar en las tres bases, y
   no existen en SQLite. Es la razón con la que ADR-0016 descartó `citext`.
2. **`ILIKE` sobre las tres columnas.** No elegida: distingue los acentos y no encuentra un nombre completo.
3. **Filtrar en el cliente sobre la lista completa.** No elegida por David (24 dic): obliga a descargar todas las cuentas.
4. **No paginar.** No elegida por David: la auditoría y las reservas ya paginan.
5. **Que un admin siga viendo a los demás admins.** No elegida por David: no puede gestionarlos.
6. **Un 403 a quien filtra por un rol que no ve.** No elegida por David: la petición es válida y no hay nada que mostrarle.

## Evidencia

- `docs/deuda/BE-97/verificacion.md`: los parámetros ignorados, los acentos, los comodines y el nombre completo, medidos.
- `docs/deuda/BE-97/plan.md`: la sonda del mecanismo de la columna.
```

## Lo que este ítem le pide al cliente
- `GET /usuarios/` y `GET /usuarios/admin/eliminados` reciben `search`, `role`, `limit` y `offset`, opcionales y combinables.
- **Sin `limit` llegan 20 cuentas.** El máximo es 100. La página siguiente se pide con `offset`; si llegan menos de `limit`, no hay
  más. La respuesta no trae el total.
- **Un admin ya no recibe admins, superadmins ni su propia cuenta.** Con `role=admin` recibe 200 y `[]`.
- 422 si el rol no existe, si `search` pasa de 150 caracteres o si la página está fuera de rango. **"Todos los roles" es no enviar `role`:** `role=` vacío es 422. `search`
  vacío sí se admite.
- La búsqueda se vuelve a pedir al escribir, tras una pausa corta, con `offset` otra vez en 0.

## Verificación final
```bash
# 1. Lo que se reemplaza ya no existe → sin salida
grep -rnE "\bcan_see\b|\bget_all_users\b" app tests --include=*.py
# 2. La columna solo la nombran el modelo y el repositorio → esos dos archivos
grep -rl "search_text" app --include=*.py
# 3. La única búsqueda parcial → 1 línea, en user_repository.py
grep -rnE "ilike\(|icontains\(|\.like\(|\.contains\(" app --include=*.py
# 4. Las dos rutas reciben los parámetros → 2
grep -c "query: Annotated\[UserDirectoryQuery, Query()\]" app/api/routers/user.py
# 5. Etiquetas del 422 → 2
grep -cE '"(search|role)": "(búsqueda|rol)"' app/main.py
# 6. Una sola migración nueva → 1 línea, b97e2c5a1d40
git diff --name-only --diff-filter=A 5879fa0 HEAD -- alembic
# 7. Lo que no se toca → sin salida
git diff --name-only 5879fa0 HEAD -- app/api/dependencies.py app/services/superadmin_bootstrap.py app/services/audit_service.py tests/conftest.py tests/test_route_guards.py pyproject.toml constraints.txt
# 8. El ADR, y ninguna <fecha> sin poner → el archivo; sin salida
ls docs/adr/0039-*.md
grep -n "<fecha>" docs/adr/0039-*.md
# 9. Los README → 2 y 2; y sin salida (la frase vieja)
grep -c "ADR-0039" README.md README.es.md
grep -nE "dynamically obscured|dinámicamente ofuscadas" README.md README.es.md
# 10. Compuerta → código 0 y cobertura de 99,39 % o más
./venv/Scripts/python.exe scripts/check.py
# 11. El carácter nulo se rechaza en los dos campos (E2) → 2 líneas: cedula, en reservation.py, y search, en user.py
grep -rnF '[^\x00]*$' app --include=*.py
# 12. El tope de offset (E2) → 1 línea, en app/schemas/reservation.py
grep -rnF 'le=2**63 - 1' app --include=*.py
# 13. De reservation.py solo cambian esas dos líneas (E2) → 2 añadidas y 2 quitadas
git diff --numstat 5879fa0 HEAD -- app/schemas/reservation.py
# 14. Los docstrings de las dos rutas (E2) → 2; y sin salida (la frase vieja)
grep -c "tourist accounts only, and a superadmin every role" app/api/routers/user.py
grep -rnE "cannot retrieve (soft-deleted )?superadmin" app --include=*.py
```

## Residuales
- **Sin índice:** con muchas cuentas, cada búsqueda lee la tabla entera. Declarado en ADR-0039; sin fila propuesta.
- **Una escritura por SQL, fuera del modelo,** deja la columna sin poner al día; la siguiente edición de esa cuenta la corrige.
  Lo mismo le pasa a una cuenta que la versión vieja edite entre la migración y el cambio de imagen.
- **Un fragmento a caballo entre dos campos** coincide (`perez jose`). Aceptado en la adenda, D.
- **El largo de la columna:** retirado por E1. La regla alarga un correo con letras no latinas o "ß" (sonda: uno de 73
  caracteres pasa a 137); con `Text` cabe siempre.
- **`PageQuery` vive en el módulo de reservas** y desde este ítem la usa también el de usuarios. Si `(backlog BE-94)` la necesita, es
  el momento de darle módulo propio.
- **Para el cierre (sesión Mentor):** las filas de BE-97 y de A8, y PLAN §2b. **`AGENTS.md` §3** no tiene línea para ADR-0039:
  David decide si la añade en el PR.

## Referencias
Context7 no estuvo disponible en esta sesión (no conectó): no hay enlaces consultados. Se comprobó por ejecución en el `venv/`:
- SQLAlchemy · 2.0.48 · eventos `before_insert` y `before_update`, `contains(autoescape=True)` e `in_()` con lista vacía.
- FastAPI · 0.135.1 · modelo de parámetros con `Query()`: `role=` vacío da 422 y `search=` vacío llega como `""`. El repositorio ya
  usa esta forma en `app/api/routers/reservation.py:139`.

## Enmiendas aprobadas

### E1 — Aprobación de David, con tres retoques (25 dic 2026, 10:32; escrita por la sesión Mentor a las 10:33)

- **Frases literales de David:** (10:18) "ok, de R1  a R3 vamos con tus recomendaciones"; (10:32) "si, confirmo los 5 puntos
  del plan." La segunda responde a la pregunta de la sesión Mentor: "¿Confirmas los cinco y apruebas el plan con R1, R2 y
  R3?"
- **Qué aprueba:** el plan que entregó el planificador (`md5` de ese archivo: `df11b1e3ec0daa1a44309f6613e2b53a`), con
  sus cinco fases; y con él, **ADR-0039, aceptado el 25 dic 2026.** Donde su texto dice `<fecha>`, se escribe
  `25 dic 2026`.
- **Confirmado por David, de "Lo que confirmas al aprobar":** las seis consecuencias de la adenda (la cuenta del propio
  admin no sale en su listado; `(backlog A8)` se salda aquí); el texto de ADR-0039; que la fase A lleva `!`; y la frase
  nueva de "Jerarquía RBAC" de los dos README.
- **R1 — La columna es `Text`, sin tope de largo** (antes, `String(352)`). La regla alarga un correo con letras no
  latinas, y junto a nombres largos no cabía: PostgreSQL habría rechazado la cuenta. El número era de la adenda (D), que
  contó los nombres y no el correo. Cambia, en la fase B: el modelo, la migración (`sa.Text()`) y la fila de
  `EXPECTED` (`FrozenColumn("TEXT")`, como `description`, `tests/test_models_schema.py:93`). Sale el residual.
- **R2 — `search` admite 150 caracteres como mucho;** más es 422, con `raw_field` igual a `search` y la etiqueta
  "búsqueda". 150 es el largo de la columna más larga de las tres, el correo. El largo se cuenta sobre lo enviado, antes
  de normalizar. Medido por la sesión Mentor fuera del repositorio (FastAPI 0.168.4, no la del repositorio): 150
  caracteres, 200; 151, 422 de tipo `string_too_long` en `["query", "search"]`; igual con "ñ". Cambia, en la fase D: el
  DTO, un caso de test y el cuerpo del commit; y, en el texto de ADR-0039, su punto 4. Los README no cambian.
- **R3 — La columna sigue obligatoria y sin valor por defecto,** como la traía el plan: David elige el fallo visible
  durante el despliegue sobre una cuenta que ninguna búsqueda encuentra. Solo añade una consecuencia al texto de
  ADR-0039.
- **Hecho en sitio por la sesión Mentor,** con once sustituciones exactas, cada una comprobada como única: la línea de
  estado de la cabecera; el "Análisis del redactor" (etiquetas del 422); las fases B y D; el texto de ADR-0039 (punto 4 y
  consecuencias); "Lo que este ítem le pide al cliente"; y "Residuales". Cada sitio lleva "(E1)" donde cabe.
- **No vuelve al planificador:** no mueve fases ni archivos, y no cambia ningún comando de la "Verificación final".
- **Cómo se ejecuta:** encadenado, con `/implementar-item BE-97`. Se detiene tras la auditoría de la fase B, para la
  ronda de David contra su PostgreSQL; después, otra vez `/implementar-item BE-97`. Los hallazgos opcionales no se
  resuelven durante la corrida: los resuelven David y la sesión Mentor al final, uno por uno, antes del PR.
- **Para el auditor de cada fase (calibre medio, adenda de la verificación, E):** tu protocolo tal cual, que es la
  compuerta, el plan contra el diff y, en la última fase, la "Verificación final". Sin mutantes ni mediciones en una
  copia: este ítem no los pide.
- **Contraste de la sesión Mentor, de lectura:** el plan entero contra la adenda. Comprobado contra el repositorio: la
  migración cuelga de la última (`b74c5e1d8a30`); los nombres de la ronda son los de `docker-compose.yml:23-28`; las dos
  frases de los README están en las líneas que el plan cita; y ningún sitio de `app/` escribe cuentas por SQL directo.
  No ejecutó nada del repositorio.

### E2 — Los tres opcionales, resueltos por David; añade una fase (25 dic 2026, 15:37; escrita por la sesión Mentor a las 15:47)

- **Frase literal de David (15:37):** "ok, O1 vamos con lo que recomiendas, O2 y O3 los resolvemos aqui de una, y haz tu
  la ronda que me propones". Responde a los tres opcionales de `gaps.md` (uno de la fase A y dos de la D), que la sesión
  Mentor le llevó a las 15:16, cada uno con su caso y sus opciones.
- **Antes, la ronda contra PostgreSQL** (`docs/deuda/BE-97/ronda-postgres.md`; David la corrió a las 15:45): las 81
  comprobaciones de búsqueda, rol, visibilidad y páginas pasan en su base. Y reproduce los dos opcionales de la D, que
  hasta entonces eran una lectura del código.
- **O1 — Los docstrings de las dos rutas** (`app/api/routers/user.py`, las dos frases que empiezan por "Delegates
  hierarchical visibility rules"). David aprobó este texto, que la fase coloca tal cual. En `listar_usuarios`:
  ```
      Delegates hierarchical visibility rules to UserService: a standard admin
      retrieves tourist accounts only, and a superadmin every role (ADR-0039).
  ```
  En `listar_usuarios_eliminados`:
  ```
      Delegates hierarchical visibility rules to UserService: a standard admin
      retrieves soft-deleted tourist accounts only, and a superadmin every role
      (ADR-0039).
  ```
- **O2 — Un carácter nulo en un texto de consulta responde 422, no 500.** Medido en PostgreSQL: `?search=%00` y
  `?search=a%00b` dan 500 (`CharacterNotInRepertoireError`) en las dos rutas de cuentas, y `?cedula=%00` da el mismo 500
  en `GET /reservas/`, donde ya pasaba. Se arregla en los tres sitios: `UserDirectoryQuery.search` y
  `ReservationFilters.cedula`. Un salto de línea, una "ñ" o cualquier otro carácter siguen pasando.
- **O3 — `offset` tiene máximo: 9223372036854775807** (2**63 - 1, el mayor entero que la base recibe). Medido en
  PostgreSQL: ese valor responde 200 y el siguiente, 500 (`DataError`), en `GET /usuarios/` y en `GET /reservas/`; en
  SQLite el corte es el mismo. El tope va en `PageQuery` (`app/schemas/reservation.py:103`), así que vale para las
  cuatro rutas que la usan: `GET /usuarios/`, `GET /usuarios/admin/eliminados`, `GET /reservas/` y `GET /reservas/mias`.
  Más que eso, 422. **Rige sobre la "Regla de alcance" y sobre el comando 7 de la "Verificación final":**
  `app/schemas/reservation.py` sí se toca, en esas dos líneas y nada más.
- **Medido por la sesión Mentor, fuera del repositorio,** con las versiones del repositorio y sobre SQLite:
  `Field(0, ge=0, le=2**63 - 1)` en `offset` y `pattern=r"^[^\x00]*$"` en `search` y en `cedula`. Con eso: el carácter
  nulo da 422, con `raw_field` igual a `search` o a `cedula` y el mensaje de formato inválido del manejador
  (`app/main.py`); `offset` de 2**63 y de 10**30 dan 422, con `raw_field` igual a `offset`, en las cuatro rutas; y
  `offset` de 2**63 - 1, una búsqueda con salto de línea y una cédula normal dan 200. Es una forma medida, no un parche
  dictado: si el planificador ve otra mejor, la propone en una línea.
- **Contrato:** una petición que respondía 500 responde 422. No rompe nada: el commit no lleva `!`.
- **Fuera de esta enmienda:** los parámetros de `GET /auditoria/` (`app/api/routers/audit.py:12-21`: su `offset` no
  tiene máximo y sus dos textos no descartan el carácter nulo), que van con `(backlog BE-94)`, el ítem que rehace esa
  consulta; el carácter nulo en los cuerpos JSON; y mover `PageQuery` de módulo.
- **Para el planificador** (calibre chico para este añadido): escribe la fase nueva con tu plantilla, después de la E, sin
  tocar el texto de las fases A a E, que están ejecutadas. Una fase si cabe en 5 archivos; si no, dos. Tests RED
  primero, por caso: el carácter nulo, solo y en medio de un texto, en `search` de las dos rutas de cuentas y en `cedula`
  de `GET /reservas/`, 422 con su `raw_field`; un salto de línea en `search`, 200; `offset` de 9223372036854775807, 200, y
  de 9223372036854775808, 422, en las cuatro rutas. `Parada de David: no`. Ajusta la "Verificación final" (el comando
  7 deja de nombrar `app/schemas/reservation.py`; añade lo que compruebe esta fase) y `progress.json` (la fase nueva,
  `pending`, y `current_target`). Di en una línea si ADR-0039, ya escrito, necesita un addendum por el 422 del carácter
  nulo; si lo necesita, su texto va literal en el plan. Los README no cambian.
- **Cómo se ejecuta:** David aprueba la fase nueva y lanza `/implementar-item BE-97`, que la corre con su auditoría.

### E3 — Aprobación de la fase F (26 dic 2026, 09:03; escrita por la sesión Mentor a las 09:03)

- **Frase literal de David (09:03):** "apruebo". Responde a la pregunta de la sesión Mentor: "¿Apruebas la fase F así?"
- **Qué aprueba:** la fase F como la escribió el planificador el 25 dic a las 16:20 (`md5` de `plan.md` con ella y antes
  de esta enmienda: `6a74d23aa23546c3c0fdcbf58fb1a56d`), con sus cuatro archivos y sus 16 casos de test; los comandos 11 a 14
  y el comando 7 nuevo de la "Verificación final"; y `progress.json` con `Fase_F` pendiente.
- **Confirmado por David al aprobar:** ADR-0039 no recibe addendum; y `app/schemas/reservation.py` se toca en dos líneas
  y nada más (el máximo de `offset` y el filtro `cedula`). Los parámetros de `GET /auditoria/` quedan para
  `(backlog BE-94)`.
- **Único cambio al texto que entregó el planificador:** la línea de estado de la cabecera.
- **Cómo se ejecuta:** `/implementar-item BE-97`, que corre la fase F con su auditoría. Sin parada de David.
- **Para el auditor de la fase F (calibre chico):** tu protocolo tal cual, que es la compuerta, el plan contra el diff y
  la "Verificación final" entera, con sus 14 comandos, porque vuelve a ser la última fase. Sin mutantes ni mediciones
  en una copia.
- **Contraste de la sesión Mentor, de lectura:** la fase F contra E2: los mismos tres arreglos, con la forma que la
  sesión midió el 25 dic. Comprobado leyendo que los comandos 13 y 14 dan lo que dicen con los textos de E2. No ejecutó
  nada del repositorio.

### E4 — Los dos opcionales de la fase F van a una fila nueva; el ítem queda sin opcionales abiertos (26 dic 2026, 09:24; escrita por la sesión Mentor a las 09:31)

- **Frase literal de David (09:24):** "FILA EN EL BACKLOG, SE HACE DE ULTIMAS, COMO RONDA DE "ASEGURAMIENTO FINAL DE LA
  CALIDAD", ANOTALO ASI." Responde a los dos opcionales de la auditoría de la fase F (`gaps.md`): `service_id` sin
  máximo en los filtros de `GET /reservas/`, y `created_to=9999-12-31`, que rompe el cálculo del día siguiente. Los dos
  son anteriores a este ítem y de reservas.
- **Qué decide:** no se arreglan aquí. Van a `(backlog BE-99)`, un barrido de todas las entradas que un DTO admite y que
  fallan más adentro, que se hace al final del bloque. No cambia ninguna fase ni ningún archivo de `app/` o de `tests/`.
- **Los tres opcionales de las fases A y D:** resueltos por la fase F (`e1d18d7`), como dice su auditoría.
- **Lo que la auditoría de la fase F dejó "no comprobado", comprobado después:** David corrió otra vez el guion de la
  ronda contra su PostgreSQL (26 dic, 09:24), sobre `7bb49e1`: las 81 comprobaciones pasan, y las seis peticiones que el
  25 dic respondían 500 responden 422 (`docs/deuda/BE-97/ronda-postgres.md`, segunda corrida).
- **Fuera del plan, autorizado por David (09:24):** la viñeta de `AGENTS.md` §3 para ADR-0039, que coloca la sesión
  Mentor con el cierre del ítem.
- **Estado del ítem:** las seis fases, ejecutadas y auditadas en PASS; ningún opcional abierto. Sigue el PR.
- **Fe de erratas (26 dic 2026, 10:38; sesión Mentor):** arriba dice "las seis peticiones"; **son siete.** Contadas en
  `ronda-postgres.md`: tres con el carácter nulo en `search`, dos con `offset` en las cuentas, una con `offset` en
  `GET /reservas/` y una con el carácter nulo en `cedula`. Las siete respondían 500 el 25 dic y responden 422 el 26.
  El mismo error está en el cuerpo del commit `d551f2f`, que no se reescribe.
