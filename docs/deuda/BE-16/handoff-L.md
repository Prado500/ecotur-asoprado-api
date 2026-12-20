# Handoff BE-16 · Fase L

Commit: `cbabed3` `docs(reservations): say that a confirmed reservation was paid`

## Archivos tocados
`app/schemas/reservation.py`, `app/services/reservation_service.py`, `tests/test_reservation_counts.py`: los tres de la
fase, ninguno más. Solo docstrings: ninguna línea de código ni de aserción cambia.

```
 app/schemas/reservation.py          | 4 ++--
 app/services/reservation_service.py | 7 ++++---
 tests/test_reservation_counts.py    | 7 ++++---
 3 files changed, 10 insertions(+), 8 deletions(-)
```

## Cómo se aplicó
El scratchpad de las fases anteriores ya no existe; se usó un directorio temporal propio fuera del repo
(`/tmp/be16L`). El bloque `diff` del Anexo L (el primero después de la línea 5771 de `plan.md`, sin las cercas; 50
líneas) se extrajo con `awk` a ese directorio. `git -c core.autocrlf=false apply --check -v` lo aceptó entero y
`git apply -v` lo aplicó limpio. Ninguna otra edición.

Byte a byte: `git diff` antes del commit, comparado con `diff` contra el Anexo, sin diferencias (`IDENTICAL`), líneas
`index` incluidas (`git hash-object` de los tres archivos: `63ef2d6`, `cd0a174`, `2ae95e3`, los del Anexo). Ningún
`\r` en `git show HEAD`. El mensaje del commit es el del plan (bloque de la fase L, sin la sangría: `MSG_IDENTICAL`).

## Evidencia
Ritual de arranque: `git status --short` vacío; `current_target` = `Fase_L`; `git fetch origin` OK (refrescado);
`origin/develop` = `ad3f764` y `merge-base HEAD origin/develop` = `ad3f764`, igual a `Base develop` de
`verificacion.md`.

Línea base antes (compuerta, exit 0; igual a `handoff-K.md`): `117 files already formatted`, `All checks passed!`,
mypy `112 source files`, `4 kept, 0 broken`, `1413 passed, 61 warnings`, `TOTAL 1866 10 278 6 99.25%`,
`Compuerta superada.`

RED (patrón 4 de la verificación), 3 líneas, las del plan:
```
app/schemas/reservation.py:225:    counts as expired (ADR-0028, point 7); before payments exist none is confirmed by the
app/services/reservation_service.py:340:        Before payments exist none is paid: in practice it tells live unpaid ones from expired
tests/test_reservation_counts.py:3:The first part of the metrics, the one that needs no payment (decision B2): a pending
```
GREEN: `0`.

`test-sanitizer`, solo como checklist: la fase no crea ni cambia ningún test (solo el docstring de módulo de
`tests/test_reservation_counts.py`); nada que revisar. Ninguna prueba reescrita.

`ruff check`, `ruff format --check` y `mypy` sobre los tres archivos tocados: `All checks passed!`,
`3 files already formatted` y `Success: no issues found in 3 source files`.

Compuerta tras la fase (`./venv/Scripts/python.exe scripts/check.py`, exit 0), salida literal:
```
117 files already formatted
All checks passed!
Success: no issues found in 112 source files
Analyzed 78 files, 281 dependencies.
Capas: api | cli -> adapters -> services -> repositories -> models KEPT
Los servicios y los adaptadores no conocen el transporte HTTP KEPT
Los repositorios solo conocen SQLAlchemy y los modelos KEPT
Los modelos y los schemas no dependen de capas superiores KEPT
Contracts: 4 kept, 0 broken.
TOTAL                                       1866     10    278      6  99.25%
Required test coverage of 92.0% reached. Total coverage: 99.25%
1413 passed, 61 warnings in 139.74s (0:02:19)
=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```
Criterio de aceptación: las cifras de K (`117` · `112` · `78, 281` · `4 kept` · `1413 passed, 61 warnings` ·
`99.25%`) y el patrón 4 en 0. Frente a la línea base de `verificacion.md` (1263 · 99,15 % · ruff 0 · mypy 0 · 4 kept)
ninguna cifra baja.

## Verificación final del plan (L es la última fase)
Desde la raíz del repo, en Git Bash, después del commit `cbabed3`. Salida de cada comando y lo que dice el plan:

| # | Medido | Plan |
|---|---|---|
| 1 | `779` | 779 (E5, nota 5; el cuerpo dice 774) |
| 2 | `8` | 8 |
| 3 | `reservation_repository.py:260` (`confirmed`), `:279` (`expired`), `reservation_service.py:162` (`pending`) | 3 líneas |
| 4 | `payment_service.py:84` (`_may_confirm`) y `reservation_service.py:162` (el alta) | 2 líneas |
| 5 | `0` | 0 |
| 6 | `53` | 53 |
| 7 | `20` | 20 |
| 8 | `alembic/versions/b16d2a7c4e91_payment_attempts.py` y `0` | la migración nueva; 0 |
| 9 | `0` | 0 |
| 10 | `2` | 2 |
| 11 | `16` | 16 |
| 12 | `2` y `2` | 2 y 2 |
| 13 | `1` | 1 |
| 14 | `2` | 2 |
| 15 | `0` | 0 |
| 16 | `5` | 5 |
| 17 | `1` | 1 |
| 18 | la compuerta de arriba: exit 0, `1413 passed, 61 warnings`, `99.25%`, `117`, mypy 0 en `112`, `4 kept` | igual |
| 19 | `37` | 37 |
| 20 | `0` | 0 |
| 21 | `b16d2a7c4e91 (head)` | `b16d2a7c4e91 (head)` |
| 22 | `4` | 4 |

Comando 21: no se corrió en el repo (leería `DATABASE_URL` del `.env`). Se corrió en una copia de `HEAD` hecha con
`git archive HEAD | tar -x` en `/tmp/be16L/copy` (sin `.env`: `ls` → `No such file or directory`), con
`DATABASE_URL="sqlite+aiosqlite:///./heads.db"` y el Python del `venv/` del repo: salida `b16d2a7c4e91 (head)`, exit 0.

## Residuales
Ninguno nuevo. Ruff y mypy sin errores en todo el repo; nada fuera de la fase. Siguen los del plan (R1 a R11), que no
son de ninguna fase.

## Dudas
Ninguna. `current_target` queda en `null`, como en los demás ítems cerrados: no hay fase siguiente. Lo que sigue es la
auditoría de L y la ronda de David contra PostgreSQL (PG0 a PG-fin), después del commit de L, como dice el plan.
