# Handoff — BE-73 · Fase D (`POST /servicios/` exige el modo y guarda las franjas; cambio de contrato)

- **Commit de la fase:** `c575ec3` `feat(services)!: require the availability mode when creating a package` (mensaje
  exacto del plan, con su `BREAKING CHANGE`).
- **Rama:** `item/be-73`. HEAD de partida: `d5d3ee2` (auditoría PASS de la fase C). Árbol limpio al empezar.
- **Línea base vigente:** `git fetch origin` correcto (refrescado); `git rev-parse --short origin/develop` → `b481654`;
  `git rev-parse --short $(git merge-base HEAD origin/develop)` → `b481654`; `Base develop` de `verificacion.md`
  (línea 125, la única registrada) → `b481654`. Coinciden.

## Archivos tocados (los 5 del plan)

- `app/schemas/service.py`: `MAX_AVAILABILITY_WINDOWS = 366`, `AvailabilityWindow` (sin validadores; entra y sale,
  A9), `_sorted_without_overlap`; en `ServiceCreate`, `availability_mode` (obligatorio) y `availability_windows`
  (`[]` por defecto, `max_length=366`, validador `sort_windows`); `ServiceListResponse` y `ServiceDetailResponse`
  ganan las dos claves (P9 b).
- `app/services/tourist_services_service.py`: `_spans`, `_window_rows`, `_audited_windows`; el alta llama a
  `check_availability(mode, [], windows, colombia_today())` antes de mirar o promover imágenes, excluye las franjas
  de `model_dump`, las guarda como filas y las escribe en la fila `CREATE`.
- `tests/test_package_availability.py` (nuevo): 19 tests (con sus parámetros).
- `tests/test_services.py`: `_create_payload` envía `"availability_mode": "always"`; la fila `CREATE` de
  `test_create_package_promotes_temporal_url` gana modo y franjas; `LIST_RESPONSE_KEYS` gana las dos claves;
  `test_be38_schema_keeps_rejecting_a_third_decimal` envía el modo.
- `tests/test_audit.py`: el `POST` envía `"availability_mode": "always"`.

## Cómo se aplicó

El bloque del Anexo D (`plan.md`, líneas 1721–2330, sin `~~~~diff` ni `~~~~`) se copió a un archivo fuera del repo
(scratchpad, `be73-D.diff`). `git apply --check --include="tests/*"` pasó. Después:

1. RED: `git apply --include="tests/*" be73-D.diff` → `pytest -q`:
   ```
   28 failed, 934 passed, 30 warnings in 39.41s
   ```
   Los que fallan: los 19 de `tests/test_package_availability.py` y 9 de `tests/test_services.py`
   (`test_create_package_promotes_temporal_url`, los 6 de `test_public_catalog_returns_stored_package_verbatim`,
   `test_deleted_column_returns_off_rule_package`, `test_be19_update_with_only_the_old_key_changes_nothing`).
   `tests/test_audit.py` pasa en RED. Igual que el plan.
2. GREEN: `git apply --exclude="tests/*" be73-D.diff` → compuerta completa (abajo).
3. Comprobación de que el árbol es el Anexo y nada más: `git apply --check -R be73-D.diff` → correcto (después del
   commit).

## Diff del commit (`git show --stat c575ec3`)

```
 app/schemas/service.py                   |  89 ++++++++-
 app/services/tourist_services_service.py |  45 ++++-
 tests/test_audit.py                      |   1 +
 tests/test_package_availability.py       | 305 +++++++++++++++++++++++++++++++
 tests/test_services.py                   |   6 +
 5 files changed, 432 insertions(+), 14 deletions(-)
```

## Compuerta

Antes de tocar nada (`./venv/Scripts/python.exe scripts/check.py`, exit 0): `TOTAL 1196 10 180 6 98.84%` ·
`943 passed, 30 warnings in 38.32s` · `Compuerta superada.` Igual que el GREEN de la fase C (y que la fila "C GREEN"
del plan).

Después del GREEN (`./venv/Scripts/python.exe scripts/check.py`, exit 0, una sola corrida; ningún `DLL load failed`,
E0.2 no aplicó). Las líneas de conteo salen de la corrida `--no-tests` sobre el mismo árbol; la de pytest, de la
completa:

```
82 files already formatted
All checks passed!
Success: no issues found in 77 source files
Analyzed 60 files, 165 dependencies.
Contracts: 4 kept, 0 broken.
Documentación coherente (reglas: R1 comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).
app\services\tourist_services_service.py     118      2     38      2  97.44%   71, 304
TOTAL                                       1227     10    184      6  98.87%
962 passed, 37 warnings in 40.47s

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```

Criterio de aceptación del plan: exit 0 (sí), `962 passed` (sí), ≥ 98,84 % (98,87 %, la cifra medida del plan),
mypy 77 (sí), `4 kept` (sí). Los 7 avisos nuevos son el `StarletteDeprecationWarning` de `HTTP_422_UNPROCESSABLE_ENTITY`
`(backlog S5)` de los 7 casos 422 nuevos (`tests/test_package_availability.py: 7 warnings`), como dice el plan. Las
dos líneas sin cubrir de `tourist_services_service.py` (71 y 304) son los dos `raise` de más de 10 imágenes que ya no
cubría la línea base (antes 51 y 277). Ratchet: cobertura sube, 4 kept igual, ruff 0 y mypy 0 como en la base.

Sobre los archivos tocados: `python -m ruff check` → `All checks passed!`; `python -m ruff format --check` →
`5 files already formatted`; `python -m mypy` → `Success: no issues found in 5 source files`.

## Mutantes MD1–MD14

Corridos como los midió el plan: una copia `git archive HEAD` (de `c575ec3`) por mutante en el scratchpad, la suite
entera (`pytest -q`) en cada una con el intérprete del venv por ruta y cwd = la copia; el árbol de trabajo no se tocó.
Cada mutante reemplaza una cadena que aparece exactamente una vez (el script lo comprueba). Una copia sin mutar de
control: `962 passed, 37 warnings`.

| Mutante | Cambio | Resultado | Fallan (entre otros) |
|---|---|---|---|
| MD1 | se quita la llamada a `check_availability` | muerto, `5 failed` | los 5 de `test_create_that_breaks_an_availability_rule_is_400_before_any_image_moves` |
| MD2 | se quita `stored["availability_windows"] = …` | muerto, `3 failed` | `test_create_in_date_ranges_…`, `test_create_in_always_stores_no_window`, `test_create_package_promotes_temporal_url` |
| MD3 | `sort_windows` devuelve `v` | muerto, `3 failed` | `[windows-share-a-day]`, `[window-ends-before-it-starts]`, `test_create_in_date_ranges_…` |
| MD4 | `<=` → `<` en el solape | muerto, `1 failed` | `[windows-share-a-day]` |
| MD5 | `Field(...)` → `Field(AvailabilityMode.date_ranges, …)` | muerto, `2 failed` | `[mode-missing]`, `test_openapi_requires_the_mode_…` |
| MD6 | `MAX_AVAILABILITY_WINDOWS = 365` | muerto, `1 failed` | `test_create_with_366_single_dates_fills_the_horizon` |
| MD7 | `ServiceDetailResponse` sin `availability_windows` | muerto, `7 failed` | `test_create_in_always_stores_no_window`, `test_deleted_column_returns_off_rule_package`, y 5 más |
| MD8 | la comprobación, después del bucle que promueve las imágenes | muerto, `5 failed` | los 5 casos 400 del alta |
| MD9 | se quita `new_tourist_service.availability_windows = …` | muerto, `5 failed` | `test_create_with_touching_windows_is_accepted`, y 4 más |
| MD10 | `_sorted_without_overlap` devuelve `windows` | muerto, `1 failed` | `test_create_in_date_ranges_stores_answers_and_audits_the_windows` |
| MD11 | `exclude={"image_urls"}` | muerto, `5 failed` | `test_create_in_date_ranges_stores_answers_and_audits_the_windows`, y 4 más |
| MD12 | sin la regla "no termina antes de empezar" | muerto, `1 failed` | `[window-ends-before-it-starts]` |
| MD13 | `ServiceListResponse` sin `availability_windows` | muerto, `8 failed` | `test_both_package_lists_show_the_mode_and_the_windows`, los 6 de `test_public_catalog_returns_stored_package_verbatim`, el de OpenAPI |
| MD14 | `ServiceListResponse` sin `availability_mode` | muerto, `8 failed` | los mismos 8 que MD13 |

Las 14 cifras coinciden con la tabla del plan (Análisis, punto 8).

## test-sanitizer (solo checklist)

El único mock es `create_autospec(AzureStorageClient, instance=True)`, con `assert_awaited_once_with(TEMP_URL)` y
`assert_not_awaited()`; el override que instala lo limpia el `app.dependency_overrides.clear()` del fixture `client`
(`tests/conftest.py:117`), que usan todos los tests que piden `storage`. Usuarios y cabeceras con `persist_user` y
`make_auth_headers`. Nombres en inglés; ningún texto en español afirmado: los 422 afirman `raw_field` y los 400 solo la
clave `detail`. Cada camino feliz trae fallos (422, 400) y bordes (hoy, 366 franjas, franjas que se tocan). Nada que
reescribir.

## Residuales y dudas

- Ninguno nuevo. `field_dict` de `app/main.py` todavía no nombra los campos nuevos (lo hace la fase E, como dice el
  plan); el texto del 422 de un modo ausente sale con el nombre técnico mientras tanto, sin efecto en los tests.
- El commit lleva `!` y `BREAKING CHANGE` (ADR-0025): `POST /servicios/` responde 422 sin `availability_mode`. La
  versión no se tocó.
