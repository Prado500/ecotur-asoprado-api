# Handoff — BE-82 · Fase D (los README dicen cómo se crea y cómo se mira la tarea)

- **Commit de la fase:** `37c0148` — `docs(readme): show how the scheduled expiry is created and watched`
  (mensaje extraído de `plan.md:355-363` sin la sangría; el del commit, comparado con `cmp`: idéntico).
- **Rama:** `item/be-82`. Ejecutado el 16 dic 2026 por `fase-ejecutor`.
- **Es la última fase del plan:** `current_target` queda en `null`, como en BE-17 y BE-70.

## Ritual de arranque

- `git status --short`: limpio. `git log --oneline -1`: `fad0eee`. `current_target` = `Fase_D`.
- Vigencia de la línea base: `git fetch origin` correcto (refrescado). `Base develop` de `verificacion.md` (única
  entrada): `1c9aab2`. `git rev-parse --short origin/develop` → `1c9aab2`;
  `git rev-parse --short $(git merge-base HEAD origin/develop)` → `1c9aab2`. Los dos coinciden.
- Compuerta antes de tocar nada (`./venv/Scripts/python.exe scripts/check.py`, exit 0, primer intento):
  `99 files already formatted` · `All checks passed!` · `Success: no issues found in 94 source files` ·
  `Analyzed 67 files, 224 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente` ·
  `1247 passed, 60 warnings in 140.66s` · `TOTAL 1626 10 250 6 99.15%`. Las cifras del cierre de C, ya con el test de E4.

## Archivos tocados

- `README.md`: sección "Scheduled task: expire unpaid reservations" tras la tabla de entornos, y dos líneas puestas al día
  (la de `cli/` en el árbol de carpetas y la del estado real de los listados).
- `README.es.md`: lo mismo en español ("Tarea programada: vencer las reservas sin pagar").

Método: el bloque `~~~~diff` del Anexo D (`plan.md:1477-1624`, 148 líneas; idéntico al de `aab0d3d`) extraído a un archivo
del scratchpad y aplicado con `git -c core.autocrlf=false apply`, exit 0. `git hash-object` antes: `9fd54bb` y `c148815`;
después: `511fc88` y `4d6f36a`, los de las líneas `index` del Anexo. `git diff HEAD~1 HEAD` del commit, comparado con `cmp`
contra el bloque: idéntico. Ningún `\r`; `git diff --check`, sin avisos.

## Tests

- **RED:** no aplica (el plan, fase D). Ningún archivo de `tests/` tocado; `test-sanitizer` tampoco aplica.
- **Comprobación del plan:** `grep -c "expire-reservations" README.md README.es.md` → antes `0` y `0`; después `5` y `5`.

## Diff del commit (`git show --stat` sobre `37c0148`)

```
 README.es.md | 49 +++++++++++++++++++++++++++++++++++++++++++++++--
 README.md    | 49 +++++++++++++++++++++++++++++++++++++++++++++++--
 2 files changed, 94 insertions(+), 4 deletions(-)
```

## Compuerta de salida

`./venv/Scripts/python.exe scripts/check.py` completa, con los README aplicados (el árbol que se commiteó), exit 0, primer
intento. Bloque RESUMEN literal:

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

Cifras literales: `99 files already formatted` · `All checks passed!` · `Success: no issues found in 94 source files`
· `Analyzed 67 files, 224 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente` ·
`1247 passed, 60 warnings in 130.49s` · `TOTAL 1626 10 250 6 99.15%`.

| | Línea base | Estado final (D) |
|---|---|---|
| Formato | 95 archivos, 0 por formatear | 99, 0 por formatear |
| ruff / mypy | 0 / 0 en 90 archivos | 0 / 0 en 94 |
| Contratos | 4 kept, 0 broken (65 archivos, 209 dependencias) | 4 kept, 0 broken (67 y 224) |
| Tests | 1234 passed, 0 failed, 60 avisos | 1247 passed, 0 failed, 60 avisos |
| Cobertura | 99,13 % (1592, 10; 248, 6) | 99,15 % (1626, 10; 250, 6) |
| Sin cubrir | `database.py` 31-35 · `main.py` 88 · `user_repository.py` 95 · `schemas/user.py` 112, 126 · `tourist_services_service.py` 76, 352 | las mismas |

`ruff` y `mypy` sobre los archivos tocados no aplican: son dos `.md`.

## Verificación final (`plan.md:596-627`), en Git Bash, después del commit

| # | Esperado | Medido |
|---|---|---|
| 1 | 1, en `reservation_expiry.py` | 1 línea, `app/services/reservation_expiry.py:35` |
| 2 | 1 | `1` |
| 3 | 3 | `3` |
| 4 | 1, 1 y 0 | `1`, `1` y `0` |
| 5 | 0 y 1 | `0` y `1` |
| 6 | 3 y 1 | `3` y `1` |
| 7 | 7 | `7` |
| 8 | 0, 0 y 0 | `0`, `0` y `0` |
| 9 | 5 y 13 | `5` y `13` |
| 10 | 1 | `1` |
| 11 | 1; 1 y 1 | `1`; `1` y `1` |
| 12 | 0, 0 y 0 | `0`, `0` y `0` |
| 13 | 5 y 5; 3 y 3 | `5` y `5`; `3` y `3` |
| 14 | 14 (E3, nota 5: el cuerpo decía 13) | `14`: `docs/adr` 3, `app` 6, `tests` 2, `pyproject.toml`, README 2 |
| 15 | la compuerta | la de arriba |

## Residuales y dudas

- **Observación sobre el texto del Anexo D, no bloqueante y sin tocar:** `RG` solo se define en el bloque del paso 1, el
  que crea el entorno de Container Apps. Quien cree más adelante el job de `staging` o de `main` no repite ese paso ("uno
  para todos los jobs"), y en una sesión nueva de Cloud Shell los pasos 3 y 4 correrían con `RG` vacía. David puede
  decidirlo junto a R2, que ya obliga a volver a esa sección.
- "Hoy, solo `develop`" será cierto cuando el PR esté mezclado y el CD haya publicado la imagen: hasta entonces, ninguna
  trae el comando.
- Sin correr aquí: ningún comando de `az`, ni `docker run`, ni la consulta SQL del README. El paso de Azure es de David,
  después del merge.
- R1 a R6 siguen abiertos tal como están escritos. Las notas de versión quedan fuera (PR `chore(release)`, ADR-0025).
- Context7 no conectó; no hizo falta para esta fase (el Anexo se aplicó literal).
- Siguiente paso del flujo: la auditoría de D. No hay más fases.
