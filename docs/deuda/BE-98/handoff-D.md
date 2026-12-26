# Handoff BE-98 · Fase D

Commit: `edf215d` `test(auth): send the accepted data policy version when registering`

## Archivos tocados
```
 tests/test_email_case.py           | 2 ++
 tests/test_superadmin_bootstrap.py | 1 +
 tests/test_user_response.py        | 2 ++
 tests/test_user_search_text.py     | 7 ++++++-
 tests/test_verification_resend.py  | 2 ++
 5 files changed, 13 insertions(+), 1 deletion(-)
```

- Los cuatro archivos que registran un turista envían `accepted_privacy_policy_version`, leída de `CURRENT_PRIVACY_POLICY`.
- `tests/test_superadmin_bootstrap.py`: el caso feliz comprueba que `privacy_policy_accepted_at` y `accepted_privacy_policy_version`
  están vacías en la cuenta que crea el comando.
- Ningún archivo de `app/` cambia y no hay casos nuevos.

## Evidencia
Arranque: árbol limpio en `36c7bdf`; `current_target` = `Fase_D`; `git fetch origin` sin error; `origin/develop` y
`merge-base HEAD origin/develop` = `1e51669`, igual a `Base develop`.

| | Verificación | Antes de tocar nada | Con la fase |
|---|---|---|---|
| pytest | 1713 passed, 0 failed | 1723 passed, 0 failed | 1723 passed, 0 failed |
| Cobertura | 99.48 % | 99.49 % | 99.49 % |
| ruff check | 0 errores | 0 errores | 0 errores |
| mypy | 0 errores en 124 archivos | 0 errores | 0 errores en 128 archivos |
| import-linter | 4 kept, 0 broken | 4 kept, 0 broken | 4 kept, 0 broken |

**No hay RED, como dice el plan:** la aplicación todavía descarta el campo. Por eso, que los cuatro cuerpos lo envíen bien no lo
comprueba ninguna aserción hasta la fase E.

La aserción del bootstrap se probó aparte, con un plugin de pytest temporal, fuera del repositorio, que llena las dos columnas en cada
`INSERT` de `User`. Falla donde debe:
```
E       AssertionError: assert (datetime.dat... 265765), 'x') == (None, None)
tests\test_superadmin_bootstrap.py:70: AssertionError
1 failed, 11 passed in 1.84s
```

`ruff check` y `mypy` sobre los cinco archivos: `All checks passed!` y `Success: no issues found in 5 source files`.

Compuerta, con los cinco archivos ya escritos y antes del commit (`./venv/Scripts/python.exe scripts/check.py`, exit 0):
```
133 files already formatted
All checks passed!
Success: no issues found in 128 source files
Contracts: 4 kept, 0 broken.
TOTAL                                       2031      8    312      4  99.49%
Required test coverage of 92.0% reached. Total coverage: 99.49%
1723 passed, 98 warnings in 78.94s (0:01:18)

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
- El plan dice que dos cuerpos de tests siguen enviando `data_consent` al registro después de E. Son cuatro: también `REGISTRATION`
  (`tests/test_email_case.py`) y `ACCOUNT` (`tests/test_user_search_text.py`), que se reutilizan para las cuentas que crea un superadmin,
  donde el booleano sigue siendo obligatorio. No se tocó ninguno: en el registro el campo de más se descartará.

## Dudas
Ninguna.
