# Gaps — BE-75

## Auditoría Fase A — 2026-12-28
**Veredicto Fase A: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos.

Qué se comprobó, sobre `d1118fc` con el árbol limpio:

- `progress.json`: `Fase_A` `completed` con `commit` `cfd3e04`, que `git show` confirma; `current_target` `Fase_B`; `last_handoff` presente;
  `edit_rules` y las otras dos fases, sin cambios. `plan.md` no cambia desde `e021b80`, el de la aprobación.
- Archivos: solo los tres de la fase; el registro (`d1118fc`) toca solo `handoff-A.md` y `progress.json`.
- Mensaje del commit: título y cuerpo idénticos a los del plan, comparados con `diff`, más su `Co-Authored-By`.
- "Cambios exactos": los ocho campos de `PackageReservations`; la firma de `count_by_package`; la unión externa con `_created_within` en su
  condición; `_in_status` en las cuatro cuentas; la agrupación y el orden por `TouristService.id`; el cero, en Python; y `base_price` en
  `persist_package`, con 50 000 por defecto. `count_by_status` no cambia, y nadie llama todavía a `count_by_package`.
- Tests: están todos los casos del plan, y el del paquete inactivo y el de la papelera cumple E1, punto 4 (cada uno con una `confirmed` y una
  `pending` vencida, y afirma sus cuatro cuentas y su valor). Son ocho nuevos y pasan. Del archivo solo cambió, además, una importación.
- Los tests detectan los errores que deben: en una copia aparte del repositorio, el auditor cambió la consulta de 13 maneras (el período en el
  `WHERE` o ausente, unión interna, precio de hoy, suma de todos los estados, `pending` y `expired` por la columna, sin papelera, sin
  inactivos, sin orden, orden descendente o por nombre, cero sin decimales). Cada una hizo caer al menos un test.
- El RED previo consta solo en el handoff: los tests y el código van en el mismo commit, y el historial no lo puede mostrar.
- "Verificación final": corresponde a la fase C y no se corrió completa. De lo que ya aplica: una línea de `func.sum` y una de `.group_by(`,
  las dos en `reservation_repository.py`; `counts?_by_status`, 4; `ReservationStatus.pending` fuera del repositorio, 2.
- Compuerta re-ejecutada por el auditor (exit 0): 1879 passed (línea base 1871); cobertura 99.53% (línea base 99.53%); ruff format
  138 archivos; ruff check 0; mypy 0 en 133; import-linter 4 kept, 0 broken; docs coherente. Igual a lo que pegó el ejecutor.
- Sin comprobar aquí, y previsto por el plan para la ronda después de B: la consulta contra un PostgreSQL real.

## Auditoría Fase B — 2026-12-28
**Veredicto Fase B: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos.

Qué se comprobó, sobre `4fc6b0b` con el árbol limpio:

- `progress.json`: `Fase_B` `completed` con `commit` `333537f`, que `git show` confirma; `current_target` `Fase_C`; `last_handoff` presente;
  `edit_rules`, `Fase_A` y `Fase_C`, sin cambios. `plan.md` no cambia desde `e021b80`, el de la aprobación.
- Archivos: solo los cinco de la fase; el registro (`4fc6b0b`) toca solo `handoff-B.md` y `progress.json`. De los tests que ya existían solo
  cambia el inventario, con una línea.
- Mensaje del commit: título y cuerpo idénticos a los del plan (el cuerpo, comparado con `diff`), más su `Co-Authored-By`.
- "Cambios exactos": los tres `NamedTuple`, `_figures` y `metrics_by_package` (un solo `utc_now()`, una consulta, totales sobre sus filas);
  los tres DTO, con los campos del ejemplo; el docstring de `CreationPeriod`; la ruta con guard de admin, después de `/por-estado` y antes de
  `/{reservation_id}`, y el comentario de esa última. Ninguna excepción de dominio nueva.
- Tests: están todos los casos del plan y pasan. Los dos que el plan no lista (el OpenAPI, y el paquete en la papelera con `is_available`
  en `true`) están dentro de la fase.
- El RED, repetido por el auditor en una copia aparte, con los tests de la fase y el `app/` de `fac2933`: 21 fallan y 100 pasan. Fallan 20 de
  los 21 casos del archivo nuevo y el inventario; el que pasa es la guarda de los tres listados. El handoff dice 20 porque uno se
  escribió después.
- Los tests detectan los errores que deben: en otra copia, el auditor cambió el código de 15 maneras (redondeo a la mitad par o hacia abajo,
  tres decimales, tasa 0 en vez de `null`, tasa promediada, activos sin mirar la papelera, sin mirar `is_available` o todos, cada extremo del
  período ignorado, cero sin decimales, iniciadas sin las vencidas, una cuenta del total cambiada por otra, la ruta sin guard y el precio
  de la fila cambiado). Cada una hizo caer al menos un test.
- "Verificación final": corresponde a la fase C. Los comandos 1 a 6 ya dan lo que el plan dice, incluida la cuenta de `ServiceListResponse`
  (0), que el handoff declaró sin correr. El 7 y el 8 esperan los documentos de C (el 8 da hoy 8 archivos de 11).
- Compuerta re-ejecutada por el auditor (exit 0): 1903 passed (línea base 1871); cobertura 99.54% (línea base 99.53%); ruff format
  139 archivos; ruff check 0; mypy 0 en 134; import-linter 4 kept, 0 broken; docs coherente. Igual a lo que pegó el ejecutor. `ruff check` y
  `mypy` sobre los cinco archivos: 0.
- Pendiente, y no es un hallazgo: la ronda de David contra PostgreSQL, que es parte del criterio de aceptación y va después de esta
  auditoría. Hasta que `ronda-postgres.md` esté en el repositorio no empieza la fase C.

## Auditoría Fase C — 2026-12-28
**Veredicto Fase C: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos.

Qué se comprobó, sobre `29f7a18` con el árbol limpio:

- `progress.json`: `Fase_C` `completed` con `commit` `d005560`, que `git show` confirma; `current_target` en `null`, porque es la última;
  `last_handoff` presente; `edit_rules`, `Fase_A` y `Fase_B`, sin cambios. `plan.md` no cambia desde `e021b80`, el de la aprobación.
- Condición de arranque: `ronda-postgres.md` entró en `b7c9440`, antes del commit de la fase. Dice 75 comprobaciones, todas pasan, sobre
  `a320dea`; desde ese commit no cambia nada en `app/` ni en `tests/`. El auditor leyó la constancia y no repitió la ronda.
- Archivos: solo los tres de la fase; el registro (`29f7a18`) toca solo `handoff-C.md` y `progress.json`.
- Mensaje del commit: título y cuerpo idénticos a los del plan, comparados con un programa, más su `Co-Authored-By`.
- Textos: ADR-0043 es idéntico al del plan con `28 dic 2026` en `{fecha}` (E1, punto 5). Las dos líneas de los README son idénticas a las del
  plan, aparecen una vez y van justo después de la de `por-estado`, que no cambia.
- Lo que ADR-0043 afirma, leído contra el código: el período en la unión, el valor de `total_amount` sin leer pagos, la fórmula de la tasa en
  `_figures`, los totales sumados sobre las filas, los activos, el orden por `id` y el guard de admin coinciden. La cita de ADR-0031, punto 7,
  es literal, y los siete ADR que nombra existen.
- "Verificación final", entera: 1) 1 y 1, en `reservation_repository.py` (`:681`, `:691`); 2) 2, en `reservation_service.py` (`:4`, `:111`);
  3) 2, `/por-paquete` (`:268`) antes de `/{reservation_id}` (`:310`); 4) 4; 0; 2; 4 en 2 archivos; 2; 3; 5) sin salida; 6) sin salida;
  7) 1 y 1; el archivo; 0; 8) 11; 9) la compuerta, abajo.
- Compuerta re-ejecutada por el auditor: 1903 passed (línea base 1871); cobertura 99.54% (línea base 99.53%); ruff format 139 archivos;
  ruff check 0; mypy 0 en 134; import-linter 4 kept, 0 broken; docs coherente. Igual a lo que pegó el ejecutor.
- Pendiente, y no es un hallazgo: el texto de `AGENTS.md` §3 (plan, "Residuales", punto 1), que coloca la sesión Mentor; y que David lea
  ADR-0043 entero en el diff, porque E1, punto 2, dice que no consta que lo leyera.
