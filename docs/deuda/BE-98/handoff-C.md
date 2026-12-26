# Handoff BE-98 · Fase C

Commit: `aa16c64` `feat(auth): serve the personal data policy and its version`

**La parada de la fase B: comprobada solo en parte.** Ni el encargo de esta fase ni `gaps.md` dicen cómo salió la ronda de David. El
ejecutor hizo una consulta que solo lee (`SELECT version_num FROM alembic_version;` en `ecotur_postgres`): responde `b98d4f1a7c63`. La
migración está aplicada. **No comprobado:** los pasos 2, 4, 5 y 6 (los conteos, las columnas, el rechazo del `CHECK` y `alembic check`).

## Archivos tocados
```
 app/api/routers/user.py       | 21 ++++++++++++-
 app/core/privacy_policy.py    | 71 +++++++++++++++++++++++++++++++++++++++++++
 app/schemas/privacy_policy.py | 16 ++++++++++
 tests/test_privacy_policy.py  | 54 ++++++++++++++++++++++++++++++++
 tests/test_route_guards.py    |  2 ++
 5 files changed, 163 insertions(+), 1 deletion(-)
```

- `app/core/privacy_policy.py`: `PrivacyPolicy` y `CURRENT_PRIVACY_POLICY`, versión `borrador-1`. El texto se generó con un script
  desde el bloque del plan, no a mano.
- `app/schemas/privacy_policy.py`: `PrivacyPolicyResponse`, sin validadores.
- `app/api/routers/user.py`: `GET /usuarios/politica-de-datos`, en `public_router`, junto a `/terminos`. El comentario que lista las
  rutas de ese router nombra también la política.
- `tests/test_privacy_policy.py`: 4 casos (la huella, dos versiones sin texto común, la versión cabe en su columna y la ruta).
- `tests/test_route_guards.py`: la ruta en `PUBLIC_ROUTES` y, con 200, en `_ANONYMOUS_ON_PUBLIC_ROUTE`.

## Evidencia
Arranque: árbol limpio en `2ed1b78`; `current_target` = `Fase_C`; `git fetch origin` sin error; `origin/develop` y
`merge-base HEAD origin/develop` = `1e51669`, igual a `Base develop`.

| | Verificación | Antes de tocar nada | Con la fase |
|---|---|---|---|
| pytest | 1713 passed, 0 failed | 1718 passed, 0 failed | 1723 passed, 0 failed |
| Cobertura | 99.48 % | 99.49 % | 99.49 % |
| ruff check | 0 errores | 0 errores | 0 errores |
| mypy | 0 errores en 124 archivos | 0 errores | 0 errores en 128 archivos |
| import-linter | 4 kept, 0 broken | 4 kept, 0 broken | 4 kept, 0 broken |

RED, con los tests escritos y sin el código:
```
E   ModuleNotFoundError: No module named 'app.core.privacy_policy'
ERROR tests/test_privacy_policy.py
1 error in 0.39s

FAILED tests/test_route_guards.py::test_every_route_is_listed_as_protected_or_public
FAILED tests/test_route_guards.py::test_public_route_answers_without_token[GET /usuarios/politica-de-datos]
2 failed, 87 passed, 6 warnings in 2.97s
```
**Alcance de ese RED:** los 4 casos de `tests/test_privacy_policy.py` fallaron juntos, al importar el módulo. No se vio fallar cada
aserción por separado.

Huella del bloque de texto de `plan.md`, medida al generar el módulo: 10 párrafos,
`a0a2200f3c3a00a98481cea74f14fc7f6790f214b108318c5f6bb6a49ce35480`, la que fija el plan y la que comprueba el test.

`git diff --stat -- app/core/terms.py app/schemas/terms.py`: sin salida. `tests/test_terms.py`, sin tocar y en verde.

`ruff check` y `mypy` sobre los cinco archivos: `All checks passed!` y `Success: no issues found in 5 source files`.

Compuerta, con los cinco archivos ya escritos y antes del commit (`./venv/Scripts/python.exe scripts/check.py`, exit 0):
```
133 files already formatted
All checks passed!
Success: no issues found in 128 source files
Contracts: 4 kept, 0 broken.
TOTAL                                       2031      8    312      4  99.49%
Required test coverage of 92.0% reached. Total coverage: 99.49%
1723 passed, 98 warnings in 75.89s (0:01:15)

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
- El resultado de los pasos 2, 4, 5 y 6 de David no consta en el repositorio.
- Los docstrings citan ADR-0040, que se escribe en la fase F. El de `tests/test_terms.py` sigue diciendo "the only one" hasta esa fase.
  Los dos están previstos en el plan.
- El docstring de `PrivacyPolicyResponse` dice que el registro devuelve la versión como `accepted_privacy_policy_version`: es cierto
  desde la fase E.

## Dudas
Ninguna.
