# Handoff — BE-73 · Fase E (`PUT /servicios/{id}` reemplaza la lista de franjas y `activar` rechaza un paquete mal formado; cambio de contrato)

- **Commit de la fase:** `79c4a29` `feat(services)!: replace the availability windows of a package on update`
  (mensaje exacto del plan, con su `BREAKING CHANGE`).
- **Rama:** `item/be-73`. HEAD de partida: `58e6532` (auditoría PASS de la fase D). Árbol limpio al empezar.
- **Línea base vigente:** `git fetch origin` correcto (refrescado); `git rev-parse --short origin/develop` → `b481654`;
  `git rev-parse --short $(git merge-base HEAD origin/develop)` → `b481654`; `Base develop` de `verificacion.md`
  (líneas 26 y 125, el mismo valor) → `b481654`. Coinciden.

## Archivos tocados (los 5 del plan)

- `app/schemas/service.py`: `ServiceUpdate` gana `availability_mode` y `availability_windows` (los dos con
  `NoExplicitNull`, ADR-0020; la lista con `max_length=MAX_AVAILABILITY_WINDOWS`) y el validador `sort_windows`
  (`_sorted_without_overlap`, el mismo del alta); docstring.
- `app/services/tourist_services_service.py`: `update_package_details` calcula el modo y las franjas finales (solo una
  petición que nombra `always` vacía la lista, P12 b) y llama a `check_availability` antes de `setattr` y de las
  imágenes, en toda petición (P6 b); excluye las franjas de `model_dump`; si la lista cambia, la reemplaza y la audita
  `old`/`new`. `toggle_package_status`, al activar, pasa el modo y las franjas guardados por `check_availability`
  (como base y como petición) antes de cambiar nada; al desactivar no comprueba (P11 b).
- `app/main.py`: `field_dict` gana `availability_mode`, `availability_windows`, `start_date`, `end_date`.
- `tests/test_package_availability.py`: 30 tests nuevos (con sus parámetros) de la edición, P11 b y P12 b.
- `tests/test_services.py`: el fixture `test_package` y `_persist_package` siembran el paquete en `always`.

## Cómo se aplicó

El bloque del Anexo E (`plan.md`, líneas 2336–3043, sin `~~~~diff` ni `~~~~`) se copió a un archivo fuera del repo
(scratchpad, `be73-E.diff`). `git apply --check --include="tests/*"` y `git apply --check --exclude="tests/*"` pasaron.

1. RED: `git apply --include="tests/*" be73-E.diff` → `pytest -q`:
   ```
   25 failed, 967 passed, 37 warnings in 38.58s
   ```
   Fallan 25 de los 30 nuevos de `tests/test_package_availability.py`; pasan los 5 que el plan dice que fijan lo que
   no cambia (reenvío en otro orden, `[an-empty-list-on-a-valid-package]`, activar con una franja ya empezada y los 2
   de retirar un paquete mal formado). Los cambios de `tests/test_services.py` pasan sobre D. Igual que el plan.
2. GREEN: `git apply --exclude="tests/*" be73-E.diff` → compuerta completa (abajo).
3. Comprobación de que el árbol es el Anexo y nada más: `git apply --check -R be73-E.diff` → correcto (después del
   commit).

## Diff del commit (`git show --stat 79c4a29`)

```
 app/main.py                              |   4 +
 app/schemas/service.py                   |  13 +-
 app/services/tourist_services_service.py |  56 +++-
 tests/test_package_availability.py       | 462 ++++++++++++++++++++++++++++++-
 tests/test_services.py                   |   9 +-
 5 files changed, 536 insertions(+), 8 deletions(-)
```

## Compuerta

Antes de tocar nada (`./venv/Scripts/python.exe scripts/check.py`, exit 0): `82 files already formatted` ·
`All checks passed!` · `Success: no issues found in 77 source files` · `Analyzed 60 files, 165 dependencies.` ·
`Contracts: 4 kept, 0 broken.` · `TOTAL 1227 10 184 6 98.87%` · `962 passed, 37 warnings in 36.78s` ·
`Compuerta superada.` Igual que el GREEN de la fase D (y que la fila "D GREEN" del plan).

Después del GREEN (`./venv/Scripts/python.exe scripts/check.py`, exit 0, una sola corrida; ningún `DLL load failed`,
E0.2 no aplicó):

```
82 files already formatted
All checks passed!
Success: no issues found in 77 source files
Analyzed 60 files, 165 dependencies.
Contracts: 4 kept, 0 broken.
Documentación coherente (reglas: R1 comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).
app\services\tourist_services_service.py     132      2     46      2  97.75%   76, 352
TOTAL                                       1247     10    192      6  98.89%
992 passed, 40 warnings in 38.62s

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```

Ratchet: 962 → 992 passed; cobertura 98,87 % → 98,89 % (criterio ≥ 98,87 %); 4 kept; mypy sin errores en 77
archivos; ruff 0. Coincide con la fila "E GREEN (segunda enmienda)" del plan. Las líneas 76 y 352 sin cubrir son los
dos `raise` de más de 10 imágenes que ya no cubría la línea base, como dice la fila "F = estado final". Avisos 37 → 40:
los 3 casos 422 nuevos de la edición (`backlog S5`, residual R5).

Sobre los archivos tocados: `python -m ruff check` (los 5) → `All checks passed!`; `python -m mypy` (los 3 de `app/`)
→ `Success: no issues found in 3 source files`.

## Checklist `test-sanitizer` (solo "Ecotur Enterprise Test Standards")

Cumple; no se reescribió nada. El doble de almacenamiento es el fixture `storage` de la fase D
(`create_autospec(AzureStorageClient, instance=True)`) y los 400 afirman `assert_not_awaited()` sobre
`promote_to_permanent` y `delete_image`; los usuarios y cabeceras salen de las fábricas de `conftest.py`; nombres en
inglés; las aserciones van sobre códigos, claves (`{"detail"}`, `raw_field` de `"detalle"`, la clave que ya usa el
handler 422 del proyecto), filas guardadas y auditoría, nunca sobre texto en español.

## No hecho en esta fase (por diseño del plan)

- **Mutantes ME1–ME20:** no se repitieron; el plan los midió sobre este mismo Anexo (53 muertos, ME13 vivo declarado).
  El árbol es el Anexo byte a byte (`git apply --check -R` correcto).
- **Paso P2 de David contra PostgreSQL:** pendiente. El plan lo pone "después del commit de E, antes de F"; la fase F
  no debe empezar hasta que David lo corra y anote sus salidas en la bitácora.

## Residuales

Ninguno nuevo. Siguen los R1–R8 del plan (R5: avisos 40, ya `backlog S5`).

## Dudas

Ninguna.
