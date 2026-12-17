# Gaps — BE-80

## Auditoría Fase A — 2026-12-17
**Veredicto Fase A: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. La fase es el Anexo A sin cambios, y la compuerta y el RED dan lo que el plan dice.

Evidencia de lo comprobado (auditor con contexto fresco, rama `item/be-80`, HEAD `adcc224`):

- Árbol: `git status --short` vacío al empezar y después de la compuerta. Las copias de esta auditoría están fuera del
  repositorio, en `C:\Users\dalde\AppData\Local\Temp\claude\s\039410618021\scratchpad\audit_be80A`, sin `.env`.
- Commit de la fase: `git show --stat 0cc6e71` → `app/models/audit.py | 2 +-`, `app/models/user.py | 2 +-`,
  `tests/test_models_schema.py | 4 ++--`, `3 files changed, 4 insertions(+), 4 deletions(-)`. Son los tres de
  "Archivos (3)". Padre `9ef1cc3` (`git cat-file -p 0cc6e71`), el commit del plan aprobado con E1. `0cc6e71` es
  ancestro de HEAD. `git diff --name-only 9ef1cc3 0cc6e71 -- docs AGENTS.md CLAUDE.md` → `0`. `git diff --name-status
  0cc6e71 adcc224` → solo `handoff-Fase_A.md` (A) y `progress.json` (M).
- Contenido: el bloque del Anexo A (`plan.md:741-788`, 48 líneas) frente a `git show 0cc6e71 --format=` con `diff` →
  idéntico, líneas `index` incluidas (`c3ac6e3..2ec9f5c`, `48cd9d8..cc49d23`, `c153c08..df41a86`). Están todos los
  "Cambios exactos": `id` sin `index=True` en `User` y `AuditLog`, y sin `indexed=True` en `users` y `audit_logs` del
  esquema congelado. Los otros `index=True` de los dos modelos (A2) no cambian: `app/models/user.py:41-42` y
  `app/models/audit.py:36`, `:39`, `:49` y `:52`.
- Mensaje de commit: el cuerpo crudo (`git cat-file -p 0cc6e71`, tras la cabecera) comparado con `diff` contra
  `plan.md:303-318` sin la sangría de dos espacios → idéntico, con el trailer. Sin `!` (B7).
- `progress.json` (`adcc224`): JSON válido (`json.load`); `Fase_A` `completed` con commit `0cc6e71`, que es real;
  `current_target` `Fase_B`; `last_handoff` presente y remite a `handoff-Fase_A.md`; `edit_rules` y `allowed_statuses`
  iguales; las fases B a G siguen `pending` con `commit: null`. El diff de `adcc224` solo toca esas tres claves.
- Compuerta, corrida por mí sobre HEAD (`./venv/Scripts/python.exe scripts/check.py`, Python 3.14.3) → exit 0:
  `99 files already formatted` · `All checks passed!` · `Success: no issues found in 94 source files` ·
  `Analyzed 67 files, 224 dependencies.` · `Contracts: 4 kept, 0 broken.` (los cuatro `KEPT`) ·
  `Documentación coherente (…)` · `1247 passed, 60 warnings in 51.68s` · `TOTAL 1626 10 250 6 99.15%`. Las diez líneas
  sin cubrir son las de la línea base: `database.py` 31-35, `main.py` 88, `user_repository.py` 95, `schemas/user.py`
  112 y 126, `tourist_services_service.py` 76 y 352. La línea base (`verificacion.md:320-346`) da las mismas cifras y lo
  mismo dice el handoff. Ninguna baja.
- Archivos tocados: `ruff check` → `All checks passed!`; `ruff format --check` → `3 files already formatted`; `mypy` →
  `Success: no issues found in 3 source files`.
- RED, repetido: copia `git archive 9ef1cc3` con solo `--include="tests/*"` del diff de la fase, y la suite completa →
  `FAILED …test_table_columns_match_the_frozen_schema[audit_logs]`, `FAILED …[users]`,
  `2 failed, 1245 passed, 60 warnings`. Es el esperado del plan.
- Mutantes del criterio, repetidos sobre copias de `0cc6e71` con `tests/test_models_schema.py`: MA1 (`index=True`
  vuelve a `users.id`) → `FAILED …[users]`, `1 failed, 16 passed`, muerto; MA2 (`audit_logs.id`) →
  `FAILED …[audit_logs]`, `1 failed, 16 passed`, muerto.
- Verificación final, lo que mueve A (sobre HEAD): 1 → `4` (eran 6); 2 → `4` (eran 6); 3 → `15` (sin cambios hasta C);
  5 → `10` (eran 12); 8 → `0`; 9 → `0` (`alembic/env.py`); 15 → `0`; 16 → `app/models/audit.py`, `app/models/user.py`,
  `tests/test_models_schema.py`. No es la última fase: la Verificación final completa queda para G.
- AGENTS: la fase solo quita argumentos. No trae código nuevo, excepciones, rutas, mocks ni aserciones sobre texto.
  Entre A y C el modelo ya no declara `ix_users_id` ni `ix_audit_logs_id` y las bases migradas siguen teniéndolos. Es
  lo previsto (plan, Análisis 1), y lo cierra la migración de C.
