# Handoff — BE-73 · Fase F (los README muestran el modo y las franjas)

- **Commit de la fase:** `a430eff` `docs(readme): show availability mode and windows in the payload example`
  (mensaje exacto del plan).
- **Rama:** `item/be-73`. HEAD de partida: `417dfd5` (bitácora con las fases C, D y E y el paso P2 de David). Árbol
  limpio al empezar.
- **Antes de F:** el paso P2 de David contra PostgreSQL está hecho y registrado en `docs/bitacora/2026-12-10.md`
  (commit `417dfd5`): P2.1–P2.9 coinciden con lo esperado.
- **Línea base vigente:** `git fetch origin` correcto (refrescado); `git rev-parse --short origin/develop` → `b481654`;
  `git rev-parse --short $(git merge-base HEAD origin/develop)` → `b481654`; `Base develop` de `verificacion.md`
  (línea 125) → `b481654`. Coinciden.

## Archivos tocados (los 2 del plan)

- `README.md`: dos claves (`availability_mode`, `availability_windows` con dos franjas) en el ejemplo de `/servicios/`
  y un párrafo debajo con las reglas de ADR-0027.
- `README.es.md`: lo mismo, en español.

## Cómo se aplicó

El bloque del Anexo F (`plan.md`, líneas 3049–3098, sin `~~~~diff` ni `~~~~`) se copió a un archivo fuera del repo
(scratchpad, `be73-F.diff`). `git apply --check` pasó; `git apply` lo aplicó; `git apply --check -R` confirmó que el
árbol es el Anexo y nada más. Los blobs resultantes son `8106da7` (`README.es.md`) y `1e826d0` (`README.md`), los mismos
que la línea `index` del Anexo: idénticos byte a byte. Los dos archivos quedan en LF (`git ls-files --eol`:
`i/lf w/lf`).

Tests: no aplica (documentación fuera de `check_docs`). Comprobación del plan:

```
$ grep -c "availability_mode" README.md README.es.md
README.md:2
README.es.md:2
```

## Diff del commit (`git show --stat a430eff`)

```
 README.es.md | 7 +++++++
 README.md    | 7 +++++++
 2 files changed, 14 insertions(+)
```

## Compuerta

Antes de tocar nada (`./venv/Scripts/python.exe scripts/check.py`, exit 0): `82 files already formatted` ·
`All checks passed!` · `Success: no issues found in 77 source files` · `Analyzed 60 files, 165 dependencies.` ·
`Contracts: 4 kept, 0 broken.` · `TOTAL 1247 10 192 6 98.89%` · `992 passed, 40 warnings in 44.91s` ·
`Compuerta superada.` Igual que el GREEN de la fase E.

Después (`./venv/Scripts/python.exe scripts/check.py`, exit 0, una sola corrida; ningún `DLL load failed`, E0.2 no
aplicó):

```
82 files already formatted
All checks passed!
Success: no issues found in 77 source files
Analyzed 60 files, 165 dependencies.
Contracts: 4 kept, 0 broken.
Documentación coherente (reglas: R1 comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).
app\services\tourist_services_service.py     132      2     46      2  97.75%   76, 352
TOTAL                                       1247     10    192      6  98.89%
992 passed, 40 warnings in 43.19s

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```

Ratchet: pytest 992 = 992; cobertura 98,89 % = 98,89 % (≥ 98,78 % de la verificación); contratos 4 kept = 4; ruff y
mypy 0 errores (la fase no toca `.py`).

## Verificación final del plan (la fase F es la última)

Comandos 1–16 de la sección "Verificación final", en Git Bash desde la raíz, después del commit `a430eff`:

| # | Esperado | Medido |
|---|---|---|
| 1 | 23 | `23` |
| 2 | 34 | `34` |
| 3 | 61 | `61` |
| 4 | 3: images, availability_windows, service | `app/models/service.py:78` `images`, `:83` `availability_windows`, `:102` `service` |
| 5 | 0 | `0` |
| 6 | 4 líneas | `83` `model_dump(`, `86` `TouristService(**`, `103` `getattr(saved`, `333` `model_dump(` |
| 7 | 15 | `15` |
| 8 | 63 | `63` |
| 9 | 6 | `6` |
| 10 | 10 y 10 | `10` y `10` |
| 11 | 12 y la misma cabeza | `12` y `b19c3f5a7b32 (head)` |
| 12 | 1 línea, el docstring | `app/services/availability_rules.py:6:needs no time zone database, which Windows lacks without the tzdata package.` |
| 13 | 18 y 0 | `18` y `0` |
| 14 | 0 | `0` |
| 15 | 16: app 6, tests 6, README 2, docs/adr 2; alembic 0 | `16` (app 6, tests 6, README 2, docs/adr 2, alembic 0) |
| 16 | exit 0; 992; ≥ 98,78 %; 82 files; mypy 77; 4 kept | la compuerta de arriba |

## Residuales y dudas

- **Cifra desfasada en el plan:** el criterio de aceptación de la fase F dice "compuerta en 0 con `980 passed` (sin
  cambios)"; la fila "F = estado final" y el comando 16 de la Verificación final dicen `992 passed`, y la fase E
  terminó en 992. Medido: `992 passed`, sin cambios respecto de E. Lo leo como un resto de una versión anterior del
  plan; no cambia nada de la fase, pero el auditor debe saberlo.
- Los residuales R1–R8 del plan siguen como el plan los describe; R7 (cierre del ítem: CONTEXT, PLAN, backlog) es de la
  sesión de cierre, antes de mezclar el PR.
- Ningún archivo fuera de la fase.
