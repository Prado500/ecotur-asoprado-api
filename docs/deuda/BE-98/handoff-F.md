# Handoff BE-98 · Fase F

Commit: `a2da635` `docs(auth): record the acceptance of the data policy in ADR-0040`

## Archivos tocados
```
 README.es.md                                       |  7 +-
 README.md                                          |  7 +-
 ...a-version-de-los-terminos-al-crear-su-cuenta.md |  4 +-
 ...la-politica-de-datos-en-lugar-de-un-booleano.md | 91 ++++++++++++++++++++++
 tests/test_terms.py                                |  4 +-
 5 files changed, 104 insertions(+), 9 deletions(-)
```

- ADR-0040, con el texto del plan. Un `diff` contra `plan.md:383-473` da una sola línea distinta: la de `<fecha>`, que pasa a
  `26 dic 2026` (E2).
- ADR-0037: solo su línea "Estado", con el texto del plan y la misma fecha.
- Los dos README: la ruta nueva, la línea de `POST /usuarios/registro` y el cuerpo de ejemplo.
- `tests/test_terms.py`: solo el docstring.

## Evidencia
Arranque: árbol limpio en `e7bb7ef`; `current_target` = `Fase_F`; `git fetch origin` sin error; `origin/develop` y
`merge-base HEAD origin/develop` = `1e51669`, igual a `Base develop`.

| | Verificación | Antes de tocar nada | Con la fase |
|---|---|---|---|
| pytest | 1713 passed, 0 failed | 1733 passed, 0 failed | 1733 passed, 0 failed |
| Cobertura | 99.48 % | 99.49 % | 99.49 % |
| ruff check | 0 errores | 0 errores | 0 errores |
| mypy | 0 errores en 124 archivos | 0 errores en 128 archivos | 0 errores en 128 archivos |
| import-linter | 4 kept, 0 broken | 4 kept, 0 broken | 4 kept, 0 broken |

La fase no lleva tests, como dice el plan. Comprobación añadida, con un script fuera del repositorio: el cuerpo de ejemplo de cada
README se valida con `TouristRegistration`, y sus dos versiones son las vigentes. No se envió por HTTP.

`ruff check` y `mypy` sobre `tests/test_terms.py`: `All checks passed!` y `Success: no issues found in 1 source file`.

"Verificación final" del plan, comandos 1 a 10 sobre `a2da635`; el 11 es la compuerta, abajo:

| # | Resultado |
|---|---|
| 1 | `b98d4f1a7c63_users_privacy_policy_acceptance.py`; `b98d4f1a7c63 (head)` |
| 2 | 2 líneas: `app/services/user_service.py:143` y `:144` |
| 3 | sin salida |
| 4 | 1 línea: `tests/test_privacy_policy.py:21` |
| 5 | 2 y 2; 1 y 1; sin salida |
| 6 | el archivo de ADR-0040; 1; sin salida |
| 7 | sin salida |
| 8 | sin salida |
| 9 | 27 |
| 10 | `feat(auth)!: require the accepted data policy version to register` |

Compuerta, con los cinco archivos ya escritos y antes del commit (`./venv/Scripts/python.exe scripts/check.py`, exit 0):
```
133 files already formatted
All checks passed!
Success: no issues found in 128 source files
Contracts: 4 kept, 0 broken.
TOTAL                                       2035      8    314      4  99.49%
Required test coverage of 92.0% reached. Total coverage: 99.49%
1733 passed, 102 warnings in 77.67s (0:01:17)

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
- Los seis del plan siguen pendientes, con el destino que cada uno dice. El 1 (`AGENTS.md` §3) lo coloca la sesión Mentor: hasta
  entonces, su viñeta de los términos llama "la única" a una excepción que ya tiene otra.
- Sigue abierto el opcional de la auditoría de la fase C (`gaps.md`): la ronda de David contra su PostgreSQL no consta entera.

## Dudas
Ninguna.
