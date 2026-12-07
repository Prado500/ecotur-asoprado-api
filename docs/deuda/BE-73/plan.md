# PLAN — BE-73: Registrar el modo de disponibilidad y las franjas de un paquete al crearlo y al editarlo

> Fuente: `docs/deuda/BE-73/verificacion.md` (confirmada; **rige su adenda "decisiones de David antes de planear",
> once puntos, cerrada el 4 dic a las 18:01**, donde difiera de la fila BE-73 del backlog, **y sobre esa adenda y sobre
> este plan rige su Adenda 2**, escrita el 7 dic: las decisiones de David sobre P1–P10 y el paso P2; **sobre las dos y
> sobre este plan rige su Adenda 3**, del 7 dic: P11 (b) y P12 (b)). Base: HEAD **`9c4349f`** de `item/be-73` (develop
> `b481654` + la verificación y sus tres adendas; `app/`, `tests/` y los README, iguales que en `17a944c`, la base de la
> primera versión). **Estado: aprobado por David el 7 dic 2026, 17:12, con E0 (sección "Enmiendas aprobadas", al final).** Enmiendas del 7 dic: sobre `6a2b6b8`, P6 (b), P9 (b) y el paso
> P2; sobre `2693b8a`, P11 (b) y P12 (b). ADR: **ADR-0027** (Anexo A), que supersede el punto 1 de ADR-0026; lo
> escribe la fase A.

## Qué se midió y qué no

**Segunda enmienda del 7 dic** (P11 b y P12 b; Adenda 3 de la verificación), sobre `2693b8a`: cambian la fase E
(su Anexo, su RED, su GREEN y sus mutantes) y, con ella, el estado final, y el texto de la fase A (ADR-0027 en el
Anexo A, y su commit), que no se mide. Medida en copias `git archive HEAD` de
**`9c4349f`** (`app/`, `tests/` y los README, iguales que en `1ba134a`), en una carpeta nueva del scratchpad
(`…\scratchpad\m3`), con el mismo método: B, C y D, aplicando los Anexos de `2693b8a`, que no cambian; E y F, de
nuevo; los 13 mutantes de E de antes y 7 nuevos, cada uno en su copia. Las filas de la línea base, B, C, D, P6 (b), la
paridad de esquema y P2 son de la medición anterior. **Comprobado antes de medir:** la herramienta que escribe los
Anexos reproduce byte a byte el Anexo E de `2693b8a` a partir de las copias de D y E de entonces; dentro de pytest,
`app.__file__` → `…\scratchpad\m3\probe\app\__init__.py` (test sonda), y `scripts/check.py` imprime `Raíz del repo:
…\scratchpad\m3\E` y `…\m3\F`.

**Enmienda del 7 dic** (P6 b, P9 b y el paso P2; Adenda 2 de la verificación), medida entera de nuevo. Todo en copias
`git archive HEAD` (**`1ba134a`**; `app/`, `tests/` y los README son los de `17a944c`, sobre la que se midió la primera
versión el 5 dic) en el scratchpad de la sesión (`C:\Users\dalde\AppData\Local\Temp\claude\s\141858275354\scratchpad`):
una carpeta por fase, acumulando las anteriores (el estado en que `fase-ejecutor` ejecutará cada una), una por RED y
**una por mutante**; nunca sobre el árbol de trabajo. Intérprete: `C:\projects\ecotur-asoprado\venv\Scripts\python.exe`
por ruta (CPython 3.14.3, Windows), con cwd = la copia. **Comprobado antes de medir:** dentro de pytest, `app.__file__`
→ `…\scratchpad\D\app\__init__.py` (test sonda), y `scripts/check.py` imprime `Raíz del repo: …\scratchpad\…`.
Versiones del venv: SQLAlchemy 2.0.48, pydantic 2.12.5, FastAPI 0.135.1, Starlette 1.3.1, Alembic 1.18.4, pytest
9.0.2, aiosqlite 0.22.1, SQLite 3.50.4. Los Anexos B–F son el diff entre copias consecutivas; C y F salen idénticos
byte a byte a los de `6a2b6b8`. **Comprobado (de nuevo en la segunda enmienda):** los cinco bloques, extraídos de
este mismo `plan.md`, se aplican en una copia limpia de `9c4349f` con `git apply --include="tests/*"` y luego
`--exclude="tests/*"`, en orden B–F, sin error;
con `git -c core.autocrlf=false apply` dejan los archivos idénticos byte a byte a la copia final. Sin esa opción,
fuera de un repositorio, git no lee `.gitattributes` (`eol=lf`) y el `autocrlf=true` de esta máquina escribe CRLF; la
compuerta sobre esa copia con CRLF es la fila "F" (mismo resultado). Dentro del repositorio rige `eol=lf`.

| Corrida | Comando | Resultado literal |
|---|---|---|
| Línea base (copia limpia de `1ba134a`) | `scripts/check.py` | exit 0 · `79 files already formatted` · `All checks passed!` · `Success: no issues found in 74 source files` · `Analyzed 58 files, 158 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente` · `912 passed, 30 warnings` · `TOTAL 1154 10 160 6 98.78%` · `Compuerta superada.` (**igual que la verificación**). La primera corrida dio exit 1 solo por import-linter: `ImportError: DLL load failed while importing _rustgrimp: An Application Control policy has blocked this file.` `(backlog AF-17)`; la segunda, la de esta fila, cargó |
| B RED (solo los tests de B) | `pytest -q` | `9 failed, 912 passed`: los 9 tests nuevos de `tests/test_service_repository.py` (7 con `AttributeError: 'TouristService' object has no attribute 'availability_windows'` y 2 aserciones: la fila no se inserta; la lista vieja sigue) |
| B GREEN | `scripts/check.py` | exit 0 · `79 files` · mypy `74 source files` · `Analyzed 58 files, 158 dependencies.` · `4 kept` · `921 passed, 30 warnings` · `TOTAL 1155 10 160 6 98.78%` |
| C RED | `pytest -q` | `Interrupted: 1 error during collection` (`ImportError: cannot import name 'availability_rules' from 'app.services'`); con `--continue-on-collection-errors`: `921 passed, 1 error` |
| C GREEN | `scripts/check.py` | exit 0 · `81 files` · mypy `76` · `Analyzed 59 files, 162 dependencies.` · `4 kept` · `943 passed, 30 warnings` · `TOTAL 1196 10 180 6 98.84%` |
| D RED | `pytest -q` | `28 failed, 934 passed`: los 19 tests nuevos de `tests/test_package_availability.py` y 9 de `tests/test_services.py` (los 6 de `test_public_catalog_returns_stored_package_verbatim` y `test_deleted_column_returns_off_rule_package`, `test_be19_update_with_only_the_old_key_changes_nothing`: claves de la respuesta; `test_create_package_promotes_temporal_url`: la fila `CREATE`). `tests/test_audit.py` pasa en RED: Pydantic ignora la clave que aún no existe |
| D GREEN | `scripts/check.py` | exit 0 · `82 files` · mypy `77` · `Analyzed 60 files, 165 dependencies.` · `4 kept` · `962 passed, 37 warnings` · `TOTAL 1227 10 184 6 98.87%`. Los 7 avisos nuevos son el `StarletteDeprecationWarning` de `HTTP_422_UNPROCESSABLE_ENTITY` `(backlog S5)` de los 7 casos 422 nuevos |
| E RED (segunda enmienda) | `pytest -q` | `25 failed, 967 passed, 37 warnings`: 25 de los 30 tests nuevos. Pasan sobre D, como deben, los 5 que fijan lo que **no** cambia: `test_resending_the_same_windows_in_another_order_changes_nothing`, `[an-empty-list-on-a-valid-package]`, `test_activating_a_package_whose_window_already_started_is_accepted` y los 2 de `test_a_malformed_package_can_be_deactivated_deleted_and_recovered`. Los cambios de `tests/test_services.py` (sembrar en `always`) pasan sobre D |
| E GREEN (segunda enmienda) | `scripts/check.py` | exit 0 · `82 files` · mypy `77` · `Analyzed 60 files, 165 dependencies.` · `4 kept` · `992 passed, 40 warnings` · `TOTAL 1247 10 192 6 98.89%` (3 avisos más que D: los 3 casos 422 de la edición; los tests de P11 y P12 no añaden ninguno) |
| **F = estado final** (copia limpia + parches B–F extraídos de este `plan.md`) | `scripts/check.py` | exit 0 · `82 files already formatted` · `All checks passed!` · `Success: no issues found in 77 source files` · `Analyzed 60 files, 165 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente` · `992 passed, 40 warnings` · `TOTAL 1247 10 192 6 98.89%` · `Compuerta superada.`, igual en la copia con CRLF y en la de LF. `app/services/availability_rules.py` al 100 %; en `tourist_services_service.py` siguen sin cubrir solo los dos `raise` de más de 10 imágenes que ya no cubría la línea base (ahora líneas 76 y 352) |
| P6 (b) sobre el plan de `6a2b6b8` | la regla aplicada a la copia de E antes de tocar sus tests, `pytest -q` | `22 failed, 956 passed`: el test que fijaba P6 (a) y 21 de `tests/test_services.py` (todos editan el fixture `test_package` o un paquete de `_persist_package`, sembrados sin modo); con las dos semillas en `always`, `tests/test_services.py` vuelve a `84 passed` |
| Paridad modelo ↔ migraciones en SQLite | de la primera medición (5 dic), sin repetir: el Anexo B de esta enmienda no cambia `app/models/` | `b19c3f5a7b32 (head)` y, las dos veces, `No new upgrade operations detected.`: la relación nueva no cambia el esquema |
| Comando de la URL de la base (pasos P0 y P2.1) | P0, de la primera medición; P2.1 (la misma consulta en trozos de `set`), con `DATABASE_URL=postgresql+asyncpg://u:secreto@localhost:5432/ecotur_db`, desde un `.bat` con `cmd /c` | imprime `localhost 5432 ecotur_db`, sin la contraseña |
| Paso P2 en `cmd` contra SQLite (sonda) | copia de F con `uvicorn` y un admin sembrado; los bloques `set`/`curl` de P2.5 a P2.9 en un `.bat` (`cmd /c`), con `TOKEN` e `ID` escritos por la sonda | login `{"access_token":"eyJ…","token_type":"bearer"}`; alta `HTTP/1.1 201 Created` con la franja `2027-03-01`–`2027-03-10`; `PUT` `HTTP/1.1 200 OK` con las dos franjas; "por activar" con el paquete y sus dos franjas. En la base: la franja vieja borrada, dos nuevas con otros `id`, el modo `date_ranges`, y dos filas de auditoría (`CREATE` con la franja; `UPDATE` con `old` y `new`) |
| P11 (b) y P12 (b), y `PUT {"availability_mode": "date_ranges"}` sobre un paquete en `always` con franjas | tests de la fase E, en la suite | ver "Decisiones de David sobre P11 y P12". La sonda de `2693b8a` (P11 a: `activar` → 200; P12 a: `PUT {"party_size": 6}` → 200 y franjas borradas) ya no describe el plan |
| Mutantes | `pytest -q` completo, una copia por mutante, sobre el estado de su fase | 54 mutantes (B 8, C 12, D 14, E 20): **53 muertos, 1 vivo declarado** (ME13, un texto en español). Los 34 de B, C y D son de la medición anterior (sus estados no cambian). Los 13 de E se repitieron sobre el estado nuevo: ME2 muta ahora la línea que mira el modo enviado, y cambian de cifra ME1, ME2, ME3, ME4, ME7, ME8, ME9, ME10, ME11 y ME12; ME14–ME20 son nuevos (P11 b y P12 b). Tabla en el Análisis, punto 8 |
| Verificación final | comandos 1–16 sobre la copia final | los valores que se dan abajo (los de `git` no: las copias no tienen `.git`; el 15 se midió con `diff -rq` entre la copia base y la final). Cambian, respecto de `2693b8a`, el 1 (22 → 23), el 3 (53 → 61), el 8 (60 → 63) y el 16 |
| `set CLAVE=` (paso P2.5, segunda enmienda) | solo esa línea, en un `.bat` con `cmd /c`, después de `set CLAVE=secreto` | `set CLAVE` imprime `CLAVE=secreto` antes y `Environment variable CLAVE not defined` después |
| Fuentes de la decisión 11 | de la primera medición (5 dic): `curl` de las tres páginas, leídas enteras | KEP-4008, RFC 9110 §9.3.4 y la página de disponibilidad de Booking.com, más su página de errores. Lo citado en el Anexo A es literal de esas páginas |

**No medido, y por qué:** (1) **Nada contra un PostgreSQL real.** El ítem no trae migración; la relación nueva no
cambia el esquema (medido en SQLite, fila de arriba) y el `alembic check` contra el PostgreSQL de David lo corren
los pasos P0 y P1. Que PostgreSQL acepte el `DELETE` y el `INSERT` de las franjas en el mismo commit, el valor del
enum `availability_mode` escrito desde Python y la auditoría en `jsonb` los comprueba el paso P2 de David; este plan
solo midió sus comandos contra SQLite. Las salidas de `psql` (`Q`) y que `doskey` expanda `%ID%` son de memoria. (2)
Context7 no conectó en ninguna de las tres sesiones (`CONNECT_TIMEOUT`): ninguna API se contrastó con su documentación;
lo que el plan usa de Pydantic, SQLAlchemy y FastAPI se midió en las copias, y los enlaces de "Referencias" son de
memoria. (3) La fase A: el ADR no se escribió en las copias (`docs/adr` queda fuera de `check_docs`). (4) Los comandos
con `git` de la Verificación final (las copias no tienen `.git`). (5) La skill `test-sanitizer`. (6) El cliente Flutter
`(backlog FE-21)`. (7) El hook de formato: las copias no lo ejecutan; los Anexos ya salen formateados (`ruff format
--check` en verde). (8) Una corrida real con el reloj del sistema en Colombia: los tests fijan hoy en el 15 dic 2026; el
paso de UTC a Colombia se midió con dos instantes fijos (04:59 y 05:00 UTC). (9) `import-linter`: bloqueado por Windows
en la primera corrida de la línea base y cargado en todas las demás `(backlog AF-17)`. (10) El paso P2 en una ventana
interactiva de `cmd`: la sonda corrió los mismos bloques desde un `.bat`, sin `set /p` interactivo (la entrada llegó por
`stdin`) y sin pegar `TOKEN` ni `ID` a mano. (11) En la segunda enmienda: las fases B, C y D, sus 34 mutantes y la
línea base (sus Anexos no cambian; sus filas son de la medición sobre `1ba134a`, con los mismos `app/` y `tests/`); el
paso P2 sobre la copia final nueva (no usa `activar`, y su `PUT` trae franjas sobre un paquete en `date_ranges`, que P12
b no cambia), salvo la línea `set CLAVE=`, medida sola.

## Resumen para aprobación

Seis fases. (A) **ADR-0027**, que supersede el punto 1 de ADR-0026: quien crea un paquete elige su modo y, en
`date_ranges`, sus franjas. (B) El paquete conoce sus franjas (relación ORM, se cargan con él en todas las lecturas,
también los dos listados, y se reemplazan enteras); sin migración. (C) Las reglas, en un módulo puro con tests
unitarios: `always` sin franjas, `date_ranges` con al menos una, y **ninguna petición abre un día anterior a hoy (fecha
de Colombia) ni a más de 365 días**; solo se juzgan los días que la petición añade (decisión 11). (D) **Cambio de
contrato, commit con `!`:** `POST /servicios/` exige `availability_mode`; las franjas no se pisan; la respuesta, los
dos listados y la fila `CREATE` muestran modo y franjas (P9 b). (E) `PUT /servicios/{id}` reemplaza la lista, nombrar
`always` borra las franjas, **toda edición exige que el paquete quede válido** (P6 b; uno en `always` con franjas
tampoco se repara solo, P12 b), **`activar` rechaza con 400 un paquete mal formado** (P11 b) y la auditoría guarda la
lista anterior y la nueva; también commit con `!`; después, el paso P2 de David escribe y reemplaza una franja en su
PostgreSQL. (F) Los dos README. Medido: 912 → 992 tests, 98,78 % → 98,89 %; 54 mutantes, 53 muertos y 1 vivo
declarado. **Riesgo principal:** cambio de contrato de tres rutas de admin (`POST`, `PUT` y `activar`; el cliente ya
no crea paquetes contra `develop`, FE-21) y de las respuestas de los listados; PostgreSQL solo lo prueban los pasos de
David (P0, P1 y P2). **No se toca:** reservas (la respuesta del recorte es de BE-70), `min_lead_days`, la consulta de
disponibilidad (BE-17), `desactivar`, la papelera y `recuperar` (no comprueban nada, P11 b), las lecturas (leer nunca
falla), los `commit()` de los repositorios (A3), migraciones, la versión. **David decidió P1–P10** (Adenda 2) **y
P11–P12** (Adenda 3, las dos en b); no queda ninguna propuesta abierta.

## Objetivo y decisiones bloqueadas

Que un admin diga al sistema, al crear y al editar un paquete, en qué modo se ofrece y en qué fechas, con las reglas
de la adenda garantizadas por la API, auditadas y sin abrir nunca una fecha pasada.

1. **`always` se puede elegir** al crear y al editar (decisión 1).
2. **El modo es obligatorio al crear, y en `date_ranges` también al menos una franja;** ningún paquete nace "por
   defecto" (decisiones 2 y 6). Commit con `!` (ADR-0025).
3. **Dos franjas que se pisan se rechazan, no se funden** (decisión 3).
4. **Pasar a `always` borra las franjas** (decisión 4).
5. **Ninguna petición abre una fecha pasada; "hoy" es la fecha de Colombia;** solo se juzgan las fechas que la
   petición añade a las guardadas (decisiones 5 y 11, con su tabla).
6. **`min_lead_days` fuera; una fecha suelta es una franja de un día** (decisión 7).
7. **El `PUT` trae la lista como debe quedar y la reemplaza; sin rutas propias; toda edición de las franjas deja
   fila de auditoría con la lista anterior y la nueva** (decisión 8, ADR-0021).
8. **La respuesta del recorte no es de este ítem:** el recorte no toca reservas y responde solo con el paquete; este
   ítem no lee `reservations` (decisión 9).
9. **Toda franja tiene principio y fin;** el DTO pide los dos (decisión 10).
10. **ADR nuevo que supersede el punto 1 de ADR-0026** (adenda, "lo que estas decisiones cambian"), Anexo A.
11. **Ningún agente cambia la versión** (ADR-0025). Sin migración: el esquema de BE-19 no cambia.
12. **P1–P10, decididas por David** (Adenda 2): tope de 365 días desde el día de la petición; como mucho 366 franjas;
    hoy se puede abrir; forma 422 y regla de negocio 400, sin excepción nueva; la clave de las franjas puede faltar y
    `date_ranges` sin franjas es 400; el valor por defecto de la columna se queda (quitarlo es `(backlog BE-81)`); hoy
    en UTC−5 fijo; franjas con `always`, 400. Detalle en la sección siguiente.
13. **Toda edición exige que el paquete quede válido** (P6 b): uno en `date_ranges` sin franjas no se edita en nada
    mientras la petición no lo deje válido. Ninguna regla ni excepción para reparar esos paquetes: los borra David.
    Cambia la respuesta de `PUT` para ellos: el commit de E también lleva `!` (ADR-0025).
14. **El modo y las franjas se ven también en los dos listados** (P9 b): `ServiceListResponse` los lleva, y
    `get_all_active_services` y `get_inactive_services` cargan las franjas.
15. **Paso P2 de David contra PostgreSQL después de la fase E**, la última de código: una franja se escribe y se
    reemplaza en un PostgreSQL real, sin destruir lo que comprueba.
16. **`activar` no publica un paquete mal formado** (P11 b): `PATCH /servicios/{id}/activar` responde 400 si el
    paquete está en `date_ranges` sin franjas o en `always` con franjas; nada cambia y no hay fila de auditoría.
    `desactivar`, la papelera y `recuperar` no comprueban nada. Sin excepción nueva. El `BREAKING CHANGE` de E lo
    nombra.
17. **Un paquete en `always` con franjas no se repara solo** (P12 b): solo una petición que nombra `always` borra las
    franjas (decisión 4); cualquier otra que lo deje así es 400. Ninguna regla más: `PUT {"availability_mode":
    "date_ranges"}` sobre ese paquete sigue la regla general. No cambian la forma de las respuestas (la clave
    `availability_windows` va siempre; en `always`, `[]`) ni los códigos de P4 y P5.

## Decisiones de David sobre las propuestas (Adenda 2 de la verificación, 5 y 7 dic)

David decidió las diez con un caso delante (`verificacion.md`, Adenda 2, que rige sobre este plan). Ocho son la opción
que medía la primera versión de este plan (`6a2b6b8`); **P6 y P9 no**, y esta enmienda las mide. Lo que sigue registra
cada decisión y lo que la mide.

- **P1 — Tope hacia el futuro: (a).** Ninguna petición abre un día posterior a hoy + 365, contados desde el día de la
  petición y no desde la creación del paquete; un paquete en `always` no tiene franjas ni tope hasta que cambie de
  modo. Se juzga como el pasado, solo sobre los días que la petición añade. Medido: abrir hasta el 15 dic 2027 con hoy
  en el 15 dic 2026 se acepta; un día más, 400; MC2 y MC12 mueren.
- **P2 — Máximo de franjas: (a) 366** por paquete, una fecha suelta por cada día que una petición puede abrir (hoy y
  los 365 siguientes); el DTO lo rechaza con 422. Medido: 366 fechas sueltas se aceptan; 367, 422; MD6 muere.
- **P3 — Abrir hoy: (a) sí.** Hoy se puede ofrecer; reservar para hoy lo impide la antelación mínima (`min_lead_days`).
  Medido: una fecha suelta hoy se acepta (unitario y HTTP); MC1 muere.
- **P4 — Códigos: (a).** Un JSON mal formado es 422 (en el DTO: franja al revés, dos que comparten un día, más de 366,
  modo ausente o desconocido, `null`); uno bien formado que contraviene una regla de negocio es 400 con
  `BusinessRuleViolationError`, que ya existe y ya está en `_DOMAIN_ERROR_STATUS`. Sin excepción nueva.
- **P5 — Franjas en el alta: (a).** La clave de las franjas puede faltar (`[]` por defecto); `date_ranges` sin franjas
  o con `[]` es 400, en el alta y en la edición, comprobado en un solo sitio (el servicio). Medido: en el alta, lista
  vacía y lista ausente dan 400; en la edición, `date-ranges-left-without-windows`.
- **P6 — Edición de un paquete en `date_ranges` sin franjas: (b), contra lo que medía `6a2b6b8`.** Toda edición exige
  que el paquete quede válido: uno en `date_ranges` sin franjas no se edita en nada mientras la petición no lo deje
  válido; la que lo deja válido, con franjas o pasando a `always`, se acepta entera (David, 7 dic, 11:37). Lo que en
  `6a2b6b8` era el mutante ME7 ("comprueba siempre") es la regla. Ninguna regla ni excepción para reparar esos
  paquetes: los borra David, y el 7 dic la base local y la de `develop` no tenían ninguno (bitácora `2026-12-07`).
  Medido: `p6-a-package-left-without-windows` (400, nada cambia) y
  `test_an_update_that_leaves_the_package_valid_is_accepted_whole` (los dos casos, 200); los 21 tests de
  `tests/test_services.py` que editaban un paquete sembrado sin modo parten ahora de uno en `always` (fase E); el
  mutante que vuelve a la opción (a) (ME7) muere.
- **P7 — Valor por defecto de la columna: (a) se queda** en este ítem; quitarlo es `(backlog BE-81)`.
- **P8 — "Hoy": (a) la fecha de Colombia en UTC−5 fijo**, como `scripts/check_docs.py:583`. Medido: a las 04:59 UTC
  del 16 dic es 15 dic; a las 05:00, 16; MC6 muere. `ZoneInfo("America/Bogota")` falla en el Windows de David sin el
  paquete `tzdata` (medido en el venv: `ZoneInfoNotFoundError: 'No time zone found with key America/Bogota'`).
- **P9 — Dónde se ven el modo y las franjas: (b), contra lo que medía `6a2b6b8`.** También en `ServiceListResponse`,
  la respuesta de los dos listados (`GET /servicios/`, el catálogo público, y `GET /servicios/admin/inactivos`, "por
  activar"), además de `ServiceDetailResponse` (alta, edición y papelera). Los dos listados del repositorio
  (`get_all_active_services` y `get_inactive_services`) cargan las franjas (fase B). Medido: MB7, MB8, MD13 y MD14
  mueren; `test_both_package_lists_show_the_mode_and_the_windows`.
- **P10 — (a)** una petición que trae franjas con `always` se rechaza con 400; pasar de `always` a `date_ranges` es
  posible, deja fila de auditoría y exige las franjas en la misma petición. **(b)** La fila 5 de la tabla de la
  decisión 11 ("Añadir una franja `[1–10 dic]`" a un paquete en `[1–31 dic]`): la lista nueva sería
  `[1–31 dic], [1–10 dic]`, que se pisan; se rechaza con 422 por la decisión 3 antes de mirar fechas. A un paquete que
  no ofrece esos días (p. ej. en `[20–31 dic]`), añadir `[1–10 dic]` se rechaza con 400 por la regla del pasado. Las
  dos lecturas están medidas: la segunda es `d11-add-a-window-that-already-passed` (unitario y HTTP) y la primera, la
  regla de solapes (`windows-share-a-day`, MD4).

## Decisiones de David sobre P11 y P12 (Adenda 3 de la verificación, 7 dic)

Las dos propuestas que trajo `2693b8a` trataban estados que, después de este ítem, solo deja una fila escrita por SQL
("paquete mal formado": en `date_ranges` sin franjas o en `always` con franjas). David eligió (b) en las dos, contra la
opción que medía `2693b8a` (`verificacion.md`, Adenda 3, que rige sobre este plan); esta enmienda las mide. Leer no
falla: el DTO de salida no vuelve a aplicar reglas (A9); lo que cambia es que la API no opera sobre ese paquete.

- **P11 — (b): `activar` rechaza un paquete mal formado.** `PATCH /servicios/{id}/activar` responde 400 con
  `BusinessRuleViolationError` (sin excepción nueva) y no lo activa: nada cambia y no hay fila de auditoría.
  `toggle_package_status` pasa el modo y las franjas guardados por la misma `check_availability`, con esas franjas
  como base y como petición: activar no abre ningún día, así que solo puede rechazarlo la regla del modo y las
  franjas, y una franja que ya empezó no lo impide. Comprueba en toda llamada a `activar`, también sobre un paquete
  que ya está activo (la Adenda 3 dice "responde 400 cuando el paquete está mal formado", sin condición).
  `desactivar`, la papelera y `recuperar` no comprueban nada: retirarlo se permite y recuperarlo lo deja inactivo.
  Medido: `test_activating_a_malformed_package_is_400_and_changes_nothing` (los dos estados, y uno ya activo),
  `test_activating_a_package_whose_window_already_started_is_accepted` y
  `test_a_malformed_package_can_be_deactivated_deleted_and_recovered`; ME15–ME19 mueren.
- **P12 — (b): un paquete en `always` con franjas no se repara solo.** Solo una petición que nombra `always` vacía la
  lista (decisión 4); las demás conservan las franjas guardadas, y el estado final se comprueba como en toda edición
  (P6 b). Los tres casos de la Adenda 3 son tests, con la franja `[20–31 dic]` guardada:

  | Petición | Respuesta medida | Test |
  |---|---|---|
  | `PUT {"party_size": 6}` | 400; nada cambia, sin fila | `[p12-a-package-in-always-with-windows]` |
  | `PUT {"availability_windows": []}` | 200; sin franjas; fila `UPDATE` con `availability_windows: {old: [20–31 dic], new: []}` | `[p12-an-empty-list]` |
  | `PUT {"availability_mode": "always"}` | 200; igual que la fila anterior (el modo no cambia y no se audita) | `[p12-naming-always]` |

  Un paquete en `always` sin franjas que recibe `[]` sigue como estaba: 200, sin cambio, sin fila
  (`[an-empty-list-on-a-valid-package]`). Pasar de `date_ranges` a `always` nombrando el modo sigue borrando las
  franjas (`test_switching_to_always_deletes_the_windows`). ME14 (vuelve a P12 a) muere.
- **`PUT {"availability_mode": "date_ranges"}` sobre un paquete en `always` con franjas: 200, regla general** (la
  Adenda 3 pide declararlo; ninguna regla propia). El modo final es el enviado; como la petición no trae franjas ni
  nombra `always`, las franjas finales son las guardadas. `check_availability` pide al menos una (la hay) y solo
  juzga los días que la petición añade a las guardadas, que son ninguno. El paquete queda en `date_ranges` con sus
  franjas, y la fila `UPDATE` registra solo `availability_mode: {old: "always", new: "date_ranges"}`: las franjas
  no cambiaron. Vale también si las franjas guardadas ya pasaron (`[1–10 dic]`, hoy 15): no abre ningún día, y el
  paquete queda válido sin días reservables, el caso que la Adenda 3 no cuenta como mal formado. Es la vía que nombró
  David a las 13:02 ("cambiando el always por date_ranges y que las franjas sigan siendo válidas"). Medido:
  `test_naming_date_ranges_keeps_the_windows_of_a_package_in_always` (`[windows-ahead]`,
  `[windows-that-already-passed]`); ME20 (nombrar cualquier modo vacía la lista) muere.
- **No cambia** (Adenda 3, confirmado por David a las 13:42): P1–P10; la clave `availability_windows` va en todas las
  respuestas de un paquete, `[]` en `always`; los códigos de P4 (422 la forma, 400 la regla) y P5 (`date_ranges` sin
  franjas o con `[]`, 400; `[]` se acepta si el paquete queda en `always`).

## Análisis del redactor

1. **Qué cambia y por qué.** El esquema existe (BE-19) y nadie lo escribe. El ítem añade: una relación
   `TouristService.availability_windows` (ORM, `delete-orphan`, por primer día), que el repositorio carga donde la
   respuesta o la edición la leen; un módulo puro de reglas (`app/services/availability_rules.py`); los campos en
   `ServiceCreate`, `ServiceUpdate`, `ServiceListResponse` y `ServiceDetailResponse` (P9 b); y el uso en
   `create_tourist_package`,
   `update_package_details` y `toggle_package_status` (al activar, P11 b). El rincón 1 de la verificación se resuelve como `image_urls`: las franjas se excluyen de
   `model_dump` (si no, el alta revienta con `AttributeError: 'dict' object has no attribute '_sa_instance_state'`:
   mutante MD11), se construyen como filas y se auditan
   aparte; `availability_mode`, que es columna, entra "sin más" en la fila `CREATE` y en `changed_fields`.
2. **La regla del pasado (decisión 11), sin recorrer días.** Se trabaja con tramos `(primer día, último día)`. Las
   franjas guardadas se funden en bloques (las que se pisan o se tocan); de cada franja pedida, la parte anterior a
   hoy y la parte posterior al tope tienen que caber enteras en un bloque guardado. Así una franja de décadas cuesta
   lo mismo que una fecha suelta y no hay que enumerar días. Los cinco casos de la tabla de David son tests
   (unitarios con hoy = 15 dic 2026 como parámetro; HTTP con el reloj fijado en el mismo día). Juntar franjas que se
   tocan importa: `[1–10]` y `[11–31]` guardadas, reenviadas como `[1–31]`, no abren nada (MC3); con un hueco el 11, sí
   (MC4).
3. **Qué comprueba la edición: toda petición, nombre o no el modo y las franjas (P6 b).** El modo
   final es el enviado o el guardado; las franjas finales son las enviadas, o ninguna si la petición nombra `always`
   (decisión 4), o las guardadas: que el modo guardado sea `always` no las borra (P12 b). Sobre ese estado final corre
   la misma `check_availability` que en el alta, con lo guardado como base. Un paquete válido pasa con cualquier
   petición que no abra días fuera del rango (reenviar lo guardado no abre nada); uno en `date_ranges` sin franjas no
   pasa mientras la petición no le dé franjas o lo pase a `always`, y uno en `always` con franjas, mientras no envíe
   `[]`, nombre `always` o lo pase a `date_ranges`. Todo antes de `setattr`, de borrar imágenes y de
   promoverlas (MD8 y ME8 mueren: los tests de 400 llevan una imagen y comprueban que nada se promovió ni borró).
   **`activar` (P11 b)** pasa el modo y las franjas guardados por la misma `check_availability`, con esas franjas
   como base y como petición, antes de cambiar nada: activar no abre ningún día, así que solo lo rechaza la regla del
   modo y las franjas, y una franja que ya empezó no lo impide (ME19). Comprueba en toda llamada a `activar`, también
   con el paquete ya activo (ME17); `desactivar` no comprueba (ME16).
4. **Orden de fases y dependencias.** A (el ADR) no depende de nada. B antes de D y E: `ServiceListResponse` y
   `ServiceDetailResponse` leen las franjas, y sin la carga del repositorio la lectura perezosa en asíncrono da
   `MissingGreenlet` (MB1–MB4, MB7 y MB8). C antes de D y E: las dos importan `check_availability` y
   `colombia_today`. D antes de E: E reutiliza `AvailabilityWindow`, `_sorted_without_overlap`, `_spans`,
   `_window_rows` y `_audited_windows`, que nacen en D. F al final: describe el contrato de D y E.
5. **Tests que congelan comportamiento relacionado.** `tests/test_services.py`: `_create_payload` (11 `POST`) pasa a
   enviar `"availability_mode": "always"`; `LIST_RESPONSE_KEYS` gana las dos claves y, con ella,
   `DETAIL_RESPONSE_KEYS`, que la incluye (P9 b; los 8 tests que leen una de las dos);
   `test_create_package_promotes_temporal_url` fija la fila `CREATE` entera y gana `availability_mode` y
   `availability_windows`; `test_be38_schema_keeps_rejecting_a_third_decimal` valida `ServiceCreate` y gana el modo
   (si no, el error tendría dos `loc`). `tests/test_audit.py:34`: un `POST` más. Los tests de BE-38 que piden "sin
   fila de auditoría" siguen verdes: un `PUT` que no nombra franjas no las cambia. **P6 (b):** 21 tests de
   `tests/test_services.py` editan el fixture `test_package` o un paquete de `_persist_package`, sembrados sin modo,
   es decir en `date_ranges` sin franjas por el valor por defecto de la columna; con la regla, los 21 responderían
   400. Las dos semillas pasan a `always` (fase E) y parten de un paquete válido, como pide la Adenda 2.
   `tests/test_models_schema.py`
   (esquema congelado) no cambia: la relación no es esquema. `tests/test_service_availability_schema.py:110` sigue
   siendo verdad en la base; solo cambia su docstring (rincón 2). `tests/test_route_guards.py`: sin rutas nuevas; los
   `POST`/`PUT` con `_EMPTY_BODY` siguen pasando. **P11 (b):** los tests de `activar` de `tests/test_services.py`
   (`test_deactivate_and_activate_package` y los de BE-38 y BE-65) activan paquetes de esas dos semillas, en `always` y
   sin franjas: siguen verdes; `tests/test_route_guards.py` llama a `activar` con el id 999 (404).
6. **Transacción (rincón 4).** En la edición, `audit_service.log_transaction` hace `commit()` en la misma sesión antes
   que `save_service`: ese commit lleva juntos la fila de auditoría, los cambios del paquete y el `DELETE`/`INSERT` de
   las franjas. En el alta, paquete, imágenes y franjas van en un commit y la auditoría en otro, después: si la
   auditoría fallara, el paquete quedaría guardado sin fila. Es el hueco conocido de `(backlog A3)`, que se cierra en
   BE-70; este ítem no lo agranda ni lo toca.
7. **Riesgos.** (a) Cambio de contrato de `POST /servicios/` (422 sin modo): commit con `!` y `BREAKING CHANGE`; y
   de `PUT /servicios/{id}` (P6 b: 400 a una edición que no deja el paquete válido, aunque no nombre el modo ni las
   franjas, donde hoy responde 200) y de `PATCH /servicios/{id}/activar` (P11 b: 400 a un paquete mal formado, donde
   hoy responde 200): el commit de E también lleva `!`, y su `BREAKING CHANGE` nombra los dos (ADR-0025, punto 8). El
   cliente ya está roto contra `develop` (FE-21) y ahora necesita además el modo y las franjas. (b) PostgreSQL: sin
   migración; P0/P1 de David, y P2, que escribe y reemplaza una franja por la API. (c) El reloj: la regla depende de
   `datetime.now`; los tests lo fijan en un solo sitio (`availability_rules.utc_now`, como
   `scripts/check_docs.py:_utc_now`), y la suite no depende de la fecha real: el resto de tests crea paquetes en
   `always`. (d) Una franja solapada metida por SQL: se muestra, y reenviarla da 422. (e) Cada listado hace una
   consulta más (el `selectinload` de las franjas), también el catálogo público.
8. **Mutantes** (cada uno en su copia, suite completa, sobre el estado de su fase):

| Mutante | Fase · archivo | Cambio | Resultado | Lo mata (entre otros) |
|---|---|---|---|---|
| MB1 | B · repositorio | `create_service` sin `selectinload` de las franjas | muerto, `1 failed` | `test_create_service_returns_an_untouched_list_loaded_and_empty` |
| MB2 | B · repositorio | `get_deleted_services` sin cargarlas | muerto, `1 failed` | `test_get_deleted_services_loads_their_windows` |
| MB3 | B · repositorio | `get_service_by_id` sin cargarlas | muerto, `3 failed` | `test_get_service_by_id_loads_the_windows_by_their_first_day` |
| MB4 | B · repositorio | `save_service` sin cargarlas | muerto, `1 failed` | `test_save_service_returns_the_row_with_its_windows_loaded` |
| MB5 | B · modelo | relación sin `cascade="all, delete-orphan"` | muerto, `1 failed` | `test_save_service_replaces_the_windows_and_deletes_the_rows_that_left` |
| MB6 | B · modelo | relación sin `order_by` | muerto, `2 failed` | `…loads_the_windows_by_their_first_day`, `test_get_all_active_services_loads_their_windows` |
| MB7 | B · repositorio | `get_all_active_services` sin cargarlas (P9 b) | muerto, `1 failed` | `test_get_all_active_services_loads_their_windows` |
| MB8 | B · repositorio | `get_inactive_services` sin cargarlas (P9 b) | muerto, `1 failed` | `test_get_inactive_services_loads_their_windows` |
| MC1 | C · reglas | `start < first_day` → `<=` (hoy no se puede abrir) | muerto, `2 failed` | `[create-today]` |
| MC2 | C · reglas | `end > last_day` → `>=` | muerto, `1 failed` | `[create-up-to-the-horizon]` |
| MC3 | C · reglas | no junta franjas que se tocan (`<= 1` → `<= 0`) | muerto, `1 failed` | `[join-two-touching-windows]` |
| MC4 | C · reglas | junta franjas con un día de hueco (`<= 2`) | muerto, `1 failed` | `[fill-a-past-gap]` |
| MC5 | C · reglas | ignora lo guardado (`_merged([])`) | muerto, `6 failed` | `[d11-shorten]`, `[d11-resend-december-and-add-january]` |
| MC6 | C · reglas | Colombia en UTC+0 | muerto, `1 failed` | `test_today_is_the_date_in_colombia[23h59-in-bogota]` |
| MC7 | C · reglas | sin la regla "`always` no lleva franjas" | muerto, `1 failed` | `test_always_takes_no_window` |
| MC8 | C · reglas | sin la regla "`date_ranges` con al menos una" | muerto, `1 failed` | `test_date_ranges_needs_at_least_one_window` |
| MC9 | C · reglas | basta con que la parte pasada empiece dentro de un bloque | muerto, `3 failed` | `[stretch-within-the-past]` |
| MC10 | C · reglas | la parte pasada es la franja entera | muerto, `1 failed` | `[stretch-a-started-window]` |
| MC11 | C · reglas | la parte posterior al tope es la franja entera | muerto, `1 failed` | `[stretch-back-a-window-past-the-horizon]` |
| MC12 | C · reglas | tope de 366 días | muerto, `1 failed` | `[create-one-day-past-the-horizon]` (el test escribe el 15 dic 2027 literal) |
| MD1 | D · servicio | el alta no llama a `check_availability` | muerto, `5 failed` | los 5 casos de `test_create_that_breaks_an_availability_rule_is_400_before_any_image_moves` |
| MD2 | D · servicio | la fila `CREATE` sin franjas | muerto, `3 failed` | `test_create_in_date_ranges_…`, `test_create_package_promotes_temporal_url` |
| MD3 | D · DTO | `ServiceCreate` no ordena ni comprueba la lista | muerto, `3 failed` | `[windows-share-a-day]`, `[window-ends-before-it-starts]` |
| MD4 | D · DTO | solape con `<` (dos franjas que comparten un día pasan) | muerto, `1 failed` | `[windows-share-a-day]` |
| MD5 | D · DTO | el modo con `date_ranges` por defecto | muerto, `2 failed` | `[mode-missing]`, el test de OpenAPI |
| MD6 | D · DTO | máximo 365 franjas | muerto, `1 failed` | `test_create_with_366_single_dates_fills_the_horizon` |
| MD7 | D · DTO | `ServiceDetailResponse` sin franjas | muerto, `7 failed` | `test_create_in_always_stores_no_window`, `test_deleted_column_returns_off_rule_package` |
| MD8 | D · servicio | la comprobación después de promover las imágenes | muerto, `5 failed` | los 5 casos 400 del alta (`promote_to_permanent` se llamó) |
| MD9 | D · servicio | el alta no guarda las franjas | muerto, `5 failed` | `test_create_with_touching_windows_is_accepted` |
| MD10 | D · DTO | `_sorted_without_overlap` devuelve la lista sin ordenar | muerto, `1 failed` | `test_create_in_date_ranges_stores_answers_and_audits_the_windows` |
| MD11 | D · servicio | `model_dump` sin excluir las franjas (rincón 1) | muerto, `5 failed` | `test_create_in_date_ranges_stores_answers_and_audits_the_windows` |
| MD12 | D · DTO | sin la regla "no termina antes de empezar" | muerto, `1 failed` | `[window-ends-before-it-starts]` (la base responde 409) |
| MD13 | D · DTO | `ServiceListResponse` sin franjas (P9 b) | muerto, `8 failed` | `test_both_package_lists_show_the_mode_and_the_windows`, los 6 de `test_public_catalog_returns_stored_package_verbatim` |
| MD14 | D · DTO | `ServiceListResponse` sin modo (P9 b) | muerto, `8 failed` | los mismos 8 que MD13 |
| ME1 | E · servicio | solo se comprueba si viene el modo | muerto, `6 failed` | `[d11-stretch-into-november]`, `[p6-a-package-left-without-windows]`, `[p12-a-package-in-always-with-windows]` |
| ME2 | E · servicio | nombrar `always` no vacía la lista | muerto, `2 failed` | `test_switching_to_always_deletes_the_windows`, `[p12-naming-always]` |
| ME3 | E · servicio | la edición ignora lo guardado | muerto, `4 failed` | `[d11-shorten]`, `test_shortening_a_window_leaves_its_reservations_as_they_are`, `[windows-that-already-passed]` |
| ME4 | E · servicio | audita las franjas aunque no cambien | muerto, `18 failed` | `test_resending_the_same_windows_in_another_order_changes_nothing`, `[an-empty-list-on-a-valid-package]`, los 2 de `test_naming_date_ranges_…` y 14 de `tests/test_services.py` que piden "sin fila" (BE-37, BE-38) |
| ME5 | E · DTO | `availability_windows` sin `NoExplicitNull` | muerto, `1 failed` | `[windows-null]` |
| ME6 | E · DTO | `ServiceUpdate` no ordena ni comprueba la lista | muerto, `2 failed` | `[windows-share-a-day]` de la edición, `…in_another_order…` |
| ME7 | E · servicio | solo se comprueba si la petición nombra el modo o las franjas (la P6 a que medía `6a2b6b8`; en `6a2b6b8`, ME7 era lo contrario, "comprueba siempre", y hoy es la regla) | muerto, `2 failed` | `[p6-a-package-left-without-windows]`, `[p12-a-package-in-always-with-windows]` |
| ME8 | E · servicio | la comprobación después de las imágenes | muerto, `8 failed` | los 8 casos de `test_update_that_breaks_an_availability_rule_is_400_and_changes_nothing` |
| ME9 | E · servicio | el modo final ignora el enviado | muerto, `7 failed` | `test_switching_to_always_…`, `test_switching_to_date_ranges_…`, `[to-always]`, los 2 de `test_naming_date_ranges_…` |
| ME10 | E · servicio | la edición no audita las franjas | muerto, `6 failed` | `[d11-shorten]` de la edición, `[p12-an-empty-list]` |
| ME11 | E · servicio | la edición audita pero no reemplaza | muerto, `8 failed` | `test_shortening_a_window_leaves_its_reservations_as_they_are`, `[p12-naming-always]` |
| ME12 | E · servicio | `model_dump` de la edición sin excluir las franjas | muerto, `7 failed` | `[d11-shorten]` de la edición, `[p12-an-empty-list]` |
| ME13 | E · `app/main.py` | sin la entrada `"availability_mode"` de `field_dict` | **vivo, declarado** (`992 passed`) | ninguno: solo cambia un texto en español del 422, que AGENTS §5 prohíbe afirmar |
| ME14 | E · servicio | vuelve a P12 (a): vacía la lista si el modo **final** es `always` | muerto, `1 failed` | `[p12-a-package-in-always-with-windows]`, el único |
| ME15 | E · servicio | `activar` no comprueba (P11 a) | muerto, `3 failed` | los 3 casos de `test_activating_a_malformed_package_is_400_and_changes_nothing` |
| ME16 | E · servicio | `desactivar` también comprueba | muerto, `2 failed` | los 2 de `test_a_malformed_package_can_be_deactivated_deleted_and_recovered` |
| ME17 | E · servicio | `activar` comprueba solo si el paquete estaba inactivo | muerto, `1 failed` | `[already-active]` |
| ME18 | E · servicio | `activar` comprueba después de guardar | muerto, `3 failed` | los 3 de `test_activating_a_malformed_…`: dos responden 400 con el paquete ya activo; el activo no se comprueba |
| ME19 | E · servicio | `activar` juzga las franjas guardadas como nuevas (`check_availability(…, [], windows, …)`) | muerto, `1 failed` | `test_activating_a_package_whose_window_already_started_is_accepted` |
| ME20 | E · servicio | nombrar cualquier modo vacía la lista | muerto, `2 failed` | los 2 de `test_naming_date_ranges_keeps_the_windows_of_a_package_in_always` |

9. **Qué NO se toca.** Ninguna ruta nueva ni cambio de router; `desactivar`, la papelera y `recuperar`, que no
   comprueban nada (P11 b; `activar` comprueba en el servicio); las lecturas, que nunca fallan; `min_lead_days`; la tabla `reservations` (ni se lee); la
   migración de BE-19, el `CHECK` y los `ON DELETE`; los `commit()` de los repositorios; `_DOMAIN_ERROR_STATUS`; la
   versión; el cliente; CONTEXT, PLAN y backlog (se escriben en el cierre).

## Regla de alcance

**Sí:** el ADR-0027 y la línea de estado de ADR-0026; la relación y su carga en los seis métodos del repositorio
que leen paquetes (`create_service`, `get_all_active_services`, `get_inactive_services`, `get_deleted_services`,
`get_service_by_id`, `save_service`); el módulo de reglas; los campos en `ServiceCreate`, `ServiceUpdate`,
`ServiceListResponse` y `ServiceDetailResponse`; el alta, la edición y la comprobación de `activar` (P11 b);
cuatro entradas de `field_dict`; los tests; los dos README. **No:** todo lo del punto 9 del Análisis. Lo que
aparezca fuera de esto va a Residuales.

## Fases

Cómo se aplica cada Anexo: se copia el bloque entre `~~~~diff` y `~~~~` a un archivo fuera del repositorio (p. ej.
`%TEMP%\be73-B.diff`) y, desde la raíz del repo, primero `git apply --include="tests/*" <archivo>` (RED) y después
`git apply --exclude="tests/*" <archivo>` (GREEN). Medido así en una copia limpia ("Qué se midió"). El bloque se copia
tal cual, sin la línea `~~~~diff` ni la `~~~~` final. La compuerta se corre como dice AGENTS §6:
`./venv/Scripts/python.exe scripts/check.py`.

### Fase A — ADR-0027 y la línea de estado de ADR-0026 (la más pequeña)
- **Por qué es la A:** es la única sin código y la de menor riesgo; empata en archivos con C y F. F tiene menos líneas,
  pero describe el contrato de D y E y no puede ir antes.
- **Archivos (2):** `docs/adr/0027-un-paquete-nace-con-su-modo-y-ninguna-peticion-abre-fechas-pasadas.md` (nuevo),
  `docs/adr/0026-un-paquete-nace-sin-fechas-y-borrar-nunca-borra-reservas.md`.
- **Cambios exactos:** crear ADR-0027 con el texto literal del Anexo A, sustituyendo `<fecha>` (una vez) por la fecha
  de aprobación que diga la línea **Estado** de la cabecera de este plan. En ADR-0026, la línea 3 pasa a ser la que da
  el Anexo A (misma fecha). Nada más de ADR-0026 cambia (ADR-0009; precedente: ADR-0017 respecto de ADR-0019).
- **Tests (RED primero):** no aplica (documentación). Comprobación: `git diff --stat` muestra 1 archivo nuevo y en
  ADR-0026 solo las líneas de estado; `./venv/Scripts/python.exe scripts/check.py --no-tests` en verde.
- **Criterio de aceptación:** ADR-0027 es exactamente el Anexo A (con la fecha); ADR-0026 solo cambia en su estado;
  `grep -c "<fecha>" docs/adr/0027-*.md docs/adr/0026-*.md` → `0` y `0`.
- **Fuera de alcance:** AGENTS.md (R2), CONTEXT, PLAN y backlog.
- **Commit:**
  ```
  docs(adr): add ADR-0027 on the mode a package is born with

  BE-73 lets an admin register the availability mode and the windows of
  a package. David decided that no package is born in a mode nobody
  chose: the mode is required on create and date_ranges needs at least
  one window. That changes point 1 of ADR-0026 (a new package is born in
  date_ranges with no window), so a new ADR supersedes that point
  (ADR-0009, point 3); points 2 to 4 of ADR-0026 stay.

  ADR-0027 also records the rules of the windows: they never share a
  day, switching to always deletes them, a PUT replaces the whole list,
  no update leaves a package that breaks them and no package that
  breaks them is activated, every package answer shows them, and no
  request opens a day before today in Colombia or more than 365 days
  ahead, judging only the days the request adds.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase B — El paquete conoce sus franjas (sin cambio de contrato)
- **Archivos (4):** `app/models/service.py`, `app/repositories/service_repository.py`,
  `tests/test_service_repository.py`, `tests/test_service_availability_schema.py`.
- **Antes de empezar:** el paso P0 de David está en la bitácora y coincide con lo esperado.
- **Cambios exactos:** Anexo B. Relación `availability_windows` (`cascade="all, delete-orphan"`,
  `order_by=start_date`, sin `back_populates`: nadie lee la franja hacia su paquete); `selectinload` de las franjas en
  `create_service`, `get_all_active_services`, `get_inactive_services`, `get_deleted_services`, `get_service_by_id` y
  `save_service` (también los dos listados: su DTO las muestra, P9 b); docstrings de los dos modelos (rincón 2: la
  base admite solapes, la aplicación no los guarda) y del test de esquema.
- **Tests (RED primero):** 9 tests nuevos al final de `tests/test_service_repository.py`. Esperado: `9 failed, 912
  passed`.
- **Criterio de aceptación:** compuerta en 0 con `921 passed`, ≥ 98,78 % (medido 98,78 %), mypy 74; MB1–MB8 muertos.
- **Fuera de alcance:** DTO, servicio y rutas (D, E); migraciones (no hay).
- **Commit:**
  ```
  feat(services): relate a package to its availability windows

  BE-19 created service_availability_windows but TouristService did not
  know its windows, so nothing could read or write them through the
  ORM. The package now owns them as it owns its images: a delete-orphan
  list, loaded by first day, that the next commits replace whole.

  - app/models/service.py: availability_windows relationship; the
    docstrings say the database admits overlapping windows and the
    application does not store them (ADR-0027).
  - app/repositories/service_repository.py: every method that reads
    packages loads the windows, the two lists included, because a lazy
    load raises MissingGreenlet on an async session and every package
    answer will show them.
  - tests: nine repository tests (order, isolation, both lists,
    recycle bin, create, save, replacement deletes the old rows); the
    schema test that stores overlapping windows explains why it still
    holds.

  No schema change: alembic check finds nothing to migrate.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase C — Las reglas de disponibilidad, en un módulo puro
- **Archivos (2):** `app/services/availability_rules.py` (nuevo), `tests/test_availability_rules.py` (nuevo).
- **Cambios exactos:** Anexo C. `COLOMBIA_TZ` (UTC−5 fijo), `OFFER_HORIZON_DAYS = 365`, `type Span`, `utc_now()`,
  `colombia_today()`, `check_availability(mode, stored, requested, today)` y dos funciones privadas (`_merged`,
  `_opens_a_day_outside`).
- **Tests (RED primero):** 22 tests unitarios: la tabla de la decisión 11 (ids `d11-…`) y sus bordes, el modo, y la
  fecha de Colombia en 04:59 y 05:00 UTC. Esperado: `Interrupted: 1 error during collection` (`ImportError`).
- **Criterio de aceptación:** compuerta en 0 con `943 passed`, ≥ 98,78 % (medido 98,84 %), mypy 76, `4 kept`;
  `availability_rules.py` al 100 %; MC1–MC12 muertos.
- **Fuera de alcance:** usar las reglas (D, E); mover `colombia_today` a un módulo común (R4).
- **Commit:**
  ```
  feat(services): add the availability rules of a package

  The rules of ADR-0027 that depend on today or on what is stored live
  in one pure module, tested without a database or a request:

  - always takes no window and date_ranges at least one;
  - a request opens no day before today nor after today plus 365 days,
    and only the days it adds to the stored ones are judged, so a
    window that already started can be sent again or shortened
    (decision 11 of the BE-73 addendum, whose five cases are tests).

  It compares spans, not days, so a window decades long costs the same
  as a single date. Today is the date in Colombia on a fixed UTC-5, as
  in scripts/check_docs.py: zoneinfo needs tzdata on Windows, and
  tzdata is not a dependency. Nothing calls the module yet.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase D — `POST /servicios/` exige el modo y guarda las franjas (cambio de contrato)
- **Archivos (5):** `app/schemas/service.py`, `app/services/tourist_services_service.py`, `tests/test_services.py`,
  `tests/test_audit.py`, `tests/test_package_availability.py` (nuevo).
- **Cambios exactos:** Anexo D. En el DTO: `MAX_AVAILABILITY_WINDOWS = 366`, `AvailabilityWindow` (sin validadores,
  la misma clase entra y sale: regla A9), `_sorted_without_overlap`, y en `ServiceCreate` `availability_mode`
  (obligatorio) y `availability_windows` (`[]` por defecto, `max_length=366`, ordenadas y sin solapes);
  `ServiceListResponse` y `ServiceDetailResponse` ganan las dos (P9 b). En el servicio: `_spans`, `_window_rows`,
  `_audited_windows`; el alta comprueba antes de tocar el CDN, excluye las franjas de `model_dump`, las guarda y las
  audita.
- **Tests (RED primero):** los tres archivos de tests. Esperado: `28 failed, 934 passed`.
- **Criterio de aceptación:** compuerta en 0 con `962 passed`, ≥ 98,84 % (medido 98,87 %), mypy 77; MD1–MD14 muertos.
- **Fuera de alcance:** la edición (E); `field_dict` (E); la consulta de disponibilidad (BE-17); los README (F); la
  versión.
- **Commit:**
  ```
  feat(services)!: require the availability mode when creating a package

  POST /servicios/ now receives availability_mode, required, and
  availability_windows; no package is born in a mode nobody chose
  (ADR-0027). A package in date_ranges needs at least one window and
  one in always takes none; the windows never share a day and open no
  day before today in Colombia or after the next 365 days. All of it is
  checked before any image is promoted.

  - app/schemas/service.py: AvailabilityWindow, received and answered
    as it is; ServiceCreate sorts the windows and rejects a backwards
    or overlapping one with a 422; ServiceListResponse and
    ServiceDetailResponse show the mode and the windows, so the lists
    show what an admin edits.
  - app/services/tourist_services_service.py: the windows are left out
    of model_dump, as image_urls, stored as rows of the package and
    written to the CREATE row with the mode (residual R2 of BE-19).
  - tests: a new module for the availability of a package; every
    existing create sends availability_mode always, and the keys of
    the package answers and the CREATE row grow by two.

  BREAKING CHANGE: POST /servicios/ answers 422 without
  availability_mode, and 400 when the mode and the windows break a
  rule of ADR-0027. Every package answer of POST, PUT, the recycle
  bin and the two lists carries availability_mode and
  availability_windows.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase E — `PUT /servicios/{id}` reemplaza la lista de franjas y `activar` rechaza un paquete mal formado (cambio de contrato)
- **Archivos (5):** `app/schemas/service.py`, `app/services/tourist_services_service.py`, `app/main.py`,
  `tests/test_package_availability.py`, `tests/test_services.py`.
- **Cambios exactos:** Anexo E. `ServiceUpdate` gana `availability_mode` y `availability_windows`, los dos con
  `NoExplicitNull` (ADR-0020), y el mismo validador de la lista. `update_package_details` decide el estado final
  (Análisis, punto 3: solo una petición que nombra `always` vacía la lista, P12 b), lo comprueba primero y en toda
  petición (P6 b), reemplaza la lista si cambió y la audita entera. `toggle_package_status`, al activar, comprueba el
  modo y las franjas guardados con `check_availability` antes de cambiar nada; al desactivar no comprueba (P11 b).
  `field_dict` gana cuatro nombres en español (`availability_mode`, `availability_windows`, `start_date`,
  `end_date`). En `tests/test_services.py`, el fixture `test_package` y `_persist_package` siembran el paquete en
  `always`: sin modo nacía en `date_ranges` sin franjas, y con P6 (b) sus 21 ediciones responderían 400.
- **Tests (RED primero):** 30 tests nuevos en `tests/test_package_availability.py` (los 18 de la edición, un caso más
  en su tabla de 400 y 11 de P11 b y P12 b, al final) y las dos semillas de `tests/test_services.py`. Esperado:
  `25 failed, 967 passed` (los 5 que pasan fijan lo que no cambia: el reenvío en otro orden, `[]` sobre un paquete en
  `always` sin franjas, activar un paquete cuya franja ya empezó y los 2 de retirar un paquete mal formado).
- **Criterio de aceptación:** compuerta en 0 con `992 passed`, ≥ 98,87 % (medido 98,89 %), mypy 77; ME1–ME12 y
  ME14–ME20 muertos; ME13 vivo y declarado (solo cambia un texto en español, que AGENTS §5 prohíbe afirmar).
- **Fuera de alcance:** qué reservas quedan fuera tras un recorte (BE-70); las imágenes; `desactivar`, la papelera y
  `recuperar`, que no comprueban nada (P11 b); las lecturas, que nunca fallan (Adenda 3); los README (F).
- **Después del commit:** el paso P2 de David contra PostgreSQL (abajo), antes de F.
- **Commit:**
  ```
  feat(services)!: replace the availability windows of a package on update

  PUT /servicios/{id} takes availability_mode and availability_windows.
  The list sent is the list the package keeps: it replaces the stored
  one, and a request that names always deletes the windows (decisions
  4 and 8 of the BE-73 addendum). Every request is checked first,
  before any change or CDN call, with the rules of ADR-0027, whether
  or not it names the mode or the windows: no update leaves a package
  that breaks them, and one that breaks them (in date_ranges without
  windows, or in always with windows) takes no update until the
  request makes it valid. A window that already started can be sent
  again or shortened.

  PATCH /servicios/{id}/activar refuses such a package too, so the API
  never publishes it; deactivating, the recycle bin and recovering
  check nothing, so it can always be withdrawn (addendum 3).

  - app/schemas/service.py: both fields reject an explicit null
    (ADR-0020); the list is sorted and checked as on create.
  - app/services/tourist_services_service.py: a changed list is
    audited whole, old and new, by first day; the same windows in
    another order are no change (ADR-0021). Shortening a window does
    not touch any reservation and answers only the package; which
    reservations were left outside is backlog BE-70. Activating checks
    the stored mode and windows before changing anything.
  - app/main.py: the 422 handler names the four new fields in Spanish.
  - tests: the BE-73 cases of the update, among them the table of
    decision 11 and a reservation that a shortening leaves untouched;
    the cases of addendum 3 for a package that breaks the rules; the
    packages that tests/test_services.py seeds start in always, a
    valid package.

  BREAKING CHANGE: PUT /servicios/{id} answers 400 when the package
  would keep a mode and windows that break ADR-0027, also when the
  request names neither: a package in date_ranges without windows, or
  in always with windows, takes no update until the request fixes it.
  PATCH /servicios/{id}/activar answers 400 for such a package and
  leaves it as it was.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase F — Los README muestran el modo y las franjas
- **Archivos (2):** `README.md`, `README.es.md`.
- **Cambios exactos:** Anexo F: dos claves en el ejemplo de `/servicios/` y un párrafo debajo, en cada idioma.
- **Tests (RED primero):** no aplica (documentación fuera de `check_docs`). Comprobación: `grep -c
  "availability_mode" README.md README.es.md` → `2` y `2`.
- **Criterio de aceptación:** compuerta en 0 con `980 passed` (sin cambios).
- **Fuera de alcance:** las notas de versión del README (las escribe el PR `chore(release)`, ADR-0025).
- **Commit:**
  ```
  docs(readme): show availability mode and windows in the payload example

  POST /servicios/ requires availability_mode since the BE-73 breaking
  change, so the payload example of both READMEs was no longer valid.
  It now carries the mode and two windows, and a short paragraph says
  the rules of ADR-0027.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

## Pasos de David contra PostgreSQL (`cmd`, puerto 5432; aviso 1 de la adenda)

Desde `C:\projects\ecotur-asoprado`, con el contenedor `ecotur_postgres` (puerto **5432**; en este Windows un
PostgreSQL instalado escucha en el 5433, bitácora `2026-12-04`) y el `.env` apuntando a él. Las salidas de `alembic`
están medidas en SQLite por este plan; la de `docker port` es **de memoria**. Cada salida, literal, a la bitácora y al
handoff de la fase. Si una no coincide, se detiene y se avisa.

**P0 — antes de la fase B** (con la fase A hecha o no: no cambia código):

| Comando | Esperado |
|---|---|
| `docker port ecotur_postgres` | `5432/tcp -> 0.0.0.0:5432` (puede salir además una línea `[::]:5432`) |
| `venv\Scripts\python.exe -c "from sqlalchemy.engine import make_url; from app.core.config import get_database_settings; u = make_url(get_database_settings().database_url); print(u.host, u.port, u.database)"` | `localhost 5432 ecotur_db` (o `127.0.0.1`). No imprime la contraseña. **Si dice `5433` u otra base, se detiene:** el `alembic` de abajo miraría otro PostgreSQL |
| `venv\Scripts\python.exe -m alembic current` | `b19c3f5a7b32 (head)` |
| `venv\Scripts\python.exe -m alembic check` | `No new upgrade operations detected.` |

**P1 — después del commit de B, antes de C:**

| Comando | Esperado |
|---|---|
| `venv\Scripts\python.exe -m alembic heads` | `b19c3f5a7b32 (head)` (ninguna migración nueva) |
| `venv\Scripts\python.exe -m alembic check` | `No new upgrade operations detected.` (la relación no es esquema) |

**P2 — después del commit de E, antes de F: una franja se escribe y se reemplaza en PostgreSQL** (Adenda 2; lo pidió
David el 5 dic). Escribe un paquete de prueba por la API, con su franja, la reemplaza con un `PUT` y lee las filas con
`psql`. No borra nada: el paquete queda inactivo (no sale en el catálogo) y sus filas quedan como prueba; si David
quiere apartarlo después, la papelera (`DELETE /servicios/{id}`) lo aparta sin borrar ninguna fila (ADR-0026). Dos
ventanas de `cmd`, las dos en `C:\projects\ecotur-asoprado`. **Medido por este plan** en una copia de la fase F contra
SQLite, con el mismo `cmd` (`cmd /c` de un `.bat`, sin `doskey`): los bloques de `set`, `python` y `curl`, y sus
salidas. **De memoria, sin medir:** todo lo que pasa por `Q` (salidas de `psql`: formato de columnas, orden de las
claves de un `jsonb`) y que `doskey` expanda `%ID%` dentro de `Q`. Las fechas valen si P2 se corre antes del 1 mar
2027 (ninguna petición abre un día pasado); después, se cambia 2027 por 2028 en todas las fechas de P2.

Ventana 1, la macro de `psql` (la usó David el 7 dic, bitácora `2026-12-07`):

```cmd
doskey Q=docker exec ecotur_postgres psql -U postgres -d ecotur_db -c $*
```

**P2.1 — A qué base se conecta la aplicación.** Cada línea añade un trozo a `C`; la última lo ejecuta:

```cmd
set C=from app.core.config import get_database_settings as s
set C=%C%; from sqlalchemy.engine import make_url as m
set C=%C%; u = m(s().database_url)
set C=%C%; print(u.host, u.port, u.database)
venv\Scripts\python.exe -c "%C%"
```

Esperado: `localhost 5432 ecotur_db` (o `127.0.0.1 5432 ecotur_db`), sin la contraseña. **Si dice `5433` u otra base,
se detiene:** todo lo de abajo escribiría en otro PostgreSQL.

**P2.2 — La base del contenedor es la misma revisión:**

```cmd
Q "SELECT current_database(), version_num FROM alembic_version;"
```

Esperado (de memoria): una fila, `ecotur_db | b19c3f5a7b32`.

```cmd
venv\Scripts\python.exe -m alembic current
```

Esperado: `b19c3f5a7b32 (head)`. El lazo fuerte entre la aplicación y el contenedor es P2.6: lo que escribe la API
aparece en `psql`.

**P2.3 — Cuántas franjas hay antes** (se anota el número, `N`):

```cmd
Q "SELECT count(*) FROM service_availability_windows;"
```

**P2.4 — La aplicación, en la ventana 2** (se deja abierta hasta P2.9):

```cmd
venv\Scripts\python.exe -m uvicorn app.main:app --port 8000
```

Esperado: `Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)`.

**P2.5 — Entrar como admin** (ventana 1). La clave se escribe en la pregunta, no en el comando: no queda en el
historial de `cmd`. Si lleva `"` o `%`, este bloque no sirve y se entra desde `/docs`.

```cmd
set /p CORREO=Correo de un admin: 
set /p CLAVE=Su clave: 
```

```cmd
set J={\"email\": \"%CORREO%\", \"password\": \"%CLAVE%\"}
curl -s http://127.0.0.1:8000/usuarios/login ^
 -H "Content-Type: application/json" -d "%J%"
```

Esperado: `{"access_token":"eyJ…","token_type":"bearer"}`. La clave ya no hace falta y se borra de la ventana (`J`,
que también la lleva, se reescribe en P2.6):

```cmd
set CLAVE=
```

Se copia el valor de `access_token`, sin comillas:

```cmd
set TOKEN=pegue-aqui-el-access_token
```

**P2.6 — Crear el paquete con una franja** (el `JSON` se arma en `J`, en trozos):

```cmd
set J={\"name\": \"Prueba De Franjas En Postgresql\",
set J=%J% \"base_price\": 50000, \"party_size\": 2,
set J=%J% \"is_available\": false,
set J=%J% \"availability_mode\": \"date_ranges\",
set J=%J% \"availability_windows\": [{\"start_date\":
set J=%J% \"2027-03-01\", \"end_date\": \"2027-03-10\"}]}
```

```cmd
curl -s -i http://127.0.0.1:8000/servicios/ ^
 -H "Authorization: Bearer %TOKEN%" ^
 -H "Content-Type: application/json" -d "%J%"
```

Esperado: `HTTP/1.1 201 Created` y un cuerpo con `"availability_mode":"date_ranges"`,
`"availability_windows":[{"start_date":"2027-03-01","end_date":"2027-03-10"}]` y `"id":` seguido del número que se
anota:

```cmd
set ID=pegue-aqui-el-id
```

```cmd
Q "SELECT * FROM service_availability_windows WHERE service_id = %ID%;"
```

Esperado (de memoria): una fila, `<id de franja> | <ID> | 2027-03-01 | 2027-03-10`; se anota el id de la franja.

```cmd
Q "SELECT availability_mode FROM tourist_services WHERE id = %ID%;"
```

Esperado (de memoria): `date_ranges`: el valor del tipo `availability_mode` que escribió Python.

**P2.7 — Reemplazar la franja con dos** (un recorte y una fecha suelta):

```cmd
set J={\"availability_windows\": [
set J=%J% {\"start_date\": \"2027-03-01\", \"end_date\": \"2027-03-05\"},
set J=%J% {\"start_date\": \"2027-03-20\", \"end_date\": \"2027-03-20\"}]}
```

```cmd
curl -s -i -X PUT http://127.0.0.1:8000/servicios/%ID% ^
 -H "Authorization: Bearer %TOKEN%" ^
 -H "Content-Type: application/json" -d "%J%"
```

Esperado: `HTTP/1.1 200 OK` y un cuerpo con `"availability_windows":` seguido de
`[{"start_date":"2027-03-01","end_date":"2027-03-05"},` y `{"start_date":"2027-03-20","end_date":"2027-03-20"}]`.

```cmd
Q "SELECT * FROM service_availability_windows WHERE service_id = %ID%;"
```

Esperado (de memoria): **dos filas, `2027-03-01 | 2027-03-05` y `2027-03-20 | 2027-03-20`, y ninguna con el id de
franja anotado en P2.6**: el `DELETE` de la vieja y el `INSERT` de las nuevas entraron en el mismo `commit`.

```cmd
Q "SELECT count(*) FROM service_availability_windows;"
```

Esperado: `N + 2` (nada más se borró).

**P2.8 — La auditoría, en `jsonb`:**

```cmd
Q "SELECT action, changes->'availability_windows' FROM audit_logs WHERE entity_id = '%ID%';"
```

Esperado (de memoria; `jsonb` ordena las claves por longitud y luego por orden alfabético): dos filas, `CREATE` con
`[{"end_date": "2027-03-10", "start_date": "2027-03-01"}]` y `UPDATE` con `{"new": [` las dos franjas nuevas `], "old":
[` la de P2.6 `]}`. Si sale una fila más, es de otra entidad con el mismo id en texto: se anota.

**P2.9 — El listado "por activar" muestra las franjas** (P9 b, con el controlador `asyncpg`):

```cmd
curl -s http://127.0.0.1:8000/servicios/admin/inactivos ^
 -H "Authorization: Bearer %TOKEN%"
```

Esperado: una lista `JSON`; el paquete de `ID` lleva `"availability_mode":"date_ranges"` y las dos franjas de P2.7.
Después, `Ctrl+C` en la ventana 2.

Si una salida no coincide, se detiene y se avisa. Cada salida, literal, a la bitácora del día.

## Verificación final

Desde la raíz del repo, en Git Bash, con todas las fases hechas. Los números cuentan también el texto que este plan
dicta (docstrings, comentarios, nombres de tests). Medidos en la copia final salvo los de `git` (15, 16).

```bash
# 1. Quién nombra las franjas o el modo fuera del modelo → 23 líneas (eran 2: app/models/__init__.py)
grep -rn --include=*.py -E "ServiceAvailabilityWindow|service_availability_windows|availability_mode|AvailabilityMode" app | grep -v "^app/models/service.py" | wc -l
# 2. Los DTO de paquete → 34 líneas (eran 0)
grep -n -E "availability_mode|window|start_date|end_date" app/schemas/service.py | wc -l
# 3. Servicio y repositorio de paquetes → 61 líneas (eran 0)
grep -n -E "window|availability_mode|start_date|end_date" app/services/tourist_services_service.py app/repositories/service_repository.py | wc -l
# 4. Relaciones ORM → 3: images, availability_windows y service
grep -rn --include=*.py "relationship(" app/models
# 5. Nadie lee reservations (decisión 9) → 0
grep -rln --include=*.py -E "Reservation\b|reservations" app/repositories app/services app/api | wc -l
# 6. Constructor y auditoría del alta → 4 líneas: dos model_dump( (alta y edición), TouristService(**, getattr(saved
grep -n -E "model_dump\(|TouristService\(\*\*|getattr\(saved" app/services/tourist_services_service.py
# 7. overlap → 15 líneas: modelo 2, schemas 7, reglas 3, test de esquema 3
grep -rn -i "overlap" app tests --include=*.py | wc -l
# 8. Llamadas de tests a POST/PUT /servicios → 63 (eran 50; 3 son de los tests de P11 b: activar y retirar)
grep -rn --include=*.py -E "\"/servicios/\"|f\"/servicios/\{" tests | wc -l
# 9. A3 fuera de alcance: los commit() de los repositorios no cambian → 6
grep -rn "commit()" app/repositories | wc -l
# 10. Sin excepción nueva → 10 clases y 10 entradas en el registro, como antes
grep -c "(DomainError):" app/core/exceptions.py; sed -n '/_DOMAIN_ERROR_STATUS: dict/,/^}/p' app/main.py | grep -c "Error:"
# 11. Sin migración → 12 archivos y la misma cabeza
ls alembic/versions/*.py | wc -l; ./venv/Scripts/python.exe -m alembic heads
# 12. Sin zoneinfo → 1 línea, el docstring de availability_rules.py que dice por qué no
grep -rn --include=*.py -E "zoneinfo|ZoneInfo|tzdata" app
# 13. Sin rutas nuevas → 18; y el router no conoce las franjas → 0
grep -rn --include=*.py -E "@(public_|admin_)?router\.(get|post|put|patch|delete)" app/api/routers | wc -l; grep -rn -i "availability\|window" app/api | wc -l
# 14. min_lead_days fuera (decisión 7) → 0
grep -rn "min_lead_days" app/schemas app/services app/api | wc -l
# 15. Alcance → 16 archivos: app 6, tests 6, README 2, docs/adr 2; alembic 0
git diff --name-only 17a944c..HEAD -- app tests README.md README.es.md docs/adr alembic | wc -l
# 16. Compuerta → exit 0; 992 passed; cobertura ≥ 98,78 % (medido 98,89 %); 82 files; mypy 0 en 77; 4 kept
./venv/Scripts/python.exe scripts/check.py
```

## Residuales

- **R1 — Los dos listados ya muestran modo y franjas (P9 b).** Lo que el turista verá en el calendario (qué días
  quedan libres tras las reservas y la antelación) sigue siendo la consulta de disponibilidad de `(backlog BE-17)`.
  Sugerencia: nota en la fila BE-17 (los listados ya llevan modo y franjas; Adenda 2) y, de la Adenda 3: leer nunca
  falla, así que un paquete mal formado insertado por SQL ya activo sale en el catálogo tal cual (ninguna lectura
  comprueba). El otro caso que la Adenda 3 dejaba a BE-17, un paquete válido cuyas franjas ya pasaron todas, ya lo
  decidió David (7 dic, 14:01: se muestra y el cliente dice "PRÓXIMAMENTE") y está en la fila desde `9c4349f`.
- **R2 — AGENTS.md §3, "Reservas (ADR-0002, su addendum y ADR-0026)"**, no nombra ADR-0027. AGENTS solo cambia en un
  PR de David; sugerencia de viñeta: "**Franjas (ADR-0027):** el modo es obligatorio al crear; `date_ranges` con al
  menos una franja y `always` sin ninguna; las franjas no comparten día; toda edición deja el paquete válido; una
  petición no abre un día anterior a hoy (Colombia) ni a más de 365 días, y solo se juzgan los días que añade;
  `activar` no publica un paquete que no cumple estas reglas."
- **R3 — El cliente** `(backlog FE-21)`: además de `party_size`, al crear tiene que enviar `availability_mode` y, en
  `date_ranges`, las franjas; al editar, la lista completa, que lee de los listados o de la respuesta del paquete
  (P9 b); un paquete que no cumple las reglas no acepta ninguna edición que no lo deje válido (P6 b, P12 b), y
  `activar` responde 400 si no las cumple (P11 b). Sugerencia: nota en la fila FE-21 (el cliente envía el modo;
  Adenda 2).
- **R4 — "Hoy en Colombia" vive en `app/services/availability_rules.py`.** BE-70 lo necesita para la antelación
  (decisión 2 de su fila); su plan decide si lo mueve a un módulo común. Sugerencia: nota en la fila BE-70.
- **R5 — Los avisos de la suite pasan de 30 a 40:** son el `StarletteDeprecationWarning` de
  `HTTP_422_UNPROCESSABLE_ENTITY` de los 10 casos 422 nuevos; ya es `(backlog S5)`.
- **R6 — La fila `CREATE` se escribe en otro commit, después del paquete** (`app/services/tourist_services_service.py`,
  alta): si la auditoría falla, el paquete queda sin fila. Sin cambio en este ítem; ya es `(backlog A3)`, dentro de
  BE-70.
- **R7 — Cierre del ítem** (CONTEXT §6/§8, PLAN §2b, backlog BE-73 → Hecho, la nota "provisional hasta BE-70" de la
  decisión 9 en la fila BE-70): los escribe la sesión de cierre antes de mezclar el PR.
- **R8 — Reservar un paquete mal formado** (Adenda 3, límites). Este ítem impide activarlo y editarlo, no reservarlo,
  y uno insertado por SQL ya activo sigue en el catálogo. Que no se pueda reservar es de `(backlog BE-70)`. Que la
  base lo rechace no cabe en un `CHECK`: las dos reglas cruzan tablas y pedirían un disparador de PostgreSQL que la
  suite sobre SQLite no vería; un `INSERT` sin modo es `(backlog BE-81)`. Sugerencia: nota en la fila BE-70, junto a
  R4 y a la nota "provisional hasta BE-70" de la decisión 9.

## Referencias

- Pydantic · 2.12.5 · `field_validator`, `Field(max_length=…)` sobre listas, `BeforeValidator`, `model_fields_set` ·
  https://docs.pydantic.dev/2.12/concepts/validators/ · https://docs.pydantic.dev/2.12/concepts/models/#fields-set
- SQLAlchemy · 2.0.48 · `relationship(cascade="all, delete-orphan", order_by=…)` y `selectinload`; la carga perezosa
  en `AsyncSession` · https://docs.sqlalchemy.org/en/20/orm/cascades.html#delete-orphan ·
  https://docs.sqlalchemy.org/en/20/orm/queryguide/relationships.html#selectin-eager-loading ·
  https://docs.sqlalchemy.org/en/20/orm/extensions/asyncio.html#preventing-implicit-io-when-using-asyncsession
- FastAPI · 0.135.1 · un mismo modelo en entrada y salida publica un solo esquema (`AvailabilityWindow`, medido en el
  test de OpenAPI) · https://fastapi.tiangolo.com/how-to/separate-openapi-schemas/
- Python · 3.14.3 · `datetime.timezone` con desfase fijo, `itertools.pairwise`, sentencia `type`; `zoneinfo` y
  `tzdata` en Windows · https://docs.python.org/3.14/library/datetime.html#timezone-objects ·
  https://docs.python.org/3.14/library/itertools.html#itertools.pairwise ·
  https://docs.python.org/3.14/library/zoneinfo.html#data-sources
- Context7 no conectó (`CONNECT_TIMEOUT`, el 5 y el 7 dic): los enlaces son de memoria y el comportamiento se
  midió en las copias. La enmienda no usa ninguna API nueva.
- Fuentes de la decisión 11, leídas enteras el 5 dic 2026: https://www.kubernetes.dev/resources/keps/4008/ ·
  https://www.rfc-editor.org/rfc/rfc9110#section-9.3.4 ·
  https://developers.booking.com/connectivity/docs/b_xml-availability.md ·
  https://developers.booking.com/connectivity/docs/b_xml-availability-troubleshooting.md

## Anexo A — ADR-0027 y la línea de estado de ADR-0026 (fase A)

Archivo nuevo `docs/adr/0027-un-paquete-nace-con-su-modo-y-ninguna-peticion-abre-fechas-pasadas.md`, con este texto
literal; `<fecha>` se sustituye por la fecha de aprobación (línea **Estado** de la cabecera de este plan):

~~~~markdown
# ADR-0027 — Un paquete nace con el modo y las franjas que elige quien lo crea, y ninguna petición abre una fecha pasada

- **Estado:** aceptado (David, <fecha>, al aprobar el plan de BE-73)
- **Propuesta:** Claude, `plan-redactor` (5 dic 2026, enmendada dos veces el 7 dic), sobre la adenda de David a la
  verificación de BE-73 (4 dic, 17:03, 17:31 y 18:01), su Adenda 2 (5 dic, 17:20 a 19:04; 7 dic, 11:07 a 11:37) y su
  Adenda 3 (7 dic, 12:34 a 13:42)
- **Ubicación en el repo:** `docs/adr/0027-un-paquete-nace-con-su-modo-y-ninguna-peticion-abre-fechas-pasadas.md`
- **Supersede parcialmente:** ADR-0026, en su punto 1 ("un paquete nuevo nace en `date_ranges` y sin franjas"). Siguen
  vigentes sus puntos 2, 3 y 4 y el valor por defecto de la columna, `date_ranges`.
- **Origen:** backlog BE-73; `docs/deuda/BE-73/verificacion.md` (veredicto; adenda, decisiones 1 a 11; Adenda 2,
  decisiones sobre P1 a P10; Adenda 3, P11 y P12); `docs/deuda/BE-73/plan.md`. Relación: ADR-0002 y su addendum (el
  punto 4 describe la base, que sigue admitiendo franjas solapadas), ADR-0009 (punto 3: cambiar una decisión es un ADR
  nuevo), ADR-0003 (una regla rota es una excepción de dominio que traduce el handler), ADR-0020 (`null` explícito),
  ADR-0021 (la auditoría registra lo que cambió), ADR-0025 (cambio de contrato).

## Contexto

ADR-0026 decidió que un paquete nuevo nace en `date_ranges` y sin franjas, sin poder reservarse hasta que alguien
registre sus fechas, y BE-19 dejó la columna y la tabla sin ninguna ruta que las escriba. BE-73 es esa ruta: el alta y
la edición de un paquete (`POST` y `PUT /servicios`) reciben el modo y las franjas. Al decidirlo con casos delante,
David cambió el punto de partida: "dejar que un paquete se cree 'por defecto' es asumir algo que tal vez el admin o
gerente no pidió. Una API es un contrato" (decisión 2). Un paquete se reserva como mucho una vez por día (ADR-0002),
así que dos franjas sobre las mismas fechas no tienen sentido (decisión 3), y nadie puede reservar una fecha pasada
(decisión 5). La edición trae un caso que el alta no tiene: una franja guardada que ya empezó. Rechazarla por empezar
en el pasado impediría reenviarla o recortarla; aceptarla sin más permitiría abrir fechas pasadas (decisión 11).

## Decisión

1. **Quien crea un paquete elige su modo, y en `date_ranges` registra al menos una franja en la misma petición.**
   `availability_mode` es obligatorio en `POST /servicios/`. Un paquete en `always` no lleva franjas y uno en
   `date_ranges` lleva al menos una. El valor por defecto de la columna, `date_ranges`, se queda: solo lo recibe una
   fila insertada por SQL sin modo.
2. **`always` y las franjas no conviven.** Una petición que nombra `always` borra las franjas del paquete, y una que
   trae franjas con `always` se rechaza. Ninguna edición deja un paquete en `date_ranges` sin franjas ni en `always`
   con franjas.
3. **Dos franjas de un paquete no comparten ningún día:** se rechazan, no se funden. Dos franjas seguidas (una
   termina el 20 y la otra empieza el 21) no comparten día. La base sigue admitiendo franjas solapadas (addendum de
   ADR-0002, punto 4): esta regla vive en la aplicación.
4. **Ninguna petición abre un día anterior a hoy ni posterior a hoy más 365 días.** Hoy es la fecha de Colombia
   (UTC−5 fijo; el país no tiene horario de verano). Solo se juzgan los días que la petición añade a los que el
   paquete ya ofrece: una franja guardada que ya empezó se puede reenviar igual, recortar o estirar hacia el futuro, y
   no se puede estirar hacia el pasado. En un alta no hay nada guardado, así que todos sus días son nuevos. Hoy se
   puede abrir: la antelación mínima (`min_lead_days`) impide reservarlo, no ofrecerlo.
5. **La lista de franjas se edita de una sola forma:** el `PUT /servicios/{id}` trae la lista completa como debe
   quedar y reemplaza la guardada; no hay rutas para añadir o quitar una franja. Sin la clave, las franjas no cambian;
   `null` es 422 (ADR-0020); `[]` deja el paquete sin franjas, lo que solo vale en `always`. Un paquete lleva como
   mucho 366 franjas: una fecha suelta por cada día que una petición puede abrir.
6. **Las reglas se comprueban antes de cualquier cambio o llamada al CDN.** Las de forma (una franja que termina
   antes de empezar, dos que comparten un día, más de 366, el modo ausente o desconocido) las rechaza el DTO con 422.
   Las que dependen de hoy o de lo guardado (el modo y las franjas que no van juntos, un día fuera del rango) las
   rechaza el servicio con `BusinessRuleViolationError`, que responde 400 (ADR-0003); no hay excepción nueva. Toda
   edición se comprueba, nombre o no el modo y las franjas: ninguna deja un paquete que no cumple estas reglas, y uno
   que no las cumple no se edita en nada mientras la petición no lo deje válido. Uno en `always` con franjas no se
   repara solo: lo deja válido una petición que envía `[]`, nombra `always` o lo pasa a `date_ranges` sin abrir días
   fuera del rango del punto 4.
7. **Auditoría (ADR-0021).** La fila `CREATE` registra el modo y las franjas guardadas. Una edición que cambia las
   franjas registra la lista anterior y la nueva, por primer día; las mismas franjas en otro orden no son un cambio.
8. **Recortar una franja no toca ninguna reserva** y responde solo con el paquete. Decir qué reservas quedaron en
   fechas que ya no se ofrecen es de `(backlog BE-70)`; hasta entonces, esto es provisional.
9. **El modo y las franjas se ven en todas las respuestas de un paquete:** el alta, la edición, la papelera y los dos
   listados (el catálogo público y "por activar"), las franjas por primer día. Como el `PUT` reemplaza la lista, quien
   edita la lee donde la edita.
10. **Un paquete que no cumple estas reglas no se activa.** `PATCH /servicios/{id}/activar` responde 400
    (`BusinessRuleViolationError`) a un paquete en `date_ranges` sin franjas o en `always` con franjas, también si ya
    está activo, y no cambia nada ni deja fila de auditoría. Activar no abre ningún día, así que el punto 4 no lo
    juzga. `desactivar`, la papelera y `recuperar` no comprueban nada.

## Consecuencias

- **Cambio de contrato:** un `POST /servicios/` sin `availability_mode` recibe 422, un `PUT /servicios/{id}` que no
  deja el paquete válido recibe 400 aunque no nombre el modo ni las franjas, y un `PATCH /servicios/{id}/activar`
  sobre un paquete que no cumple las reglas recibe 400. Los dos commits llevan `!` (ADR-0025).
  El cliente ya no crea paquetes contra `develop` desde el PR #111 `(backlog FE-21)`; ahora tiene que enviar también
  el modo y, en `date_ranges`, las franjas. Las respuestas del alta, de la edición, de la papelera y de los dos
  listados llevan `availability_mode` y `availability_windows`; cada listado hace una consulta más, la de las franjas.
- Un paquete mal formado, en `date_ranges` sin franjas o en `always` con franjas (después de BE-73 solo lo deja una
  fila escrita por SQL), no se edita en nada mientras la petición no lo deje válido, y no se activa. El 7 dic la base
  local de David y la de `develop` no tenían ninguno en `date_ranges` sin franjas; si apareciera, David lo borra
  (bitácora `2026-12-07`).
- **Límites (Adenda 3).** Comprueban el modo y las franjas `POST /servicios/`, `PUT /servicios/{id}` y
  `PATCH /servicios/{id}/activar`; `desactivar`, la papelera (`DELETE /servicios/{id}`) y `recuperar` no comprueban
  nada: retirar un paquete mal formado se permite, y recuperarlo lo deja inactivo, en "por activar". Leer nunca
  falla: el DTO de salida no vuelve a aplicar reglas (backlog A9), así que un paquete mal formado no tumba el catálogo,
  y uno insertado por SQL ya activo sigue en él. Que no se pueda reservar es de `(backlog BE-70)`; que la base
  rechace un `INSERT` sin modo es `(backlog BE-81)`; las dos reglas que cruzan tablas pedirían un disparador de
  PostgreSQL que la suite sobre SQLite no vería.
- Con el tope de 365 días, quien quiera ofrecer un paquete más allá de un año vuelve a editarlo cuando se acerque la
  fecha.
- "Hoy" es UTC−5 fijo, como en `scripts/check_docs.py`: no hace falta una base de zonas horarias, que Windows no trae
  sin el paquete `tzdata`, y `tzdata` no es dependencia del proyecto. Si Colombia volviera a tener horario de verano,
  este punto se revisa.
- Una franja solapada insertada por SQL se muestra tal cual; reenviarla en un `PUT` da 422.
- Para cambiar la lista, el cliente envía también las franjas que se quedan: el `PUT` reemplaza, no añade.

## Alternativas consideradas

1. **Modo y franjas opcionales en el alta, con `date_ranges` por defecto** (recomendación de la sesión Mentor).
   Rechazada por David (decisión 2).
2. **Fundir dos franjas que se pisan.** Rechazada por David (decisión 3).
3. **Una ruta `POST` propia para añadir franjas.** Rechazada por David (decisión 11): no resuelve recortar una
   franja a medias y añade rutas.
4. **Aceptar franjas que empiezan en el pasado.** Rechazada por David (decisión 11): reabre la decisión 5.
5. **Declarar la regla para que la bloquee el cliente.** Rechazada por David (decisión 11): el contrato es la API.
6. **Juzgar cada franja entera: aceptar una que empezó en el pasado solo si llega idéntica a una guardada**, como la
   regla conservadora de KEP-4008, que ignora un error en un campo que no cambió. No elegida: rechaza un recorte, que
   la decisión 11 acepta, porque una franja recortada ya no es idéntica.
7. **Sin tope hacia el futuro.** No elegida: un año mal escrito (2062 por 2026) dejaría un paquete a la venta
   durante décadas. Booking.com también pone un tope.
8. **`ZoneInfo("America/Bogota")`.** No elegida: en Windows pide `tzdata`, que no es dependencia del proyecto.
9. **Una excepción de dominio nueva para las franjas, o 409.** No elegida: `BusinessRuleViolationError` ya significa
   "una regla de negocio rechaza la petición" y responde 400 en todo el proyecto (ADR-0003). RFC 9110 sugiere 409 o 415
   cuando la representación de un `PUT` no es coherente con el recurso; el proyecto no usa 409 para reglas de negocio.
10. **Una restricción `EXCLUDE USING gist` en la base contra los solapes.** No elegida, como en BE-19 (su P4): pide la
    extensión `btree_gist` y la suite, que corre en SQLite, no la vería.
11. **Comprobar solo la edición que nombra el modo o las franjas**, para que los paquetes en `date_ranges` sin franjas
    se pudieran seguir editando (P6 a del plan). Rechazada por David (5 dic): no quiere una excepción a su propia regla
    por paquetes de prueba; que esos paquetes los borra él lo dijo el 7 dic.
12. **El modo y las franjas solo en las respuestas del alta, la edición y la papelera** (P9 a del plan). Rechazada por
    David (5 dic): los listados son donde el cliente pinta el catálogo y las columnas de administración, y un admin
    tiene que ver las franjas "en el mismo sitio donde se editan las fechas".
13. **`activar` sin comprobar nada** (P11 a del plan): solo el `PUT` comprobaba, y un paquete en `date_ranges` sin
    franjas e inactivo se publicaba con 200, sin ningún día reservable. Rechazada por David (7 dic): ante datos escritos
    a mano en la base contra las reglas, un fallo ruidoso "en el sitio que hace sentido".
14. **Que cualquier edición repare un paquete en `always` con franjas borrándolas** (P12 a del plan): un
    `PUT {"party_size": 6}` respondía 200 y borraba las franjas, con su fila. Rechazada por David (7 dic): es la
    extensión de su P6 (b); un paquete mal formado no devuelve 200 a una edición que no lo corrige, y con (a) los dos
    estados mal formados se trataban distinto.

## Evidencia

- `docs/deuda/BE-73/plan.md`, medido por `plan-redactor` en copias del repositorio (5 dic 2026, y de nuevo el 7 dic
  con sus dos enmiendas): la compuerta pasa de 912 a 992 tests y la cobertura de 98,78 % a 98,89 %. Los cinco
  casos de la tabla de la decisión 11 son tests unitarios de las reglas y tests de `POST` y `PUT /servicios`, con hoy
  fijado en el 15 dic 2026. Los mutantes de las fases B a E están en el plan.
- Fuentes leídas por `plan-redactor` el 5 dic 2026, en la página entera:
  - Kubernetes, KEP-4008 "CRD Validation Ratcheting" (https://www.kubernetes.dev/resources/keps/4008/): "allows
    updates to custom resources that fail validation to succeed if the validation errors were on unchanged
    keypaths"; y, para las listas que cambian como una unidad, "the ratcheting rules do not apply to values nested
    inside atomic lists and maps". La comparación por días de la decisión 4 es lo que el KEP no hace dentro de una
    lista así.
  - RFC 9110, sección 9.3.4 (https://www.rfc-editor.org/rfc/rfc9110#section-9.3.4): "The PUT method requests that
    the state of the target resource be created or replaced with the state defined by the representation enclosed
    in the request message content", y "An origin server SHOULD verify that the PUT representation is consistent
    with its configured constraints for the target resource".
  - Booking.com, API de disponibilidad (https://developers.booking.com/connectivity/docs/b_xml-availability.md):
    admite fechas "from 1 day in the past (follows Central European Time (CET) timezone) and up to 5 years in
    future", recomienda "Provide availability for at least 12 months ahead" y "Send only changes, not full
    refreshes": trabaja por fechas, no reemplazando una lista. Sus errores de fechas que se pisan
    (`PRICE_DATES_OVERLAP`, `ADDITIONAL_GUEST_PRICE_DATES_OVERLAP`, en
    https://developers.booking.com/connectivity/docs/b_xml-availability-troubleshooting.md) son de precios, no de
    disponibilidad.
~~~~

En `docs/adr/0026-un-paquete-nace-sin-fechas-y-borrar-nunca-borra-reservas.md`, la línea 3

~~~~markdown
- **Estado:** aceptado (David, 1 dic 2026, al aprobar el plan de BE-19 con E0)
~~~~

pasa a ser (la misma `<fecha>`):

~~~~markdown
- **Estado:** aceptado (David, 1 dic 2026, al aprobar el plan de BE-19 con E0). **Superado parcialmente por ADR-0027**
  (<fecha>): el punto 1 (un paquete nuevo nace en `date_ranges` y sin franjas); los puntos 2, 3 y 4 siguen vigentes.
~~~~

## Anexos B a F — parches exactos de cada fase

Generados con `git diff --no-index` entre copias consecutivas y comprobados con `git apply` sobre una copia limpia de
`9c4349f` (punto "Qué se midió"). C y F no cambian respecto de `6a2b6b8`, ni B y D respecto de `2693b8a`; B, D y E llevan P6 (b) y P9 (b), y E además P11 (b) y P12 (b). Rutas relativas a la raíz del repo.

### Anexo B — fase B (relación y carga)

~~~~diff
diff --git a/app/models/service.py b/app/models/service.py
index d0d69e9..580580b 100644
--- a/app/models/service.py
+++ b/app/models/service.py
@@ -38,14 +38,15 @@ class AvailabilityMode(str, enum.Enum):  # noqa: UP042 (backlog D2)
 class TouristService(Base):
     """SQLAlchemy domain model for a tourist service offered on the platform.
 
-    Owns its images: deleting a service removes them both in the ORM
-    (``delete-orphan`` cascade) and in the database (``ON DELETE CASCADE`` foreign key).
-    They load in the order they were stored (by id), so the first one is the primary
-    image and the same list reads the same on every database (ADR-0021).
-
-    A new package is born in ``date_ranges`` with no window, so it cannot be booked until its
-    dates are registered (backlog BE-73); the packages stored before BE-19 were migrated to
-    ``always``. The minimum lead time is at least one day, and the database enforces it.
+    Owns its images and its availability windows: deleting a service removes them both in the
+    ORM (``delete-orphan`` cascade) and in the database (``ON DELETE CASCADE`` foreign key).
+    The images load in the order they were stored (by id), so the first one is the primary
+    image and the same list reads the same on every database (ADR-0021); the windows load by
+    their first day.
+
+    ``date_ranges`` is the column's default, the mode of a row inserted without one; the
+    packages stored before BE-19 were migrated to ``always`` (ADR-0026). The minimum lead
+    time is at least one day, and the database enforces it.
     """
 
     __tablename__ = "tourist_services"
@@ -79,6 +80,10 @@ class TouristService(Base):
         cascade="all, delete-orphan",
         order_by=lambda: ServiceImage.id,
     )
+    availability_windows: Mapped[list[ServiceAvailabilityWindow]] = relationship(
+        cascade="all, delete-orphan",
+        order_by=lambda: ServiceAvailabilityWindow.start_date,
+    )
 
 
 class ServiceImage(Base):
@@ -101,9 +106,10 @@ class ServiceAvailabilityWindow(Base):
     """SQLAlchemy domain model for a span of days on which a tourist service can be booked.
 
     Read only when the service is in ``date_ranges`` (ADR-0002). Both ends are included, so a
-    single date is a window whose first and last days are the same; windows of one service may
-    overlap, and a day is open if any of them covers it. Deleting the service deletes its
-    windows in the database (``ON DELETE CASCADE``), as it does its images.
+    single date is a window whose first and last days are the same. The database lets two
+    windows of one service overlap, and a day is open if any of them covers it (ADR-0002,
+    addendum, point 4); the application never stores two that overlap (ADR-0027). Deleting the
+    service deletes its windows, in the ORM and in the database, as it does its images.
     """
 
     __tablename__ = "service_availability_windows"
diff --git a/app/repositories/service_repository.py b/app/repositories/service_repository.py
index e9a09d7..251725a 100644
--- a/app/repositories/service_repository.py
+++ b/app/repositories/service_repository.py
@@ -12,44 +12,56 @@ class ServiceRepository:
         self.db = db
 
     async def create_service(self, service: TouristService) -> TouristService:
-        """Creates a new TouristService entity."""
+        """Creates a TouristService and returns it with its images and windows loaded."""
         self.db.add(service)
         await self.db.commit()
         # The freshest db registry, in which all the tourist service's images are properly
         # linked to their corresponding service, is retrieved.
         stmt = (
             select(TouristService)
-            .options(selectinload(TouristService.images))
+            .options(
+                selectinload(TouristService.images),
+                selectinload(TouristService.availability_windows),
+            )
             .where(TouristService.id == service.id)
         )
         result = await self.db.execute(stmt)
         return result.scalar_one()
 
     async def get_all_active_services(self) -> list[TouristService]:
-        """Returns a list of active TouristService entities (is_available = True)."""
+        """Returns the active TouristService entities, with their images and windows loaded."""
         stmt = (
             select(TouristService)
-            .options(selectinload(TouristService.images))
+            .options(
+                selectinload(TouristService.images),
+                selectinload(TouristService.availability_windows),
+            )
             .where(TouristService.is_available == True, TouristService.deleted_at.is_(None))
         )
         result = await self.db.execute(stmt)
         return list(result.scalars().all())
 
     async def get_inactive_services(self) -> list[TouristService]:
-        """Returns a list of inactive TouristService entities (is_available = False)."""
+        """Returns the inactive TouristService entities, with their images and windows loaded."""
         stmt = (
             select(TouristService)
-            .options(selectinload(TouristService.images))
+            .options(
+                selectinload(TouristService.images),
+                selectinload(TouristService.availability_windows),
+            )
             .where(TouristService.is_available == False, TouristService.deleted_at.is_(None))
         )
         result = await self.db.execute(stmt)
         return list(result.scalars().all())
 
     async def get_deleted_services(self) -> list[TouristService]:
-        """Returns a list of deleted TouristService entities."""
+        """Returns the deleted TouristService entities, with their images and windows loaded."""
         stmt = (
             select(TouristService)
-            .options(selectinload(TouristService.images))
+            .options(
+                selectinload(TouristService.images),
+                selectinload(TouristService.availability_windows),
+            )
             .where(TouristService.deleted_at.is_not(None))
         )
         result = await self.db.execute(stmt)
@@ -61,11 +73,15 @@ class ServiceRepository:
         """Returns a TouristService based on its id.
 
         If no 2nd-positional argument is given, it will bring only non-deleted tourist services.
-        Otherwise, it will retrieve a package even if it was soft-deleted.
+        Otherwise, it will retrieve a package even if it was soft-deleted. Its images and its
+        windows come loaded, so the update can replace them.
         """
         stmt = (
             select(TouristService)
-            .options(selectinload(TouristService.images))
+            .options(
+                selectinload(TouristService.images),
+                selectinload(TouristService.availability_windows),
+            )
             .where(TouristService.id == service_id)
         )
         if not include_deleted:
@@ -81,7 +97,7 @@ class ServiceRepository:
             service (TouristService): The tracked entity whose changes are committed.
 
         Returns:
-            TouristService: The committed row, with its images loaded.
+            TouristService: The committed row, with its images and windows loaded.
 
         Raises:
             NoResultFound: The row is gone. It was just committed and nothing deletes rows
@@ -93,7 +109,10 @@ class ServiceRepository:
         await self.db.commit()
         stmt = (
             select(TouristService)
-            .options(selectinload(TouristService.images))
+            .options(
+                selectinload(TouristService.images),
+                selectinload(TouristService.availability_windows),
+            )
             .where(TouristService.id == service.id)
         )
         result = await self.db.execute(stmt)
diff --git a/tests/test_service_availability_schema.py b/tests/test_service_availability_schema.py
index 6dc6450..805a233 100644
--- a/tests/test_service_availability_schema.py
+++ b/tests/test_service_availability_schema.py
@@ -108,7 +108,11 @@ async def test_a_window_of_a_missing_package_is_refused(db_session):
 
 
 async def test_single_dates_and_overlapping_windows_are_stored(db_session):
-    """Edge case: a single date is a one-day window, and two windows of a package may overlap."""
+    """Edge case: a single date is a one-day window, and the database stores two that overlap.
+
+    The application never sends two overlapping windows of one package (ADR-0027); the rule
+    lives in the application only, so this one still holds in the database.
+    """
     package = await _stored_package(db_session)
     spans = [(JUNE_12, JUNE_12), (JUNE_15, JUNE_15), (JUNE_7, JUNE_16)]
     db_session.add_all(
diff --git a/tests/test_service_repository.py b/tests/test_service_repository.py
index 217ec8e..f7907c5 100644
--- a/tests/test_service_repository.py
+++ b/tests/test_service_repository.py
@@ -1,20 +1,25 @@
 """
-Repository test suite for ServiceRepository.save_service.
+Repository test suite for ServiceRepository: save_service, and the windows a package loads.
 
 Runs against the real repository and a real session: save_service's contract is what
 it does with the row in the database, and that cannot be observed through a double.
 """
 
-from datetime import UTC, datetime
+from datetime import UTC, date, datetime
 from decimal import Decimal
 from typing import Any
 
 import pytest
-from sqlalchemy import delete
+from sqlalchemy import delete, select
 from sqlalchemy.exc import NoResultFound
 from sqlalchemy.ext.asyncio import AsyncSession
 
-from app.models.service import ServiceCategory, ServiceImage, TouristService
+from app.models.service import (
+    ServiceAvailabilityWindow,
+    ServiceCategory,
+    ServiceImage,
+    TouristService,
+)
 from app.repositories.service_repository import ServiceRepository
 
 
@@ -108,3 +113,146 @@ async def test_save_service_returns_the_row_with_its_images_loaded(
     saved = await repo.save_service(package)
 
     assert [image.image_url for image in saved.images] == [image_url]
+
+
+# === BE-73: a package loads its availability windows with it (ADR-0027) ===
+# Every read that feeds a package answer or the update loads them; a lazy load would raise
+# MissingGreenlet. They come by first day, and replacing the list deletes the rows that left it.
+
+JUNE_1 = date(2027, 6, 1)
+JUNE_5 = date(2027, 6, 5)
+JUNE_12 = date(2027, 6, 12)
+
+
+async def _store_windows(
+    db_session: AsyncSession, service_id: int, spans: list[tuple[date, date]]
+) -> None:
+    """Commits windows for a stored package, in the order given, without loading its list."""
+    db_session.add_all(
+        ServiceAvailabilityWindow(service_id=service_id, start_date=start, end_date=end)
+        for start, end in spans
+    )
+    await db_session.commit()
+
+
+def _spans(package: TouristService) -> list[tuple[date, date]]:
+    """Returns the windows a package holds, as (first day, last day)."""
+    return [(window.start_date, window.end_date) for window in package.availability_windows]
+
+
+async def test_get_service_by_id_loads_the_windows_by_their_first_day(
+    db_session: AsyncSession, repo: ServiceRepository
+) -> None:
+    """Happy path: the windows come loaded and by first day, not in the order they were stored."""
+    package = await _persist(db_session, _package())
+    await _store_windows(db_session, package.id, [(JUNE_12, JUNE_12), (JUNE_1, JUNE_5)])
+
+    found = await repo.get_service_by_id(package.id)
+
+    assert found is not None
+    assert _spans(found) == [(JUNE_1, JUNE_5), (JUNE_12, JUNE_12)]
+
+
+async def test_get_service_by_id_loads_only_the_windows_of_that_package(
+    db_session: AsyncSession, repo: ServiceRepository
+) -> None:
+    """Edge case: a neighbour's windows stay with it, and a package without any loads []."""
+    package = await _persist(db_session, _package())
+    neighbour = await _persist(db_session, _package(name="Paquete Vecino De Prueba"))
+    await _store_windows(db_session, neighbour.id, [(JUNE_1, JUNE_5)])
+
+    found = await repo.get_service_by_id(package.id)
+
+    assert found is not None
+    assert found.availability_windows == []
+
+
+async def test_get_all_active_services_loads_their_windows(
+    db_session: AsyncSession, repo: ServiceRepository
+) -> None:
+    """Edge case: the public catalog answers ServiceListResponse, which reads the windows."""
+    package = await _persist(db_session, _package())
+    await _store_windows(db_session, package.id, [(JUNE_12, JUNE_12), (JUNE_1, JUNE_5)])
+
+    active = await repo.get_all_active_services()
+
+    assert [_spans(row) for row in active] == [[(JUNE_1, JUNE_5), (JUNE_12, JUNE_12)]]
+
+
+async def test_get_inactive_services_loads_their_windows(
+    db_session: AsyncSession, repo: ServiceRepository
+) -> None:
+    """Edge case: the inactive column answers ServiceListResponse too, and reads them."""
+    package = await _persist(db_session, _package(is_available=False))
+    await _store_windows(db_session, package.id, [(JUNE_1, JUNE_5)])
+
+    inactive = await repo.get_inactive_services()
+
+    assert [_spans(row) for row in inactive] == [[(JUNE_1, JUNE_5)]]
+
+
+async def test_get_deleted_services_loads_their_windows(
+    db_session: AsyncSession, repo: ServiceRepository
+) -> None:
+    """Edge case: the recycle bin answers ServiceDetailResponse, which reads the windows."""
+    deleted_at = datetime(2026, 1, 15, 12, 0, tzinfo=UTC)
+    package = await _persist(db_session, _package(deleted_at=deleted_at))
+    await _store_windows(db_session, package.id, [(JUNE_1, JUNE_5)])
+
+    deleted = await repo.get_deleted_services()
+
+    assert [_spans(row) for row in deleted] == [[(JUNE_1, JUNE_5)]]
+
+
+async def test_create_service_stores_the_windows_and_returns_them_loaded(
+    db_session: AsyncSession, repo: ServiceRepository
+) -> None:
+    """Happy path: windows set on a new package are inserted with it and come back loaded."""
+    package = _package()
+    package.availability_windows = [ServiceAvailabilityWindow(start_date=JUNE_1, end_date=JUNE_5)]
+
+    created = await repo.create_service(package)
+
+    assert _spans(created) == [(JUNE_1, JUNE_5)]
+    window = ServiceAvailabilityWindow
+    rows = await db_session.execute(select(window.service_id, window.start_date, window.end_date))
+    assert [tuple(row) for row in rows] == [(created.id, JUNE_1, JUNE_5)]
+
+
+async def test_create_service_returns_an_untouched_list_loaded_and_empty(
+    repo: ServiceRepository,
+) -> None:
+    """Edge case: a package whose list was never set answers [] instead of a lazy load."""
+    created = await repo.create_service(_package())
+
+    assert created.availability_windows == []
+
+
+async def test_save_service_returns_the_row_with_its_windows_loaded(
+    db_session: AsyncSession, repo: ServiceRepository
+) -> None:
+    """Edge case: windows stored apart from the package are loaded by the call."""
+    package = await _persist(db_session, _package())
+    await _store_windows(db_session, package.id, [(JUNE_1, JUNE_5)])
+
+    saved = await repo.save_service(package)
+
+    assert _spans(saved) == [(JUNE_1, JUNE_5)]
+
+
+async def test_save_service_replaces_the_windows_and_deletes_the_rows_that_left(
+    db_session: AsyncSession, repo: ServiceRepository
+) -> None:
+    """Happy path: a new list replaces the stored one; the rows that left it are deleted."""
+    package = await _persist(db_session, _package())
+    await _store_windows(db_session, package.id, [(JUNE_1, JUNE_5), (JUNE_12, JUNE_12)])
+    found = await repo.get_service_by_id(package.id)
+    assert found is not None
+    found.availability_windows = [ServiceAvailabilityWindow(start_date=JUNE_1, end_date=JUNE_12)]
+
+    saved = await repo.save_service(found)
+
+    assert _spans(saved) == [(JUNE_1, JUNE_12)]
+    window = ServiceAvailabilityWindow
+    rows = await db_session.execute(select(window.service_id, window.start_date, window.end_date))
+    assert [tuple(row) for row in rows] == [(package.id, JUNE_1, JUNE_12)]
~~~~

### Anexo C — fase C (reglas)

~~~~diff
diff --git a/app/services/availability_rules.py b/app/services/availability_rules.py
new file mode 100644
index 0000000..9e931f5
--- /dev/null
+++ b/app/services/availability_rules.py
@@ -0,0 +1,129 @@
+"""Availability rules of a package: which windows go with each mode, and which days may open.
+
+The rules work on spans of dates, (first day, last day) with both ends included, so they are
+tested without a database or a request (ADR-0027). Today is the date in Colombia, on a fixed
+UTC-5 as in scripts/check_docs.py: the country has no daylight saving time, and a fixed offset
+needs no time zone database, which Windows lacks without the tzdata package.
+"""
+
+from collections.abc import Sequence
+from datetime import UTC, date, datetime, timedelta, timezone
+
+from app.core.exceptions import BusinessRuleViolationError
+from app.models.service import AvailabilityMode
+
+COLOMBIA_TZ = timezone(timedelta(hours=-5), "America/Bogota")
+"""Colombia's time zone: a fixed UTC-5, without daylight saving time."""
+
+OFFER_HORIZON_DAYS = 365
+"""How far ahead a request may open a day: up to today plus this many days (ADR-0027)."""
+
+type Span = tuple[date, date]
+"""A window as (first day, last day), both included."""
+
+
+def utc_now() -> datetime:
+    """Returns the current instant in UTC.
+
+    It is the one clock these rules read, so a test fixes the date in a single place.
+
+    Returns:
+        A timezone-aware datetime in UTC.
+    """
+    return datetime.now(UTC)
+
+
+def colombia_today() -> date:
+    """Returns today's date in Colombia, the day against which "past" is measured (ADR-0027).
+
+    Returns:
+        The calendar date in Colombia at this instant.
+    """
+    return utc_now().astimezone(COLOMBIA_TZ).date()
+
+
+def check_availability(
+    mode: AvailabilityMode, stored: Sequence[Span], requested: Sequence[Span], today: date
+) -> None:
+    """Checks that a package may keep the requested windows in the given mode.
+
+    A package in always has no window, and one in date_ranges has at least one. A request
+    opens no day before today nor after the offer horizon, and only the days it opens are
+    judged: a stored window that started in the past can be sent again, or shortened, and is
+    still accepted (ADR-0027). A creation has nothing stored, so every day it offers is new.
+
+    Args:
+        mode: The mode the package will have.
+        stored: The windows the package has now; empty for a new package.
+        requested: The windows the package will have, none overlapping another.
+        today: Today's date in Colombia.
+
+    Raises:
+        BusinessRuleViolationError: If the mode and the windows do not go together, or the
+            request opens a day before today or after today plus OFFER_HORIZON_DAYS.
+    """
+    if mode is AvailabilityMode.always and requested:
+        raise BusinessRuleViolationError(
+            detail="Un paquete disponible todos los días no lleva franjas de fechas."
+        )
+    if mode is AvailabilityMode.date_ranges and not requested:
+        raise BusinessRuleViolationError(
+            detail="Un paquete por franjas de fechas necesita al menos una franja."
+        )
+    last_day = today + timedelta(days=OFFER_HORIZON_DAYS)
+    if _opens_a_day_outside(stored, requested, today, last_day):
+        raise BusinessRuleViolationError(
+            detail=(
+                "Las fechas que se añaden a las franjas deben estar entre hoy y los próximos "
+                f"{OFFER_HORIZON_DAYS} días."
+            )
+        )
+
+
+def _merged(spans: Sequence[Span]) -> list[Span]:
+    """Joins the spans that overlap or touch, so every covered day lies in exactly one block.
+
+    Args:
+        spans: Windows in any order; they may overlap.
+
+    Returns:
+        The blocks by first day, with at least one uncovered day between two of them.
+    """
+    blocks: list[Span] = []
+    for start, end in sorted(spans):
+        if blocks and (start - blocks[-1][1]).days <= 1:
+            blocks[-1] = (blocks[-1][0], max(blocks[-1][1], end))
+        else:
+            blocks.append((start, end))
+    return blocks
+
+
+def _opens_a_day_outside(
+    stored: Sequence[Span], requested: Sequence[Span], first_day: date, last_day: date
+) -> bool:
+    """Tells whether the requested windows offer a day out of bounds that the stored ones do not.
+
+    The part of each requested window before first_day, and the part after last_day, must lie
+    inside one stored block. It compares spans, not days one by one, so a window decades long
+    costs the same as a single date.
+
+    Args:
+        stored: The windows the package has now.
+        requested: The windows the package will have.
+        first_day: The first day a request may open.
+        last_day: The last day a request may open.
+
+    Returns:
+        True if some day outside [first_day, last_day] is offered by the request and not now.
+    """
+    blocks = _merged(stored)
+    for start, end in requested:
+        outside: list[Span] = []
+        if start < first_day:
+            outside.append((start, min(end, first_day - timedelta(days=1))))
+        if end > last_day:
+            outside.append((max(start, last_day + timedelta(days=1)), end))
+        for part_start, part_end in outside:
+            if not any(low <= part_start and part_end <= high for low, high in blocks):
+                return True
+    return False
diff --git a/tests/test_availability_rules.py b/tests/test_availability_rules.py
new file mode 100644
index 0000000..c2b8308
--- /dev/null
+++ b/tests/test_availability_rules.py
@@ -0,0 +1,129 @@
+"""Unit tests of the availability rules of a package (ADR-0027, BE-73).
+
+Pure functions over spans of dates: no database and no request. Today is 15 Dec 2026, the day
+of the table David decided on (docs/deuda/BE-73/verificacion.md, addendum, decision 11).
+"""
+
+from datetime import UTC, date, datetime, timedelta
+
+import pytest
+
+from app.core.exceptions import BusinessRuleViolationError
+from app.models.service import AvailabilityMode
+from app.services import availability_rules
+from app.services.availability_rules import Span, check_availability, colombia_today
+
+TODAY = date(2026, 12, 15)
+HORIZON = date(2027, 12, 15)  # today plus 365 days, written out so the number is pinned
+DECEMBER: Span = (date(2026, 12, 1), date(2026, 12, 31))
+FIRST_TEN: Span = (date(2026, 12, 1), date(2026, 12, 10))
+LATE_DECEMBER: Span = (date(2026, 12, 20), date(2026, 12, 31))
+# A window stored before the horizon rule, or by SQL, that ends after today's horizon.
+BEYOND: Span = (date(2027, 12, 10), date(2028, 1, 31))
+
+
+@pytest.mark.parametrize(
+    ("stored", "requested"),
+    [
+        pytest.param(
+            [DECEMBER],
+            [DECEMBER, (date(2027, 1, 5), date(2027, 1, 10))],
+            id="d11-resend-december-and-add-january",
+        ),
+        pytest.param([DECEMBER], [(date(2026, 12, 1), date(2026, 12, 20))], id="d11-shorten"),
+        pytest.param([DECEMBER], [DECEMBER], id="resend-a-started-window"),
+        pytest.param(
+            [(date(2026, 12, 1), date(2026, 12, 20))], [DECEMBER], id="stretch-a-started-window"
+        ),
+        pytest.param(
+            [FIRST_TEN, (date(2026, 12, 11), date(2026, 12, 31))],
+            [DECEMBER],
+            id="join-two-touching-windows",
+        ),
+        pytest.param([], [(TODAY, TODAY)], id="create-today"),
+        pytest.param([], [(TODAY, HORIZON)], id="create-up-to-the-horizon"),
+        pytest.param(
+            [BEYOND], [(date(2027, 12, 1), BEYOND[1])], id="stretch-back-a-window-past-the-horizon"
+        ),
+    ],
+)
+def test_a_request_that_opens_no_day_out_of_bounds_is_accepted(
+    stored: list[Span], requested: list[Span]
+) -> None:
+    """Happy path and edge cases: only the days a request opens are judged, today included."""
+    check_availability(AvailabilityMode.date_ranges, stored, requested, TODAY)
+
+
+@pytest.mark.parametrize(
+    ("stored", "requested"),
+    [
+        pytest.param([], [DECEMBER], id="d11-create-december"),
+        pytest.param(
+            [DECEMBER], [(date(2026, 11, 25), date(2026, 12, 31))], id="d11-stretch-into-november"
+        ),
+        pytest.param(
+            [LATE_DECEMBER], [FIRST_TEN, LATE_DECEMBER], id="d11-add-a-window-that-already-passed"
+        ),
+        pytest.param(
+            [(date(2026, 12, 1), date(2026, 12, 5))], [FIRST_TEN], id="stretch-within-the-past"
+        ),
+        pytest.param(
+            [FIRST_TEN, (date(2026, 12, 12), date(2026, 12, 31))],
+            [DECEMBER],
+            id="fill-a-past-gap",
+        ),
+        pytest.param([], [(TODAY - timedelta(days=1), TODAY)], id="create-from-yesterday"),
+        pytest.param(
+            [], [(TODAY, HORIZON + timedelta(days=1))], id="create-one-day-past-the-horizon"
+        ),
+        pytest.param(
+            [BEYOND], [(BEYOND[0], date(2028, 2, 1))], id="stretch-forward-past-the-horizon"
+        ),
+    ],
+)
+def test_a_request_that_opens_a_day_out_of_bounds_is_rejected(
+    stored: list[Span], requested: list[Span]
+) -> None:
+    """Unhappy path: a new day before today or after the horizon is a business rule violation."""
+    with pytest.raises(BusinessRuleViolationError):
+        check_availability(AvailabilityMode.date_ranges, stored, requested, TODAY)
+
+
+def test_always_takes_no_window() -> None:
+    """Unhappy path: a package in always cannot list windows, even valid ones."""
+    with pytest.raises(BusinessRuleViolationError):
+        check_availability(AvailabilityMode.always, [], [LATE_DECEMBER], TODAY)
+
+
+def test_always_without_windows_is_accepted_even_if_some_were_stored() -> None:
+    """Edge case: switching to always leaves no window, whatever the package had (decision 4)."""
+    check_availability(AvailabilityMode.always, [DECEMBER], [], TODAY)
+
+
+def test_date_ranges_needs_at_least_one_window() -> None:
+    """Unhappy path: a package in date_ranges with no window could never be booked."""
+    with pytest.raises(BusinessRuleViolationError):
+        check_availability(AvailabilityMode.date_ranges, [DECEMBER], [], TODAY)
+
+
+@pytest.mark.parametrize(
+    ("instant", "expected"),
+    [
+        pytest.param(datetime(2026, 12, 16, 4, 59, tzinfo=UTC), TODAY, id="23h59-in-bogota"),
+        pytest.param(
+            datetime(2026, 12, 16, 5, 0, tzinfo=UTC), date(2026, 12, 16), id="midnight-in-bogota"
+        ),
+    ],
+)
+def test_today_is_the_date_in_colombia(
+    monkeypatch: pytest.MonkeyPatch, instant: datetime, expected: date
+) -> None:
+    """Edge case: from 19:00 in Bogotá, UTC is already on the next day; today is still Bogotá's."""
+    monkeypatch.setattr(availability_rules, "utc_now", lambda: instant)
+
+    assert colombia_today() == expected
+
+
+def test_the_clock_is_utc() -> None:
+    """Edge case: the clock the rules read carries its time zone, UTC."""
+    assert availability_rules.utc_now().tzinfo is UTC
~~~~

### Anexo D — fase D (alta, cambio de contrato)

~~~~diff
diff --git a/app/schemas/service.py b/app/schemas/service.py
index 504e327..7b3ae10 100644
--- a/app/schemas/service.py
+++ b/app/schemas/service.py
@@ -1,16 +1,21 @@
-from datetime import datetime
+from datetime import date, datetime
 from decimal import Decimal
+from itertools import pairwise
 from typing import Annotated
 
 from pydantic import BaseModel, ConfigDict, Field, HttpUrl, field_validator
 
-from app.models.service import ServiceCategory
+from app.models.service import AvailabilityMode, ServiceCategory
 from app.schemas.message import MessageResponse
 from app.schemas.partial_update import NoExplicitNull
 
 # Scale of tourist_services.base_price, NUMERIC(10, 2): every price is written with two decimals.
 _CENTS = Decimal("0.01")
 
+# Most windows a package may list: one single date for each day a request may open, today and
+# the next 365 (ADR-0027).
+MAX_AVAILABILITY_WINDOWS = 366
+
 
 class ServiceImageResponse(BaseModel):
     id: int
@@ -19,6 +24,46 @@ class ServiceImageResponse(BaseModel):
     model_config = ConfigDict(from_attributes=True)
 
 
+class AvailabilityWindow(BaseModel):
+    """A span of days on which a package can be booked, both ends included (ADR-0027).
+
+    The same class is received and answered: it carries no validator, so it reads any stored
+    window as it is (backlog A9). The rules on a list of windows run in the input DTOs.
+
+    Attributes:
+        start_date: First day of the window.
+        end_date: Last day of the window; the same as start_date for a single date.
+    """
+
+    start_date: date
+    end_date: date
+    model_config = ConfigDict(from_attributes=True)
+
+
+def _sorted_without_overlap(windows: list[AvailabilityWindow]) -> list[AvailabilityWindow]:
+    """Sorts the windows by first day and rejects one that ends early or overlaps another.
+
+    Two windows of a package that share a day make no sense, since a package is booked at most
+    once per day (ADR-0027). The dates themselves (past, horizon) are the service's to judge.
+
+    Args:
+        windows: The windows received, in any order.
+
+    Returns:
+        The same windows, by first day.
+
+    Raises:
+        ValueError: If a window ends before it starts, or two windows share a day; the 422
+            handler shows its message.
+    """
+    ordered = sorted(windows, key=lambda window: window.start_date)
+    if any(window.end_date < window.start_date for window in ordered):
+        raise ValueError("Una franja no puede terminar antes de empezar.")
+    if any(later.start_date <= earlier.end_date for earlier, later in pairwise(ordered)):
+        raise ValueError("Dos franjas del paquete no pueden compartir fechas.")
+    return ordered
+
+
 class ServiceBase(BaseModel):
     model_config = ConfigDict(str_strip_whitespace=True)
 
@@ -63,6 +108,13 @@ class ServiceBase(BaseModel):
 
 
 class ServiceCreate(ServiceBase):
+    """Creation payload of a tourist package.
+
+    The availability mode is required, and in date_ranges at least one window: no package is
+    born in a mode nobody chose (ADR-0027). The windows come by first day and none overlaps
+    another; whether their dates may be opened is checked by the service, which knows today.
+    """
+
     # HttpUrl delegates the image url string domain and protocol verification to Rust.
     image_urls: list[HttpUrl] = Field(
         default=[],
@@ -72,6 +124,26 @@ class ServiceCreate(ServiceBase):
             "Asegúrese de haber pegado un link que empiece por http:// o https://"
         ),
     )
+    availability_mode: AvailabilityMode = Field(
+        ...,
+        description=(
+            "'always': se reserva cualquier día; 'date_ranges': solo los días de sus franjas."
+        ),
+    )
+    availability_windows: list[AvailabilityWindow] = Field(
+        default=[],
+        max_length=MAX_AVAILABILITY_WINDOWS,
+        description=(
+            "Franjas de fechas, con los dos extremos incluidos; una fecha suelta es una franja "
+            "de un día. Al menos una con 'date_ranges' y ninguna con 'always'."
+        ),
+    )
+
+    @field_validator("availability_windows")
+    @classmethod
+    def sort_windows(cls, v: list[AvailabilityWindow]) -> list[AvailabilityWindow]:
+        """Sorts the windows by first day and rejects a backwards or overlapping one."""
+        return _sorted_without_overlap(v)
 
 
 class ServiceListResponse(BaseModel):
@@ -79,7 +151,9 @@ class ServiceListResponse(BaseModel):
 
     Declared on BaseModel on purpose: it describes what is stored and never re-applies
     the input rules of ServiceBase (length, price floor, capacity cap, title-case), so
-    one off-rule package cannot take the public catalog down (backlog A9).
+    one off-rule package cannot take the public catalog down (backlog A9). It shows the
+    mode and the windows the package keeps, by first day, where the client reads and edits
+    them (ADR-0027).
     """
 
     name: str
@@ -88,15 +162,18 @@ class ServiceListResponse(BaseModel):
     base_price: Decimal
     party_size: int
     is_available: bool = False
+    availability_mode: AvailabilityMode
+    availability_windows: list[AvailabilityWindow] = []
     id: int
     images: list[ServiceImageResponse] = []
     model_config = ConfigDict(from_attributes=True)
 
 
 class ServiceDetailResponse(BaseModel):
-    """Serialized detail view of a stored tourist package, including its timestamps.
+    """Serialized detail view of a stored tourist package, with its timestamps and availability.
 
-    Same rationale as ServiceListResponse: no input rules on output (backlog A9).
+    Same rationale as ServiceListResponse: no input rules on output (backlog A9). It shows the
+    mode and the windows the package keeps, by first day (ADR-0027).
     """
 
     name: str
@@ -105,6 +182,8 @@ class ServiceDetailResponse(BaseModel):
     base_price: Decimal
     party_size: int
     is_available: bool = False
+    availability_mode: AvailabilityMode
+    availability_windows: list[AvailabilityWindow] = []
     id: int
     created_at: datetime
     deleted_at: datetime | None = None
diff --git a/app/services/tourist_services_service.py b/app/services/tourist_services_service.py
index 7465f3a..cc94ff6 100644
--- a/app/services/tourist_services_service.py
+++ b/app/services/tourist_services_service.py
@@ -1,14 +1,31 @@
 import asyncio
+from collections.abc import Iterable
 from datetime import UTC, datetime
 
 from app.core.exceptions import BusinessRuleViolationError, InvalidImageUrlError, NotFoundError
 from app.core.storage import AzureStorageClient, StagedImage
 from app.models.audit import AuditAction
-from app.models.service import ServiceImage, TouristService
+from app.models.service import ServiceAvailabilityWindow, ServiceImage, TouristService
 from app.models.user import User
 from app.repositories.service_repository import ServiceRepository
-from app.schemas.service import ServiceCreate, ServiceUpdate
+from app.schemas.service import AvailabilityWindow, ServiceCreate, ServiceUpdate
 from app.services.audit_service import AuditService, audit_value, changed_fields
+from app.services.availability_rules import Span, check_availability, colombia_today
+
+
+def _spans(windows: Iterable[AvailabilityWindow | ServiceAvailabilityWindow]) -> list[Span]:
+    """Returns windows, received or stored, as (first day, last day) in the order given."""
+    return [(window.start_date, window.end_date) for window in windows]
+
+
+def _window_rows(spans: Iterable[Span]) -> list[ServiceAvailabilityWindow]:
+    """Builds the rows of a package's windows, which its delete-orphan list replaces whole."""
+    return [ServiceAvailabilityWindow(start_date=start, end_date=end) for start, end in spans]
+
+
+def _audited_windows(spans: Iterable[Span]) -> list[dict[str, str]]:
+    """Returns windows in the JSON form an audit row stores: ISO dates, in the order given."""
+    return [{"start_date": start.isoformat(), "end_date": end.isoformat()} for start, end in spans]
 
 
 class TouristServicesService:
@@ -30,19 +47,22 @@ class TouristServicesService:
         """Creates a package, promoting its staged images to the permanent container.
 
         A new package only accepts blobs of the temporal container (uploaded first through
-        the staging endpoint); any other URL is rejected before touching the CDN. The CREATE
-        row records the package as stored: its saved columns and its promoted image URLs, in
-        order (ADR-0021).
+        the staging endpoint); any other URL is rejected before touching the CDN. It is born
+        in the mode its creator chose, with its windows, which open no day before today in
+        Colombia nor after the offer horizon (ADR-0027). The CREATE row records the package as
+        stored: its saved columns, its promoted image URLs, in order, and its windows, by
+        first day (ADR-0021).
 
         Args:
-            package_data: Validated creation payload, including the image URLs.
+            package_data: Validated creation payload, including the image URLs and windows.
             current_user: Administrator performing the operation (audit trail).
 
         Returns:
-            TouristService: The persisted package with its images.
+            TouristService: The persisted package with its images and windows.
 
         Raises:
-            BusinessRuleViolationError: If more than 10 images are supplied.
+            BusinessRuleViolationError: If more than 10 images are supplied, or the mode and
+                the windows break a rule of ADR-0027; checked before any image moves.
             InvalidImageUrlError: If any image is not a temporal blob (checked for all of them
                 before promoting any), or a temporal blob no longer exists.
             StorageUnavailableError: If the CDN fails while promoting an image.
@@ -52,8 +72,14 @@ class TouristServicesService:
                 detail="El número de imágenes a subir excede el límite permitido por paquete (10). "
             )
 
-        tourist_service_data = package_data.model_dump(exclude={"image_urls"})
+        windows = _spans(package_data.availability_windows)
+        check_availability(package_data.availability_mode, [], windows, colombia_today())
+
+        tourist_service_data = package_data.model_dump(
+            exclude={"image_urls", "availability_windows"}
+        )
         new_tourist_service = TouristService(**tourist_service_data)
+        new_tourist_service.availability_windows = _window_rows(windows)
 
         raw_urls = [str(url) for url in package_data.image_urls]
         if not all(self.storage_client.is_temporal_url(raw) for raw in raw_urls):
@@ -71,6 +97,7 @@ class TouristServicesService:
 
         stored = {field: audit_value(getattr(saved, field)) for field in tourist_service_data}
         stored["image_urls"] = [image.image_url for image in saved.images]
+        stored["availability_windows"] = _audited_windows(_spans(saved.availability_windows))
         await self.audit_service.log_transaction(
             entity_name="TouristService",
             entity_id=str(saved.id),
diff --git a/tests/test_audit.py b/tests/test_audit.py
index 7775234..a58c38a 100644
--- a/tests/test_audit.py
+++ b/tests/test_audit.py
@@ -26,6 +26,7 @@ async def test_audit_trail_creation_and_retrieval(client, persist_user, make_aut
         "base_price": 50000,
         "party_size": 10,
         "is_available": True,
+        "availability_mode": "always",
         "image_urls": [
             "https://ecoturasopradocdn2026.blob.core.windows.net/temp-ecotur-images/test.jpg"
         ],
diff --git a/tests/test_package_availability.py b/tests/test_package_availability.py
new file mode 100644
index 0000000..6185a85
--- /dev/null
+++ b/tests/test_package_availability.py
@@ -0,0 +1,305 @@
+"""Integration tests of a package's availability through /servicios (BE-73, ADR-0027).
+
+POST /servicios/ requires the mode, and in date_ranges at least one window; the answer and the
+CREATE row show both. Today is fixed at 15 Dec 2026, noon in Bogotá: the day of the table David
+decided on (docs/deuda/BE-73/verificacion.md, addendum, decision 11).
+"""
+
+from datetime import UTC, date, datetime, timedelta
+from typing import Any
+from unittest.mock import create_autospec
+
+import pytest
+from sqlalchemy import select
+
+from app.api.dependencies import get_storage_client
+from app.core.storage import AzureStorageClient
+from app.main import app
+from app.models.audit import AuditAction, AuditLog
+from app.models.service import AvailabilityMode, ServiceAvailabilityWindow, TouristService
+from app.models.user import UserRole
+from app.services import availability_rules
+
+TEMP_URL = "https://ecoturasopradocdn2026.blob.core.windows.net/temp-ecotur-images/cover.jpg"
+PERMANENT_URL = "https://ecoturasopradocdn2026.blob.core.windows.net/ecotur-images/cover.jpg"
+
+DEC_1 = date(2026, 12, 1)
+DEC_15 = date(2026, 12, 15)  # today
+DEC_20 = date(2026, 12, 20)
+DEC_31 = date(2026, 12, 31)
+JAN_5 = date(2027, 1, 5)
+JAN_10 = date(2027, 1, 10)
+
+
+@pytest.fixture(autouse=True)
+def today_is_december_15(monkeypatch: pytest.MonkeyPatch) -> None:
+    """Fixes the rules' clock at 15 Dec 2026, noon in Bogotá, for every test of this module."""
+    noon_in_bogota = datetime(2026, 12, 15, 17, 0, tzinfo=UTC)
+    monkeypatch.setattr(availability_rules, "utc_now", lambda: noon_in_bogota)
+
+
+@pytest.fixture
+async def admin_headers(persist_user, make_auth_headers) -> dict[str, str]:
+    """Authorization headers of a persisted admin built with the central factories."""
+    admin = await persist_user(role=UserRole.admin)
+    headers: dict[str, str] = make_auth_headers(admin)
+    return headers
+
+
+@pytest.fixture
+def storage() -> Any:
+    """Autospecced storage client: every URL is temporal and is promoted to PERMANENT_URL."""
+    double = create_autospec(AzureStorageClient, instance=True)
+    double.is_temporal_url.return_value = True
+    double.is_permanent_url.return_value = False
+    double.promote_to_permanent.return_value = PERMANENT_URL
+    app.dependency_overrides[get_storage_client] = lambda: double
+    return double
+
+
+def _window(start: date, end: date) -> dict[str, str]:
+    """Returns a window as the JSON of /servicios writes it."""
+    return {"start_date": start.isoformat(), "end_date": end.isoformat()}
+
+
+def _create_body(mode: Any, windows: list[dict[str, str]] | None = None) -> dict[str, Any]:
+    """Builds a valid creation body with one staged image, the given mode and windows."""
+    body: dict[str, Any] = {
+        "name": "Ruta De Las Franjas Del Prado",
+        "category": "otro",
+        "base_price": 50000,
+        "party_size": 4,
+        "is_available": True,
+        "image_urls": [TEMP_URL],
+        "availability_mode": mode,
+    }
+    if windows is not None:
+        body["availability_windows"] = windows
+    return body
+
+
+async def _stored_windows(db_session) -> list[tuple[int, date, date]]:
+    """Returns every stored window as (package id, first day, last day), by first day."""
+    window = ServiceAvailabilityWindow
+    rows = await db_session.execute(
+        select(window.service_id, window.start_date, window.end_date).order_by(window.start_date)
+    )
+    return [tuple(row) for row in rows]
+
+
+async def _audit_rows(db_session) -> list[AuditLog]:
+    """Returns every audit row written so far, oldest first."""
+    result = await db_session.execute(select(AuditLog).order_by(AuditLog.id))
+    return list(result.scalars().all())
+
+
+async def _assert_nothing_stored(db_session, storage: Any) -> None:
+    """Asserts a refused creation left no package, window, audit row or promoted image."""
+    assert (await db_session.execute(select(TouristService))).scalars().all() == []
+    assert await _stored_windows(db_session) == []
+    assert await _audit_rows(db_session) == []
+    storage.promote_to_permanent.assert_not_awaited()
+
+
+# === POST /servicios/: the package is born with the mode and the windows it was given ===
+
+
+async def test_create_in_date_ranges_stores_answers_and_audits_the_windows(
+    client, db_session, admin_headers, storage
+):
+    """Happy path: windows sent out of order are stored, answered and audited by first day."""
+    body = _create_body("date_ranges", [_window(JAN_5, JAN_10), _window(DEC_15, DEC_31)])
+
+    response = await client.post("/servicios/", json=body, headers=admin_headers)
+
+    assert response.status_code == 201
+    created = response.json()
+    expected = [_window(DEC_15, DEC_31), _window(JAN_5, JAN_10)]
+    assert created["availability_mode"] == "date_ranges"
+    assert created["availability_windows"] == expected
+    package_id = created["id"]
+    assert await _stored_windows(db_session) == [
+        (package_id, DEC_15, DEC_31),
+        (package_id, JAN_5, JAN_10),
+    ]
+    stored = await db_session.get(TouristService, package_id)
+    assert stored is not None
+    assert stored.availability_mode is AvailabilityMode.date_ranges
+    audits = await _audit_rows(db_session)
+    assert [(row.action, row.entity_id) for row in audits] == [
+        (AuditAction.CREATE, str(package_id))
+    ]
+    changes = audits[0].changes
+    assert changes is not None
+    assert (changes["availability_mode"], changes["availability_windows"]) == (
+        "date_ranges",
+        expected,
+    )
+    storage.promote_to_permanent.assert_awaited_once_with(TEMP_URL)
+
+
+async def test_create_in_always_stores_no_window(client, db_session, admin_headers, storage):
+    """Happy path: a package in always has no window, and its CREATE row says so."""
+    response = await client.post("/servicios/", json=_create_body("always"), headers=admin_headers)
+
+    assert response.status_code == 201
+    created = response.json()
+    assert (created["availability_mode"], created["availability_windows"]) == ("always", [])
+    stored = await db_session.get(TouristService, created["id"])
+    assert stored is not None
+    assert stored.availability_mode is AvailabilityMode.always
+    assert await _stored_windows(db_session) == []
+    changes = (await _audit_rows(db_session))[0].changes
+    assert changes is not None
+    assert (changes["availability_mode"], changes["availability_windows"]) == ("always", [])
+
+
+async def test_create_a_single_date_today(client, db_session, admin_headers, storage):
+    """Edge case: a single date is a one-day window, and today can be offered.
+
+    The minimum lead time stops booking today, not offering it (ADR-0027).
+    """
+    body = _create_body("date_ranges", [_window(DEC_15, DEC_15)])
+
+    response = await client.post("/servicios/", json=body, headers=admin_headers)
+
+    assert response.status_code == 201
+    assert response.json()["availability_windows"] == [_window(DEC_15, DEC_15)]
+    assert await _stored_windows(db_session) == [(response.json()["id"], DEC_15, DEC_15)]
+
+
+async def test_create_with_366_single_dates_fills_the_horizon(
+    client, db_session, admin_headers, storage
+):
+    """Edge case: one single date for each day from today to the horizon is the longest list."""
+    days = [DEC_15 + timedelta(days=offset) for offset in range(366)]
+    body = _create_body("date_ranges", [_window(day, day) for day in days])
+
+    response = await client.post("/servicios/", json=body, headers=admin_headers)
+
+    assert response.status_code == 201
+    assert len(response.json()["availability_windows"]) == 366
+    assert len(await _stored_windows(db_session)) == 366
+
+
+def _without_mode() -> dict[str, Any]:
+    body = _create_body("always")
+    del body["availability_mode"]
+    return body
+
+
+@pytest.mark.parametrize(
+    ("body", "field"),
+    [
+        pytest.param(_without_mode(), "availability_mode", id="mode-missing"),
+        pytest.param(_create_body(None), "availability_mode", id="mode-null"),
+        pytest.param(_create_body("sometimes"), "availability_mode", id="mode-unknown"),
+        pytest.param(
+            _create_body("date_ranges", [_window(DEC_15, DEC_20), _window(DEC_20, DEC_31)]),
+            "availability_windows",
+            id="windows-share-a-day",
+        ),
+        pytest.param(
+            _create_body("date_ranges", [_window(DEC_20, DEC_15)]),
+            "availability_windows",
+            id="window-ends-before-it-starts",
+        ),
+        pytest.param(
+            _create_body(
+                "date_ranges",
+                [
+                    _window(DEC_15 + timedelta(days=offset), DEC_15 + timedelta(days=offset))
+                    for offset in range(367)
+                ],
+            ),
+            "availability_windows",
+            id="367-windows",
+        ),
+        pytest.param(
+            _create_body("date_ranges", [{"start_date": "2026-12-20"}]),
+            "end_date",
+            id="window-without-an-end",
+        ),
+    ],
+)
+async def test_create_with_a_malformed_availability_is_422_and_stores_nothing(
+    client, db_session, admin_headers, storage, body, field
+):
+    """Unhappy path: the body breaks the shape of the mode or the windows; nothing happens."""
+    response = await client.post("/servicios/", json=body, headers=admin_headers)
+
+    assert response.status_code == 422
+    assert [error["raw_field"] for error in response.json()["detalle"]] == [field]
+    await _assert_nothing_stored(db_session, storage)
+
+
+async def test_create_with_touching_windows_is_accepted(client, db_session, admin_headers, storage):
+    """Edge case: a window that starts the day after another ends shares no day with it."""
+    body = _create_body(
+        "date_ranges", [_window(DEC_15, DEC_20), _window(date(2026, 12, 21), DEC_31)]
+    )
+
+    response = await client.post("/servicios/", json=body, headers=admin_headers)
+
+    assert response.status_code == 201
+    assert len(await _stored_windows(db_session)) == 2
+
+
+@pytest.mark.parametrize(
+    "body",
+    [
+        pytest.param(_create_body("date_ranges", []), id="date-ranges-with-an-empty-list"),
+        pytest.param(_create_body("date_ranges"), id="date-ranges-without-the-list"),
+        pytest.param(_create_body("always", [_window(DEC_15, DEC_31)]), id="always-with-windows"),
+        pytest.param(_create_body("date_ranges", [_window(DEC_1, DEC_31)]), id="d11-past-days"),
+        pytest.param(
+            _create_body("date_ranges", [_window(date(2027, 12, 10), date(2027, 12, 16))]),
+            id="past-the-horizon",
+        ),
+    ],
+)
+async def test_create_that_breaks_an_availability_rule_is_400_before_any_image_moves(
+    client, db_session, admin_headers, storage, body
+):
+    """Unhappy path: a rule of ADR-0027 is broken; 400, and no image is promoted."""
+    response = await client.post("/servicios/", json=body, headers=admin_headers)
+
+    assert response.status_code == 400
+    assert set(response.json()) == {"detail"}
+    await _assert_nothing_stored(db_session, storage)
+
+
+async def test_both_package_lists_show_the_mode_and_the_windows(
+    client, db_session, admin_headers, storage
+):
+    """Happy path: the catalog and the inactive column show the windows an admin edits."""
+    active = _create_body("date_ranges", [_window(JAN_5, JAN_10), _window(DEC_15, DEC_31)])
+    inactive = {**_create_body("always"), "name": "Ruta Inactiva Del Prado", "is_available": False}
+    for body in (active, inactive):
+        created = await client.post("/servicios/", json=body, headers=admin_headers)
+        assert created.status_code == 201
+
+    catalog = await client.get("/servicios/")
+    column = await client.get("/servicios/admin/inactivos", headers=admin_headers)
+
+    assert (catalog.status_code, column.status_code) == (200, 200)
+    shown = [
+        (item["availability_mode"], item["availability_windows"])
+        for item in [*catalog.json(), *column.json()]
+    ]
+    assert shown == [
+        ("date_ranges", [_window(DEC_15, DEC_31), _window(JAN_5, JAN_10)]),
+        ("always", []),
+    ]
+
+
+async def test_openapi_requires_the_mode_on_create_and_shows_both_on_every_answer(client):
+    """Edge case: the published contract says what the client must send and what it reads."""
+    schemas = (await client.get("/openapi.json")).json()["components"]["schemas"]
+
+    required = schemas["ServiceCreate"]["required"]
+    assert ("availability_mode" in required, "availability_windows" in required) == (True, False)
+    for answer in ("ServiceListResponse", "ServiceDetailResponse"):
+        properties = schemas[answer]["properties"]
+        assert {"availability_mode", "availability_windows"} <= set(properties)
+    assert sorted(schemas["AvailabilityWindow"]["required"]) == ["end_date", "start_date"]
diff --git a/tests/test_services.py b/tests/test_services.py
index a238d1e..3626c35 100644
--- a/tests/test_services.py
+++ b/tests/test_services.py
@@ -362,6 +362,7 @@ def _create_payload(image_urls: list[str]) -> dict:
         "party_size": 10,
         "is_available": True,
         "image_urls": image_urls,
+        "availability_mode": "always",
     }
 
 
@@ -486,7 +487,9 @@ async def test_create_package_promotes_temporal_url(
                 "base_price": "50000.00",
                 "party_size": 10,
                 "is_available": True,
+                "availability_mode": "always",
                 "image_urls": [PERMANENT_URL],
+                "availability_windows": [],
             },
         )
     ]
@@ -611,6 +614,8 @@ LIST_RESPONSE_KEYS = {
     "base_price",
     "party_size",
     "is_available",
+    "availability_mode",
+    "availability_windows",
     "id",
     "images",
 }
@@ -1184,6 +1189,7 @@ def test_be38_schema_keeps_rejecting_a_third_decimal() -> None:
         "name": "Caminata por el sendero ecologico",
         "base_price": "50000.555",
         "party_size": "10",
+        "availability_mode": "always",
     }
     for schema, payload in (
         (ServiceCreate, create_payload),
~~~~

### Anexo E — fase E (edición y `activar`)

~~~~diff
diff --git a/app/main.py b/app/main.py
index d012370..44922aa 100644
--- a/app/main.py
+++ b/app/main.py
@@ -47,6 +47,10 @@ async def validation_exception_handler(request: Request, exc: RequestValidationE
         "name": "nombre del paquete",
         "base_price": "precio base",
         "party_size": "tamaño del grupo",
+        "availability_mode": "modo de disponibilidad",
+        "availability_windows": "franjas de fechas",
+        "start_date": "fecha de inicio",
+        "end_date": "fecha final",
     }
 
     for error in exc.errors():
diff --git a/app/schemas/service.py b/app/schemas/service.py
index 7b3ae10..47421b1 100644
--- a/app/schemas/service.py
+++ b/app/schemas/service.py
@@ -200,7 +200,8 @@ class ServiceUpdate(BaseModel):
 
     An explicit null is accepted only on description, whose column admits empty, and on
     image_urls, where it leaves the images as they are; on any other field it is a 422
-    (ADR-0020).
+    (ADR-0020). availability_windows, when present, is the whole list the package keeps and
+    replaces the stored one (ADR-0027).
     """
 
     name: Annotated[str | None, NoExplicitNull] = Field(None, min_length=20, max_length=65)
@@ -212,6 +213,10 @@ class ServiceUpdate(BaseModel):
     party_size: Annotated[int | None, NoExplicitNull] = Field(None, gt=0, le=30)
     is_available: Annotated[bool | None, NoExplicitNull] = None
     image_urls: list[HttpUrl] | None = Field(None, max_length=10)
+    availability_mode: Annotated[AvailabilityMode | None, NoExplicitNull] = None
+    availability_windows: Annotated[list[AvailabilityWindow] | None, NoExplicitNull] = Field(
+        None, max_length=MAX_AVAILABILITY_WINDOWS
+    )
 
     @field_validator("name")
     @classmethod
@@ -226,6 +231,12 @@ class ServiceUpdate(BaseModel):
         """Writes the price with the two decimals of its column: 50000 becomes 50000.00."""
         return v.quantize(_CENTS)
 
+    @field_validator("availability_windows")
+    @classmethod
+    def sort_windows(cls, v: list[AvailabilityWindow]) -> list[AvailabilityWindow]:
+        """Sorts the windows by first day and rejects a backwards or overlapping one."""
+        return _sorted_without_overlap(v)
+
 
 class ServiceMessageResponse(MessageResponse):
     """Body of the routes that move a package to or from the recycle bin (BE-65).
diff --git a/app/services/tourist_services_service.py b/app/services/tourist_services_service.py
index cc94ff6..8f6fb9a 100644
--- a/app/services/tourist_services_service.py
+++ b/app/services/tourist_services_service.py
@@ -5,7 +5,12 @@ from datetime import UTC, datetime
 from app.core.exceptions import BusinessRuleViolationError, InvalidImageUrlError, NotFoundError
 from app.core.storage import AzureStorageClient, StagedImage
 from app.models.audit import AuditAction
-from app.models.service import ServiceAvailabilityWindow, ServiceImage, TouristService
+from app.models.service import (
+    AvailabilityMode,
+    ServiceAvailabilityWindow,
+    ServiceImage,
+    TouristService,
+)
 from app.models.user import User
 from app.repositories.service_repository import ServiceRepository
 from app.schemas.service import AvailabilityWindow, ServiceCreate, ServiceUpdate
@@ -140,7 +145,9 @@ class TouristServicesService:
 
         Transitions a package between the 'Por Activar' and 'Activos' columns.
         Activating an active package or deactivating an inactive one changes nothing
-        and writes no audit row (ADR-0021).
+        and writes no audit row (ADR-0021). A package whose mode and windows do not go
+        together (only SQL leaves one) is not activated, active or not; deactivating checks
+        nothing, so such a package can always be withdrawn (ADR-0027).
 
         Args:
             service_id (int): The unique identifier of the package.
@@ -149,12 +156,20 @@ class TouristServicesService:
 
         Raises:
             NotFoundError: If the package does not exist or is deleted.
+            BusinessRuleViolationError: If activating a package in date_ranges without
+                windows or in always with windows; nothing changes.
         """
         service = await self.service_repo.get_service_by_id(service_id)
 
         if not service:
             raise NotFoundError(detail="Paquete no encontrado.")
 
+        if is_available:
+            # Activating opens no day: the stored windows are also the requested ones, so
+            # only the rule of the mode and the windows can refuse it.
+            windows = _spans(service.availability_windows)
+            check_availability(service.availability_mode, windows, windows, colombia_today())
+
         if service.is_available != is_available:
             service.is_available = is_available
             await self.service_repo.save_service(service)
@@ -268,6 +283,14 @@ class TouristServicesService:
         Only the fields whose value changes are audited, as old and new values; the
         images count as the ordered list of stored URLs, with the promoted ones as new.
         A request that changes nothing writes no audit row (ADR-0021).
+        Every request is checked first, before any change or CDN call, whether or not it names
+        the mode or the windows: the package keeps a mode and windows that go together, and the
+        request opens no day before today nor after the offer horizon, while a window that
+        already started can be sent again or shortened (ADR-0027). The windows sent replace the
+        stored ones, and a request that names always deletes them; any other request keeps the
+        stored ones, so a package in always with windows (only SQL leaves one) takes no update
+        that does not remove them or switch it to date_ranges. They are audited whole, old and
+        new, by first day, and the same windows in another order are no change.
 
         Args:
             service_id (int): The target package ID.
@@ -279,7 +302,8 @@ class TouristServicesService:
 
         Raises:
             NotFoundError: If the target package is unavailable.
-            BusinessRuleViolationError: If more than 10 images are supplied.
+            BusinessRuleViolationError: If more than 10 images are supplied, or the mode and
+                the windows break a rule of ADR-0027.
             InvalidImageUrlError: If an image is neither a temporal nor a permanent CDN blob;
                 raised before any blob is deleted or copied.
             StorageUnavailableError: If the CDN fails while deleting or promoting images.
@@ -291,12 +315,36 @@ class TouristServicesService:
                 detail="Paquete no encontrado. Está deshabilitado (deleted_at != None) o no exíste."
             )
 
+        # 0. Availability: the mode and the windows the package will keep, checked first
+        stored_windows = _spans(service.availability_windows)
+        windows = stored_windows
+        mode = (
+            service.availability_mode
+            if update_data.availability_mode is None
+            else update_data.availability_mode
+        )
+        if update_data.availability_windows is not None:
+            windows = _spans(update_data.availability_windows)
+        elif update_data.availability_mode is AvailabilityMode.always:
+            windows = []
+        check_availability(mode, stored_windows, windows, colombia_today())
+
         # 1. Update primitive fields (Scalar Mutation), once what changes is read
-        update_dict = update_data.model_dump(exclude_unset=True, exclude={"image_urls"})
+        update_dict = update_data.model_dump(
+            exclude_unset=True, exclude={"image_urls", "availability_windows"}
+        )
         changes = changed_fields(service, update_dict)
         for key, value in update_dict.items():
             setattr(service, key, value)
 
+        # 1.1 A different list of windows replaces the stored one, rows included
+        if windows != stored_windows:
+            service.availability_windows = _window_rows(windows)
+            changes["availability_windows"] = {
+                "old": _audited_windows(stored_windows),
+                "new": _audited_windows(windows),
+            }
+
         # 2. Update relational fields (Destruction and Re-creation paradigm)
         if update_data.image_urls is not None:
             # 2.1 Verify that there is room for those new images and throw exception if not.
diff --git a/tests/test_package_availability.py b/tests/test_package_availability.py
index 6185a85..7442696 100644
--- a/tests/test_package_availability.py
+++ b/tests/test_package_availability.py
@@ -1,11 +1,14 @@
 """Integration tests of a package's availability through /servicios (BE-73, ADR-0027).
 
 POST /servicios/ requires the mode, and in date_ranges at least one window; the answer and the
-CREATE row show both. Today is fixed at 15 Dec 2026, noon in Bogotá: the day of the table David
-decided on (docs/deuda/BE-73/verificacion.md, addendum, decision 11).
+CREATE row show both. PUT /servicios/{id} replaces the list with the one sent and opens no past
+day, and PATCH /servicios/{id}/activar refuses a package whose mode and windows do not go
+together. Today is fixed at 15 Dec 2026, noon in Bogotá: the day of the table David decided on
+(docs/deuda/BE-73/verificacion.md, addendum, decision 11).
 """
 
 from datetime import UTC, date, datetime, timedelta
+from decimal import Decimal
 from typing import Any
 from unittest.mock import create_autospec
 
@@ -16,6 +19,7 @@ from app.api.dependencies import get_storage_client
 from app.core.storage import AzureStorageClient
 from app.main import app
 from app.models.audit import AuditAction, AuditLog
+from app.models.reservation import Reservation, ReservationStatus
 from app.models.service import AvailabilityMode, ServiceAvailabilityWindow, TouristService
 from app.models.user import UserRole
 from app.services import availability_rules
@@ -30,6 +34,22 @@ DEC_31 = date(2026, 12, 31)
 JAN_5 = date(2027, 1, 5)
 JAN_10 = date(2027, 1, 10)
 
+# Keys of ServiceDetailResponse, the answer of POST and PUT /servicios.
+DETAIL_KEYS = {
+    "name",
+    "description",
+    "category",
+    "base_price",
+    "party_size",
+    "is_available",
+    "availability_mode",
+    "availability_windows",
+    "id",
+    "created_at",
+    "deleted_at",
+    "images",
+}
+
 
 @pytest.fixture(autouse=True)
 def today_is_december_15(monkeypatch: pytest.MonkeyPatch) -> None:
@@ -303,3 +323,441 @@ async def test_openapi_requires_the_mode_on_create_and_shows_both_on_every_answe
         properties = schemas[answer]["properties"]
         assert {"availability_mode", "availability_windows"} <= set(properties)
     assert sorted(schemas["AvailabilityWindow"]["required"]) == ["end_date", "start_date"]
+
+
+# === PUT /servicios/{id}: the list sent is the list the package keeps (decisions 8, 9 and 11) ===
+
+
+async def _stored_package(
+    db_session,
+    mode: AvailabilityMode,
+    spans: list[tuple[date, date]],
+    *,
+    is_available: bool = True,
+) -> TouristService:
+    """Seeds a package through the ORM in the given mode and windows, bypassing DTOs and rules."""
+    package = TouristService(
+        name="Ruta De Las Franjas Del Prado",
+        base_price=Decimal("50000.00"),
+        party_size=4,
+        is_available=is_available,
+        availability_mode=mode,
+    )
+    package.availability_windows = [
+        ServiceAvailabilityWindow(start_date=start, end_date=end) for start, end in spans
+    ]
+    db_session.add(package)
+    await db_session.commit()
+    return package
+
+
+async def _put(client, headers, package_id: int, body: dict[str, Any]):
+    """Sends an update of a package."""
+    return await client.put(f"/servicios/{package_id}", json=body, headers=headers)
+
+
+@pytest.mark.parametrize(
+    ("sent", "kept"),
+    [
+        pytest.param(
+            [(DEC_1, DEC_31), (JAN_5, JAN_10)],
+            [(DEC_1, DEC_31), (JAN_5, JAN_10)],
+            id="d11-resend-december-and-add-january",
+        ),
+        pytest.param([(DEC_1, DEC_20)], [(DEC_1, DEC_20)], id="d11-shorten"),
+    ],
+)
+async def test_update_replaces_the_list_and_audits_the_old_and_the_new(
+    client, db_session, admin_headers, storage, sent, kept
+):
+    """Happy path: a December window that already started is resent, extended or shortened."""
+    package = await _stored_package(db_session, AvailabilityMode.date_ranges, [(DEC_1, DEC_31)])
+    body = {"availability_windows": [_window(start, end) for start, end in sent]}
+
+    response = await _put(client, admin_headers, package.id, body)
+
+    assert response.status_code == 200
+    assert response.json()["availability_windows"] == [_window(s, e) for s, e in kept]
+    assert await _stored_windows(db_session) == [(package.id, s, e) for s, e in kept]
+    audits = await _audit_rows(db_session)
+    assert [(row.action, row.changes) for row in audits] == [
+        (
+            AuditAction.UPDATE,
+            {
+                "availability_windows": {
+                    "old": [_window(DEC_1, DEC_31)],
+                    "new": [_window(s, e) for s, e in kept],
+                }
+            },
+        )
+    ]
+
+
+async def test_shortening_a_window_leaves_its_reservations_as_they_are(
+    client, db_session, admin_headers, persist_user
+):
+    """Edge case: a reservation left outside the windows is not touched, and the answer is
+    only the package (decision 9; what to tell about it comes with backlog BE-70)."""
+    package = await _stored_package(db_session, AvailabilityMode.date_ranges, [(DEC_1, DEC_31)])
+    tourist = await persist_user()
+    christmas = date(2026, 12, 25)
+    expires_at = datetime(2026, 12, 15, 18, 0, tzinfo=UTC)
+    db_session.add(
+        Reservation(
+            service_id=package.id,
+            user_id=tourist.id,
+            reservation_date=christmas,
+            status=ReservationStatus.pending,
+            total_amount=Decimal("50000.00"),
+            party_size_snapshot=4,
+            expires_at=expires_at,
+        )
+    )
+    await db_session.commit()
+
+    response = await _put(
+        client, admin_headers, package.id, {"availability_windows": [_window(DEC_1, DEC_20)]}
+    )
+
+    assert response.status_code == 200
+    assert set(response.json()) == DETAIL_KEYS
+    assert await _stored_windows(db_session) == [(package.id, DEC_1, DEC_20)]
+    rows = await db_session.execute(
+        select(Reservation.service_id, Reservation.reservation_date, Reservation.status)
+    )
+    assert [tuple(row) for row in rows] == [(package.id, christmas, ReservationStatus.pending)]
+
+
+async def test_switching_to_always_deletes_the_windows(client, db_session, admin_headers):
+    """Happy path: always and windows do not coexist; the switch audits both changes."""
+    package = await _stored_package(db_session, AvailabilityMode.date_ranges, [(DEC_15, DEC_31)])
+
+    response = await _put(client, admin_headers, package.id, {"availability_mode": "always"})
+
+    assert response.status_code == 200
+    answer = response.json()
+    assert (answer["availability_mode"], answer["availability_windows"]) == ("always", [])
+    assert await _stored_windows(db_session) == []
+    await db_session.refresh(package)
+    assert package.availability_mode is AvailabilityMode.always
+    assert [row.changes for row in await _audit_rows(db_session)] == [
+        {
+            "availability_mode": {"old": "date_ranges", "new": "always"},
+            "availability_windows": {"old": [_window(DEC_15, DEC_31)], "new": []},
+        }
+    ]
+
+
+async def test_switching_to_date_ranges_needs_and_stores_new_windows(
+    client, db_session, admin_headers
+):
+    """Happy path: a package in always moves to date_ranges with windows that open from today."""
+    package = await _stored_package(db_session, AvailabilityMode.always, [])
+    body = {"availability_mode": "date_ranges", "availability_windows": [_window(DEC_20, DEC_31)]}
+
+    response = await _put(client, admin_headers, package.id, body)
+
+    assert response.status_code == 200
+    assert await _stored_windows(db_session) == [(package.id, DEC_20, DEC_31)]
+    assert [row.changes for row in await _audit_rows(db_session)] == [
+        {
+            "availability_mode": {"old": "always", "new": "date_ranges"},
+            "availability_windows": {"old": [], "new": [_window(DEC_20, DEC_31)]},
+        }
+    ]
+
+
+async def test_resending_the_same_windows_in_another_order_changes_nothing(
+    client, db_session, admin_headers
+):
+    """Edge case: the list is compared by first day; the same windows are no change (ADR-0021)."""
+    package = await _stored_package(
+        db_session, AvailabilityMode.date_ranges, [(DEC_15, DEC_20), (JAN_5, JAN_10)]
+    )
+    body = {
+        "availability_mode": "date_ranges",
+        "availability_windows": [_window(JAN_5, JAN_10), _window(DEC_15, DEC_20)],
+    }
+
+    response = await _put(client, admin_headers, package.id, body)
+
+    assert response.status_code == 200
+    assert response.json()["availability_windows"] == [
+        _window(DEC_15, DEC_20),
+        _window(JAN_5, JAN_10),
+    ]
+    assert await _stored_windows(db_session) == [
+        (package.id, DEC_15, DEC_20),
+        (package.id, JAN_5, JAN_10),
+    ]
+    assert await _audit_rows(db_session) == []
+
+
+@pytest.mark.parametrize(
+    ("body", "mode", "kept"),
+    [
+        pytest.param(
+            {"availability_windows": [_window(DEC_20, DEC_31)]},
+            AvailabilityMode.date_ranges,
+            [(DEC_20, DEC_31)],
+            id="with-windows",
+        ),
+        pytest.param({"availability_mode": "always"}, AvailabilityMode.always, [], id="to-always"),
+    ],
+)
+async def test_an_update_that_leaves_the_package_valid_is_accepted_whole(
+    client, db_session, admin_headers, body, mode, kept
+):
+    """Edge case: a package in date_ranges without windows (after BE-73, only SQL leaves one)
+    takes an update that leaves it valid, the other fields included (P6 b)."""
+    package = await _stored_package(db_session, AvailabilityMode.date_ranges, [])
+
+    response = await _put(client, admin_headers, package.id, {**body, "party_size": 6})
+
+    assert response.status_code == 200
+    assert response.json()["party_size"] == 6
+    assert await _stored_windows(db_session) == [(package.id, s, e) for s, e in kept]
+    await db_session.refresh(package)
+    assert (package.availability_mode, package.party_size) == (mode, 6)
+
+
+@pytest.mark.parametrize(
+    ("mode", "spans", "body"),
+    [
+        pytest.param(
+            AvailabilityMode.date_ranges,
+            [(DEC_1, DEC_31)],
+            {"availability_windows": [_window(date(2026, 11, 25), DEC_31)]},
+            id="d11-stretch-into-november",
+        ),
+        pytest.param(
+            AvailabilityMode.date_ranges,
+            [(DEC_20, DEC_31)],
+            {"availability_windows": [_window(DEC_1, date(2026, 12, 10)), _window(DEC_20, DEC_31)]},
+            id="d11-add-a-window-that-already-passed",
+        ),
+        pytest.param(
+            AvailabilityMode.date_ranges,
+            [(DEC_15, DEC_31)],
+            {"availability_windows": []},
+            id="date-ranges-left-without-windows",
+        ),
+        pytest.param(
+            AvailabilityMode.always,
+            [],
+            {"availability_mode": "date_ranges"},
+            id="date-ranges-without-windows-from-always",
+        ),
+        pytest.param(
+            AvailabilityMode.always,
+            [],
+            {"availability_windows": [_window(DEC_20, DEC_31)]},
+            id="windows-on-a-package-in-always",
+        ),
+        pytest.param(
+            AvailabilityMode.date_ranges,
+            [(DEC_15, DEC_31)],
+            {"availability_mode": "always", "availability_windows": [_window(DEC_15, DEC_31)]},
+            id="always-with-windows",
+        ),
+        pytest.param(
+            AvailabilityMode.date_ranges,
+            [],
+            {"party_size": 6},
+            id="p6-a-package-left-without-windows",
+        ),
+        pytest.param(
+            AvailabilityMode.always,
+            [(DEC_20, DEC_31)],
+            {"party_size": 6},
+            id="p12-a-package-in-always-with-windows",
+        ),
+    ],
+)
+async def test_update_that_breaks_an_availability_rule_is_400_and_changes_nothing(
+    client, db_session, admin_headers, storage, mode, spans, body
+):
+    """Unhappy path: 400 before any change or CDN call, even with new images in the body."""
+    package = await _stored_package(db_session, mode, spans)
+
+    response = await _put(client, admin_headers, package.id, {**body, "image_urls": [TEMP_URL]})
+
+    assert response.status_code == 400
+    assert set(response.json()) == {"detail"}
+    assert await _stored_windows(db_session) == [(package.id, s, e) for s, e in spans]
+    await db_session.refresh(package)
+    assert package.availability_mode is mode
+    assert await _audit_rows(db_session) == []
+    storage.promote_to_permanent.assert_not_awaited()
+    storage.delete_image.assert_not_awaited()
+
+
+@pytest.mark.parametrize(
+    ("body", "field"),
+    [
+        pytest.param({"availability_mode": None}, "availability_mode", id="mode-null"),
+        pytest.param({"availability_windows": None}, "availability_windows", id="windows-null"),
+        pytest.param(
+            {"availability_windows": [_window(DEC_15, DEC_20), _window(DEC_20, DEC_31)]},
+            "availability_windows",
+            id="windows-share-a-day",
+        ),
+    ],
+)
+async def test_update_with_a_malformed_availability_is_422_and_changes_nothing(
+    client, db_session, admin_headers, body, field
+):
+    """Unhappy path: null on the mode or the list, or two windows sharing a day (ADR-0020)."""
+    package = await _stored_package(db_session, AvailabilityMode.date_ranges, [(DEC_15, DEC_31)])
+
+    response = await _put(client, admin_headers, package.id, body)
+
+    assert response.status_code == 422
+    assert [error["raw_field"] for error in response.json()["detalle"]] == [field]
+    assert await _stored_windows(db_session) == [(package.id, DEC_15, DEC_31)]
+    assert await _audit_rows(db_session) == []
+
+
+# === A malformed package: in date_ranges without windows, or in always with windows ===
+# After BE-73 only SQL leaves one. The API does not operate on it until a request fixes it, and
+# reading it never fails (docs/deuda/BE-73/verificacion.md, addendum 3).
+
+
+@pytest.mark.parametrize(
+    ("spans", "body", "audits"),
+    [
+        pytest.param(
+            [(DEC_20, DEC_31)],
+            {"availability_windows": []},
+            [{"availability_windows": {"old": [_window(DEC_20, DEC_31)], "new": []}}],
+            id="p12-an-empty-list",
+        ),
+        pytest.param(
+            [(DEC_20, DEC_31)],
+            {"availability_mode": "always"},
+            [{"availability_windows": {"old": [_window(DEC_20, DEC_31)], "new": []}}],
+            id="p12-naming-always",
+        ),
+        pytest.param([], {"availability_windows": []}, [], id="an-empty-list-on-a-valid-package"),
+    ],
+)
+async def test_an_empty_list_or_always_leaves_a_package_in_always_without_windows(
+    client, db_session, admin_headers, spans, body, audits
+):
+    """Happy path and edge case: [] or naming always deletes the windows of a package in always,
+    with their audit row; [] on one without windows changes nothing and writes no row (P12 b)."""
+    package = await _stored_package(db_session, AvailabilityMode.always, spans)
+
+    response = await _put(client, admin_headers, package.id, body)
+
+    assert response.status_code == 200
+    answer = response.json()
+    assert (answer["availability_mode"], answer["availability_windows"]) == ("always", [])
+    assert await _stored_windows(db_session) == []
+    await db_session.refresh(package)
+    assert package.availability_mode is AvailabilityMode.always
+    assert [row.changes for row in await _audit_rows(db_session)] == audits
+
+
+@pytest.mark.parametrize(
+    "spans",
+    [
+        pytest.param([(DEC_20, DEC_31)], id="windows-ahead"),
+        pytest.param([(DEC_1, date(2026, 12, 10))], id="windows-that-already-passed"),
+    ],
+)
+async def test_naming_date_ranges_keeps_the_windows_of_a_package_in_always(
+    client, db_session, admin_headers, spans
+):
+    """Edge case: no rule of its own, the general one (P12 b). The package keeps date_ranges and
+    its stored windows; that opens no day, so it is valid even if they already passed."""
+    package = await _stored_package(db_session, AvailabilityMode.always, spans)
+
+    response = await _put(client, admin_headers, package.id, {"availability_mode": "date_ranges"})
+
+    assert response.status_code == 200
+    assert response.json()["availability_windows"] == [_window(s, e) for s, e in spans]
+    assert await _stored_windows(db_session) == [(package.id, s, e) for s, e in spans]
+    await db_session.refresh(package)
+    assert package.availability_mode is AvailabilityMode.date_ranges
+    assert [row.changes for row in await _audit_rows(db_session)] == [
+        {"availability_mode": {"old": "always", "new": "date_ranges"}}
+    ]
+
+
+@pytest.mark.parametrize(
+    ("mode", "spans", "is_available"),
+    [
+        pytest.param(AvailabilityMode.date_ranges, [], False, id="date-ranges-without-windows"),
+        pytest.param(AvailabilityMode.always, [(DEC_20, DEC_31)], False, id="always-with-windows"),
+        pytest.param(AvailabilityMode.date_ranges, [], True, id="already-active"),
+    ],
+)
+async def test_activating_a_malformed_package_is_400_and_changes_nothing(
+    client, db_session, admin_headers, mode, spans, is_available
+):
+    """Unhappy path: activar refuses a package whose mode and windows do not go together, also
+    one already active; nothing changes and no audit row is written (P11 b)."""
+    package = await _stored_package(db_session, mode, spans, is_available=is_available)
+
+    response = await client.patch(f"/servicios/{package.id}/activar", headers=admin_headers)
+
+    assert response.status_code == 400
+    assert set(response.json()) == {"detail"}
+    await db_session.refresh(package)
+    assert (package.is_available, package.availability_mode) == (is_available, mode)
+    assert await _stored_windows(db_session) == [(package.id, s, e) for s, e in spans]
+    assert await _audit_rows(db_session) == []
+
+
+async def test_activating_a_package_whose_window_already_started_is_accepted(
+    client, db_session, admin_headers
+):
+    """Happy path: activating opens no day, so a window that began before today is no reason to
+    refuse it; only the mode and the windows are checked (P11 b)."""
+    package = await _stored_package(
+        db_session, AvailabilityMode.date_ranges, [(DEC_1, DEC_31)], is_available=False
+    )
+
+    response = await client.patch(f"/servicios/{package.id}/activar", headers=admin_headers)
+
+    assert response.status_code == 200
+    await db_session.refresh(package)
+    assert package.is_available is True
+    audits = await _audit_rows(db_session)
+    assert [(row.action, row.entity_id) for row in audits] == [
+        (AuditAction.ACTIVATE, str(package.id))
+    ]
+
+
+@pytest.mark.parametrize(
+    ("mode", "spans"),
+    [
+        pytest.param(AvailabilityMode.date_ranges, [], id="date-ranges-without-windows"),
+        pytest.param(AvailabilityMode.always, [(DEC_20, DEC_31)], id="always-with-windows"),
+    ],
+)
+async def test_a_malformed_package_can_be_deactivated_deleted_and_recovered(
+    client, db_session, admin_headers, mode, spans
+):
+    """Edge case: desactivar, the recycle bin and recuperar check nothing, so a malformed package
+    can be withdrawn; recovering it leaves it inactive, waiting to be activated (P11 b)."""
+    package = await _stored_package(db_session, mode, spans)
+    url = f"/servicios/{package.id}"
+
+    statuses = [
+        (await client.patch(f"{url}/desactivar", headers=admin_headers)).status_code,
+        (await client.delete(url, headers=admin_headers)).status_code,
+        (await client.patch(f"{url}/recuperar", headers=admin_headers)).status_code,
+    ]
+
+    assert statuses == [200, 200, 200]
+    await db_session.refresh(package)
+    assert (package.is_available, package.deleted_at) == (False, None)
+    assert package.availability_mode is mode
+    assert await _stored_windows(db_session) == [(package.id, s, e) for s, e in spans]
+    assert [row.action for row in await _audit_rows(db_session)] == [
+        AuditAction.DEACTIVATE,
+        AuditAction.SOFT_DELETE,
+        AuditAction.RECOVER,
+    ]
diff --git a/tests/test_services.py b/tests/test_services.py
index 3626c35..89a3b07 100644
--- a/tests/test_services.py
+++ b/tests/test_services.py
@@ -25,7 +25,7 @@ from app.core.exceptions import (
 from app.core.storage import AzureStorageClient, StagedImage
 from app.main import app
 from app.models.audit import AuditAction, AuditLog
-from app.models.service import ServiceCategory, ServiceImage, TouristService
+from app.models.service import AvailabilityMode, ServiceCategory, ServiceImage, TouristService
 from app.models.user import UserRole
 from app.schemas.service import ServiceCreate, ServiceUpdate
 
@@ -47,6 +47,8 @@ async def test_package(db_session) -> TouristService:
     """
     Seeds a standard, active tourist package into the test database.
 
+    It is in always, so an update leaves it valid without windows (ADR-0027).
+
     Args:
         db_session: The active SQLAlchemy asynchronous test session.
 
@@ -63,6 +65,7 @@ async def test_package(db_session) -> TouristService:
         base_price=50000.00,
         party_size=15,
         is_available=True,
+        availability_mode=AvailabilityMode.always,
     )
     db_session.add(service)
     await db_session.commit()
@@ -625,6 +628,9 @@ DETAIL_RESPONSE_KEYS = LIST_RESPONSE_KEYS | {"created_at", "deleted_at"}
 async def _persist_package(db_session, **overrides) -> TouristService:
     """Seeds a package through the ORM with valid defaults, bypassing the form DTOs.
 
+    The default mode is always, so an update leaves the package valid without windows
+    (ADR-0027).
+
     Args:
         db_session: The active SQLAlchemy asynchronous test session.
         **overrides: Column values that replace the valid defaults.
@@ -638,6 +644,7 @@ async def _persist_package(db_session, **overrides) -> TouristService:
         "party_size": 15,
         "category": ServiceCategory.agroturismo,
         "is_available": True,
+        "availability_mode": AvailabilityMode.always,
     }
     values.update(overrides)
     package = TouristService(**values)
~~~~

### Anexo F — fase F (README)

~~~~diff
diff --git a/README.es.md b/README.es.md
index 505d316..8106da7 100644
--- a/README.es.md
+++ b/README.es.md
@@ -206,6 +206,11 @@ docker-compose exec web alembic upgrade head
   "base_price": 85000.00,
   "party_size": 15,
   "is_available": true,
+  "availability_mode": "date_ranges",
+  "availability_windows": [
+    {"start_date": "2027-01-08", "end_date": "2027-01-17"},
+    {"start_date": "2027-03-20", "end_date": "2027-03-20"}
+  ],
   "image_urls": [
     "https://ecoturasopradocdn.blob.core.windows.net/temp-ecotur-images/uuid-1.jpg",
     "https://ecoturasopradocdn.blob.core.windows.net/temp-ecotur-images/uuid-2.jpg"
@@ -214,6 +219,8 @@ docker-compose exec web alembic upgrade head
 
 ```
 
+`availability_mode` es obligatorio: `always` (cualquier día, sin franjas) o `date_ranges` (solo los días de sus franjas, al menos una). Una franja incluye sus dos extremos, una fecha suelta es una franja de un día y dos franjas nunca comparten un día. Una petición no puede añadir un día anterior a hoy ni a más de 365 días, en hora de Colombia. `PUT /servicios/{id}` recibe la lista completa como debe quedar (ADR-0027).
+
 ---
 
 ## Seguridad y Notas Críticas
diff --git a/README.md b/README.md
index 1955d24..1e826d0 100644
--- a/README.md
+++ b/README.md
@@ -209,6 +209,11 @@ Run `git config blame.ignoreRevsFile .git-blame-ignore-revs` once per clone, so
   "base_price": 85000.00,
   "party_size": 15,
   "is_available": true,
+  "availability_mode": "date_ranges",
+  "availability_windows": [
+    {"start_date": "2027-01-08", "end_date": "2027-01-17"},
+    {"start_date": "2027-03-20", "end_date": "2027-03-20"}
+  ],
   "image_urls": [
     "https://ecoturasopradocdn.blob.core.windows.net/temp-ecotur-images/uuid-1.jpg",
     "https://ecoturasopradocdn.blob.core.windows.net/temp-ecotur-images/uuid-2.jpg"
@@ -217,6 +222,8 @@ Run `git config blame.ignoreRevsFile .git-blame-ignore-revs` once per clone, so
 
 ```
 
+`availability_mode` is required: `always` (any day, no windows) or `date_ranges` (only the days of its windows, at least one). A window includes both ends, a single date is a one-day window, and two windows never share a day. A request cannot add a day before today or more than 365 days ahead, in Colombian time. `PUT /servicios/{id}` takes the whole list as it must stay (ADR-0027).
+
 ---
 
 ##  Security & Critical Notes
~~~~

## Enmiendas aprobadas

### E0 — 7 dic 2026 (aprobación de David a las 17:12, tras el contraste de la sesión Mentor)

El plan queda **aprobado** con esta enmienda (David, 17:12: "ok, entonces apruebo"). No cambia ninguna fase, cifra,
Anexo ni comando de la Verificación final, y `progress.json` no se toca. Donde el plan y esta enmienda difieran, rige
la enmienda.

1. **Fecha de ADR-0027 y de la línea de estado de ADR-0026:** en el Anexo A, `<fecha>` es `7 dic 2026`, las dos
   veces que aparece en los textos que la fase A escribe (una en el de ADR-0027 y una en la línea nueva de
   ADR-0026). La fase A sustituye ese marcador y nada más.
2. **Si Windows bloquea una librería compilada de la compuerta** `(backlog AF-17)`. Si un paso de
   `scripts/check.py` falla con `ImportError: DLL load failed while importing …` por la política de Application
   Control (el 7 dic le pasó al planificador con `_rustgrimp`, de import-linter, en la primera corrida de la línea
   base, y cargó en la segunda), la compuerta **se repite**. No se usa `--soft` ni se acepta una fase con ese paso en
   rojo sin una enmienda nueva de David; si sigue sin cargar, el ejecutor se detiene sin commitear y avisa. El
   handoff dice cuántas veces se repitió.
3. **El paso P0 de David ya está corrido** (7 dic, 17:11; salidas en `docs/bitacora/2026-12-07.md`): las cuatro
   coinciden con lo esperado. La consulta de la URL de la base se corrió en los cuatro trozos de `set C=` que el plan
   dicta para P2.1, no en la línea única de la tabla de P0; es la misma consulta. Es lo que la fase B pide en "Antes
   de empezar".
