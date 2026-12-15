# Handoff — BE-17 · Fase K (los README muestran cómo se consultan las reservas)

- **Commit de la fase:** `d9f3df5` — `docs(readme): show how reservations are read` (mensaje exacto del plan,
  `plan.md:898-906` sin la sangría de dos espacios, con el trailer `Co-Authored-By`; pasado a `git commit -F` desde un
  archivo extraído con `sed`, fuera del repo; `git cat-file commit HEAD` sin la cabecera, comparado con `cmp` contra
  ese archivo: idéntico, 433 bytes).
- **Rama:** `item/be-17`. Ejecutado el 15 dic 2026 por `fase-ejecutor`.
- **Es la última fase del plan:** `current_target` queda en `null`, como en los ítems cerrados.

## Ritual de arranque

- `git status --short`: limpio. `git log --oneline -1`: `4047924` (PG4 en la bitácora y en `handoff-Fase_J.md`).
  Entre `d077afa` (progreso de J) y esta fase hay tres commits que no son de ninguna fase: `d4dd3ea` (auditoría de J,
  `gaps.md`), `14df6c1` (el parche de E3, punto 2, solo `tests/test_reservation_counts.py`, 1 línea) y `4047924`
  (`docs/bitacora/2026-12-15.md` y `handoff-Fase_J.md`). Ninguno toca los README.
- `current_target` = `Fase_K`.
- Vigencia de la línea base: `git fetch origin` correcto (exit 0; refrescado). `Base develop` de `verificacion.md`
  (única entrada, `:187`): `ff8ae62`. `git rev-parse --short origin/develop` → `ff8ae62`;
  `git rev-parse --short $(git merge-base HEAD origin/develop)` → `ff8ae62`. Los dos coinciden.
- Compuerta antes de tocar nada (`./venv/Scripts/python.exe scripts/check.py`, exit 0, primer intento, sin
  `DLL load failed` ni bloqueo de Application Control): `95 files already formatted` · `All checks passed!` ·
  `Success: no issues found in 90 source files` · `Analyzed 65 files, 209 dependencies.` ·
  `Contracts: 4 kept, 0 broken.` · `Documentación coherente` · `1234 passed, 60 warnings in 146.85s (0:02:26)` ·
  `TOTAL 1592 10 248 6 99.13%`. Igual que la salida de J (con el docstring de E3 ya corregido, como midió E3, punto
  3); frente a la línea base de `verificacion.md` (1111 passed, 99.02 %, mypy 0 en 86, 4 kept), mejor o igual.

## Archivos tocados

- `README.md`: en "Public Routes", `GET /servicios/{id}/disponibilidad?date_from=2027-01-01&date_to=2027-01-31`;
  después del párrafo de `POST /reservas/`, `GET /reservas/mias?group=upcoming&limit=20&offset=0`,
  `GET /reservas/?status=live&date_from=2027-01-01&date_to=2027-01-31`,
  `GET /reservas/por-estado?created_from=2026-12-01&created_to=2026-12-31` y un párrafo sobre el estado real, la
  paginación, `service_id` y `service_name`, la `cedula` y `tourist_deleted_at`, el `[]` de un filtro sin
  coincidencias, el día de creación en Colombia y el 422 del rango invertido.
- `README.es.md`: lo mismo en español, en "Rutas Públicas" y tras el párrafo de `POST /reservas/`.

Método: el bloque `~~~~diff` del Anexo K (`plan.md:4521-4570`, 50 líneas, ningún `\r`) extraído a un archivo fuera
del repo. Antes de aplicar, `git hash-object` de los dos README coincide con las líneas `index` del Anexo
(`a00499c` en `README.es.md`, `63935ab` en `README.md`); ninguno lleva `\r`. `git -c core.autocrlf=false apply
--check -v`, sin error; después `git -c core.autocrlf=false apply`. Después, `git hash-object` = las líneas `index`
de destino (`9fd54bb`, `c148815`), sin `\r`, y `git diff HEAD~1 HEAD` del commit comparado con `cmp` contra el
bloque extraído: idéntico byte a byte. Ningún README se editó con `Edit`/`Write`.

## Tests

- **RED:** no aplica (el plan, fase K: "Tests (RED primero): no aplica"). Ningún archivo de `tests/` tocado.
- **Comprobación del plan:** `grep -c "/reservas/\|disponibilidad" README.md README.es.md` → antes `2` y `2`; después
  `6` y `6`. Lo que el plan espera.
- **`test-sanitizer`:** no aplica; la fase no toca pruebas y no se reescribió ninguna.

## Diff del commit (`git show --stat HEAD` sobre `d9f3df5`)

```
 README.es.md | 7 +++++++
 README.md    | 7 +++++++
 2 files changed, 14 insertions(+)
```

## Compuerta de salida

`./venv/Scripts/python.exe scripts/check.py` completa, con los README aplicados (el mismo árbol que se commiteó),
exit 0, primer intento (sin `DLL load failed` ni bloqueo de Application Control; mypy sin `--soft`). Bloque RESUMEN
literal:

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
· `Analyzed 65 files, 209 dependencies.` · `Contracts: 4 kept, 0 broken.` · `Documentación coherente (reglas: R1
comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).` ·
`1234 passed, 60 warnings in 144.91s (0:02:24)` · `TOTAL 1592 10 248 6 99.13%`. Las 10 líneas sin cubrir son las de
la línea base: `app\db\database.py` 31-35 · `app\main.py` 88 · `app\repositories\user_repository.py` 95 ·
`app\schemas\user.py` 112, 126 · `app\services\tourist_services_service.py` 76, 352.

`ruff` y `mypy` sobre los archivos tocados: no aplican (dos `.md`, ningún `.py`).

Ratchet: tests 1234 → 1234, cobertura 99.13 % → 99.13 %, contratos 4 → 4 kept, ruff 0 → 0, mypy 0 → 0 (90
archivos). Coincide con la fila "K = estado final (E1)" de "Qué medí" del plan y con el criterio de aceptación
(`1234 passed`, sin cambios).

## Verificación final (`plan.md:1152-1198`), en Git Bash, después del commit

| # | Esperado por el plan | Medido |
|---|---|---|
| 1 | 4 | `4` |
| 2 | 27; 1; 4 | `27`; `1`; `4` |
| 3 | 3 | `3` |
| 4 | 8 | `8` |
| 5 | 1 | `1` |
| 6 | 12 y 7 | `12` y `7` |
| 7 | 41 | `41` |
| 8 | 0; 4 | `0`; `4` |
| 9 | 5 | `5` |
| 10 | 1 | `1` |
| 11 | 10; 0 | `10`; `0` |
| 12 | 16; 0 | `16`; `0` |
| 13 | 2; 1 | `2`; `1` |
| 14 | 0 | `0` |
| 15 | 4 | `4` |
| 16 | 9; 13 | `9`; `13` |
| 17 | 5 (con `--include=*.py`, E3, punto 1) | `5` (sin el filtro, `10`: los `.pyc` de `tests/__pycache__/`) |
| 18 | 1; 0 y 0 | `1`; `0` y `0` |
| 19 | 6 y 6 | `6` y `6` |
| 20 | 19 (app 8, tests 7, docs/adr 2, README 2) | `19`: `app` 8, `tests` 7, `docs` 2, `README.md` 1, `README.es.md` 1 |
| 21 | 1; 2; 2 | `1`; `2`; `2` |
| 22 | 0; 0 y 0 | `0`; `0` y `0` |
| 23 | la compuerta | la de arriba: exit 0, `1234 passed`, 99.13 %, `95 files`, mypy 0 en 90, `4 kept` |

E3, punto 2, comprobación: `grep -c "seven tourists" tests/test_reservation_counts.py` → `1`;
`grep -rn --include=*.py "four tourists" tests app | wc -l` → `0`.

## Residuales y dudas

- Ninguno nuevo. Las notas de versión quedan fuera (fase K, "Fuera de alcance": PR `chore(release)`, ADR-0025).
- Pendiente según el flujo (AGENTS §8): la auditoría de K (`/auditar BE-17 Fase_K`), que corre la Verificación
  final y la compuerta; después, el PR lo abre David.
- Entorno (no bloqueante): el bloque extraído, el mensaje del commit, los diff de comparación y los registros de las
  dos compuertas están en `%TEMP%\be17k`; no se borró nada. Los puede borrar David.
