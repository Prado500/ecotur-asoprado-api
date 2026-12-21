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

## Auditoría Fase B — 2026-12-21
**Veredicto Fase B: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Evidencia de cada comprobación:

- Árbol: `git status --short` vacío antes de escribir este bloque; HEAD `75895dc` (progress) sobre `0726f43` (fase B),
  cuyo padre es `5654b14` (la auditoría de la fase A).
- `progress.json`: JSON válido; `Fase_B` `completed` con `commit` `0726f43`, que `git show --stat` confirma (3 archivos,
  36+/10-); `current_target` `Fase_C`; `last_handoff` presente; frente a `5654b14` solo cambian esos campos:
  `edit_rules` y las otras cinco fases siguen igual.
- Mensaje de commit: idéntico al bloque "Commit" de la fase B (extraído de `plan.md`, comparado con
  `git log -1 --format=%B 0726f43`).
- Archivos: `0726f43` toca solo los tres de la fase; `75895dc`, solo `handoff-B.md` y `progress.json`. El adaptador
  falso, sus tests y el router no cambian.
- Cambios exactos: el Anexo B extraído de `plan.md` y `git diff 0726f43^ 0726f43` son iguales byte a byte (5618
  caracteres, incluidas las líneas `index`). El commit no lleva `\r`.
- RED, reproducido en una copia `git archive` de `0726f43` con los dos archivos de `app/` de su padre (`import app`
  resuelve a la copia): `1 failed, 24 passed`, con `AttributeError: 'NoneType' object has no attribute 'status'` en
  `_settle` (`app/services/payment_service.py:229` de ese estado). Es el que el plan dedujo.
- GREEN: `test_a_signed_notice_that_is_not_about_a_payment_changes_nothing` pasa; con el resto de su archivo y
  `tests/test_fake_payment_gateway.py`, 52 passed. Comprueba el argumento que recibe el puerto, el estado releído del
  intento y de la reserva, y que no hay filas de auditoría.
- Criterio de aceptación: 1414 tests, uno más que la línea base, y mypy acepta el adaptador falso sin tocarlo.
- `AGENTS.md`: el doble lleva `create_autospec(PaymentGateway, instance=True)`; el servicio no importa FastAPI ni un
  adaptador; ninguna excepción de dominio, ruta ni variable nueva; docstrings al día en los dos métodos que cambian. Que
  el docstring del webhook (`app/api/routers/payment.py`) todavía no nombre este aviso es de la fase F, según el plan.
- Compuerta re-ejecutada (`./venv/Scripts/python.exe scripts/check.py`, exit 0): `117 files already formatted`,
  `All checks passed!`, `Success: no issues found in 112 source files`, `Contracts: 4 kept, 0 broken.`,
  `Documentación coherente`, `1414 passed, 61 warnings`, `99.26%`. Línea base de `verificacion.md`: 1413 passed ·
  99,25 % · ruff 0 en 117 · mypy 0 en 112 · 4 kept. Igual a lo pegado en `handoff-B.md`. `ruff check`,
  `ruff format --check` y `mypy` sobre los tres archivos de la fase: sin errores.
- No comprobado: el 200 del webhook ante un aviso así, por HTTP. Ningún adaptador devuelve `None` todavía, y el test de
  esa ruta es de la fase E; aquí se leyó en el router, que responde 200 si `handle_event` no lanza.
- No es la última fase: la "Verificación final" no aplica todavía.
