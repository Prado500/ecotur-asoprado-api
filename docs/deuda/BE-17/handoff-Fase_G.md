# Handoff — BE-17 · Fase G (el listado del admin con cinco filtros, en el modelo, el repositorio y el servicio)

- **Commit de la fase:** `8fa4f4a` — `feat(reservations): filter the platform's reservations for an admin`
  (mensaje exacto del plan, `plan.md:773-789` sin la sangría de dos espacios, con el trailer `Co-Authored-By`; pasado a
  `git commit -F` desde un archivo extraído con `sed`, fuera del repo; `git cat-file commit HEAD` sin la cabecera,
  comparado con `cmp` contra ese archivo: idéntico, 774 bytes).
- **Rama:** `item/be-17`. Ejecutado el 14 dic 2026 por `fase-ejecutor`.
- **Precondición:** PG2 corrido por David el 14 dic (sección final de `handoff-Fase_F.md`, commit `3bb553a`). La fase G
  no necesita PostgreSQL; el siguiente paso de David es **PG3, después de H**.

## Ritual de arranque

- `git status --short`: limpio. `git log --oneline -1`: `3bb553a` (PG2 registrado tras F).
- `current_target` = `Fase_G`.
- Vigencia de la línea base: `git fetch origin` correcto (sin salida de error; refrescado). `Base develop` de
  `verificacion.md` (única entrada, `:187`): `ff8ae62`. `git rev-parse --short origin/develop` → `ff8ae62`;
  `git rev-parse --short $(git merge-base HEAD origin/develop)` → `ff8ae62`. Los dos coinciden.
- Compuerta antes de tocar nada (`./venv/Scripts/python.exe scripts/check.py`, exit 0, primer intento, sin
  `DLL load failed` ni bloqueo de Application Control): `93 files already formatted` · `All checks passed!` ·
  `Success: no issues found in 88 source files` · `Analyzed 65 files, 208 dependencies.` ·
  `Contracts: 4 kept, 0 broken.` · `Documentación coherente` · `1182 passed, 53 warnings in 113.34s (0:01:53)` ·
  `TOTAL 1507 10 228 6 99.08%`. Igual que la salida de la fase F; frente a la línea base de `verificacion.md`
  (1111 passed, 99.02 %, mypy 0 en 86, 4 kept), mejor o igual.

## Archivos tocados

- `app/models/reservation.py`: `ReservationStatusFilter` (`pending`, `confirmed`, `cancelled`, `expired`, `live`; no se
  guarda; `# noqa: UP042 (backlog D2)` como `ReservationGroup`).
- `app/repositories/reservation_repository.py`: imports de `ReservationStatusFilter` y `User`; `_in_status` (`live` →
  `_holds_its_date`; `pending` → columna `pending` y `_holds_its_date`; `expired` → `_expired_in_fact`; `confirmed` y
  `cancelled` → la columna); `_created_within` (`[since, before)`, un extremo ausente no filtra); `list_matching`
  (cinco filtros, la cédula con `user_id IN (SELECT id FROM users WHERE cedula = …)` sin condición sobre `deleted_at`,
  `selectinload` del turista y del paquete, `order_by(Reservation.id.desc())`, `limit`/`offset`, y `_listed` para el
  estado real).
- `app/services/reservation_service.py`: imports `UTC`, `datetime`, `time` y `ReservationStatusFilter`;
  `_midnight_in_colombia`, `_creation_bounds` (un día de creación de Colombia → `[desde, hasta)` en UTC) y
  `matching_reservations` (lee `availability_rules.utc_now()` y delega en `list_matching`).
- `tests/test_reservation_listing.py` (nuevo): fixture `platform` (dos turistas, uno en la papelera; un admin; dos
  paquetes con nombres distintos; cinco reservas creadas en los bordes del día de Colombia) y 11 funciones, 21 casos.

Método: el bloque `~~~~diff` del Anexo G (`plan.md:3245-3757`, 513 líneas, ningún `\r`) extraído a un archivo fuera
del repo. Antes de aplicar, `git hash-object` de los tres archivos existentes coincide con las líneas `index` del
Anexo (`17c1e7b`, `bd5b7e3`, `5e1aab6`). `git -c core.autocrlf=false apply --check -v` con `--include="tests/*"` y con
`--exclude="tests/*"`, sin error; después `apply --include="tests/*"` (RED) y `apply --exclude="tests/*"` (GREEN).
Después, `git hash-object` de los cuatro archivos = las líneas `index` de destino (`1efbc4e`, `8ff5b30`, `1d5f168`,
`2613af1`), y `git diff HEAD~1 HEAD` del commit comparado con `diff` contra el bloque extraído: idéntico. Ningún
archivo tocado lleva `\r` (contado byte a byte: 0 en los cuatro). Ningún archivo de la fase se editó con
`Edit`/`Write`: el hook de `ruff` no los tocó.

## TDD

- **RED** (solo `tests/test_reservation_listing.py`), `python -m pytest -q -p no:cacheprovider`:
  `ImportError: cannot import name 'ReservationStatusFilter' from 'app.models.reservation'` ·
  `Interrupted: 1 error during collection` · `1 error in 0.67s`. Con `--continue-on-collection-errors`:
  `1182 passed, 53 warnings, 1 error in 103.25s (0:01:43)`. Lo que el plan espera (fila "G RED (E1)").
- **GREEN**, el módulo solo (`--no-cov`): `21 passed in 0.58s` (los 21 del plan).
- **Mutantes MG1–MG8** (criterio de aceptación), cada uno en su copia nueva fuera del repo
  (`%TEMP%\be17g\mut\<mutante>`: los archivos de `git ls-files -z -co --exclude-standard` con la fase aplicada, 502;
  sin `.env`, `venv` ni `.git`; el script se niega a copiar un `.env` y a reutilizar una carpeta, y no borra nada),
  suite completa con `pytest -q`, cwd y `PYTHONPATH` = la copia, uno tras otro. Antes, una sonda en otra copia
  (`assert False, app.__file__`) imprimió `C:\Users\dalde\AppData\Local\Temp\be17g\mut\probe\app\__init__.py`: la
  copia importa su propio `app`. `diff -r` de cada copia contra el repo: en `app/`, solo la línea mutada; `tests/`,
  idéntico.

| Mutante | Cambio | Resultado |
|---|---|---|
| MG1 | la subconsulta de la cédula con `User.deleted_at.is_(None)` | muerto, `2 failed, 1201 passed, 53 warnings` (`test_the_cedula_filter_finds_the_reservations_of_its_tourist[a-tourist-in-the-recycle-bin]`, `test_the_filters_combine`) |
| MG2 | `_in_status(pending)` → `Reservation.status == _PENDING` | muerto, `1 failed, 1202 passed, 53 warnings` (`test_the_status_filter_reads_the_real_status[pending-means-payable]`) |
| MG3 | `_in_status(live)` → `Reservation.status.in_([_PENDING, ReservationStatus.confirmed])` | muerto, `1 failed, 1202 passed, 53 warnings` (`test_the_status_filter_reads_the_real_status[live]`) |
| MG4 | `_midnight_in_colombia` → `datetime.combine(day, time.min, UTC)` | muerto, `3 failed, 1200 passed, 53 warnings` (`test_a_day_of_creation_is_a_day_in_colombia[from-the-13th]`, `[up-to-the-12th]`, `[only-the-13th]`) |
| MG5 | `before = … _midnight_in_colombia(last)` | muerto, `2 failed, 1201 passed, 53 warnings` (`test_a_day_of_creation_is_a_day_in_colombia[up-to-the-12th]`, `[only-the-13th]`) |
| MG6 | `order_by(Reservation.id.asc())` | muerto, `14 failed, 1189 passed, 53 warnings` (`test_with_no_filter_every_reservation_comes_newest_first`, `test_the_cedula_filter_finds_the_reservations_of_its_tourist[an-active-tourist]`, … `test_a_page_is_a_slice_of_the_same_order`) |
| MG7 | `.options(selectinload(Reservation.service))` (sin el turista) | muerto, `1 failed, 1202 passed, 53 warnings` (`test_each_row_shows_the_real_status_and_its_tourist`) |
| MG8 | `.options(selectinload(Reservation.user))` (sin el paquete) | muerto, `1 failed, 1202 passed, 53 warnings` (`test_each_row_comes_with_its_own_package`) |

  Las ocho cifras y los tests citados son los de la tabla del plan (Análisis, punto 10). Ningún cambio en el repo.

- **`test-sanitizer`** (solo como checklist, "Ecotur Enterprise Test Standards"): ningún mock (el reloj es el
  `monkeypatch` de `availability_rules.utc_now`, como en los módulos de E y F); turistas, admin, paquetes, reservas y
  servicio salen de `persist_user`, `persist_package`, `persist_reservation` y `reservation_service` de
  `tests/conftest.py`, compuestos en el fixture `platform` del módulo; nombres en inglés; ninguna aserción sobre texto
  en español (ids, enumerados y los nombres de paquete que el propio test siembra). Caminos: feliz (sin filtros, la
  cédula de una activa, el paquete, los rangos, las combinaciones, la página), fallo (cédula y paquete de nadie →
  vacío; la cédula de un admin → vacío) y borde (la papelera, la `pending` vencida sin marcar, 04:59/05:00 UTC en
  Bogotá, un extremo solo). Estado: el test del estado real lee la fila tras `expunge_all` y afirma que la columna
  sigue `pending`. La autorización es de H (la ruta). No se reescribió ninguna prueba.

## Diff del commit (`git show --stat HEAD` sobre `8fa4f4a`)

```
 app/models/reservation.py                  |  21 +++
 app/repositories/reservation_repository.py | 102 ++++++++++++-
 app/services/reservation_service.py        |  89 ++++++++++-
 tests/test_reservation_listing.py          | 231 +++++++++++++++++++++++++++++
 4 files changed, 440 insertions(+), 3 deletions(-)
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

Cifras literales: `94 files already formatted` · `All checks passed!` · `Success: no issues found in 89 source files`
· `Analyzed 65 files, 209 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente` ·
`1203 passed, 53 warnings in 108.85s (0:01:48)` · `TOTAL 1552 10 248 6 99.11%`. Las 10 líneas sin cubrir son las de
la línea base (`database.py` 31-35, `main.py` 85, `user_repository.py` 95, `user.py` 112 y 126,
`tourist_services_service.py` 76 y 352); los tres archivos de `app` tocados, sin líneas sin cubrir (entre los
`41 files skipped due to complete coverage`). Avisos: 53, como antes (la fase no tiene tests HTTP).

Archivos tocados, aparte: `python -m ruff format --check` → `4 files already formatted`; `python -m ruff check` →
`All checks passed!`; `python -m mypy` → `Success: no issues found in 4 source files`.

Ratchet: tests 1182 → 1203 (+21), cobertura 99.08 % → 99.11 %, contratos 4 → 4 kept, ruff 0 → 0, mypy 0 → 0 (89
archivos). Coincide con la fila "G GREEN (E1)" de "Qué medí" del plan (`94 files`, mypy `89`, `209 dependencies`,
`4 kept`, `TOTAL 1552 10 248 6 99.11%`, `1203 passed, 53 warnings`) y con el criterio de aceptación.

Comandos de la Verificación final en el punto intermedio de G (para quien audite): 1 → `2` (al final, 4); 2 → `25`,
`1`, `4` (al final, 27, 1, 4); 3 → `1` (al final, 3); 4 → `6` (al final, 8); 5 → `1`; 6 → `11` y `6` (al final, 12 y
7); 7 → `39` (al final, 41); 8 → `0` y `0` (al final, 0 y 4); 9 → `5`; 10 → `1`; 11 → `10` y `0` (como al final);
12 → `11` y `0` (al final, 16 y 0); 13 → `2` y `1`; 14 → `0`; 15 → `2` (al final, 4); 16 → `9` y `13`; 17 → `8` con
el comando tal cual (cuenta también los `.pyc` de `tests/__pycache__`), `4` con `--include=*.py` (`conftest.py`,
`test_own_reservations.py`, `test_reservation_availability.py`, `test_reservation_listing.py`; el plan mide 5 al
final); 21 → `1`, `2` y `2` (como al final); 22 → `0`.

## Residuales y dudas

- Ninguno nuevo en el código.
- Entorno (no bloqueante): las copias de los mutantes y la sonda siguen en `%TEMP%\be17g\mut` (y el script y los
  registros en `%TEMP%\be17g`); no se borró nada. Las puede borrar David. El hook de `ruff` de `.claude/settings.json`
  actuó también sobre ese script, fuera del repo, al escribirlo; no tocó ningún archivo del repo.
- El comando 17 de la Verificación final, en un árbol con `tests/__pycache__`, cuenta los `.pyc`: en el repo da más
  que en las copias del plan (que no los tienen). No es de esta fase; lo anoto para quien corra la Verificación final.
- Siguiente fase: `Fase_H` (Anexo H: `GET /reservas/` para admin y superadmin). Después de H, el paso **PG3** de David
  contra PostgreSQL.
