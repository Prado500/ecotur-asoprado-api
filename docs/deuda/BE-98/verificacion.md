# Verificación — BE-98: el backend no sirve la política de tratamiento de datos personales

**Veredicto:** confirmada
**Fuente del ítem:** `docs/backlog.md:156` (§A, fila BE-98); bitácora `2026-12-25` (`:28-29`, `:48-49`); `docs/CONTEXT.md:470`
**Fecha:** 26 dic 2026

## Qué describe el ítem
El registro obliga a aceptar la política de tratamiento de datos personales con un booleano, `data_consent`, y ninguna
ruta sirve el texto que se acepta ni se guarda qué versión se aceptó. Los términos y condiciones sí lo tienen desde
BE-74 (ADR-0037).

**Ya decidido por David (25 dic, 08:25 y 08:28); no se vuelve a preguntar:** la política la sirve el backend, con su
texto y guardando qué versión aceptó cada turista, como ADR-0037 hizo con los términos; trae migración y ADR; es el
primer ítem emergente del cliente. La fila y la bitácora añaden que se confirma en la adenda.

## Evidencia en el código
**No existe nada de la política:** ni texto, ni versión, ni ruta, ni columna. El patrón 1 da cuatro líneas en `app/`,
`tests/` y `alembic/`, y las cuatro nombran a `data_consent`. En `origin/staging` y `origin/main` tampoco.

**Lo que existe, `data_consent`: 9 líneas en 6 archivos de `app/`.**
- `app/schemas/user.py:95` — `data_consent: bool = Field(..., description="Aceptación de la Ley 1581 …")`, en `UserCreate`.
- `app/schemas/user.py:118-128` — `check_consent`: `false` es 422 ("Debe aceptar la política de tratamiento de datos…").
- `app/models/user.py:77` — `Mapped[bool]`, `default=False`: sin fecha ni versión. `:90`, comentario que lo separa de los términos.
- `app/services/user_service.py:126` — `register_tourist` lo copia; `:529`, `create_administrative_account` también.
- `app/services/superadmin_bootstrap.py:61` y `app/cli/bootstrap_superadmin.py:89` — `data_consent=True`, fijo (ADR-0015, punto 5).
- `app/main.py:54` — su nombre en los 422, "tratamiento de datos personales".
- **Se escribe y nadie lo lee:** ningún repositorio, política, consulta ni DTO de salida lo usa. Login, reservas y pagos no lo miran.
  Tampoco va en la auditoría: la fila `CREATE` del registro lleva solo `accepted_terms_version` (`app/services/user_service.py:142`).

**Medido** (los DTO, en una copia `git archive` del `HEAD`): ausente, `null`, `false`, `0` y `"false"` son 422; **`1`, `"true"`,
`"yes"` y `"on"` pasan como `True`**, porque el campo no es estricto. Un campo desconocido se descarta sin aviso.

**El precedente, que es lo que falta aquí** (BE-74, ADR-0037):
- `app/core/terms.py:14-45` — `Terms(version, text)` y `CURRENT_TERMS`, `borrador-1`.
- `app/schemas/terms.py:4-16` — `TermsResponse`. `app/api/routers/user.py:72-82` — `GET /usuarios/terminos`, pública.
- `app/schemas/user.py:131-149` — `TouristRegistration(UserCreate)`, con `accepted_terms_version`; `UserCreateByAdmin` (`:152`) no la recibe.
- `app/services/user_service.py:105-109` — 409 antes de leer la base; `:117` y `:128-130` — fecha del servidor y versión, en el mismo `INSERT`.
- `app/core/exceptions.py:356` y `app/main.py:164` — `TermsVersionNotCurrentError`, 409.
- `app/models/user.py:61-64` y `:92-93` — `CHECK` y dos columnas; `alembic/versions/b74c5e1d8a30_users_terms_acceptance.py`.
- `tests/test_terms.py:20-51` — huella por versión, ancho de la columna y la ruta.

## Afirmaciones de las fuentes, contrastadas
| Afirmación | Resultado |
|---|---|
| Fila: `data_consent` está en `app/schemas/user.py:95` | Cierta. La bitácora del 25 dic dice `:94`, que era su línea antes de BE-97 |
| Fila: del tratamiento de datos "solo existe" ese campo | Incompleta: son 9 líneas en 6 archivos, con la columna, dos servicios y el comando |
| Fila: da 422 si llega en falso (`:118-127`) | Cierta, y se queda corta: también ausente y `null`; en cambio `1` y `"yes"` pasan |
| Fila: ninguna ruta sirve un texto | Cierta |
| Fila: es el criterio de la HU-01 (`docs/ERS.md:85`) | **Matiz importante.** Lo que `:85-86` pide es que el formulario exija la aceptación antes de crear la cuenta, y el backend ya lo hace; la bitácora del 24 dic (`:57`) da la HU-01 por cumplida. **Lo que falta está en RNF-01 (`:336-338`), que la fila no cita** (`:86` remite a él): "un apartado visible de 'Términos, Condiciones y Políticas de Privacidad' que adapte los manuales físicos de la entidad" a la Ley 1581 |
| Fila: el definitivo es de ASOPRADO | Coincide con RNF-01, que además dice que hay **manuales físicos** de donde sale. Ningún documento del repositorio los trae |
| Fila: "las cuentas que ya aceptaron con el booleano" | **No todas aceptaron:** `true` lo lleva también toda cuenta creada por un superadmin (lo envía él) y la del comando (lo fija el código) |
| Trae migración | Cierta: `users` no tiene columna que lo guarde. Cabeza actual, `b97e2c5a1d40` |

## Ficheros afectados (mapa completo)
Según lo decidido. Los marcados con (P-n) dependen de una pregunta abierta.

**`app/`**
- `app/core/terms.py`, o un módulo hermano — el texto y su versión (P1).
- `app/schemas/terms.py`, o uno hermano — el DTO de salida, si no se reutiliza `TermsResponse`.
- `app/api/routers/user.py` — la ruta pública y el docstring de `registrar_turista` (P5).
- `app/schemas/user.py` — el campo en `TouristRegistration` (P3); `data_consent` (P4).
- `app/services/user_service.py` — la comprobación, las columnas y la fila `CREATE` (P3, P7).
- `app/core/exceptions.py` y `app/main.py` — si lleva excepción propia (P3); la etiqueta del campo en `field_dict` (`app/main.py:47-74`).
- `app/models/user.py` — dos columnas y su `CHECK`; el comentario de `:89-91`.
- `app/services/superadmin_bootstrap.py` y `app/cli/bootstrap_superadmin.py` — solo si cambian (P2, P4).

**`alembic/`** — una migración nueva, hija de `b97e2c5a1d40`.

**`tests/`**
- Cuerpos de registro, 6 archivos: `test_auth.py`, `test_email_case.py`, `test_user_response.py`, `test_user_search_text.py`,
  `test_user_service.py`, `test_verification_resend.py`.
- Esquema: `test_models_schema.py` (columnas en `:72-90`, `CHECK` en `:166-171`).
- **`test_migration_terms_acceptance.py:122`** exige que, tras bajar la migración de BE-74, `users` tenga un solo `CHECK`: falla con uno nuevo (medido).
- `test_route_guards.py` — `PUBLIC_ROUTES` (`:98`) y `_ANONYMOUS_ON_PUBLIC_ROUTE` (ADR-0012). `test_domain_error_handler.py:58`, si hay excepción nueva.
- `test_terms.py`, o uno hermano, para la huella; y un test de la migración nueva.
- Solo si el campo llega a las cuentas administrativas: `test_bootstrap_superadmin_command.py`, `test_superadmin_bootstrap.py`,
  `test_config.py`, `test_unit_of_work.py`, `test_user_access_policy.py`.

**Documentos** — `README.md:237-238` y `:257-258`; `README.es.md:234-235` y `:254-255`; ADR nuevo (el siguiente libre es 0040);
`AGENTS.md:84-90`, que cambia un humano por PR.

**No hay semillas** (`seed`, `.sql`, colecciones de peticiones): `git ls-files` no lista ninguna. **El cliente** está en otro repositorio.

## Rincones no mencionados por la fuente
1. **La regla "la única excepción" deja de ser cierta.** `AGENTS.md:86-87`, ADR-0037 punto 3 y `tests/test_terms.py:6-8` dicen que
   la huella de los términos es la única aserción permitida sobre un texto en español. Una huella para la política es la segunda.
   Hay que decirlo en el ADR nuevo y en `AGENTS.md` (por PR humano).
2. **ADR-0037 punto 7 decidió que "`data_consent` no cambia, ni su regla ni su significado".** Si P4 lo cambia, invierte un punto
   de un ADR aceptado: no cabe en un addendum (ADR-0009, punto 3) y el ADR nuevo tiene que decir que supersede ese punto.
3. **Nadie acepta los términos por otra persona (`app/schemas/user.py:134-135`), pero la política sí:** `POST /usuarios/admin` exige que
   el superadmin envíe `data_consent: true` por el dueño de la cuenta.
4. **Un 409 más en el registro, sin nada que lo distinga.** El cuerpo es solo `{"detail"}` (`app/main.py:191-195`). Hoy hay dos: la
   versión de los términos y el `IntegrityError` de dos registros a la vez. Con la política serían tres.
5. **`docs/backlog.md:155` y `docs/PLAN.md:97` aún dicen que el PR de BE-97 está por abrir;** el `HEAD` es su merge (#130). No es de
   este ítem: la guía del 26 dic lo deja para el primer commit del siguiente.

## Patrones de detección (copiables)
Con Git Bash, desde la raíz. Entre paréntesis, lo que dan hoy.
```bash
# 1. Rastro de una política en el código (4 líneas, todas de data_consent)
grep -rniE "privacy|policy_version|pol.{1,3}tica de (tratamiento|privacidad)|tratamiento de datos|1581" app tests alembic conftest.py --include=*.py
# 2. Todo lo que toca data_consent (28 líneas; 9 en app/)
grep -rn "data_consent" app alembic/versions tests --include=*.py
# 3. Quién construye un User en app/ (3: bootstrap, registro y alta administrativa)
grep -rnE "= User\(" app --include=*.py
# 4. Tests que registran por HTTP (6 archivos; test_route_guards.py es el inventario)
grep -rl '"/usuarios/registro"' tests --include=*.py
# 5. Tests con un alta que lleva el booleano (10 archivos)
grep -rlE '"data_consent": True|data_consent=True' tests --include=*.py
# 6. El precedente completo, para contrastar que la política lo cubre
grep -rnE "accepted_terms_version|terms_accepted_at|CURRENT_TERMS|TermsVersionNotCurrentError|/usuarios/terminos" app tests alembic README.md README.es.md AGENTS.md --include=*.py --include=*.md
```
En el patrón 1, `pol.{1,3}tica` y no `pol[ií]tica`: la verificación de BE-74 anotó que este Git Bash no encuentra la clase con tilde.

## Línea base (`scripts/check.py` con el Python del venv por ruta, AGENTS §6)
- Base develop: `1e51669` (refrescada con `git fetch origin`; `git merge-base HEAD origin/develop` coincide, y es también el `HEAD`).
- Comando: `./venv/Scripts/python.exe scripts/check.py` → código de salida 0. La compuerta pasa antes de tocar nada.

```text
=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```
- pytest: `1713 passed, 98 warnings in 81.44s (0:01:21)`; 0 failed.
- Cobertura total: 99.48% (`TOTAL 2016 8 312 4 99.48%`). `app\schemas\user.py`: 97.30%, falta la 113.
- ruff: `129 files already formatted`; `All checks passed!`.
- mypy: `Success: no issues found in 124 source files`.
- import-linter: `Contracts: 4 kept, 0 broken.` (las cuatro, KEPT).

## Lo que rompe cada opción, medido
Cuatro copias `git archive` del `HEAD`, sin `.env`, cada una con un solo cambio de sonda y los tests sin tocar; suite completa en SQLite.
Los nombres de la sonda (`accepted_privacy_version`, `privacy_accepted_at`) no son una propuesta.

| Sonda | Fallan | Dónde |
|---|---|---|
| S1. Versión obligatoria en `TouristRegistration` | 22 | Los 6 archivos de registro. Ninguno administrativo |
| S2. Versión obligatoria en `UserCreate` | 55 | Los de S1, más `POST /usuarios/admin` y el comando `bootstrap_superadmin`, que deja de crear la cuenta |
| S3. Dos columnas con nulo y su `CHECK` en el modelo | 3 | 2 de `test_models_schema.py` y `test_migration_terms_acceptance.py:122` |
| S4. S1, y `data_consent` sale del registro (sigue en `UserCreateByAdmin`) | 22 | Los mismos 22 de S1 |

S1 y S4 cuestan casi lo mismo en tests: en S4 sobran, además, los tres casos de `data_consent` de `tests/test_auth.py:120-141`.

## Preguntas abiertas para David
Ninguna está decidida. Las tres primeras son las de la fila; las demás salieron de la verificación.

### P1 (abierta) — El texto
- **Hoy:** no hay ninguno, y ningún documento del repositorio dice qué debe contener. RNF-01 dice que adapta los manuales físicos de ASOPRADO.
- **a) Un borrador marcado por su versión** (`borrador-1`), como los términos. No bloquea el ítem. Quien se registre acepta un
  borrador, y se distingue de quien acepte el definitivo. David lo lee entero antes de aprobar el plan.
- **b) Esperar el de ASOPRADO.** Detiene el ítem: `(backlog BE-93)` está en `B-FUTURO` porque el de los términos no existe. **Falta
  saber si David puede conseguir los manuales.**
- **Lo que la aplicación hace de verdad, para que el texto no diga otra cosa** (leído en el código):
  - Guarda cédula, correo, nombre, apellido, celular (opcional) y el hash de la contraseña (`app/models/user.py:68-73`), y las reservas y los pagos de la cuenta.
  - Un admin ve las cuentas de turista y un superadmin, todas (ADR-0039); las consultas de reservas muestran la cédula (`app/schemas/reservation.py:62`).
  - La auditoría guarda la cédula y los valores anterior y nuevo de lo que cambia; ninguna ruta la borra.
  - El correo sale por el servidor SMTP configurado, por defecto `smtp.gmail.com` (`app/core/config.py:86`). A Wompi se le envían
    referencia, monto, plazo y firma, ningún dato personal (`app/adapters/wompi_payment_gateway.py:152-162`); lo que el turista escriba allí lo recibe Wompi.
  - El motor imprime el SQL con sus parámetros (`app/db/database.py:7`, `echo=True`; `(backlog A5)`): correos y hashes llegan al log.
  - El turista corrige sus datos (`PATCH /usuarios/{cedula}`) y borra su cuenta, pero **el borrado es lógico**: la fila y sus datos se quedan
    (`app/repositories/user_repository.py:99`). Un texto que prometa suprimir los datos describiría algo que no existe; `(backlog BE-10)` ya nombra ese derecho.

### P2 (abierta) — Las cuentas que ya existen
- **Hoy:** `data_consent` es `true` en todas las que se vieron: 36 de 36 en la base local de David el 23 dic (bitácora `2026-12-23`, `:451`); el 25
  dic había 38. De `develop` no hay dato. El booleano no dice quién lo aceptó. Que `accepted_terms_version` tenga valor sí dice que la
  cuenta pasó por el registro, pero solo desde BE-74.
- **a) Quedan sin versión ("no consta"),** como con los términos (ADR-0037, punto 2). La migración no toca filas; nada se rompe. No se sabe
  qué texto aceptaron, y es la verdad: no había ninguno.
- **b) Rellenarlas con una versión que signifique "anterior al texto".** La migración escribe en todas las filas y pondría como
  aceptadas las que creó un superadmin o el comando. Si el `CHECK` exige fecha, hay que inventarla (`created_at` admite nulo).
- **c) Volver a pedirles la aceptación.** Necesita una ruta nueva con sesión, una regla que diga qué no pueden hacer hasta aceptar y
  otra pantalla del cliente. Es más que este ítem, y para los términos sigue sin decidir `(backlog BE-93)`.
- **Va con ella:** las cuentas que crea un superadmin y la del comando. Con los términos quedaron vacías por decisión de David (BE-74, B3).

### P3 (abierta) — Si el registro exige la versión vigente
- **Hoy:** con los términos, ausente es 422 y una que no es la vigente, 409, sin crear la cuenta.
- **a) Exigirla igual.** Rompe otra vez el contrato de `POST /usuarios/registro` (`!`, ADR-0025): el cliente de `develop` no registra
  hasta que la envíe. `staging` y `main` no tienen ni lo de los términos: recibirían los dos cambios juntos.
- **b) Exigir el campo y guardar cualquier versión.** Rompe el contrato igual, y la fila podría decir que aceptó un texto que nunca se sirvió.
- **c) Opcional.** El cliente no se rompe, pero habría cuentas nuevas sin versión, contra lo ya decidido ("qué versión aceptó cada turista").
- **Si es a), falta decir cómo sabe el cliente cuál de las dos versiones venció** (rincón 4): volver a pedir los dos textos, como hoy, o
  algo en el cuerpo del 409, que sería una forma nueva para esta API.

### P4 (abierta) — Qué pasa con `data_consent` en el registro
- **a) Se queda, junto a la versión.** No contradice a ADR-0037. Son dos campos para una aceptación: la forma que ADR-0037 descartó para
  los términos (alternativa 2: "la casilla solo podría valer `true`"). El cliente solo añade un campo.
- **b) La versión lo reemplaza en el registro.** Un campo por aceptación, como los términos. Supersede el punto 7 de ADR-0037. Un
  cliente que lo siga enviando no falla: se descarta. Hay que decidir qué hace la columna (`NOT NULL`) y si `POST /usuarios/admin` lo conserva.
- **Medido:** S1 y S4, 22 fallos cada una.

### P5 (abierta) — Una ruta propia o la de los términos
- **a) Ruta propia,** con su texto y su versión. `GET /usuarios/terminos` no cambia; un texto cambia sin el otro. El cliente hace dos peticiones.
- **b) La misma ruta con los dos textos.** Rompe la respuesta de `GET /usuarios/terminos`. RNF-01 habla de un solo apartado, pero eso
  es la pantalla: cabe con las dos opciones.

### P6 (abierta) — Quién acepta por una cuenta que crea un superadmin
Hoy el superadmin envía `data_consent: true` por otra persona, y sin él recibe 422. **a)** Se deja y se declara; no se rompe nada.
**b)** Deja de pedirse: cambia el contrato de `POST /usuarios/admin`, y el comando y ADR-0015 (punto 5), que lo fijan en `True`.

### P7 (abierta) — La auditoría
Si la fila `CREATE` del registro lleva también la versión de la política. Con los términos David decidió que sí (ADR-0037, punto 8). Cambia
la aserción exacta de `tests/test_user_service.py:130`.

## Sin comprobar
- El cliente: está en otro repositorio. No se sabe si ya envía `accepted_terms_version` ni qué dice hoy su casilla.
- PostgreSQL y las cuentas de `develop`, `staging` y `main`. Las sondas corrieron en SQLite, y ninguna escribió la migración.
- Qué tiene que contener la política según la Ley 1581, y si hay que guardar prueba de la aceptación: lo tiene que revisar un abogado o la
  SIC. No se consultó ninguna fuente externa.
- Los manuales físicos de ASOPRADO: solo consta que el ERS los nombra.

## Conclusión para el planificador
El plan debe servir el texto y su versión por una ruta pública y guardar, en el registro, qué versión aceptó cada turista y cuándo, con
migración y ADR nuevo, sobre el molde de BE-74. Antes, David decide P1 a P7; P1 (el texto, que lee entero) y P4 (qué pasa con
`data_consent`) son las que más cambian el plan.
No debe tocar: los términos ni su versión, las cuentas que ya existen salvo que P2 diga otra cosa, `echo=True` (A5), el borrado de cuentas
(BE-10) ni `AGENTS.md`, que va como residual para un PR humano (rincón 1).
Riesgos: (1) el campo en `UserCreate` rompe `POST /usuarios/admin` y `bootstrap_superadmin` (S2, 55 fallos): va en `TouristRegistration`;
(2) el contrato del registro se rompe por segunda vez en pocos días: un solo commit con `!` y un bloque para el cliente; (3) el `CHECK`
nuevo rompe `test_migration_terms_acceptance.py:122`, que el plan tiene que nombrar; (4) la migración corre antes que la imagen nueva
(`.azure-pipelines/cd-pipeline.yml:62`): una columna `NOT NULL` sin valor por defecto haría fallar los registros de la versión
anterior, y dos columnas con nulo no. No es de calibre chico: migración, contrato, ADR y una ronda de David contra su PostgreSQL.

## Adenda — decisiones de David y calibre del plan (26 dic 2026; escrita por la sesión Mentor a las 11:30)

Rige sobre "Preguntas abiertas para David" y sobre la "Conclusión para el planificador" donde digan cosas distintas:
**P1 a P7 quedan decididas aquí.** Lo anterior no se toca. Tu prompt no lee `docs/backlog.md` ni las bitácoras: la
sección A transcribe lo ya decidido. El texto literal de cada mensaje de David está en `docs/bitacora/2026-12-26.md`.

Contraste de la sesión Mentor contra el código de `1e51669` (de lectura; no repitió la compuerta, los seis patrones ni
las cuatro sondas): coinciden `app/schemas/user.py:86-155`, `app/models/user.py:58-93`,
`app/services/user_service.py:105-142` y `:521-531`, `app/api/routers/user.py:72-82`, `app/core/terms.py`,
`app/main.py:186-195`, `tests/test_migration_terms_acceptance.py:122`, `tests/test_auth.py:120-141`,
`.azure-pipelines/cd-pipeline.yml:59-62` y `docs/ERS.md:85-86` y `:336-338`.

### A. Decidido antes de este ítem (se transcribe; no se propone)
1. **La política la sirve el backend, con su texto y su versión, y guarda qué versión aceptó cada turista** (David, 25
   dic, 08:25; literal: "he decidido que la politica la sirva el backend, como texto y version, asi tome algo mas de
   tiempo"). Trae migración y ADR.
2. **El texto definitivo es de ASOPRADO** (fila BE-98; RNF-01, `docs/ERS.md:336-338`). Lo que este ítem sirve es un
   borrador.
3. **El cliente lo lleva otra sesión,** en su repositorio; este ítem dice qué le pide.

### B. Decidido por David el 26 dic (11:26)
Literal: "sobre las 5 cosas que decido, acepto lo que tu recomiendas para cada una." Las cinco, como se las llevó la
sesión Mentor, con el caso y las opciones delante:
1. **El texto (P1): un borrador con los datos reales de ASOPRADO,** versión `borrador-1`, que dice solo lo que la
   aplicación hace. Ni huecos a la vista ni esperar el texto de ASOPRADO. Qué trae, en D.
2. **`data_consent` (P4 y P6): un campo por aceptación.** En `POST /usuarios/registro`, la versión de la política
   reemplaza al booleano: enviarla es aceptar esa versión, y el servicio deja la columna `data_consent` en `true`.
   `POST /usuarios/admin` y el comando `bootstrap_superadmin` no cambian: siguen con el booleano. **El ADR nuevo supera
   el punto 7 de ADR-0037** ("`data_consent` no cambia"), y lo dice. Que un superadmin acepte por otra persona se
   deja y se declara, en el ADR y en una nota del backlog (residual).
3. **Las cuentas que ya existen (P2): no consta.** Quedan sin versión; la migración no toca ninguna fila. Si se les
   vuelve a pedir la aceptación es otro ítem: se suma a lo que `(backlog BE-93)` tiene sin decidir (residual).
4. **La ruta (P5): una ruta propia.** `GET /usuarios/terminos` no cambia.
5. **Cuál de las dos versiones venció (P3):** lo dice el `detail` del 409, y el cliente vuelve a pedir los dos textos.
   El cuerpo del error sigue siendo `{"detail"}` y nada más.

### C. Consecuencias que la sesión Mentor lee de lo anterior (David las confirma al aprobar el plan)
1. De A1 y de la sonda S2 (55 fallos): **el campo va en `TouristRegistration`, no en `UserCreate`.**
2. De A1 (P3): **el registro exige la versión vigente.** Ausente, `null`, `false` o vacía, 422; una que no es la vigente,
   409, antes de leer la base y sin crear la cuenta, con su excepción de dominio registrada en `_DOMAIN_ERROR_STATUS`.
   Rompe el contrato de `POST /usuarios/registro` por segunda vez: **un solo commit con `!`,** y el plan dice cuál.
3. De A1 y del riesgo 4 de la conclusión: **dos columnas en `users`, que admiten nulo, vacías o llenas las dos** (un
   `CHECK`), con la fecha del servidor (`DateTime(timezone=True)`, el mismo `now` que `terms_accepted_at`) y la versión
   (40 caracteres, como la de los términos). Solo las escribe el registro. Quien muestre la fecha la muestra en hora
   de Colombia; en este ítem ninguna respuesta la muestra.
4. De A1: **el texto y su versión viven juntos en el código, con su huella en un test,** como los términos. Es la
   segunda aserción sobre un texto en español: el ADR nuevo lo dice, y el texto para `AGENTS.md` (residual) corrige "la
   única excepción" de `AGENTS.md:86-87`.
5. De B2 y de ADR-0037, punto 8 (P7): **la fila `CREATE` del registro lleva también la versión de la política,** junto a
   la de los términos, y nada más.
6. De B2: **un cliente que siga enviando `data_consent` al registro no falla;** el campo se descarta, como cualquier
   campo de más. Los tres casos de `data_consent` de `tests/test_auth.py:120-141` pasan a serlo del campo nuevo: ningún
   caso se pierde y la cuenta de tests no baja. Di arriba del resumen qué tests cambian.
7. De B2 y B3: **las cuentas que crea un superadmin y la del comando quedan con las dos columnas vacías** y con su
   booleano como hoy.
8. De B1 y del criterio de David para los términos (23 dic: "quita lo de BORRADOR, eso en la demo no debe aparecer"):
   **el texto no dice que es un borrador;** lo dicen su versión, el ADR y el docstring del módulo.
9. De B5: si las dos versiones están vencidas a la vez, responde una sola; di cuál y por qué.

### D. El texto de la política: qué trae y con qué datos
**Es texto que lee el usuario final: va literal en el plan, y David lo lee entero antes de aprobar.** Texto plano, de
"usted", en párrafos cortos con una línea en blanco entre ellos, como los términos.

- **Contenido mínimo** (artículo 13 del Decreto 1377 de 2013, compilado en el artículo 2.2.2.25.3.1 del Decreto 1074
  de 2015; leído por la sesión Mentor el 26 dic en
  `https://normativa.colpensiones.gov.co/colpensiones/docs/decreto_1074_2015_pr026.htm`, **sin revisión legal**): (1)
  nombre o razón social, domicilio, dirección, correo y teléfono del responsable; (2) el tratamiento y su finalidad;
  (3) los derechos del titular; (4) quién atiende peticiones, consultas y reclamos; (5) el procedimiento para conocer,
  actualizar, rectificar y suprimir los datos y para revocar la autorización; (6) la fecha de entrada en vigencia y
  el período de vigencia de la base de datos.
- **Datos de ASOPRADO,** dados por David el 26 dic (11:26), en dos capturas:
  - Razón social: Asociación de Usuarios del Distrito de Adecuación de Tierras de Mediana Escala Río Prado "ASOPRADO".
  - Dirección: Km 1 vía Prado - Purificación.
  - Correo: `asoprado2008@yahoo.es`. Celular: 318 390 25 25 y 318 415 20 37.
  - Quejas y reclamos: `atencionalciudadanoasoprado@gmail.com`.
  - Horario de atención: de 7:00 a. m. a 12:30 p. m. y de 2:00 p. m. a 6:00 p. m.
  - **Sin dato: el domicilio** (municipio y departamento). No lo inventes: si David no lo da antes de aprobar, el
    texto lleva solo la dirección.
- **Quién atiende las peticiones (4) y por dónde se ejercen los derechos (5):** el correo de quejas y reclamos. Es
  lectura de la sesión Mentor; David la confirma al leer el texto.
- **Qué se trata y para qué (2):** sácalo del código, con la lista de P1 de arriba ("Lo que la aplicación hace de
  verdad"): qué datos guarda la cuenta, quién los ve, el correo de verificación, las reservas y los pagos, y que lo
  que el turista escribe en la pasarela lo recibe la pasarela.
- **Lo que el texto no puede decir:** que la aplicación suprime los datos (el borrado de una cuenta es lógico:
  `(backlog BE-10)`); la supresión se solicita a ASOPRADO, por ese correo. Tampoco promete plazos, medidas de
  seguridad ni usos que nadie decidió ni midió.
- **La vigencia (6):** propón la frase más corta que no invente un plazo; David la decide al leer.
- **No adapta los manuales físicos de ASOPRADO** que nombra RNF-01: ningún documento del repositorio los trae. El ADR
  lo declara, y el texto definitivo, que sí los adaptará, se suma a `(backlog BE-93)`.

### E. Calibre: medio, con medición ligera (reglas de David del 17 y del 24 dic; dicho a David antes de sus decisiones)
Una migración sin relleno, una ruta pública con su DTO, un texto, el cuerpo del registro y un ADR que supera un punto
de otro. Sin dinero y sin concurrencia; el molde es BE-74. Para el planificador:
- **Las fases justas,** de 5 archivos como mucho; se esperan cinco o seis. Sin parches dictados ni Anexos, sin
  mediciones en copia, sin mutantes y sin lista de propuestas: lo que David deba decidir va en una línea del "Resumen
  para aprobación".
- **Los nombres son tuyos** (el campo, las columnas, el `CHECK`, la ruta, el módulo, la excepción): los de las sondas
  no son una propuesta. La ruta, en español y junto a las del registro.
- **`Parada de David: sí` después de la fase de la migración,** y solo en ella: David corre la migración contra su
  PostgreSQL local, que tiene cuentas, y mira las dos columnas. Los pasos van en el plan, para `cmd` de Windows, y
  empiezan con `echo %OS%`. La migración cuelga de `b97e2c5a1d40`, tiene su test, y el plan nombra
  `tests/test_migration_terms_acceptance.py:122`, que hoy exige un solo `CHECK` en `users`.
- **Tests RED primero,** por caso: la ruta pública (200, versión y texto; en `PUBLIC_ROUTES` y en
  `_ANONYMOUS_ON_PUBLIC_ROUTE`); el registro sin el campo, con `null`, con `false` y vacío, 422, y el 422 nombra el
  campo; con una versión que no es la vigente, 409 y ninguna cuenta; con la vigente, 201 y las dos columnas llenas,
  `data_consent` en `true` y la fila `CREATE` con las dos versiones; el registro que además envía `data_consent`, igual;
  `POST /usuarios/admin` y el comando, en verde sin el campo y con las columnas vacías; la huella del texto y el ancho
  de la columna; y la migración, con filas ya guardadas, subir y bajar.
- **La cobertura no baja** de 99,48 % **y los tests no bajan** de 1713.
- **Documentos:** un **ADR nuevo, el 0040,** con su texto **literal** en el plan: qué decide (B y C), que supera el
  punto 7 de ADR-0037, la segunda excepción a AGENTS §5, lo que queda declarado (C7, D) y sus alternativas (las
  opciones de P1 a P6 que no se eligieron). Las líneas de `README.md` y `README.es.md`: la ruta nueva y el cuerpo de
  ejemplo del registro. Y, como residual, el texto para `AGENTS.md` §3, que David lee y coloca la sesión Mentor.
- **Una sección corta "Lo que este ítem le pide al cliente":** la ruta nueva y lo que responde; el cuerpo del registro,
  antes y después (sale `data_consent`, entra la versión de la política); el 422 y el 409, con qué hace el cliente en
  cada uno (B5); y que la casilla sigue en la pantalla y no viaja.
- **Residuales:** las notas de B2 y B3; el texto definitivo y los manuales (D); y que `staging` y `main` recibirán
  juntos este cambio de contrato y el de BE-74.

### Fuera de este ítem
Volver a pedir la aceptación cuando cambie el texto, y avisar de un cambio sustancial `(backlog BE-93)`; el texto
definitivo y su revisión legal; el contrato de `POST /usuarios/admin` y ADR-0015; que el booleano de esa ruta admita `1`
o `"yes"`; `echo=True` `(backlog A5)`; el borrado de cuentas `(backlog BE-10)`; los términos y su versión; el cliente.
