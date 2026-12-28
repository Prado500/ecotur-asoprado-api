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
