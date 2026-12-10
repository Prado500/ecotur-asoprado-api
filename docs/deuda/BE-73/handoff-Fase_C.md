# Handoff — BE-73 · Fase C (las reglas de disponibilidad, en un módulo puro)

- **Commit de la fase:** `0747547` `feat(services): add the availability rules of a package` (mensaje exacto del
  plan).
- **Rama:** `item/be-73`. HEAD de partida: `d1aca42` (bitácora del 10 dic con el paso P1 de David). Árbol limpio al
  empezar.
- **Línea base vigente:** `git fetch origin` correcto (refrescado); `git rev-parse --short origin/develop` → `b481654`;
  `git rev-parse --short $(git merge-base HEAD origin/develop)` → `b481654`; `Base develop` de `verificacion.md`
  (línea 125, la única registrada) → `b481654`. Coinciden.
- **Antes de empezar:** el paso P1 de David (después de B, antes de C) está en `docs/bitacora/2026-12-10.md`,
  sección "Paso P1 de David: las dos salidas coinciden (10:08)", commit `d1aca42`.

## Archivos tocados (los 2 del plan)

- `app/services/availability_rules.py` (nuevo): `COLOMBIA_TZ` (UTC−5 fijo), `OFFER_HORIZON_DAYS = 365`,
  `type Span`, `utc_now()`, `colombia_today()`, `check_availability(mode, stored, requested, today)`, `_merged` y
  `_opens_a_day_outside`.
- `tests/test_availability_rules.py` (nuevo): 22 tests unitarios.

## Cómo se aplicó

El bloque del Anexo C (`plan.md`, líneas 1446–1715, sin `~~~~diff` ni `~~~~`) se copió a un archivo fuera del repo
(scratchpad, `be73-C.diff`). `git apply --check` de las dos mitades pasó. Después:

1. RED: `git apply --include="tests/*" be73-C.diff` → `pytest -q`:
   ```
   E   ImportError: cannot import name 'availability_rules' from 'app.services' (C:\projects\ecotur-asoprado\app\services\__init__.py)
   ERROR tests/test_availability_rules.py
   !!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!
   1 error in 0.59s
   ```
   Con `--continue-on-collection-errors`: `921 passed, 30 warnings, 1 error in 40.79s`. Igual que el plan.
2. GREEN: `git apply --exclude="tests/*" be73-C.diff` → `pytest -q tests/test_availability_rules.py`: `22 passed`.
3. Comprobación de que el árbol es el Anexo y nada más: `git apply --check -R be73-C.diff` → correcto (antes del
   commit, y otra vez después de los mutantes).

## Diff del commit (`git show --stat 0747547`)

```
 app/services/availability_rules.py | 129 +++++++++++++++++++++++++++++++++++++
 tests/test_availability_rules.py   | 129 +++++++++++++++++++++++++++++++++++++
 2 files changed, 258 insertions(+)
```

## Compuerta

Antes de tocar nada (`./venv/Scripts/python.exe scripts/check.py`, exit 0): `79 files already formatted` ·
`All checks passed!` · `Success: no issues found in 74 source files` · `Contracts: 4 kept, 0 broken.` ·
`TOTAL 1155 10 160 6 98.78%` · `921 passed, 30 warnings in 43.65s`. Igual que el GREEN de la fase B.

Después del GREEN (`./venv/Scripts/python.exe scripts/check.py`, exit 0, una sola corrida; ningún `DLL load failed`,
E0.2 no aplicó):

```
81 files already formatted
All checks passed!
Success: no issues found in 76 source files
Analyzed 59 files, 162 dependencies.
Contracts: 4 kept, 0 broken.
TOTAL                                       1196     10    180      6  98.84%
943 passed, 30 warnings in 40.52s

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```

Criterio de aceptación del plan: exit 0 (sí), `943 passed` (sí), ≥ 98,78 % (98,84 %, la cifra medida del plan),
mypy 76 (sí), `4 kept` (sí). `availability_rules.py` al 100 %: no aparece en la tabla de la compuerta (`36 files
skipped due to complete coverage.`) y, medido aparte, `app\services\availability_rules.py 41 0 20 0 100.00%`.
Ratchet: cobertura sube, 4 kept igual, ruff 0 y mypy 0 como en la base.

Sobre los archivos tocados: `python -m ruff check` → `All checks passed!`; `python -m ruff format --check` →
`2 files already formatted`; `python -m mypy` → `Success: no issues found in 2 source files`.

## Mutantes MC1–MC12

Corridos sobre `app/services/availability_rules.py` en el árbol de trabajo, uno por uno, con un script del scratchpad
que reemplaza una cadena única, corre `pytest -q tests/test_availability_rules.py` y restaura los bytes originales
(restauración comprobada con `git apply --check -R`). Se corrió solo ese archivo de tests, no la suite entera: `grep
-rln availability_rules app tests scripts` → solo `tests/test_availability_rules.py`; ningún otro test importa el
módulo, así que el resultado es el mismo.

| Mutante | Cambio | Resultado | Fallan |
|---|---|---|---|
| MC1 | `start < first_day` → `<=` | muerto, `2 failed` | `[create-today]`, `[create-up-to-the-horizon]` |
| MC2 | `end > last_day` → `>=` | muerto, `1 failed` | `[create-up-to-the-horizon]` |
| MC3 | `.days <= 1` → `<= 0` | muerto, `1 failed` | `[join-two-touching-windows]` |
| MC4 | `.days <= 1` → `<= 2` | muerto, `1 failed` | `[fill-a-past-gap]` |
| MC5 | `_merged(stored)` → `_merged([])` | muerto, `6 failed` | `[d11-resend-december-and-add-january]`, `[d11-shorten]`, y 4 más |
| MC6 | `timedelta(hours=-5)` → `hours=0` | muerto, `1 failed` | `test_today_is_the_date_in_colombia[23h59-in-bogota]` |
| MC7 | sin la regla de `always` | muerto, `1 failed` | `test_always_takes_no_window` |
| MC8 | sin la regla de `date_ranges` | muerto, `1 failed` | `test_date_ranges_needs_at_least_one_window` |
| MC9 | `low <= part_start <= high` | muerto, `3 failed` | `[stretch-within-the-past]`, `[fill-a-past-gap]`, `[stretch-forward-past-the-horizon]` |
| MC10 | parte pasada = franja entera | muerto, `1 failed` | `[stretch-a-started-window]` |
| MC11 | parte posterior al tope = franja entera | muerto, `1 failed` | `[stretch-back-a-window-past-the-horizon]` |
| MC12 | `OFFER_HORIZON_DAYS = 366` | muerto, `1 failed` | `[create-one-day-past-the-horizon]` |

Las 12 cifras coinciden con la tabla del plan (Análisis, punto 8).

## test-sanitizer (solo checklist)

Sin mocks (el reloj se fija con `monkeypatch` en un único punto, `availability_rules.utc_now`); los rechazos afirman
el tipo `BusinessRuleViolationError`, ningún texto en español; caminos felices, de fallo y de borde presentes
(8 aceptados, 8 rechazados, modo, y las 04:59/05:00 UTC). Nada que reescribir.

## Residuales y dudas

- Ninguno nuevo. Nada llama todavía al módulo (lo usan D y E, como dice el plan).
