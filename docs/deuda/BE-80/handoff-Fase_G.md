# Handoff — BE-80 · Fase G (un test vigila que las migraciones tengan una sola cabeza)

- **Commit de la fase:** `8506b85` — `test(db): check that the migrations have a single head` (mensaje extraído de
  `plan.md:1811-1821`, E1 nota 3, sin la sangría de cinco espacios; el cuerpo crudo del commit, `git cat-file -p HEAD`
  tras la cabecera, comparado con `diff`: idéntico, con el trailer). Padre: `cf8756c`.
- **Rama:** `item/be-80`. Ejecutado el 17 dic 2026 por `fase-ejecutor`. Es la última fase del plan (A a F, y G por E1).

## Ritual de arranque

- `git status --short`: limpio. `git log --oneline -1`: `cf8756c`.
- `current_target` = `Fase_G`.
- Vigencia de la línea base: `git fetch origin` correcto (refrescado). `Base develop` de `verificacion.md` (única
  entrada, línea 321): `9d6f60a`. `git rev-parse --short origin/develop` → `9d6f60a`;
  `git rev-parse --short $(git merge-base HEAD origin/develop)` → `9d6f60a`. Los dos coinciden.
- Compuerta antes de tocar nada (`./venv/Scripts/python.exe scripts/check.py`, exit 0, primer intento, sin bloqueo de
  Application Control): `101 files already formatted` · `All checks passed!` ·
  `Success: no issues found in 96 source files` · `Analyzed 67 files, 224 dependencies.` ·
  `Contracts: 4 kept, 0 broken.` · `Documentación coherente` · `1262 passed, 60 warnings in 121.00s (0:02:01)` ·
  `TOTAL 1626 10 250 6 99.15%`. Igual que la salida de F; frente a la línea base de `verificacion.md` (1247, 99
  archivos, mypy 94), +15 tests y +2 archivos, los de B, C y F. Nada peor.

## Archivos tocados (el único de la fase)

- `tests/test_migration_chain.py` (nuevo)

Método, sin edición a mano: el bloque `~~~~diff` del Anexo G (`plan.md:1827-1850`, 24 líneas) extraído a
`C:\Users\dalde\AppData\Local\Temp\be80-faseG\anexoG.diff`; `git -c core.autocrlf=false apply --check --verbose` →
`Checking patch tests/test_migration_chain.py...`, sin error; aplicado después del RED. `git hash-object` del archivo
en el árbol y `git rev-parse --short HEAD:tests/test_migration_chain.py` → `3f3c155`, el blob de destino del Anexo.

## Diff del commit (`git show --stat --format= 8506b85`)

```
 tests/test_migration_chain.py | 18 ++++++++++++++++++
 1 file changed, 18 insertions(+)
```

## RED (el mutante MC6, como define E1)

El test es una guarda y pasa con la cadena bien formada; su RED es MC6: el `down_revision` de `b80a1d4c7e29` pasa de
`'b70a4c1e2d93'` a `'b19c3f5a7b32'`. Copias `git archive` en `C:\Users\dalde\AppData\Local\Temp\be80-faseG\`, cada una
con el Anexo G aplicado y sin `.env` (comprobado: `0` en las cuatro): `g0` (HEAD `cf8756c`), `mc6` (`g0` con MC6),
`c0` (C, `c3489c1`) y `cmc6` (`c0` con MC6). La mutación, un `sed` de una línea que aparecía una sola vez (`grep -c` →
`1`); `diff -r` contra la copia sin mutar: solo la línea 15 de la migración. Comando, cwd = la copia:
`/c/projects/ecotur-asoprado/venv/Scripts/python.exe -B -m pytest -p no:cacheprovider --no-cov -q -rfE
tests/test_migration_chain.py`.

```
=== mc6
>       assert len(heads) == 1
E       AssertionError: assert 2 == 1
E        +  where 2 = len(['b70a4c1e2d93', 'b81a3e6f0c52'])
FAILED tests/test_migration_chain.py::test_the_migrations_have_a_single_head
1 failed in 2.11s
=== cmc6
E       AssertionError: assert 2 == 1
E        +  where 2 = len(['b70a4c1e2d93', 'b80a1d4c7e29'])
FAILED tests/test_migration_chain.py::test_the_migrations_have_a_single_head
1 failed in 0.28s
=== g0
1 passed in 0.10s
=== c0
1 passed in 0.10s
```

Es el RED de E1 (`assert 2 == 1`, `1 failed`), sobre HEAD y sobre C. Las cabezas que lista son las de cada copia, así
que el test leyó el `alembic/` de la copia. Suite completa sobre `mc6` (`--no-cov`): `FAILED
tests/test_migration_chain.py::test_the_migrations_have_a_single_head` · `1 failed, 1262 passed, 60 warnings in
110.02s`. **MC6 deja de estar vivo** (antes de G, el plan lo medía `1254 passed` sobre C).

GREEN en el árbol, solo el test: `1 passed in 0.10s`.

## Compuerta de salida

`./venv/Scripts/python.exe scripts/check.py` completa, exit 0, primer intento, sin bloqueo de Application Control.
Cifras: `Python 3.14.3` · `102 files already formatted` · `All checks passed!` ·
`Success: no issues found in 97 source files` · `Analyzed 67 files, 224 dependencies.` ·
`Capas: api | cli -> services -> repositories -> models KEPT` · `Los servicios no conocen el transporte HTTP KEPT` ·
`Los repositorios solo conocen SQLAlchemy y los modelos KEPT` ·
`Los modelos y los schemas no dependen de capas superiores KEPT` · `Contracts: 4 kept, 0 broken.` ·
`Documentación coherente (reglas: R1 comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).` ·
`Required test coverage of 92.0% reached. Total coverage: 99.15%` · `1263 passed, 60 warnings in 115.42s (0:01:55)`.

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

Sobre el archivo tocado: `python -m ruff check` → `All checks passed!`; `ruff format --check` →
`1 file already formatted`; `python -m mypy` → `Success: no issues found in 1 source file`.

Ratchet contra la línea base: tests 1247 → 1263 (0 fallidos; +1 de B, +6 de C, +8 de F, +1 de G); cobertura 99,15 % →
99,15 %; contratos 4 kept → 4 kept; ruff 0 → 0 (99 → 102 archivos); mypy 0 → 0 (94 → 97 archivos). Ninguna cifra
baja. Es el criterio de aceptación de E1 (`1263 passed, 60 warnings`, 99,15 %, 102 archivos, mypy 97).

`./venv/Scripts/python.exe -m alembic heads` → `b81a3e6f0c52 (head)`.

**Punto de corte con G, medido** (E1 lo daba deducido de C más uno): `scripts/check.py` sobre la copia `c0` (C con el
Anexo G), con el venv del repositorio por ruta → exit 0 ·
`Raíz del repo: C:\Users\dalde\AppData\Local\Temp\be80-faseG\c0` · `101 files already formatted` ·
`All checks passed!` · `Success: no issues found in 96 source files` · `Contracts: 4 kept, 0 broken.` ·
`Documentación coherente` · `1255 passed, 60 warnings in 120.40s (0:02:00)` · `TOTAL 1626 10 250 6 99.15%` ·
`Compuerta superada.` Coincide con lo deducido.

## Verificación final (medida sobre `8506b85`, con los cambios de E1, nota 4)

- 1: `0`. 2: `0`. 3: `30`. 4: `tests/test_reservations_schema.py:5`, `tests/test_service_availability_schema.py:3`.
  5: `6`. 6: `1`.
- 7: `ls alembic/versions/*.py | wc -l` → `15`; `alembic heads` → `b81a3e6f0c52 (head)`.
- 8: `0`. 9: `0` y `0`.
- 10: `0` y `0`. 11: `0`.
- 12: `1` en cada uno de los cinco archivos. 13: `2`.
- 14: ADR-0033 → `1`; `ADR-0033` en ADR-0026 y ADR-0027 → `1` y `1`; `<fecha>` → `0`, `0` y `0`.
- 15: `0`.
- 16: `18` archivos desde `30ad787` (`uniq -c` por raíz): alembic 2, app 4, docs 3 (`docs/adr`), tests 9. Es el 18
  de E1.
- 17: la compuerta de arriba (`1263 passed`, 99,15 %, `102 files`, mypy 0 en `97`, `4 kept`).
- 18: `grep -c "def test_the_migrations_have_a_single_head" tests/test_migration_chain.py` → `1`.

## test-sanitizer (solo como checklist, "Ecotur Enterprise Test Standards")

1. Mocks: ninguno. 2. Fixtures DRY: no hay usuarios ni tokens; el test lee `alembic/` desde su propia ruta, como los
tests de migración (`MIGRATION`/`VERSIONS`). 3. Inglés: nombre, constante, docstrings y aserción. 4. Contratos JSON y
5. ABAC: no aplican. AGENTS §5: la aserción compara un número de cabezas, ningún texto. Es una guarda de un solo caso,
como la definió E1; "cualquier otra comprobación de la cadena" está fuera de alcance por E1, así que no se añadieron
casos. Cumple; nada reescrito.

## Residuales y dudas

- **R2 del plan: hecho por G** (E1, nota 4).
- **Pendiente de David:** su ronda PG0 a PG-fin contra PostgreSQL (plan, "Pasos de David contra PostgreSQL"; E1,
  nota 6). Este ejecutor no la corrió, no tocó ninguna base real ni leyó `.env`.
- **Pendiente de David tras la última auditoría** (plan, R1): los dos textos de AGENTS §3; ninguna fase toca
  `AGENTS.md`.
- Las copias de esta fase (`C:\Users\dalde\AppData\Local\Temp\be80-faseG\{g0,mc6,c0,cmc6}`, el parche, el mensaje del
  commit y las salidas de la compuerta) quedan fuera del repositorio; no se borró ninguna carpeta.
- Sin dudas sobre el plan. `current_target` → `null`: no quedan fases.
