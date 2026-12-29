# Gaps — BE-96

## Auditoría Fase A — 2026-12-29
**Veredicto Fase A: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos.

Qué se comprobó, sobre `2c7bb0a` con el árbol limpio:

- `progress.json`: `Fase_A` `completed` con `commit` `431fc96`, que `git show` confirma; `current_target` `Fase_B`; `last_handoff` presente;
  `edit_rules` y las otras cinco fases, sin cambios. `plan.md` no cambia desde `831979b`, el de la aprobación con E1.
- Archivos: solo los cinco de la fase; el registro (`2c7bb0a`) toca solo `handoff-A.md` y `progress.json`.
- Mensaje del commit: título y cuerpo idénticos a los del plan, comparados con un programa, más su `Co-Authored-By`.
- "Cambios exactos": las tres columnas NOT NULL, la clave primaria de dos, la clave foránea `ON DELETE RESTRICT`, sin `id`, sin más índices,
  sin valor por defecto y sin relación en `TouristService`; el modelo, exportado en `__all__`. La migración es hija de `b98d4f1a7c63`, crea la
  tabla vacía, su `downgrade` borra solo la tabla, y la primera línea de su docstring es la del plan. Compilados para PostgreSQL, el modelo y
  la migración definen la misma tabla. Nadie la escribe ni la lee todavía.
- Tests: están todos los casos del plan, nueve de la migración y uno del esquema congelado, y pasan. El fixture guarda dos paquetes donde el
  plan dice uno: hace falta para probar "otro paquete", y para que en el borrado solo las vistas puedan rechazarlo.
- Los tests detectan los errores que deben: en una copia aparte del repositorio, el auditor cambió la migración de tres maneras. `CASCADE` en
  lugar de `RESTRICT`: 2 failed; la clave solo en `service_id`: 3 failed; sin clave foránea: 3 failed.
- El RED previo consta solo en el handoff: los tests y el código van en el mismo commit, y el historial no lo puede mostrar.
- Criterio de aceptación: una sola cabeza, `b96e4a2d7c15` (`ScriptDirectory.get_heads()`).
- "Verificación final": corresponde a la fase F y no se corrió completa. De lo que ya aplica, el comando 1: 8 tablas y el archivo
  `b96e4a2d7c15`.
- Compuerta re-ejecutada por el auditor (exit 0): 1913 passed (línea base 1903); cobertura 99.54% (línea base 99.54%); ruff format
  140 archivos; ruff check 0; mypy 0 en 135; import-linter 4 kept, 0 broken; docs coherente. Igual a lo que pegó el ejecutor. `ruff check` y
  `mypy` sobre los cinco archivos: 0.
- Sin comprobar aquí, y previsto por el plan para la ronda después de E: la migración y `alembic check` contra un PostgreSQL real.

## Auditoría Fase B — 2026-12-29
**Veredicto Fase B: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos.

Qué se comprobó, sobre `5567fe5` con el árbol limpio:

- `progress.json`: `Fase_B` `completed` con `commit` `51711f9`, que `git show` confirma; `current_target` `Fase_C`; `last_handoff` presente;
  `edit_rules` y las otras cinco fases, sin cambios. `plan.md` no cambia desde `831979b`.
- Archivos: solo los cuatro de la fase; el registro (`5567fe5`) toca solo `handoff-B.md` y `progress.json`.
- Mensaje del commit: título y cuerpo idénticos a los del plan, comparados con un programa, más su `Co-Authored-By`.
- "Cambios exactos": `PackageNotActiveError` con la forma de `PackageNotBookableError`; `add_view`, una sola orden `INSERT … ON CONFLICT` sin
  `commit()`, y su docstring dice que confirma quien la llama; `PackageViewService` con un solo método, sus dos rechazos, sus dos `detail`, el
  día de `colombia_today()` y el cierre con `UnitOfWork`.
- Tests: están todos los casos del plan, y uno más (`add_view` no confirma); once tests, doce casos, y pasan.
- Los tests detectan los errores que deben: en una copia aparte del repositorio, el auditor puso ocho errores, uno por uno, y con todos falla
  algún test. El choque guarda 1: 4 failed; suma sobre el valor enviado y no sobre el guardado: 2; lee antes y suma en Python: 1; el
  repositorio confirma: 1; el servicio no confirma: 1; el inactivo cuenta: 1; se lee la papelera: 2; el día en UTC: 1.
- El RED previo consta solo en el handoff: los tests y el código van en el mismo commit, y el historial no lo puede mostrar.
- Criterio de aceptación: ningún constructor existente cambia (`TouristServicesService(` 1 línea y `ReservationService(` 3, como antes).
- `PackageNotActiveError` no está en `_DOMAIN_ERROR_STATUS`, y no es un hallazgo: el plan aprobado lo pone en la fase C, del mismo PR, y
  ninguna ruta llama hoy al servicio. **La auditoría de C debe comprobarlo.**
- "Verificación final": corresponde a la fase F y no se corrió completa. De lo que ya aplica: comando 3, 1 línea, en
  `service_repository.py`; comando 5, solo sus dos últimas cuentas, 1 y 3; comandos 6 y 7, sin salida.
- Compuerta re-ejecutada por el auditor (exit 0): 1925 passed (línea base 1903); cobertura 99.54% (línea base 99.54%); ruff format
  142 archivos; ruff check 0; mypy 0 en 137; import-linter 4 kept, 0 broken; docs coherente. Igual a lo que pegó el ejecutor. `ruff check` y
  `mypy` sobre los cuatro archivos: 0.
- Sin comprobar aquí, y previsto por el plan para la ronda después de E: la orden contra un PostgreSQL real y los avisos simultáneos.

## Auditoría Fase C — 2026-12-29
**Veredicto Fase C: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos.

Qué se comprobó, sobre `bf876f5` con el árbol limpio:

- `progress.json`: `Fase_C` `completed` con `commit` `f817224`, que `git show` confirma; `current_target` `Fase_D`; `last_handoff` presente;
  `edit_rules` y las otras cinco fases, sin cambios. `plan.md` no cambia desde `831979b`.
- Archivos: solo los cinco de la fase; el registro (`bf876f5`) toca solo `handoff-C.md` y `progress.json`.
- Mensaje del commit: título y cuerpo idénticos a los del plan, comparados con un programa, más su `Co-Authored-By`.
- "Cambios exactos": `PackageNotActiveError` en `_DOMAIN_ERROR_STATUS` con 409, junto a las que dependen del estado: queda resuelto lo que la
  auditoría de B dejó para esta. `get_package_view_service`, sobre la sesión de la petición. La ruta, en `public_router` junto al
  calendario, con 204, sin cuerpo y sin leer el token; el id, de 1 a 2**31 - 1, como `_DetailId`; el docstring dice las dos cosas que pide el
  plan. El inventario, en sus dos tablas, y el comentario de la segunda nombra el parámetro de ruta.
- Tests: están todos los casos del plan; ocho tests, trece casos, y pasan.
- Los tests detectan los errores que deben: en una copia aparte del repositorio, el auditor puso diez errores, uno por uno, y con todos falla
  algún test de `tests/test_package_views.py` o `tests/test_route_guards.py`. El 409 sin registrar: 1 failed; registrado como 400: 1; el id sin
  tope superior: 1; con el tope uno más abajo: 1; sin tope inferior: 1; la ruta en `admin_router`: 13; responde 200: 7; no llama al
  servicio: 9; el servicio no confirma: 6; la ruta pide un cuerpo: 13. Sin errores puestos, 114 passed.
- El RED previo consta solo en el handoff: los tests y el código van en el mismo commit, y el historial no lo puede mostrar.
- Criterio de aceptación: `tests/test_domain_error_handler.py` no cambia desde `6fb3ae7`.
- "Verificación final": corresponde a la fase F y no se corrió completa. De lo que ya aplica: comando 2, 7 rutas, dos de ellas
  `public_router`; comando 3, 1 línea; comando 5, cuatro de sus siete cuentas (los campos de vistas en el catálogo, 0; el límite de
  peticiones, 0; los dos constructores, 1 y 3); comandos 6 y 7, sin salida.
- Compuerta re-ejecutada por el auditor (exit 0): 1939 passed (línea base 1903); cobertura 99.54% (línea base 99.54%); ruff format
  143 archivos; ruff check 0; mypy 0 en 138; import-linter 4 kept, 0 broken; docs coherente. Igual a lo que pegó el ejecutor. `ruff check` y
  `mypy` sobre los cinco archivos: 0.
- Sin comprobar aquí, y previsto por el plan para la ronda después de E: la ruta contra un PostgreSQL real y los avisos simultáneos.

## Auditoría Fase D — 2026-12-29
**Veredicto Fase D: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos.

Qué se comprobó, sobre `f500cff` con el árbol limpio:

- `progress.json`: `Fase_D` `completed` con `commit` `2334cd6`, que `git show` confirma; `current_target` `Fase_E`; `last_handoff` presente;
  `edit_rules` y las otras cinco fases, sin cambios. `plan.md` no cambia desde `831979b`.
- Archivos: solo los cuatro de la fase; el registro (`f500cff`) toca solo `handoff-D.md` y `progress.json`.
- Mensaje del commit: título y cuerpo idénticos a los del plan, comparados con un programa, más su `Co-Authored-By`.
- "Cambios exactos": `PackageReservations.views`, `int`, fuera de `counts`, y su docstring lo dice; `count_by_package` recibe `viewed_from` y
  `viewed_to`, incluidos, y suma las vistas en una subconsulta correlacionada, 0 sin filas; `metrics_by_package` le pasa `created_from` y
  `created_to` sin convertir; `persist_views`, en `tests/conftest.py`. Compilada para PostgreSQL, es una sola sentencia, con la forma que
  midió E1: la subconsulta va en el `SELECT` y el `GROUP BY` sigue siendo solo el `id` del paquete.
- Tests: están todos los casos del plan; cinco tests nuevos, once casos, y pasan. El caso de la fila entera gana `views=0`; el de la sentencia
  única gana una aserción; ninguna se quitó.
- Los tests del repositorio detectan los errores que deben: en una copia aparte, el auditor puso siete errores en la consulta, uno por uno, y
  con todos falla algún test. El primer día excluido: 3 failed; el último: 3; sin período: 6; sin `coalesce`: 5; sin correlacionar: 2; cuenta
  filas en vez de sumar vistas: 9; un segundo `JOIN` directo, sin corte por día: 7.
- **Lo que el servicio le pasa al repositorio no lo vigila ningún test todavía:** con los dos extremos intercambiados, y también sin pasar
  ninguno, 68 passed. Leído en el código, está bien. No es un hallazgo: el plan pide los tests de D en el repositorio y pone en E los del
  período por la ruta. **La auditoría de E debe repetir esos dos errores y ver que falla algún test.**
- El RED previo consta solo en el handoff: los tests y el código van en el mismo commit, y el historial no lo puede mostrar.
- Criterio de aceptación: ninguna respuesta cambia. El OpenAPI de `afc0c44` y el de `2334cd6` son idénticos, y `tests/test_package_metrics.py`
  no cambia y pasa.
- "Verificación final": corresponde a la fase F y no se corrió completa. De lo que ya aplica: comando 1, solo su primera cuenta, 8 tablas;
  comando 3, 1 línea; comando 4, 2 y 1, en `reservation_repository.py`; comando 5, entero, como dice el plan; comandos 6 y 7, sin salida.
- Compuerta re-ejecutada por el auditor (exit 0): 1950 passed (línea base 1903); cobertura 99.54% (línea base 99.54%); ruff format
  143 archivos; ruff check 0; mypy 0 en 138; import-linter 4 kept, 0 broken; docs coherente. Igual a lo que pegó el ejecutor. `ruff check` y
  `mypy` sobre los cuatro archivos: 0.
- Sin comprobar aquí, y previsto por el plan para la ronda después de E: la consulta contra un PostgreSQL real, con las tablas reales.

## Auditoría Fase E — 2026-12-29
**Veredicto Fase E: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. **Sigue la parada de David:** la ronda contra su PostgreSQL es el último punto del criterio de aceptación de esta fase, el plan
la pone después de esta auditoría, y no se ha hecho: `ronda-postgres.md` no existe. F no empieza sin ese archivo en el repositorio.

Qué se comprobó, sobre `77a8b98` con el árbol limpio:

- `progress.json`: `Fase_E` `completed` con `commit` `45fbc16`, que `git show` confirma; `current_target` `Fase_F`; `last_handoff` presente y
  nombra la parada; `edit_rules` y las otras cinco fases, sin cambios. `plan.md` no cambia desde `831979b`.
- Archivos: solo los cuatro de la fase; el registro (`77a8b98`) toca solo `handoff-E.md` y `progress.json`.
- Mensaje del commit: título y cuerpo idénticos a los del plan, comparados con un programa, más su `Co-Authored-By`.
- "Cambios exactos": `PlatformMetrics.total_views`, la suma de `views` de las filas; `_figures` no cambia; `views` y `total_views`, enteros
  obligatorios, en el lugar del ejemplo, y los pone el router; los tres docstrings dicen que el período corta también las vistas, por su día.
- Tests: están todos los casos del plan; dos tests nuevos, cuatro casos, y pasan. Las claves y los valores de `reservations` y de `totals`
  que ya se afirmaban siguen iguales, y ninguna aserción se quitó.
- El RED se reprodujo: con los tests de esta fase sobre el código de `c13bb06`, en una copia aparte, 11 failed, 14 passed, lo que dice el
  handoff.
- **Queda resuelto lo que la auditoría de D dejó para esta:** en una copia aparte, con los dos extremos intercambiados, 4 failed; sin pasar
  ninguno, 6 failed. Otros nueve errores, uno por uno, y con todos falla algún test de `tests/test_package_metrics.py`: solo el primer
  extremo, 3; solo el último, 4; el total cuenta filas, 9; el total sin los retirados, 5; cada fila muestra el total, 8; el total muestra los
  paquetes activos, 9; `views` opcional, 1; `total_views` opcional, 1; `views` admite `null`, 1. Sin errores puestos, 25 passed.
- Contrato: entre el OpenAPI de `c13bb06` y el de esta fase solo cambian los dos campos nuevos y las descripciones de esa ruta y de sus dos
  DTO. `por-estado` no cambia, y `tests/test_reservation_counts.py`, tampoco.
- "Verificación final": corresponde a la fase F y no se corrió completa. De lo que ya aplica, los comandos 1 a 7 dan lo que dice el plan.
- Compuerta re-ejecutada por el auditor (exit 0): 1954 passed (línea base 1903); cobertura 99.54% (línea base 99.54%); ruff format
  143 archivos; ruff check 0; mypy 0 en 138; import-linter 4 kept, 0 broken; docs coherente. Igual a lo que pegó el ejecutor. `ruff check` y
  `mypy` sobre los cuatro archivos: 0.
- Sin comprobar aquí, porque es de la ronda: la migración, los avisos simultáneos y las vistas por período contra un PostgreSQL real.
