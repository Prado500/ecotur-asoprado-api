# Handoff BE-94 · Fase A

Commit: `348c3cc` `feat(audit): add the rule of what each role sees in the audit trail`

**Parada de David: no.** Sigue la auditoría de esta fase y después la fase B.

## Archivos tocados
```
 app/main.py                        |  4 ++++
 app/models/audit.py                | 15 ++++++++++++++-
 app/services/user_access_policy.py | 20 ++++++++++++++++++++
 tests/test_audit.py                | 38 +++++++++++++++++++++++++++++++++++++-
 tests/test_user_access_policy.py   | 17 +++++++++++++++++
 5 files changed, 92 insertions(+), 2 deletions(-)
```

- `app/services/user_access_policy.py`: `roles_visible_in_audit`; `None` para un superadmin, `visible_roles` para los demás.
- `app/models/audit.py`: `AuditedEntity`, con los cuatro tipos; el comentario de `entity_name` remite a ella.
- `app/main.py`: las cuatro etiquetas de los 422.
- `tests/test_user_access_policy.py`: la regla para los tres roles.
- `tests/test_audit.py`: la lista contra los literales de las llamadas a `log_transaction` y `stage_transaction` en `app/`, leídas con
  `ast`. Una llamada cuyo `entity_name` no sea un literal por nombre también hace fallar el test, con su archivo y línea.

## Evidencia
Arranque: árbol limpio en `115a4eb`; `current_target` = `Fase_A`; `git fetch origin` sin error; `origin/develop` y
`merge-base HEAD origin/develop` = `36b0c0b`, igual a `Base develop`.

| | Verificación | Antes de tocar nada | Con la fase |
|---|---|---|---|
| pytest | 1733 passed, 0 failed | 1733 passed, 0 failed | 1737 passed, 0 failed |
| Cobertura | 99.49 % | 99.49 % | 99.49 % |
| ruff check | 0 errores | 0 errores | 0 errores |
| mypy | 0 errores en 128 archivos | 0 errores en 128 archivos | 0 errores en 128 archivos |
| import-linter | 4 kept, 0 broken | 4 kept, 0 broken | 4 kept, 0 broken |

RED, con los tests escritos y sin código. `tests/test_audit.py` no se pudo importar, así que su test nuevo cayó en la recolección y no
por su aserción:
```
E   ImportError: cannot import name 'AuditedEntity' from 'app.models.audit'
ERROR tests/test_audit.py
FAILED tests/test_user_access_policy.py::TestRolesVisibleInAudit::test_be94_roles_visible_in_audit_per_viewer[superadmin]
FAILED tests/test_user_access_policy.py::TestRolesVisibleInAudit::test_be94_roles_visible_in_audit_per_viewer[admin]
FAILED tests/test_user_access_policy.py::TestRolesVisibleInAudit::test_be94_roles_visible_in_audit_per_viewer[tourist]
3 failed, 106 passed in 5.00s
```
Con el código, los dos archivos: `117 passed in 5.12s`. Por eso se comprobó aparte la aserción de la lista: con una sin
`PaymentAttempt`, puesta en memoria y sin tocar archivos, el test falla con `AssertionError`.

`ruff check` y `mypy` sobre los cinco archivos: `All checks passed!` y `Success: no issues found in 5 source files`.

Compuerta, con los cinco archivos ya escritos y antes del commit (`./venv/Scripts/python.exe scripts/check.py`, exit 0):
```
133 files already formatted
All checks passed!
Success: no issues found in 128 source files
Contracts: 4 kept, 0 broken.
TOTAL                                       2044      8    316      4  99.49%
Required test coverage of 92.0% reached. Total coverage: 99.49%
1737 passed, 102 warnings in 83.14s (0:01:23)

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```

## Residuales
- Nada usa todavía la regla ni la lista (previsto: las usa C).
- Las etiquetas no tienen test: son texto en español, y AGENTS §5 prohíbe afirmar sobre él.
- Los docstrings citan ADR-0041, que se escribe en la fase D (previsto en el plan).

## Dudas
Ninguna.
