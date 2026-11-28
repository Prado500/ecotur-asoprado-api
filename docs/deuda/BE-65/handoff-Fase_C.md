# Handoff — BE-65 · Fase C (rutas de usuario)

- **Commit de la fase:** `4dd274e`, `refactor(users): build the account answers in the router, with schemas`
  (mensaje exacto del plan, fase C, más la línea `Co-Authored-By` de la convención de la rama).
- **Rama:** `item/be-65`. HEAD al arrancar: `c05eb9c` (auditoría PASS de la fase B; árbol limpio). **Base develop:**
  `0911898` (`git fetch origin` correcto; `git rev-parse --short origin/develop` y
  `git rev-parse --short $(git merge-base HEAD origin/develop)` dan `0911898`, igual a `verificacion.md`).
- **Compuerta:** `./venv/Scripts/python.exe scripts/check.py`, sin `--soft`. Windows no bloqueó `_rustgrimp`
  (import-linter evaluó `Contracts: 4 kept, 0 broken.`), así que E0, punto 4, no aplicó.
- Es la última fase: `current_target` queda en `null`.

## Archivos tocados
El Anexo C del plan (líneas 841-1323 de `plan.md`), extraído con `sed` a un archivo del scratchpad y aplicado con
`git apply`, sin reescribirlo: `git apply --check` limpio; primero `--include='tests/*'` (RED) y luego
`--exclude='tests/*'` (GREEN), como manda la fase. Los cinco archivos quedan en UTF-8 con LF.

- `app/schemas/user.py`: `UserRecoveryResponse(BaseModel)` con `success`, `cc`, `correo`, `nombre`, `apellido`,
  `message`, sin validadores.
- `app/services/user_service.py`: `verify_email_account -> bool` (`return False` con la marca llena, `return True` al
  final), `delete_user_account -> User` (`return soft_deleted_user`), `recover_user_account -> User`
  (`return target_user`), con sus `Returns:`; la regla del enlace y la auditoría no se mueven.
- `app/api/routers/user.py`: import de `UserRecoveryResponse`; constantes `EMAIL_VERIFIED_MESSAGE`,
  `EMAIL_ALREADY_VERIFIED_MESSAGE`, `ACCOUNT_DELETED_MESSAGE` (plantilla `{email}`/`{cedula}`) y
  `ACCOUNT_RECOVERED_MESSAGE` tras `RESEND_VERIFICATION_MESSAGE`; en los tres handlers `response_model`,
  `-> dict[str, bool | str]` y el cuerpo armado.
- `tests/test_auth.py`: imports `pytest` y `user_router`; los cinco tests `test_be65_*` (8 casos).
- `tests/test_user_service.py`: los cuatro unitarios de la verificación pasan a `result is True` / `is False` (el último
  renombrado `test_verify_email_second_use_reports_the_email_as_already_verified`); nuevos
  `test_delete_returns_the_soft_deleted_account` y `test_recover_returns_the_recovered_account`.

## Diff (`git show --stat 4dd274e`)
```
 app/api/routers/user.py      |  54 +++++++++++++++-----
 app/schemas/user.py          |  25 +++++++++
 app/services/user_service.py |  38 ++++----------
 tests/test_auth.py           | 117 +++++++++++++++++++++++++++++++++++++++++++
 tests/test_user_service.py   |  44 ++++++++++++----
 5 files changed, 229 insertions(+), 49 deletions(-)
```

## RED (solo los tests aplicados, `pytest -q`)
`14 failed, 852 passed, 29 warnings in 32.71s`, igual al plan. Motivos (líneas `E` agrupadas, direcciones de memoria
quitadas):

```
      1 E       AttributeError: module 'app.api.routers.user' has no attribute 'ACCOUNT_DELETED_MESSAGE'
      1 E       AttributeError: module 'app.api.routers.user' has no attribute 'ACCOUNT_RECOVERED_MESSAGE'
      2 E       AttributeError: module 'app.api.routers.user' has no attribute 'EMAIL_VERIFIED_MESSAGE'
      2 E       AssertionError: assert {} == {'$ref': '#/c...sageResponse'}
      1 E       AssertionError: assert {} == {'$ref': '#/c...veryResponse'}
      1 E       KeyError: 'UserRecoveryResponse'
      3 E       AssertionError: assert {'message': 'Cuenta verificada exitosamente. Ya puede iniciar sesi�n.', 'success': True} is True
      1 E       AssertionError: assert {'message': 'Su correo ya fue verificado.', 'success': True} is False
      1 E       AssertionError: assert {'message': 'La cuenta vinculada a user11@test.com, con C.C. 1000000011 ha sido eliminada exitosamente.', 'success': True} is <app.models.user.User object>
      1 E       AssertionError: assert {'apellido': 'Doe', 'cc': '1000000013', 'correo': 'user13@test.com', 'message': 'Usuario recuperado. Se encuentra inactivo por seguridad.', ...} is <app.models.user.User object>
```
Es decir, 4 `AttributeError` (`EMAIL_VERIFIED_MESSAGE` ×2, `ACCOUNT_DELETED_MESSAGE`, `ACCOUNT_RECOVERED_MESSAGE`),
3 `assert {} == {'$ref': …}`, 1 `KeyError` y 6 unitarios (`is True` ×3, `is False`, `is <User>` ×2), como en la tabla
de mediciones. (La `�` es la consola de Windows al capturar la salida, no el archivo.)

## Compuerta de arranque (antes de tocar nada)
Exit 0. `75 files already formatted` · `All checks passed!` · `Success: no issues found in 70 source files` ·
`Analyzed 57 files, 152 dependencies.` · `Contracts: 4 kept, 0 broken.` · `856 passed, 29 warnings in 32.91s` ·
`TOTAL 1105 10 160 6 98.74%` · `Compuerta superada.` Coincide con la fila "B GREEN" del plan y la salida de la fase B.

## Compuerta de salida (literal)
Código de salida: `0`.

```
75 files already formatted
All checks passed!
Success: no issues found in 70 source files
Analyzed 57 files, 152 dependencies.
Contracts: 4 kept, 0 broken.
Documentación coherente (reglas: R1 comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).
TOTAL                                       1114     10    160      6  98.74%
Required test coverage of 92.0% reached. Total coverage: 98.74%
866 passed, 29 warnings in 33.43s
```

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

Ratchet frente a la línea base de `verificacion.md` (845 · 98,73 %) y frente a la fase B (856 · 98,74 %): tests
856 → 866 (0 failed), cobertura 98.74 % → 98.74 %, contratos 4 kept → 4 kept, ruff 0 → 0, mypy 0 → 0 (70 archivos).
Son las cifras de la fila "C GREEN = estado final" del plan.

Sobre lo tocado: `ruff check` de los 5 archivos → `All checks passed!`; `ruff format --check` → `5 files already
formatted`; `mypy` de los 3 de `app/` → `Success: no issues found in 3 source files`.

## Verificación final (comandos 1-10 del plan, sobre el HEAD `4dd274e`)
| # | Salida | Esperado |
|---|---|---|
| 1 | `22` y `22` | `22` y `22` |
| 2 | `service.py:58:@admin_router.post(`, `user.py:105:@public_router.get(`, `user.py:128:@public_router.post(`, `user.py:198:@self_service_router.delete(` | 4 líneas (service.py:58; user.py:105, 128, 198) |
| 3 | `205:@app.get("/", tags=["Health Check"])` | esa línea |
| 4 | `app/services/tourist_services_service.py:207:    async def image_uploader(self, images_files: list[StagedImage]) -> dict:` y `0` | 1 línea y `0` |
| 5 | `6`, `6`, `0`, `16` | `6`, `6`, `0`, `16` |
| 6 | ocho líneas `1 1 0 0` | ocho veces `1 1 0 0` |
| 7 | sin salida | sin salida |
| 8 | `0` (`tests/test_auth.py`) y `0` (`tests/test_services.py`); además `10` en `tests/test_user_service.py` (los cuatro unitarios reescritos) | `0` y `0` (10 en `test_user_service.py`) |
| 9 | la compuerta de salida de arriba | exit 0 · 75 files · mypy 70 · 4 kept · 866 passed · 98.74 % |
| 10 | 10 archivos: los 9 de los Anexos B y C y `docs/adr/0024-…`, `10 files changed, 476 insertions(+), 92 deletions(-)` | 10 archivos |

## Mutantes (criterio: MC1–MC12 y MC15 muertos)
Suite completa (`pytest -q -p no:cacheprovider tests/`), sobre una copia de los archivos versionados del árbol final
en el scratchpad (`…\scratchpad\mcbase`; `import app` → `…\scratchpad\mcbase\app\__init__.py`; sin mutar,
`866 passed`). Cada mutante es un reemplazo exacto de un ancla única (el script comprueba que aparece una sola vez) y
el archivo se restaura después de cada corrida; al final, `diff -q` de los tres archivos de `app/` contra el repo: sin
diferencias. Se corrieron también MC13 y MC14.

| # | Resultado | Lo matan |
|---|---|---|
| MC1 | `2 failed, 864 passed` | `test_be65_verify_link_answers_one_message_per_case[registered-tourist]`, `[activated-by-an-admin]` |
| MC2 | `6 failed, 860 passed` | `test_link_used_again_after_admin_deactivation_keeps_the_account_inactive`, `test_second_click_on_the_link_changes_nothing_and_answers_another_message`, los 2 de MC1, `test_verify_email_with_the_mark_filled_changes_nothing`, `test_verify_email_second_use_reports_the_email_as_already_verified` |
| MC3 | `1 failed, 865 passed` | `test_be65_delete_answers_with_the_deleted_account_in_the_message` |
| MC4 | `1 failed, 865 passed` | el mismo de MC3 |
| MC5 | `1 failed, 865 passed` | `test_be65_recover_answers_the_account_keys_in_their_order` |
| MC6 | `2 failed, 864 passed` | `…_recover_answers_the_account_keys_in_their_order`, `test_be65_user_recovery_response_documents_six_required_keys_in_order` |
| MC7 | `2 failed, 864 passed` | `test_be65_user_route_declares_its_response_schema[recover]`, `…_documents_six_required_keys_in_order` |
| MC8 | `1 failed, 865 passed` | `…_declares_its_response_schema[verify]` |
| MC9 | `1 failed, 865 passed` | `…_declares_its_response_schema[delete]` |
| MC10 | `2 failed, 864 passed` | `…_recover_answers_…`, `…_documents_six_required_keys_in_order` |
| MC11 | `2 failed, 864 passed` | `…_delete_answers_with_the_deleted_account_in_the_message`, `test_delete_returns_the_soft_deleted_account` |
| MC12 | `2 failed, 864 passed` | `…_recover_answers_the_account_keys_in_their_order`, `test_recover_returns_the_recovered_account` |
| MC13 | `866 passed` (vivo, como declara el plan) | el comando 6 sobre la copia mutada da `0 0 0 0` para `"Su correo ya fue verificado."` |
| MC14 | `866 passed` (vivo, equivalente, como declara el plan) | — |
| MC15 | `5 failed, 861 passed` | `test_link_finishes_the_registration_of_a_recovered_account`, `test_link_does_not_activate_a_recovered_account_that_was_verified`, `test_admin_recovers_tourist_as_inactive`, `…_recover_answers_the_account_keys_in_their_order`, `test_be36_recovered_superadmin_reactivated_by_peer_can_log_in` |

Coinciden uno por uno con la tabla de mutantes del plan.

## `test-sanitizer` (solo checklist, "Ecotur Enterprise Test Standards")
1. Mocks con `spec`: los unitarios usan los fixtures `user_repo` y `audit_service` del archivo, ambos
`create_autospec(..., instance=True)`; los tests HTTP no usan mocks. 2. Fixtures DRY: `persist_user`, `make_user` y
`make_auth_headers` de `conftest.py`; nada construido a mano. 3. Inglés: nombres, variables y docstrings en inglés.
4. Contrato: afirman sobre las claves (`success`, `message`, `cc`, `correo`, `nombre`, `apellido`) y su orden, y
sobre el texto a través de la constante del router, nunca sobre un literal en español (AGENTS §5); los nombres
propios `"Ana"`/`"Gómez"` son datos de entrada del propio test, no texto de la app. 5. ABAC: no aplica; los guards de
las tres rutas siguen en `tests/test_route_guards.py` (sin tocar) y los caminos de fallo de borrado, recuperación y
verificación los cubren los tests existentes que el plan congela. No se reescribió ninguna prueba fuera de las cuatro
que dicta el Anexo C. R4 del plan sigue igual (no se editan los tests HTTP existentes).

## Residuales
Ninguno nuevo. Los R1-R5 del plan siguen como están. Pendiente de David según el plan: la viñeta del Anexo D en
AGENTS §3 (tras la última auditoría), la nota de R3 en la fila P2 del backlog y la prueba del cliente Flutter contra
la rama.

## Notas operativas
- La copia de mutantes quedó en el scratchpad de la sesión:
  `C:\Users\dalde\AppData\Local\Temp\claude\3d697dd508bd54e7\77418edd-6f95-4e5f-9b32-1f9089b4132b\scratchpad\mcbase`
  (y el script en `…\scratchpad\mutscripts\run_mc.py`). No se borró; está fuera del repo.
- Al copiar con `git ls-files | tar`, `tar` no pudo leer un archivo de `docs/archive/auditorias/` con nombre Unicode;
  no afecta a pytest ni a la copia de `app/` y `tests/`.

## Dudas
Ninguna.
