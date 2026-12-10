# Handoff — BE-73 · Fase B (el paquete conoce sus franjas, sin cambio de contrato)

- **Commit de la fase:** `baa0f7f` `feat(services): relate a package to its availability windows` (mensaje exacto del
  plan).
- **Rama:** `item/be-73`. HEAD de partida: `9c0e4bf` (auditoría de la fase A, PASS). Árbol limpio al empezar.
- **Línea base vigente:** `git fetch origin` correcto (refrescado); `git rev-parse --short origin/develop` → `b481654`;
  `git rev-parse --short $(git merge-base HEAD origin/develop)` → `b481654`; `Base develop` de `verificacion.md`
  (línea 125, la única registrada) → `b481654`. Coinciden.
- **Antes de empezar:** el paso P0 de David está en `docs/bitacora/2026-12-07.md` (sección de las 17:11, "las cuatro
  salidas coinciden"), como dice E0.3.

## Archivos tocados (los 4 del plan)

- `app/models/service.py`: relación `availability_windows` (`cascade="all, delete-orphan"`,
  `order_by=lambda: ServiceAvailabilityWindow.start_date`, sin `back_populates`); docstrings de `TouristService` y de
  `ServiceAvailabilityWindow`.
- `app/repositories/service_repository.py`: `selectinload(TouristService.availability_windows)` en `create_service`,
  `get_all_active_services`, `get_inactive_services`, `get_deleted_services`, `get_service_by_id` y `save_service`;
  docstrings.
- `tests/test_service_repository.py`: 9 tests nuevos al final, docstring del módulo e imports.
- `tests/test_service_availability_schema.py`: solo el docstring de
  `test_single_dates_and_overlapping_windows_are_stored`.

## Cómo se aplicó

El bloque del Anexo B (`plan.md`, líneas 1082–1440, sin `~~~~diff` ni `~~~~`) se copió a un archivo fuera del repo
(scratchpad, `be73-B.diff`). `git apply --check` de las dos mitades pasó. Después:

1. RED: `git apply --include="tests/*" be73-B.diff` → `pytest -q`:
   ```
   9 failed, 912 passed, 30 warnings in 37.63s
   ```
   Los 9 son los tests nuevos de `tests/test_service_repository.py`. Motivos: 7 ×
   `AttributeError: 'TouristService' object has no attribute 'availability_windows'`; los dos que leen filas con
   `select` fallan por aserción (la lista asignada a un atributo que el mapeo no conoce no se inserta ni reemplaza).
2. GREEN: `git apply --exclude="tests/*" be73-B.diff`.
3. Comprobación de que el árbol es el Anexo y nada más: `git apply --check -R be73-B.diff` → correcto.

## Diff del commit (`git show --stat baa0f7f`)

```
 app/models/service.py                     |  28 +++---
 app/repositories/service_repository.py    |  43 +++++---
 tests/test_service_availability_schema.py |   6 +-
 tests/test_service_repository.py          | 156 +++++++++++++++++++++++++++++-
 4 files changed, 205 insertions(+), 28 deletions(-)
```

## Compuerta

Antes de tocar nada (`./venv/Scripts/python.exe scripts/check.py`, exit 0): `79 files already formatted` ·
`All checks passed!` · `Success: no issues found in 74 source files` · `Contracts: 4 kept, 0 broken.` ·
`TOTAL 1154 10 160 6 98.78%` · `912 passed, 30 warnings in 37.50s`. Igual que la verificación y que el handoff de A.

Después del GREEN (`./venv/Scripts/python.exe scripts/check.py`, exit 0, una sola corrida; ningún `DLL load failed`,
E0.2 no aplicó):

```
79 files already formatted
All checks passed!
Success: no issues found in 74 source files
Contracts: 4 kept, 0 broken.
TOTAL                                       1155     10    160      6  98.78%
921 passed, 30 warnings in 38.45s
=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```

Criterio de aceptación del plan: `921 passed` (sí), ≥ 98,78 % (98,78 %), mypy 74 (sí), exit 0 (sí). Ratchet: cobertura
igual, 4 kept igual, ruff 0 y mypy 0 como en la base.

Sobre los archivos tocados: `python -m ruff check` → `All checks passed!`; `python -m ruff format --check` →
`4 files already formatted`; `python -m mypy` → `Success: no issues found in 4 source files`.

## Mutantes MB1–MB8 (todos muertos, con las cifras del plan)

Script en el scratchpad: muta un archivo, corre `pytest -q tests/test_service_repository.py
tests/test_service_availability_schema.py` y restaura los bytes originales (el `git apply --check -R` de arriba se
corrió después de los mutantes).

```
MB1 create_service | 1 failed, 27 passed | ['test_create_service_returns_an_untouched_list_loaded_and_empty']
MB7 get_all_active_services | 1 failed, 27 passed | ['test_get_all_active_services_loads_their_windows']
MB8 get_inactive_services | 1 failed, 27 passed | ['test_get_inactive_services_loads_their_windows']
MB2 get_deleted_services | 1 failed, 27 passed | ['test_get_deleted_services_loads_their_windows']
MB3 get_service_by_id | 3 failed, 25 passed | ['test_get_service_by_id_loads_the_windows_by_their_first_day', 'test_get_service_by_id_loads_only_the_windows_of_that_package', 'test_save_service_replaces_the_windows_and_deletes_the_rows_that_left']
MB4 save_service | 1 failed, 27 passed | ['test_save_service_returns_the_row_with_its_windows_loaded']
MB5 no delete-orphan | 1 failed, 27 passed | ['test_save_service_replaces_the_windows_and_deletes_the_rows_that_left']
MB6 no order_by | 2 failed, 26 passed | ['test_get_service_by_id_loads_the_windows_by_their_first_day', 'test_get_all_active_services_loads_their_windows']
```

Diferencia de método con el plan: el plan corrió cada mutante con `pytest -q` completo; aquí solo los dos archivos de
la fase. Los conteos de fallos y los tests que matan coinciden con la tabla del Análisis, punto 8.

## test-sanitizer (checklist)

Tests contra repositorio y sesión reales, sin dobles; paquetes con las fábricas del módulo (`_package`, `_persist`);
ninguna aserción sobre texto en español; cada test afirma estructura y estado (filas leídas con `select` en los dos de
escritura). Caminos felices 3, bordes 6. Nada que reescribir.

## Residuales y pendientes

- **Paso P1 de David (después de este commit, antes de C):** `venv\Scripts\python.exe -m alembic heads` →
  `b19c3f5a7b32 (head)` y `venv\Scripts\python.exe -m alembic check` → `No new upgrade operations detected.` No lo
  corrí: es un paso de David contra su PostgreSQL (lee la configuración de `.env`). El cuerpo del commit afirma que
  `alembic check` no encuentra nada; lo confirma P1.
- Ningún archivo fuera de los cuatro de la fase. Ningún hallazgo nuevo.

## Dudas

Ninguna.
