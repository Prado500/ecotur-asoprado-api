# Gaps — BE-27

## Auditoría Fase A — 2026-12-21
**Veredicto Fase A: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Evidencia de cada comprobación:

- Árbol: `git status --short` vacío antes de escribir este archivo; HEAD `b35419b` (progress) sobre `e886ccd` (fase A),
  cuyo padre es `09c85cb` (la aprobación con E2).
- `progress.json`: JSON válido; `Fase_A` `completed` con `commit` `e886ccd`, que `git show --stat` confirma (2 archivos,
  138+/1-); `current_target` `Fase_B`; `last_handoff` presente; `edit_rules` y las otras cinco fases, sin cambios
  desde `09c85cb`.
- Mensaje de commit: idéntico al bloque "Commit" de la fase A (extraído de `plan.md`, comparado con
  `git log -1 --format=%B e886ccd`).
- Archivos: `e886ccd` toca solo ADR-0034 (3+/1-) y ADR-0035 (nuevo, 135 líneas), los dos de la fase; `b35419b`, solo
  `handoff-A.md` y `progress.json`.
- Cambios exactos: el Anexo A extraído de `plan.md` (155 líneas), con `<fecha>` cambiada por `21 dic 2026` (E2, punto 1),
  y el diff de `e886ccd` solo difieren en las dos líneas `index` (los hashes de los blobs, que cambian con la fecha).
  El commit no lleva `\r`.
- RED/GREEN: el Anexo trae `<fecha>` en 2 líneas, una por archivo; `git grep -n "<fecha>" e886ccd -- docs/adr` sale vacío.
  El RED no se volvió a ejecutar: se deduce del Anexo.
- Criterio de aceptación: de ADR-0034 solo cambia su línea de estado (1 línea por 3); compuerta en 0 con 1413 tests.
- Contenido de ADR-0035 contra el repositorio: las cuatro frases que cita de ADR-0034 están en sus puntos 1, 2 y 7; el
  mínimo de 40 000 está en `app/schemas/service.py:82` y `:245`; que un aprobado con otro monto queda por devolver y que
  un intento con resultado no cambia, en `PaymentService._settle` (`app/services/payment_service.py`). El punto 7 (el
  orden de la lista) se recalculó con un script propio sobre la cadena firmada del ejemplo, no con el adaptador, que
  todavía no existe: el id cambia solo en dos de los seis órdenes, el monto que resulta tiene cinco cifras como mucho,
  y el estado no cambia en ninguno.
- Compuerta re-ejecutada (`./venv/Scripts/python.exe scripts/check.py`, exit 0): `117 files already formatted`,
  `All checks passed!`, `Success: no issues found in 112 source files`, `Contracts: 4 kept, 0 broken.`,
  `Documentación coherente`, `1413 passed, 61 warnings`, `99.25%`. Igual a la línea base de `verificacion.md`
  (1413 passed · 99,25 % · ruff 0 en 117 · mypy 0 en 112 · 4 kept) y a lo pegado en `handoff-A.md`.
- Tests: la fase no exige tests de código (documental); ningún `.py` tocado.
- No comprobado: lo que ADR-0035 dice de la documentación de Wompi se contrastó solo con `verificacion.md` y su adenda;
  no se abrió ninguna página.
- No es la última fase: la "Verificación final" no aplica todavía.
