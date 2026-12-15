# Handoff — BE-17 · Fase I (BE-18: las cuentas por estado real, en el repositorio y el servicio)

- **Commit de la fase:** `77e8bba` — `feat(reservations): count the reservations by real status (BE-18)` (mensaje
  exacto del plan, `plan.md:845-855` sin la sangría de dos espacios, con el trailer `Co-Authored-By`; pasado a
  `git commit -F` desde un archivo extraído con `sed`, fuera del repo; `git cat-file commit HEAD` sin la cabecera,
  comparado con `cmp` contra ese archivo: idéntico, 551 bytes).
- **Rama:** `item/be-17`. Ejecutado el 15 dic 2026 por `fase-ejecutor`.
- **Precondición:** PG3 corrido por David el 15 dic (sección final de `handoff-Fase_H.md`, commit `3494683`). La fase I
  no necesita PostgreSQL; el siguiente paso de David, **PG4**, va después de J.

## Ritual de arranque

- `git status --short`: limpio. `git log --oneline -1`: `3494683` (PG3 de David después de H).
- `current_target` = `Fase_I`.
- Vigencia de la línea base: `git fetch origin` correcto (exit 0; refrescado). `Base develop` de `verificacion.md`
  (única entrada, `:187`): `ff8ae62`. `git rev-parse --short origin/develop` → `ff8ae62`;
  `git rev-parse --short $(git merge-base HEAD origin/develop)` → `ff8ae62`. Los dos coinciden.
- Compuerta antes de tocar nada (`./venv/Scripts/python.exe scripts/check.py`, exit 0, primer intento, sin
  `DLL load failed` ni bloqueo de Application Control): `94 files already formatted` · `All checks passed!` ·
  `Success: no issues found in 89 source files` · `Analyzed 65 files, 209 dependencies.` ·
  `Contracts: 4 kept, 0 broken.` · `Documentación coherente` · `1217 passed, 58 warnings in 116.07s (0:01:56)` ·
  `TOTAL 1572 10 248 6 99.12%`. Igual que la salida de la fase H; frente a la línea base de `verificacion.md`
  (1111 passed, 99.02 %, mypy 0 en 86, 4 kept), mejor o igual.

## Archivos tocados

- `app/repositories/reservation_repository.py`: `ReservationCounts(NamedTuple)` (`pending`, `confirmed`, `cancelled`,
  `expired`) y `ReservationRepository.count_by_status(now, *, created_since, created_before)`: un `select` con cuatro
  `func.count().filter(_in_status(<filtro>, now))` sobre `Reservation`, con `.where(*_created_within(...))`.
- `app/services/reservation_service.py`: import de `ReservationCounts` (el import pasa a tres líneas) y
  `ReservationService.counts_by_status(created_from, created_to)`, que pasa por `_creation_bounds` y llama al
  repositorio con `availability_rules.utc_now()`.
- `tests/test_reservation_counts.py` (nuevo): 4 funciones, 7 casos (siete reservas de cuatro turistas con el reloj
  fijo el 15 dic a mediodía en Bogotá; sin reservas; cuatro períodos; contar no escribe).

Método: el bloque `~~~~diff` del Anexo I (`plan.md:4095-4311`, 217 líneas, ningún `\r`) extraído a un archivo fuera
del repo. Antes de aplicar, `git hash-object` de los dos archivos que existían coincide con las líneas `index` del
Anexo (`8ff5b30`, `1d5f168`) y `tests/test_reservation_counts.py` no existía. `git -c core.autocrlf=false apply
--check -v` con `--include="tests/*"` y con `--exclude="tests/*"`, sin error; después `apply --include="tests/*"` (RED)
y `apply --exclude="tests/*"` (GREEN). Después, `git hash-object` de los tres = las líneas `index` de destino
(`c35ff67`, `2ff5747`, `d0e8f5b`), y `git diff HEAD~1 HEAD` del commit comparado con `diff` contra el bloque extraído:
idéntico. Ningún archivo tocado lleva `\r` (0 en los tres). Ningún archivo de la fase se editó con `Edit`/`Write`: el
hook de `ruff` no los tocó.

## TDD

- **RED** (solo `tests/test_reservation_counts.py`), `python -m pytest -q -p no:cacheprovider`:
  `ImportError: cannot import name 'ReservationCounts' from 'app.repositories.reservation_repository'` ·
  `Interrupted: 1 error during collection` · `1 error in 0.65s`. Con `--continue-on-collection-errors`:
  `1217 passed, 58 warnings, 1 error in 108.79s (0:01:48)`. Lo que el plan espera (fila "I RED (E1)" y la fase I).
- **GREEN**, el módulo solo (`--no-cov`): `7 passed in 0.25s`.
- **Mutantes MI1 y MI2** (criterio de aceptación), cada uno en su copia nueva fuera del repo
  (`%TEMP%\be17i\mut\<mutante>`: los archivos de `git ls-files -z -co --exclude-standard` con la fase aplicada, 506;
  sin `.env`, `venv` ni `.git`; el script, `%TEMP%\be17i-scripts\mutants.py`, se niega a copiar un `.env` y a
  reutilizar una carpeta, y no borra nada), suite completa con `pytest -q -p no:cacheprovider`, cwd y `PYTHONPATH` = la
  copia, uno tras otro. Antes, una sonda en otra copia (`assert False, app.__file__`) imprimió
  `C:\Users\dalde\AppData\Local\Temp\be17i\mut\probe\app\__init__.py`: la copia importa su propio `app`. `diff -r` de
  cada copia contra el repo: en `app/`, solo la línea mutada (`435c435` en MI1, `441d440` en MI2); `tests/`, idéntico.

| Mutante | Cambio | Resultado |
|---|---|---|
| MI1 | la cuenta `pending` con `Reservation.status == ReservationStatus.pending` en lugar de `_in_status(ReservationStatusFilter.pending, now)` | muerto, `4 failed, 1220 passed, 58 warnings` (`test_every_reservation_counts_once_by_its_real_status`, `test_the_period_is_a_range_of_creation_days_in_colombia[from-the-13th]`, `[up-to-the-12th]`, `[only-the-13th]`) |
| MI2 | sin `.where(*_created_within(created_since, created_before))` en `count_by_status` | muerto, `4 failed, 1220 passed, 58 warnings` (`test_the_period_is_a_range_of_creation_days_in_colombia[from-the-13th]`, `[up-to-the-12th]`, `[only-the-13th]`, `[a-period-with-none]`) |

  Las dos cifras (`4 failed`) y los tests citados son los de la tabla del plan (Análisis, punto 10). Ningún cambio en
  el repo.

- **`test-sanitizer`** (solo como checklist, "Ecotur Enterprise Test Standards"): ningún mock (el reloj es el
  `monkeypatch` de `availability_rules.utc_now`, como en los módulos de E–H); paquetes, turistas y reservas salen de
  `persist_package`, `persist_user` y `persist_reservation`, y el servicio de `reservation_service`, todos de
  `tests/conftest.py` (B16); nombres en inglés; ninguna aserción sobre texto en español (solo valores de
  `ReservationCounts`, su suma y el enumerado `status`). Caminos: feliz (cada reserva cuenta una vez por su estado real,
  las dos `pending` vencidas como `expired`) y borde (sin reservas, cuatro ceros; cuatro períodos sobre los bordes de
  04:59 y 05:00 UTC; contar no escribe). Esta fase no tiene caminos de fallo propios (el servicio no lanza); los 422 y
  el guard van en J, como dice el plan. No se reescribió ninguna prueba.

## Diff del commit (`git show --stat HEAD` sobre `77e8bba`)

```
 app/repositories/reservation_repository.py |  47 +++++++++++++
 app/services/reservation_service.py        |  29 +++++++-
 tests/test_reservation_counts.py           | 102 +++++++++++++++++++++++++++++
 3 files changed, 177 insertions(+), 1 deletion(-)
```

## Compuerta de salida

`./venv/Scripts/python.exe scripts/check.py` completa, exit 0, primer intento (sin `DLL load failed` ni bloqueo de
Application Control; mypy sin `--soft`). Bloque RESUMEN literal:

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

Cifras literales: `95 files already formatted` · `All checks passed!` · `Success: no issues found in 90 source files`
· `Analyzed 65 files, 209 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente` ·
`1224 passed, 58 warnings in 125.99s (0:02:05)` · `TOTAL 1580 10 248 6 99.12%` · `41 files skipped due to complete
coverage.` Las 10 líneas sin cubrir son las de la línea base (`database.py` 31-35, `main.py` 88, `user_repository.py`
95, `user.py` 112 y 126, `tourist_services_service.py` 76 y 352); los dos archivos de `app` tocados, sin líneas sin
cubrir. Avisos: 58 → 58.

Archivos tocados, aparte: `python -m ruff format --check` → `3 files already formatted`; `python -m ruff check` →
`All checks passed!`; `python -m mypy` → `Success: no issues found in 3 source files`.

Ratchet: tests 1217 → 1224 (+7), cobertura 99.12 % → 99.12 %, contratos 4 → 4 kept, ruff 0 → 0, mypy 0 → 0 (90
archivos). Coincide con la fila "I GREEN (E1)" de "Qué medí" del plan (`95 files`, mypy `90`, `209 dependencies`,
`4 kept`, `TOTAL 1580 10 248 6 99.12%`, `1224 passed, 58 warnings`) y con el criterio de aceptación.

Comandos de la Verificación final en el punto intermedio de I (para quien audite): 1 → `3` (al final, 4); 2 → `26`,
`1`, `4` (al final, 27, 1, 4); 3 → `2` (al final, 3); 4 → `7` (al final, 8); 5 → `1`; 6 → `12` y `7` (como al final);
7 → `41`; 8 → `0` y `4` (como al final); 9 → `5`; 10 → `1`; 11 → `10` y `0`; 12 → `16` y `0`; 13 → `2` y `1`; 14 →
`0`; 15 → `3` (al final, 4); 16 → `9` y `13`; 17 → `5` con `--include=*.py` (como al final); 21 → `1`, `2` y `2`; 22 →
`0` (la parte de `app/models` y `alembic`).

## Residuales y dudas

- Ninguno nuevo en el código.
- Entorno (no bloqueante): las copias de los mutantes y la sonda siguen en `%TEMP%\be17i\mut`, los registros de RED y
  de la compuerta en `%TEMP%\be17i`, y el script en `%TEMP%\be17i-scripts`; no se borró nada. Los puede borrar David.
- Siguiente fase: `Fase_J` (Anexo J: `GET /reservas/por-estado`). Después de J, el paso **PG4** de David.
