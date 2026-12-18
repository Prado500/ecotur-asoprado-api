# Handoff — BE-80 · Fase A (`users` y `audit_logs`: la clave primaria sin `index=True`)

- **Commit de la fase:** `0cc6e71` — `refactor(models): drop index=True from the users and audit_logs keys`
  (mensaje extraído de `plan.md:303-318` sin la sangría; el del commit, comparado con `diff`: idéntico).
- **Rama:** `item/be-80`. Ejecutado el 17 dic 2026 por `fase-ejecutor`.

## Ritual de arranque

- `git status --short`: limpio. `git log --oneline -1`: `9ef1cc3`.
- `current_target` = `Fase_A`.
- Vigencia de la línea base: `git fetch origin` correcto (refrescado). `Base develop` de `verificacion.md` (única
  entrada, línea 321): `9d6f60a`. `git rev-parse --short origin/develop` → `9d6f60a`;
  `git rev-parse --short $(git merge-base HEAD origin/develop)` → `9d6f60a`. Los dos coinciden.
- Compuerta antes de tocar nada (`./venv/Scripts/python.exe scripts/check.py`, exit 0, primer intento, sin bloqueo de
  Application Control): `99 files already formatted` · `All checks passed!` ·
  `Success: no issues found in 94 source files` · `Analyzed 67 files, 224 dependencies.` ·
  `Contracts: 4 kept, 0 broken.` · `Documentación coherente` · `1247 passed, 60 warnings in 55.61s` ·
  `TOTAL 1626 10 250 6 99.15%`. Igual que la línea base de `verificacion.md` (líneas 320 a 346).

## Archivos tocados

- `app/models/user.py` (una línea: `id` sin `index=True`).
- `app/models/audit.py` (una línea: `id` sin `index=True`).
- `tests/test_models_schema.py` (dos líneas del esquema congelado: `users.id` y `audit_logs.id` sin `indexed=True`).

Método: el bloque `~~~~diff` del Anexo A (`plan.md:740-789`, 48 líneas) extraído al scratchpad;
`git -c core.autocrlf=false apply --check` con `--include="tests/*"` y con `--exclude="tests/*"`, los dos sin error.
Primero `apply --include="tests/*"` (RED), después `apply --exclude="tests/*"` (GREEN). `git diff` resultante: las
líneas `index` coinciden con las del Anexo (`c3ac6e3..2ec9f5c`, `48cd9d8..cc49d23`, `c153c08..df41a86`). Ninguna
edición a mano.

## RED (solo los tests del Anexo A aplicados)

`./venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`:

```
FAILED tests/test_models_schema.py::test_table_columns_match_the_frozen_schema[audit_logs]
FAILED tests/test_models_schema.py::test_table_columns_match_the_frozen_schema[users]
2 failed, 1245 passed, 60 warnings in 52.54s
```

Lo esperado por el plan: `2 failed, 1245 passed, 60 warnings` (`[audit_logs]` y `[users]`). Coincide.

## Diff del commit (`git show --stat` sobre `0cc6e71`)

```
 app/models/audit.py         | 2 +-
 app/models/user.py          | 2 +-
 tests/test_models_schema.py | 4 ++--
 3 files changed, 4 insertions(+), 4 deletions(-)
```

## Compuerta de salida

`./venv/Scripts/python.exe scripts/check.py` completa, exit 0, primer intento, sin bloqueo de Application Control.
Cifras: `99 files already formatted` · `All checks passed!` · `Success: no issues found in 94 source files` ·
`Analyzed 67 files, 224 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente (reglas: R1
comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).` ·
`Required test coverage of 92.0% reached. Total coverage: 99.15%` · `1247 passed, 60 warnings in 52.92s`.

Bloque RESUMEN literal:

```
=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```

Cobertura: `TOTAL 1626 10 250 6 99.15%`. Líneas sin cubrir, las mismas diez de la línea base:

```
app\db\database.py                            13      4      0      0  69.23%   31-35
app\main.py                                   58      1     18      1  97.37%   88
app\repositories\user_repository.py           57      1      6      1  96.83%   95
app\schemas\user.py                           60      2      8      2  94.12%   112, 126
app\services\tourist_services_service.py     132      2     46      2  97.75%   76, 352
```

Sobre los archivos tocados:
`python -m ruff check app/models/user.py app/models/audit.py tests/test_models_schema.py` → `All checks passed!`;
`python -m ruff format --check …` → `3 files already formatted`;
`python -m mypy …` → `Success: no issues found in 3 source files`.

Ratchet contra la línea base: tests 1247 → 1247 (0 fallidos); cobertura 99,15 % → 99,15 %; contratos 4 kept → 4 kept;
ruff 0 → 0 (99 archivos); mypy 0 → 0 (94 archivos). Ninguna cifra baja. Es el criterio de aceptación de la fase.

## Mutantes del criterio de aceptación

Cada uno en una copia `git archive HEAD` con los tres archivos de la fase, en
`C:\Users\dalde\AppData\Local\Temp\claude\s\039410618021\scratchpad\be80A_mut\{ma1,ma2}` (sin `.env`), con
`/c/projects/ecotur-asoprado/venv/Scripts/python.exe -B -m pytest -p no:cacheprovider -q -rf`, cwd = la copia. Nada
sobre el árbol.

| Mutante | Qué cambia | Resultado |
|---|---|---|
| MA1 | `index=True` vuelve a `users.id` | `FAILED …[users]` · `1 failed, 1246 passed, 60 warnings in 52.66s` — muerto |
| MA2 | `index=True` vuelve a `audit_logs.id` | `FAILED …[audit_logs]` · `1 failed, 1246 passed, 60 warnings in 52.11s` — muerto |

Las cifras son las del plan (tabla de mutantes). MA3 (un `Index` explícito) no se corrió: el plan lo declara vivo en A
a propósito y lo mata la guarda de la fase B (MB1).

## Verificación final, lo que mueve A (medido sobre `0cc6e71`)

- 1: `grep -rn --include=*.py "primary_key=True, index=True" app/ | wc -l` → `4` (eran 6; quedan las cuatro de B).
- 2: `grep -c 'primary_key=True, indexed=True' tests/test_models_schema.py` → `4` (eran 6).
- 5: `grep -rn --include=*.py "index=True" app/ | wc -l` → `10` (eran 12; A2: los otros seis siguen).
- 8: `git diff --name-only 30ad787..HEAD -- alembic/versions | wc -l` → `0`.
- 15: `git log --format=%s 30ad787..HEAD | grep -c '!:'` → `0`.
- 16 (alcance hasta aquí): `app/models/audit.py`, `app/models/user.py`, `tests/test_models_schema.py`.

## test-sanitizer (solo como checklist)

La fase cambia dos líneas de datos del esquema congelado y ningún test nuevo: sin mocks, sin preparación duplicada,
nombres en inglés, sin claves JSON ni ABAC. Cumple; nada reescrito.

## Residuales y dudas

- Ninguno nuevo. Entre A y C el modelo ya no declara `ix_users_id` ni `ix_audit_logs_id` y las bases migradas aún los
  tienen; es lo previsto por el plan (Análisis, punto 1) y lo cierra la migración de C.
- Sin dudas sobre el plan.
