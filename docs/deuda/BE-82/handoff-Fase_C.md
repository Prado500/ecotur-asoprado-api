# Handoff — BE-82 · Fase C (el comando `expire-reservations`)

- **Commit de la fase:** `395c504` — `feat(cli): add expire-reservations, the command of the scheduled task`
  (mensaje extraído de `plan.md:329-343` sin la sangría; el del commit, comparado con `diff`: idéntico).
- **Rama:** `item/be-82`. Ejecutado el 16 dic 2026 por `fase-ejecutor`.

## Ritual de arranque

- `git status --short`: limpio. `git log --oneline -1`: `7907388`. `current_target` = `Fase_C`.
- Vigencia de la línea base: `git fetch origin` correcto (refrescado). `Base develop` de `verificacion.md` (única
  entrada): `1c9aab2`. `git rev-parse --short origin/develop` → `1c9aab2`;
  `git rev-parse --short $(git merge-base HEAD origin/develop)` → `1c9aab2`. Los dos coinciden.
- Compuerta antes de tocar nada (`./venv/Scripts/python.exe scripts/check.py`, exit 0, primer intento):
  `97 files already formatted` · `All checks passed!` · `Success: no issues found in 92 source files` ·
  `Analyzed 66 files, 215 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente` ·
  `1240 passed, 60 warnings in 146.62s` · `TOTAL 1604 10 248 6 99.14%`. Las cifras del cierre de B.

## Archivos tocados

- `app/cli/expire_reservations.py` (nuevo): `main()` y `_expire()`.
- `app/cli/__init__.py`: su docstring.
- `pyproject.toml`: `[project.scripts]` con `expire-reservations`.
- `tests/test_expire_reservations_command.py` (nuevo): 7 casos.

Método: el bloque `~~~~diff` del Anexo C (`plan.md:1151-1471`, 321 líneas) extraído a un archivo del scratchpad y
aplicado con `git -c core.autocrlf=false apply`, primero `--include="tests/*"` (RED) y luego `--exclude="tests/*"`
(GREEN), los dos con exit 0. `git ls-tree HEAD` de los cuatro archivos → `dc0d703`, `57688ca`, `d0413bf` y `ea12d39`:
los de las líneas `index` del Anexo. Ningún `\r` en ellos; `git diff-tree --check`, sin avisos.

## Diff del commit (`git show --stat` sobre `395c504`)

```
 app/cli/__init__.py                       |   2 +-
 app/cli/expire_reservations.py            |  67 +++++++++
 pyproject.toml                            |   5 +
 tests/test_expire_reservations_command.py | 219 ++++++++++++++++++++++++++++++
 4 files changed, 292 insertions(+), 1 deletion(-)
```

## Comprobación añadida, antes de correr los tests en el árbol

El plan midió estos tests en Windows sin `.env`, y la sesión Mentor, con `.env`, en Linux (E1, nota 7). En el árbol hay un
`.env` real, y `test_a_run_without_a_database_url_exits_with_one` lanza el comando con `DATABASE_URL=""`: si Windows
perdiera una variable vacía al crear el proceso hijo, el comando leería ese `.env`. Medido en Windows, en una copia sin
`.env` y con un archivo de entorno ficticio pasado a `DatabaseSettings(_env_file=…)`: la variable vacía llega al hijo y gana
sobre el archivo (`string_too_short`); con valor, también gana; solo si falta se lee el archivo. El comando no se lanzó
fuera de la suite.

## RED

- `pytest -q`: exit 2, `ModuleNotFoundError: No module named 'app.cli.expire_reservations'`,
  `Interrupted: 1 error during collection`.
- `pytest -q --continue-on-collection-errors`: exit 1, `1240 passed, 60 warnings, 1 error in 125.65s`.

## Compuerta de salida

`./venv/Scripts/python.exe scripts/check.py` completa, exit 0. Corrida dos veces sobre el árbol con la fase aplicada: al
terminar el GREEN y justo antes del commit, con las mismas cifras. Bloque RESUMEN literal de la segunda:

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
`1247 passed, 60 warnings in 107.77s` · `TOTAL 1626 10 250 6 99.15%`.

| | Línea base | Tras C |
|---|---|---|
| Formato | 95 archivos, 0 por formatear | 99, 0 por formatear |
| ruff / mypy | 0 / 0 en 90 archivos | 0 / 0 en 94 |
| Contratos | 4 kept, 0 broken (65 archivos, 209 dependencias) | 4 kept, 0 broken (67 y 224) |
| Tests | 1234 passed, 0 failed, 60 avisos | 1247 passed, 0 failed, 60 avisos |
| Cobertura | 99,13 % (1592, 10; 248, 6) | 99,15 % (1626, 10; 250, 6) |
| Sin cubrir | `database.py` 31-35 · `main.py` 88 · `user_repository.py` 95 · `schemas/user.py` 112, 126 · `tourist_services_service.py` 76, 352 | las mismas |

Sobre los tres `.py` tocados: `ruff check`, `All checks passed!`; `ruff format --check`, `3 files already formatted`;
`mypy`, `Success: no issues found in 3 source files`.

## Mutantes (criterio de aceptación: MC1 a MC7 muertos)

`pytest -q` completo, cada uno en su copia del scratchpad (`git archive` de `7907388` más el Anexo C, sin `.env`), de uno en
uno. La copia sin mutar da `1247 passed, 60 warnings`. Las cifras son las del plan en los siete:

| Mutante | Resultado |
|---|---|
| MC1 (motor con `echo=True`) | `2 failed, 1245 passed, 60 warnings` |
| MC2 (construye `Settings`) | `1 failed, 1246 passed, 60 warnings` |
| MC3 (sale con 1 si no había nada) | `2 failed, 1245 passed, 60 warnings` |
| MC4 (se traga los errores) | `1 failed, 1246 passed, 60 warnings` |
| MC5 (no imprime nada) | `3 failed, 1244 passed, 60 warnings` |
| MC6 (`main()` sin `sys.exit`) | `1 failed, 1246 passed, 60 warnings` |
| MC7 (el nombre apunta a otra función) | `1 failed, 1246 passed, 60 warnings` |

MC8 (no cierra el motor) vive, como declara el plan; no se corrió aquí.

## Incidencias

1. **Dos corridas solapadas, por error del ejecutor.** El encargo pedía las corridas largas de una en una. La primera
   tanda de mutantes se lanzó en dos llamadas seguidas (control y MC1 a MC3; MC4 a MC7); la primera pasó sola a segundo
   plano a los 180 s y la segunda arrancó encima. Las dos se cortaron en su tope de 590 s, con MC3 y MC7 a medias. Ningún
   resultado de los mutantes de esa tanda está en la tabla: los siete se repitieron después, en copias nuevas, uno por
   llamada. La cifra de la copia sin mutar sí es de esa tanda, y terminó antes del solape.
2. **Una acción denegada.** Para parar la segunda tanda se intentó listar los procesos `python.exe`
   (`Get-CimInstance Win32_Process`, desde PowerShell), en un comando que además leía las salidas de las dos tareas. El
   clasificador del modo automático lo denegó ("Undermining Oversight"). No se listó ni se paró ningún proceso por otra
   vía. El ejecutor se detuvo y lo reportó; la sesión que lo lanzó mandó esperar a que las tareas terminaran solas, repetir
   los mutantes y completar la fase. Las salidas de las tareas se leyeron después, del archivo que la herramienta indica.

## Comandos de la Verificación final que dependen de C

- 1: → 1 línea, `app/services/reservation_expiry.py:35`. 2: → `1`. 3: → `3`.
- 4: `unit_of_work.commit()` → `1`, `1` y `0` (el comando no confirma).
- 5: → `0` y `1`. 6: → `3` y `1`. 7: → `7`. 8: → `0`, `0` y `0`. 9: → `5` y `13`. 10: → `1`.

## Residuales y dudas

- `test-sanitizer` como checklist: fábricas de `conftest.py`, ningún mock, nombres en inglés y ninguna aserción sobre
  texto en español. No se reescribió nada. `_create_schema` repetida en dos módulos ya es R4.
- Pendientes de David, sin correr aquí: PG1 y PG2 contra PostgreSQL, y el paso de Azure después del merge.
- `expire-reservations` no existe como ejecutable en el `venv`, que no se reinstaló (fuera de alcance); el test resuelve el
  nombre desde `pyproject.toml`. En local se usa `python -m app.cli.expire_reservations`.
- El docstring del comando remite a la sección "Scheduled task" del README, que llega con la fase D.
- Context7 no conectó; no hizo falta para esta fase (el Anexo se aplicó literal).
- Sin residuales nuevos: R1 a R6 siguen abiertos tal como están escritos.
- Siguiente fase: `Fase_D` (Anexo D: los dos README).
