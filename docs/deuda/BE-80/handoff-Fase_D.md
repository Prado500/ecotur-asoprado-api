# Handoff — BE-80 · Fase D (ADR-0033 y las líneas de estado de ADR-0026 y ADR-0027)

- **Commit de la fase:** `ac0c27e` — `docs(adr): add ADR-0033, availability_mode without a default` (mensaje extraído
  de `plan.md:403-417` sin la sangría; el cuerpo crudo del commit, `git cat-file -p HEAD` tras la cabecera, comparado
  con `diff`: idéntico, con el trailer). Padre: `cbe48c6`.
- **Rama:** `item/be-80`. Ejecutado el 17 dic 2026 por `fase-ejecutor`.
- **Rige E1** (`plan.md`, "Enmiendas aprobadas", notas 1 y 2): `<fecha>` = `17 dic 2026`, y el parche de dos frases de
  ADR-0033 se aplica después del Anexo D y antes de sustituir la fecha.

## Ritual de arranque

- `git status --short`: limpio. `git log --oneline -1`: `cbe48c6`.
- `current_target` = `Fase_D`.
- Vigencia de la línea base: `git fetch origin` correcto (refrescado). `Base develop` de `verificacion.md` (única
  entrada, línea 321): `9d6f60a`. `git rev-parse --short origin/develop` → `9d6f60a`;
  `git rev-parse --short $(git merge-base HEAD origin/develop)` → `9d6f60a`. Los dos coinciden.
- Compuerta antes de tocar nada (`./venv/Scripts/python.exe scripts/check.py`, exit 0, primer intento, sin bloqueo de
  Application Control): `100 files already formatted` · `All checks passed!` ·
  `Success: no issues found in 95 source files` · `Analyzed 67 files, 224 dependencies.` ·
  `Contracts: 4 kept, 0 broken.` · `Documentación coherente` · `1254 passed, 60 warnings in 49.82s` ·
  `TOTAL 1626 10 250 6 99.15%`. Igual que la salida de C; frente a la línea base de `verificacion.md` (1247, 99 archivos,
  mypy 94), +7 tests y +1 archivo, los de B y C. Nada peor.

## Archivos tocados

- `docs/adr/0033-la-base-rechaza-un-paquete-que-no-dice-su-modo.md` (nuevo).
- `docs/adr/0026-un-paquete-nace-sin-fechas-y-borrar-nunca-borra-reservas.md` (solo la línea de estado: +2 líneas).
- `docs/adr/0027-un-paquete-nace-con-su-modo-y-ninguna-peticion-abre-fechas-pasadas.md` (solo la línea de estado).

Método, sin ediciones a mano salvo la fecha:

1. El bloque `~~~~diff` del Anexo D (`plan.md:1164-1268`, 105 líneas) extraído al scratchpad;
   `git -c core.autocrlf=false apply --check` sin error; aplicado entero (D no tiene tests). `git hash-object` de los
   tres archivos → `23fd07c`, `5db6e59`, `26109b7`: los blobs de destino del Anexo D.
2. El parche de E1, nota 2 (`plan.md:1768-1791`, 24 líneas) extraído; `apply --check` sin error; aplicado.
   `git hash-object` de ADR-0033 → `dafdf5a`: el blob de destino del parche.
3. `<fecha>` → `17 dic 2026`, una vez en cada archivo (E1, nota 1), con tres reemplazos exactos.
4. Contraste independiente: `git archive HEAD docs/adr` en una copia del scratchpad, los dos parches aplicados y
   `sed 's/<fecha>/17 dic 2026/'`; `cmp` de los tres archivos contra el árbol → idénticos.

## Comprobaciones de la fase

- `grep -c "<fecha>" docs/adr/0033-*.md docs/adr/0026-*.md docs/adr/0027-*.md` → `0`, `0` y `0`.
- `ls docs/adr/0033-* | wc -l` → `1`; `grep -c "ADR-0033" docs/adr/0026-*.md docs/adr/0027-*.md` → `1` y `1`
  (comando 14 de la Verificación final).
- Ninguna línea pasa de 120 caracteres en los tres archivos (medido en caracteres con Python; `awk length` cuenta
  bytes y da falsos 121-123 en líneas con tildes, cuatro de ellas preexistentes en ADR-0027).
- Sin `\r` en los tres archivos.
- En ADR-0026 y ADR-0027 solo cambia la línea de estado (diff del commit: `@@ -2,6 +2,8 @@` y `@@ -1,6 +1,8 @@`).

## Diff del commit (`git show --stat --format= ac0c27e`)

```
 ...ace-sin-fechas-y-borrar-nunca-borra-reservas.md |  2 +
 ...-modo-y-ninguna-peticion-abre-fechas-pasadas.md |  4 +-
 ...-base-rechaza-un-paquete-que-no-dice-su-modo.md | 72 ++++++++++++++++++++++
 3 files changed, 77 insertions(+), 1 deletion(-)
```

## Compuerta de salida

`./venv/Scripts/python.exe scripts/check.py` completa, exit 0, primer intento, sin bloqueo de Application Control.
Cifras: `Python 3.14.3` · `100 files already formatted` · `All checks passed!` ·
`Success: no issues found in 95 source files` · `Analyzed 67 files, 224 dependencies.` ·
`Capas: api | cli -> services -> repositories -> models KEPT` · `Los servicios no conocen el transporte HTTP KEPT` ·
`Los repositorios solo conocen SQLAlchemy y los modelos KEPT` ·
`Los modelos y los schemas no dependen de capas superiores KEPT` · `Contracts: 4 kept, 0 broken.` ·
`Documentación coherente (reglas: R1 comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).` ·
`Required test coverage of 92.0% reached. Total coverage: 99.15%` · `1254 passed, 60 warnings in 50.35s`.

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

La comprobación literal del plan, `./venv/Scripts/python.exe scripts/check.py --no-tests` → exit 0:
`100 files already formatted` · `All checks passed!` · `Success: no issues found in 95 source files` ·
`Contracts: 4 kept, 0 broken.` · `Documentación coherente (…)` · `Compuerta superada.` Es lo que el plan midió para D.

Ratchet contra la línea base: tests 1247 → 1254 (0 fallidos; los +7 son de B y C, D no añade); cobertura 99,15 % →
99,15 %; contratos 4 kept → 4 kept; ruff 0 → 0; mypy 0 → 0 (95 archivos, los de C). Ninguna cifra baja. La fase no
toca Python: `ruff` y `mypy` sobre archivos tocados no aplican.

## Verificación final, lo que mueve D (medido sobre `ac0c27e`)

- 14: `ls docs/adr/0033-* | wc -l` → `1`; `ADR-0033` en ADR-0026 y ADR-0027 → `1` y `1`; `<fecha>` → `0`, `0` y `0`.
- 15: `git log --format=%s 30ad787..HEAD | grep -c '!:'` → `0`.
- 16: 12 archivos desde `30ad787`: los 9 del corte más los 3 de `docs/adr` de esta fase.

## test-sanitizer (solo como checklist)

No aplica: la fase no tiene tests (documentación, plan: "Tests (RED primero): no aplica").

## Residuales y dudas

- Ninguno nuevo. ADR-0033 cita la migración `b81a3e6f0c52` y el comportamiento de la fase F, que aún no existen en el
  árbol; es lo que el plan ordena (D no depende de nada; F la escribe).
- Fuera de alcance, sin tocar: `AGENTS.md` (R1), `docs/CONTEXT.md` y el backlog.
- Siguiente: `Fase_E`.
