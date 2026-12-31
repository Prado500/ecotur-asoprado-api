# Handoff BE-110 · Fase E

Commit: `75a159f` `feat(email): write the three emails of the password recovery`

Siguiente: `Fase_F`. La fase E no lleva parada de David.

## Archivos tocados
```
 app/core/email.py               | 244 ++++++++++++++++++++++++++++++++++++----
 tests/conftest.py               |  23 +++-
 tests/test_email.py             | 137 ++++++++++++++++++----
 tests/test_fixtures_contract.py |  20 ++++
 4 files changed, 379 insertions(+), 45 deletions(-)
```

- `app/core/email.py`: la plantilla queda escrita una vez en `_render_email`, con el botón (`_LinkButton`) y la línea del pie opcionales; `_send_html` arma y entrega el
  mensaje. `send_verification_email` las usa. Nacen `send_password_reset_email(email_to, first_name, token, base_url)` (D1),
  `send_password_changed_email(email_to, first_name)` (D2) y `send_email_change_email(email_to, first_name, token, base_url)` (D3, con la frase de E1).
  `PASSWORD_RESET_PATH`. `send_verification_email` gana su tipo de retorno y su docstring pasa a inglés (AGENTS §4).
- `tests/conftest.py`: `send_message`, el doble de `fast_mail.send_message` para toda la suite, automático y con la firma real.
- `tests/test_email.py`: usa ese doble en lugar del suyo, con el mismo nombre; doce casos nuevos.
- `tests/test_fixtures_contract.py`: dos tests nuevos, el doble pedido por su nombre y sin pedirlo.

## Evidencia
Arranque: árbol limpio en `0a6e6e5`; `current_target` = `Fase_E`; `git fetch origin` sin error; `origin/develop` y
`merge-base HEAD origin/develop` = `e8e9614`, igual a `Base develop`.

| | Verificación | Antes de tocar nada | Con la fase |
|---|---|---|---|
| pytest | 2083 passed, 0 failed | 2100 passed, 0 failed | 2114 passed, 0 failed |
| Cobertura | 99,57 % | 99,57 % | 99,58 % |
| ruff check | 0 errores | 0 errores | 0 errores |
| mypy | 0 errores en 142 archivos | 0 errores en 143 archivos | 0 errores en 143 archivos |
| import-linter | 4 kept, 0 broken | 4 kept, 0 broken | 4 kept, 0 broken |

RED, con los tests puestos y sin el código:
- `tests/test_email.py` no se pudo importar: `ImportError: cannot import name 'PASSWORD_RESET_PATH'`. Sus casos nuevos no se vieron fallar uno por uno.
- `tests/test_fixtures_contract.py`: `1 failed, 13 passed, 1 error in 0.73s`; los dos nuevos.

GREEN, los dos archivos: `34 passed in 0.91s`.

Criterio de aceptación:
- Los tests de `send_verification_email` pasan y ninguna de sus aserciones cambió. En `tests/test_email.py` salieron el fixture `send_message`, que pasó a
  `conftest.py`, y tres líneas de `_send_and_capture`, que pasaron a `_sent_message`.
- Con un guion suelto, fuera del repositorio: el cuerpo y el asunto del correo de verificación son idénticos, byte a byte, a los de `0a6e6e5`; y los asuntos y los textos de D1, D2
  y D3 coinciden con la sección D de la adenda, con la frase de D3 que dicta E1 (sin contar espacios ni etiquetas HTML). Salida:
```
verification identical bytes: True | subject: True
D1 subject: True | text: True
D2 subject: True | text: True
D3 subject: True | text: True
```

Nadie los envía todavía: en `app/`, los nombres de las tres funciones salen solo en su definición.

`ruff format`, `ruff check` y `mypy` sobre los cuatro archivos tocados: `4 files left unchanged`, `All checks passed!` y `Success: no issues found in 4 source files`.

`test-sanitizer`, como checklist: el único doble lleva `autospec=True` y vive una vez en `conftest.py`; nombres en inglés; ninguna aserción sobre texto en español.

Compuerta antes del commit (`./venv/Scripts/python.exe scripts/check.py`, código 0):
```
148 files already formatted
All checks passed!
Success: no issues found in 143 source files
Contracts: 4 kept, 0 broken.
TOTAL                                       2447      8    380      4  99.58%
Required test coverage of 92.0% reached. Total coverage: 99.58%
2114 passed, 143 warnings in 98.94s (0:01:38)

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```

De la "Verificación final" del plan, con el commit hecho: la 2 da una línea, la de `app/core/email.py` (la otra nace en G); la 8, sin salida.

## Para tener en cuenta
- Los tres correos nuevos toman la forma del que ya existía: el enlace va en su propio párrafo, debajo de "copie y pegue este enlace en su navegador:"; la línea del
  vencimiento, en cursiva; y el pie conserva "© 2026 Ecotur Asoprado. Todos los derechos reservados.", que D1 a D3 no nombran.
- El doble cubre el único cliente SMTP que hay, `fast_mail`. Un segundo cliente pediría el suyo.
- Ningún correo salió de verdad: cómo se ven en un buzón lo muestra el punto 7 de la ronda.

## Residuales
Ninguno.

## Dudas
Ninguna.
