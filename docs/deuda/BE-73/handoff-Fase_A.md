# Handoff — BE-73 · Fase A (ADR-0027 y la línea de estado de ADR-0026)

- **Commit de la fase:** `d557df5` `docs(adr): add ADR-0027 on the mode a package is born with` (mensaje exacto del plan).
- **Rama:** `item/be-73`. HEAD de partida: `9361693` (aprobación del plan con E0). Árbol limpio al empezar.
- **Línea base vigente:** `git fetch origin` correcto; `git rev-parse --short origin/develop` → `b481654`;
  `git rev-parse --short $(git merge-base HEAD origin/develop)` → `b481654`; `Base develop` de `verificacion.md`
  (línea 125, la única registrada) → `b481654`. Coinciden.

## Archivos tocados

- `docs/adr/0027-un-paquete-nace-con-su-modo-y-ninguna-peticion-abre-fechas-pasadas.md` (nuevo).
- `docs/adr/0026-un-paquete-nace-sin-fechas-y-borrar-nunca-borra-reservas.md` (solo la línea 3, de estado).

## Cómo se escribió

Con un script que extrae los bloques del Anexo A de `plan.md` (líneas 908–1058 para ADR-0027; 1064 y 1070–1071 para
ADR-0026), comprueba que hay exactamente un `<fecha>` en el texto de ADR-0027 y que la línea 3 de ADR-0026 es la vieja
que da el Anexo, y sustituye `<fecha>` por `7 dic 2026` (E0.1). LF en los dos archivos, como el plan.

Comprobación de que ADR-0027 es el Anexo A salvo la fecha:

```
$ sed -n '908,1058p' docs/deuda/BE-73/plan.md | diff - docs/adr/0027-…md
3c3
< - **Estado:** aceptado (David, <fecha>, al aprobar el plan de BE-73)
---
> - **Estado:** aceptado (David, 7 dic 2026, al aprobar el plan de BE-73)
```

Criterio de aceptación del plan:

```
$ grep -c "<fecha>" docs/adr/0027-*.md docs/adr/0026-*.md
docs/adr/0027-un-paquete-nace-con-su-modo-y-ninguna-peticion-abre-fechas-pasadas.md:0
docs/adr/0026-un-paquete-nace-sin-fechas-y-borrar-nunca-borra-reservas.md:0
```

## Diff del commit (`git show --stat d557df5`)

```
 ...ace-sin-fechas-y-borrar-nunca-borra-reservas.md |   3 +-
 ...-modo-y-ninguna-peticion-abre-fechas-pasadas.md | 151 +++++++++++++++++++++
 2 files changed, 153 insertions(+), 1 deletion(-)
```

En ADR-0026 (`git diff` antes del commit):

```
-- **Estado:** aceptado (David, 1 dic 2026, al aprobar el plan de BE-19 con E0)
+- **Estado:** aceptado (David, 1 dic 2026, al aprobar el plan de BE-19 con E0). **Superado parcialmente por ADR-0027**
+  (7 dic 2026): el punto 1 (un paquete nuevo nace en `date_ranges` y sin franjas); los puntos 2, 3 y 4 siguen vigentes.
```

## Compuerta

Antes de tocar nada (`./venv/Scripts/python.exe scripts/check.py`, exit 0): `79 files already formatted` ·
`All checks passed!` · `Success: no issues found in 74 source files` · `Contracts: 4 kept, 0 broken.` ·
`Documentación coherente` · `TOTAL 1154 10 160 6 98.78%` · `912 passed, 30 warnings in 39.56s`. Igual que la
verificación (912 passed, 98.78 %, 79 files, mypy 74, 4 kept).

Después de la fase (compuerta completa, que incluye lo que pide `--no-tests`), exit 0, **una sola corrida**: no hubo
`ImportError: DLL load failed` (E0.2 no hizo falta).

```
79 files already formatted
All checks passed!
Success: no issues found in 74 source files
Contracts: 4 kept, 0 broken.
Documentación coherente (reglas: R1 comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).
TOTAL                                       1154     10    160      6  98.78%
912 passed, 30 warnings in 44.72s

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```

Ratchet: pytest verde (912 = 912); cobertura 98.78 % = línea base; 4 kept = línea base; ruff y mypy sin errores en
total. La fase no toca ningún `.py`, así que `ruff`/`mypy` sobre archivos tocados no aplica.

## Tests

No aplica (documentación; el plan no pide RED). `test-sanitizer`: no aplica, la fase no añade ni cambia tests.

## Residuales y dudas

- Ninguno nuevo. Los R1–R8 del plan siguen abiertos para fases posteriores y el cierre (R2: AGENTS.md no nombra
  ADR-0027; lo cambia David en su PR).
- Siguiente: Fase B. Su "Antes de empezar" (paso P0 de David) ya está cumplido según E0.3 (bitácora `2026-12-07`).
