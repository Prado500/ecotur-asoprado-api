# Gaps — BE-97

## Auditoría Fase A — 2026-12-25
**Veredicto Fase A: PASS (0 bloqueantes, 1 opcionales).**

[OPCIONAL] — Fase A — Los docstrings de las dos rutas se quedan cortos: dicen que un admin no recibe superadmins, y ahora tampoco
recibe a otros admins ni su propia cuenta. No son falsos. El archivo no es de esta fase, sino de la D, pero los "Cambios exactos"
de la D no piden corregirlos: si nadie lo decide, pueden quedar así — evidencia: `app/api/routers/user.py:280-281` y `:299-300`.

Qué se comprobó, sobre `6454344` con el árbol limpio:

- `progress.json`: `Fase_A` `completed` con `commit` `facee76`, que `git show` confirma; `current_target` `Fase_B`;
  `last_handoff` presente; `edit_rules` y las otras cuatro fases, sin cambios. `plan.md` y `verificacion.md` no cambian desde `e04c197`.
- Archivos: solo los cinco de la fase; el registro (`6454344`) toca solo `handoff-A.md` y `progress.json`.
- Mensaje del commit: título (con `!`) y cuerpo idénticos a los del plan (`diff` vacío), más su `Co-Authored-By`.
- Cambios exactos: `visible_roles` con la firma del plan, todos los roles para un superadmin y rango estrictamente menor para los
  demás (`app/services/user_access_policy.py:139-158`); los dos listados del servicio filtran con ella, en memoria, con sus
  docstrings corregidos. `can_see` no aparece en `app/`, `tests/`, `docs/` (fuera de `docs/deuda/`) ni en los README.
- Fuera de alcance respetado: ni `user_repository.py` ni las reglas `assert_can_*` cambian.
- Tests: están los tres casos unitarios, los tres de HTTP y el ajuste de `test_user_directory_survives_one_off_rule_record`. Los
  seis `be97`, ejecutados aparte: `6 passed`. Comparan listas de cédulas exactas, sin aserciones debilitadas.
- Criterio "los tests nuevos fallaron antes": no se cumple para `test_be97_superadmin_directory_lists_every_role`, y el handoff lo
  dice. No es un hallazgo: el plan pide ese test y fija algo que la fase no cambia, así que no podía fallar.
- AGENTS §3 y §5: sin excepciones, rutas ni variables nuevas; la regla vive en la política; ninguna aserción sobre texto en español.
- Compuerta re-ejecutada por el auditor (exit 0): 1600 passed (línea base 1600); cobertura 99.39% (igual a la línea base); ruff
  format 125 archivos; ruff check 0; mypy 0 en 120; import-linter 4 kept, 0 broken; docs coherente. Igual a lo que pegó el
  ejecutor. `ruff check` y `mypy` sobre los cinco archivos, sin errores.
- **No comprobado:** el RED (`6 failed, 161 passed`) lo afirma el handoff; no se repitió, porque este ítem no pide copias (E1). La
  "Verificación final" del plan corresponde a la fase E.
- Previsto en el plan, no es hallazgo: los docstrings citan ADR-0039, que se escribe en la E, y `README.md:341` y su par en
  español todavía nombran solo a los superadmins.

## Auditoría Fase B — 2026-12-25
**Veredicto Fase B: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. **Queda abierto un criterio de aceptación que no es de esta auditoría:** la ronda de David contra PostgreSQL
("Pasos de David" del plan), que va antes de la C.

Qué se comprobó, sobre `6cb1e0f` con el árbol limpio:

- `progress.json`: `Fase_B` `completed` con `commit` `cfd8d03`, que `git show` confirma; `current_target` `Fase_C`;
  `last_handoff` presente; `edit_rules` y las otras cuatro fases, sin cambios. `plan.md` y `verificacion.md` no cambian desde `e04c197`.
- Archivos: solo los cinco de la fase; el registro (`6cb1e0f`) toca solo `handoff-B.md` y `progress.json`.
- Mensaje del commit: título y cuerpo idénticos a los del plan (`diff`), más su `Co-Authored-By`.
- Modelo: `normalize_search_text` con la firma y los cuatro pasos del plan; `search_text` es `Mapped[str]` con `Text` (E1), sin
  índice ni valor por defecto; el evento la llena en `before_insert` y `before_update` con nombre, apellido y correo
  (`app/models/user.py:29-45`, `:94-114`). En `app/` solo la nombra ese archivo.
- Migración: cuelga de `b74c5e1d8a30`; columna vacía, relleno fila por fila sin filtrar las borradas, `NOT NULL`; copia propia de
  la regla, igual hoy a la del modelo; `downgrade` quita solo la columna; la primera línea del docstring es la del plan. Una sola
  cabeza (`tests/test_migration_chain.py`, en verde).
- Tests: están todos los que pide el plan, con los textos esperados como literales, y la fila `FrozenColumn("TEXT")`. El handoff
  declara un añadido (`test_be97_refused_update_leaves_the_search_text`), dentro de un archivo de la fase. Los de los cuatro
  archivos de test implicados, ejecutados aparte: `45 passed`.
- Criterio "ningún archivo de `app/services/` cambia": cumplido. Los tres sitios que crean cuentas usan `User(...)`, y ningún
  `insert` o `update` por SQL sobre `User` en `app/` ni en `scripts/` se salta el evento.
- La columna no sale en respuestas ni en auditoría: `UserResponse` no la declara, y ninguna escritura de auditoría de cuentas
  vuelca la entidad entera. Los tests lo afirman en la edición.
- AGENTS §3 y §5: sin excepciones, rutas ni variables nuevas; ninguna aserción sobre texto humano en español.
- Compuerta re-ejecutada por el auditor (exit 0): 1620 passed (línea base 1600); cobertura 99.40% (línea base 99.39%); ruff format
  127 archivos; ruff check 0; mypy 0 en 122; import-linter 4 kept, 0 broken; docs coherente. Igual a lo que pegó el ejecutor.
  `ruff check` y `mypy` sobre los cinco archivos, sin errores (la migración incluida, que la compuerta no revisa).
- **No comprobado:** la migración contra PostgreSQL (solo corrió en SQLite) y el RED, que lo afirma el handoff; no se repitió,
  porque este ítem no pide copias (E1). La "Verificación final" del plan corresponde a la fase E.
- Previsto en el plan, no es hallazgo: los docstrings citan ADR-0039, que se escribe en la E.

## Auditoría Fase C — 2026-12-25
**Veredicto Fase C: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos nuevos. El opcional de la fase A (docstrings de las dos rutas) sigue abierto; la C no toca ese archivo.

**Criterio que la auditoría de la B dejó abierto:** David informó el 25 dic 2026, antes de lanzar la C, de que su ronda contra
PostgreSQL salió como está escrita (38 cuentas, 8 borradas, `alembic check` sin operaciones nuevas). Es su informe: el auditor no
lo comprobó.

Qué se comprobó, sobre `c9e49b3` con el árbol limpio:

- `progress.json`: `Fase_C` `completed` con `commit` `1a49bc5`, que `git show` confirma; `current_target` `Fase_D`;
  `last_handoff` presente; `edit_rules` y las otras cuatro fases, sin cambios. `plan.md` y `verificacion.md` no cambian desde `e04c197`.
- Archivos: solo los tres de la fase; el registro (`c9e49b3`) toca solo `handoff-C.md` y `progress.json`.
- Mensaje del commit: título y cuerpo idénticos a los del plan (`diff` vacío), más su `Co-Authored-By`.
- Repositorio: `list_users` con la firma del plan (`app/repositories/user_repository.py:105-140`). Roles, estado borrado, búsqueda,
  orden y página van en una sola consulta; `search` pasa por `normalize_search_text` y, si queda algo, por
  `contains(..., autoescape=True)`.
- Servicio: los dos listados le pasan `visible_roles(...)` y `deleted`, y ya no filtran en memoria
  (`app/services/user_service.py:326-328`, `:406-408`). `get_all_users` no aparece en `app/`, `tests/`, `scripts/`, los README ni
  `docs/` (fuera de `docs/deuda/`).
- Fuera de alcance respetado: ni el router ni los schemas cambian; ninguna ruta pasa todavía `search`, `limit` ni `offset`.
- Tests: están todos los que pide el plan; los 13 casos `be97` del archivo, ejecutados aparte: `13 passed`. Comparan cuentas
  exactas y en orden, salvo el de roles, que compara cantidad y conjunto de roles. El añadido que declara el handoff (búsqueda en
  blanco) está dentro de un archivo de la fase y cubre la decisión bloqueada 3.
- Criterio "los tests HTTP pasan sin cambiarlos": cumplido. Entre `6458412` y `c9e49b3` el único archivo de `tests/` que cambia es
  `test_user_repository.py`.
- AGENTS §3 y §5: el repositorio recibe los roles y no decide la regla; sin `commit()` nuevo, excepciones, rutas ni variables
  nuevas; ninguna aserción sobre texto humano en español.
- Compuerta re-ejecutada por el auditor (exit 0): 1633 passed (línea base 1600); cobertura 99.40% (línea base 99.39%); ruff format
  127 archivos; ruff check 0; mypy 0 en 122; import-linter 4 kept, 0 broken; docs coherente. Igual a lo que pegó el ejecutor.
  `ruff check` y `mypy` sobre los tres archivos, sin errores.
- **No comprobado:** la consulta ejecutada contra PostgreSQL (la suite corre en SQLite) y el RED (`13 failed, 15 passed`), que lo
  afirma el handoff; no se repitió, porque este ítem no pide copias (E1). La "Verificación final" del plan corresponde a la fase E.
- Previsto en el plan, no es hallazgo: el docstring de `list_users` cita ADR-0039, que se escribe en la E.

## Auditoría Fase D — 2026-12-25
**Veredicto Fase D: PASS (0 bloqueantes, 2 opcionales).**

[OPCIONAL] — Fase D — Un carácter nulo en `search` (`?search=%00`) llega hasta la consulta: el DTO lo admite y la normalización no
lo quita. PostgreSQL no admite ese carácter en un texto, así que se espera un 500 y no un 422. El handoff lo declara como duda, y
el plan no lo contempla. No reproducido contra PostgreSQL — evidencia: `app/schemas/user.py`, `UserDirectoryQuery.search` solo
lleva `max_length`; ejecutado, `normalize_search_text(UserDirectoryQuery(search="\x00").search)` devuelve `'\x00'`; `app/main.py`
no tiene manejador para ese error de la base (`:39`, `:124`, `:169`).
[OPCIONAL] — Fase D — `offset` no tiene máximo: un número que no cabe en un entero de la base también llega a la consulta, y se
espera un 500. Viene de `PageQuery`, que el plan manda reutilizar y no tocar, así que ya pasaba en los listados de reservas que la
usan. No reproducido por HTTP — evidencia: `app/schemas/reservation.py:103`, `Field(0, ge=0)`; ejecutado,
`UserDirectoryQuery(offset=10**30)` se acepta.

El opcional de la fase A (docstrings de las dos rutas) sigue abierto: la D toca esos docstrings solo para añadir `query`, y el
handoff lo dice. Por E1, los opcionales los resuelven David y la sesión Mentor al final.

Qué se comprobó, sobre `85433b9` con el árbol limpio:

- `progress.json`: `Fase_D` `completed` con `commit` `e686d2f`, que `git show` confirma; `current_target` `Fase_E`;
  `last_handoff` presente; `edit_rules` y las otras cuatro fases, sin cambios. `plan.md` y `verificacion.md` no cambian desde `e04c197`.
- Archivos: solo los cinco de la fase; el registro (`85433b9`) toca solo `handoff-D.md` y `progress.json`.
- Mensaje del commit: título (con `!`) y cuerpo idénticos a los del plan, más su `Co-Authored-By`.
- Cambios exactos: `UserDirectoryQuery(PageQuery)` con los dos campos del plan; las dos rutas la reciben con la forma pedida y la
  pasan a su método; la intersección con `visible_roles` y la conversión del rol por su valor están en `_list_accounts`
  (`app/services/user_service.py`); las dos etiquetas, en `field_dict`.
- Tests: están todos los que pide el plan, cada uno sobre las dos rutas, incluidas todas las filas de la tabla D de la adenda. El
  archivo, ejecutado aparte: `64 passed`. Cada 200 compara el código y las cédulas exactas, en orden; cada 422, el código y
  `raw_field`. El añadido que declara el handoff (`test_be97_admin_filters_by_tourist`) está dentro de un archivo de la fase.
- Criterio "`tests/test_route_guards.py` no cambia": cumplido, respecto de `5879fa0`.
- Fuera de alcance respetado: sin total en la respuesta; ni la auditoría ni `app/schemas/reservation.py` cambian.
- Comandos 1 a 7 de la "Verificación final", adelantados: todos dan lo esperado. Los demás corresponden a la fase E.
- AGENTS §3 y §5: el router solo delega y conserva su `response_model`; la regla de roles sigue en la política; sin excepciones,
  rutas ni variables nuevas; ninguna aserción sobre texto humano en español.
- Compuerta re-ejecutada por el auditor (exit 0): 1697 passed (línea base 1600); cobertura 99.48% (línea base 99.39%); ruff format
  128 archivos; ruff check 0; mypy 0 en 123; import-linter 4 kept, 0 broken; docs coherente. Igual a lo que pegó el ejecutor.
  `ruff check` y `mypy` sobre los cinco archivos, sin errores.
- **No comprobado:** las dos rutas contra PostgreSQL (la suite corre en SQLite) y el RED (`54 failed, 10 passed`), que lo afirma el
  handoff; no se repitió, porque este ítem no pide copias (E1).
- Previsto en el plan, no es hallazgo: los docstrings citan ADR-0039, que se escribe en la E.

## Auditoría Fase E — 2026-12-25
**Veredicto Fase E: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos nuevos. **Del ítem quedan abiertos tres opcionales,** que resuelven David y la sesión Mentor antes del PR (E1): los
docstrings de las dos rutas (fase A), el carácter nulo en `search` y el `offset` sin máximo (fase D).

Qué se comprobó, sobre `ad727ce` con el árbol limpio:

- `progress.json`: `Fase_E` `completed` con `commit` `0ba4c5b`, que `git show` confirma; `current_target` `null`, porque era la
  última; `last_handoff` presente; `edit_rules` y las otras cuatro fases, sin cambios. Los cinco hashes están en la rama. `plan.md`
  y `verificacion.md` no cambian desde `e04c197`.
- Archivos: solo los tres de la fase; el registro (`ad727ce`) toca solo `handoff-E.md` y `progress.json`.
- Mensaje del commit: título y cuerpo idénticos a los del plan (`diff` vacío), más su `Co-Authored-By`.
- ADR-0039: idéntico al texto del plan (`diff` vacío), con `<fecha>` escrita como `25 dic 2026` (E1).
- README: en cada uno, las tres líneas del plan y ninguna otra. La nueva de `GET /usuarios/` coincide carácter por carácter; la de
  la papelera y la de la jerarquía se compararon leyendo el diff.
- Lo que dicen los documentos, contra el código: los cuatro parámetros y sus límites, el orden, los roles que ve un admin, la lista
  vacía ante un rol que no ve y la consulta única coinciden con `app/schemas/user.py:228-241`,
  `app/repositories/user_repository.py:105-140` y `app/services/user_service.py:416-443`.
- Compuerta re-ejecutada por el auditor (exit 0): 1697 passed (línea base 1600); cobertura 99.48% (línea base 99.39%); ruff format
  128 archivos; ruff check 0; mypy 0 en 123; import-linter 4 kept, 0 broken; docs coherente. Igual a lo que pegó el ejecutor. La
  fase no toca ningún `.py`.

"Verificación final" del plan, ejecutada por el auditor sobre `ad727ce`; los diez comandos dan lo esperado:

| # | Salida |
|---|---|
| 1 | vacía |
| 2 | `app/models/user.py`, `app/repositories/user_repository.py` |
| 3 | una línea, `app/repositories/user_repository.py:135` |
| 4 | `2` |
| 5 | `2` |
| 6 | `alembic/versions/b97e2c5a1d40_users_search_text.py` |
| 7 | vacía |
| 8 | el archivo de ADR-0039; ningún `<fecha>` |
| 9 | `README.md:2`, `README.es.md:2`; ninguna frase vieja |
| 10 | exit 0, 99.48% |

- **No comprobado:** la búsqueda y las dos rutas contra PostgreSQL; la suite corre en SQLite, y la ronda de David cubrió la
  migración, no las consultas.
- Para el cierre (sesión Mentor), previsto en el plan, no es hallazgo: `docs/backlog.md:155` (BE-97) y `:173` (A8),
  `docs/PLAN.md:97`, y si `AGENTS.md` §3 lleva una línea para ADR-0039. El plan no nombra otros dos sitios que también quedan
  viejos: `docs/PLAN.md:110` (A8 en `B-FUTURO`) y `docs/CONTEXT.md:475-477` (dice que la política oculta a un admin solo los
  superadmins). Los tres documentos están fuera del alcance de las cinco fases.

## Auditoría Fase F — 2026-12-26
**Veredicto Fase F: PASS (0 bloqueantes, 2 opcionales).**

[OPCIONAL] — Fase F — `service_id`, en los filtros de `GET /reservas/`, no tiene máximo: un número que no cabe en la columna (un
`INTEGER`) llega a la consulta, y se espera un 500, como pasaba con `offset`. Ya era así antes de este ítem, y E2 no lo nombra ni
lo mide. No reproducido por HTTP ni contra PostgreSQL — evidencia: `app/schemas/reservation.py:168`, `Field(None, gt=0)`;
ejecutado, `ReservationFilters(service_id=2**31)` y `(service_id=10**30)` se aceptan; `app/repositories/reservation_repository.py`,
`list_matching`, lo compara tal cual.
[OPCIONAL] — Fase F — `created_to=9999-12-31` rompe el cálculo del día siguiente antes de llegar a la base, en el listado de
reservas y en sus conteos: se espera un 500. También es anterior a este ítem y E2 no lo nombra. No reproducido por HTTP —
evidencia: `app/services/reservation_service.py:75`; ejecutado, `_creation_bounds(None, date(9999, 12, 31))` lanza
`OverflowError: date value out of range`; `app/main.py` no tiene manejador para ese error (`:39`, `:124`, `:169`).

Corregirlos aquí chocaría con E2 y E3, que limitan `app/schemas/reservation.py` a dos líneas: si David los quiere, van al backlog.

**Los tres opcionales que quedaban abiertos están RESUELTOS (`e1d18d7`):** los docstrings de las dos rutas (fase A), el carácter
nulo en `search` y el `offset` sin máximo (fase D).

Qué se comprobó, sobre `e3d485b` con el árbol limpio:

- `progress.json`: `Fase_F` `completed` con `commit` `e1d18d7`, que `git show` confirma; `current_target` `null`, porque era la
  última; `last_handoff` presente; `edit_rules` y las otras cinco fases, sin cambios. Los seis hashes están en la rama. `plan.md`
  no cambia desde `aecad25`, el commit que registra E3.
- Archivos: solo los cuatro de la fase; el registro (`e3d485b`) toca solo `handoff-F.md` y `progress.json`.
- Mensaje del commit: título y cuerpo idénticos a los del plan (`diff` vacío), más su `Co-Authored-By`.
- Cambios exactos: las dos líneas de `reservation.py`, el `pattern` y la frase del docstring de `search`, y los dos textos de E2
  (O1), todos como los escribe el plan. En `app/api/routers/user.py` no cambia ningún código.
- Tests: están los 16 casos del plan (6, 4, 4 y 2); el archivo, ejecutado aparte: `16 passed`. Cada 422 compara el código y
  `raw_field`; los de `offset` máximo comprueban antes que la primera página trae una fila. Ningún test existente cambia.
- AGENTS §3 y §5: la regla vive en los DTO de parámetros; sin excepciones, rutas ni variables nuevas; usuarios y tokens salen de
  las fábricas; ninguna aserción sobre texto humano en español.
- Compuerta re-ejecutada por el auditor (exit 0): 1713 passed (línea base 1600); cobertura 99.48% (línea base 99.39%); ruff format
  129 archivos; ruff check 0; mypy 0 en 124; import-linter 4 kept, 0 broken; docs coherente. Igual a lo que pegó el ejecutor.
  `ruff check` y `mypy` sobre los cuatro archivos, sin errores.

"Verificación final" del plan, ejecutada por el auditor sobre `e3d485b`; los 14 comandos dan lo esperado:

| # | Salida |
|---|---|
| 1 | vacía |
| 2 | `app/models/user.py`, `app/repositories/user_repository.py` |
| 3 | una línea, `app/repositories/user_repository.py:135` |
| 4 | `2` |
| 5 | `2` |
| 6 | `alembic/versions/b97e2c5a1d40_users_search_text.py` |
| 7 | vacía |
| 8 | el archivo de ADR-0039; ningún `<fecha>` |
| 9 | `README.md:2`, `README.es.md:2`; ninguna frase vieja |
| 10 | exit 0, 99.48% |
| 11 | dos líneas: `app/schemas/reservation.py:167` (`cedula`) y `app/schemas/user.py:241` (`search`) |
| 12 | una línea, `app/schemas/reservation.py:103` |
| 13 | `2	2	app/schemas/reservation.py` |
| 14 | `2`; ninguna frase vieja |

- **No comprobado:** estas peticiones contra PostgreSQL con el código nuevo (la suite corre en SQLite), y el RED (`10 failed, 6
  passed`), que lo afirma el handoff; no se repitió, porque E3 no pide copias.
- Para el cierre (sesión Mentor), sigue en pie la lista del bloque de la fase E: ninguno de esos documentos es de esta fase.
