# Handoff BE-27 · Fase E

Commit: `23212d5` `feat(payments): choose Wompi with PAYMENT_GATEWAY`

## Archivos tocados
```
 .env.example               |   4 +-
 app/api/dependencies.py    |  17 ++--
 app/core/config.py         |  52 ++++++++++--
 tests/test_config.py       |  82 +++++++++++++++++-
 tests/test_wompi_routes.py | 206 +++++++++++++++++++++++++++++++++++++++++++++
 5 files changed, 346 insertions(+), 15 deletions(-)
```

## Cómo se aplicó
Bloque `diff` del Anexo E extraído de `plan.md` sin las cercas (464 líneas), a un archivo del scratchpad fuera del repo, y
aplicado en dos pasos con `git -c core.autocrlf=false apply`: primero los dos archivos de `tests/`, después `app/` y
`.env.example`. Los blobs del commit son los que nombra el Anexo: `9e45f99`, `1c53270`, `df51078`, `13fb9e8` y `63863c5`.
Ninguna otra edición.

## Evidencia
Ritual de arranque: árbol limpio en `c147a4f`; `current_target` = `Fase_E`; `git fetch origin` OK; `origin/develop` =
`7c19516` y `merge-base HEAD origin/develop` = `7c19516`, igual a `Base develop` de `verificacion.md`.

Línea base antes (igual a la de cierre de la fase D): exit 0, 1499 passed, 99.28 %, los seis pasos en verde. La de
`verificacion.md` es 1413 passed y 99.25 %.

RED, con los tests y sin tocar `app/` (`pytest tests/test_config.py tests/test_wompi_routes.py --no-cov -q`, exit 1):
fallan 15 de los 18 casos nuevos. El resto de la suite no se corrió en RED.
```
FAILED tests/test_config.py::test_wompi_starts_with_the_three_keys_of_one_environment[test]
FAILED tests/test_config.py::test_wompi_starts_with_the_three_keys_of_one_environment[prod]
FAILED tests/test_config.py::test_wompi_does_not_start_with_a_wrong_key[no-public-key]
FAILED tests/test_config.py::test_wompi_does_not_start_with_a_wrong_key[no-integrity-secret]
FAILED tests/test_config.py::test_wompi_does_not_start_with_a_wrong_key[no-events-secret]
FAILED tests/test_config.py::test_wompi_does_not_start_with_a_wrong_key[private-key-instead-of-public]
FAILED tests/test_config.py::test_wompi_does_not_start_with_a_wrong_key[secret-of-another-environment]
FAILED tests/test_config.py::test_wompi_does_not_start_with_a_wrong_key[secrets-swapped]
FAILED tests/test_config.py::test_wompi_does_not_start_without_any_key - asse...
FAILED tests/test_wompi_routes.py::test_the_settings_choose_wompi_with_its_own_keys
FAILED tests/test_wompi_routes.py::test_starting_a_payment_gives_wompis_page_and_again_the_same
FAILED tests/test_wompi_routes.py::test_an_approved_event_confirms_the_reservation
FAILED tests/test_wompi_routes.py::test_a_declined_event_leaves_the_reservation_pending
FAILED tests/test_wompi_routes.py::test_a_signed_event_of_another_kind_answers_200_and_changes_nothing
FAILED tests/test_wompi_routes.py::test_an_event_wompi_did_not_sign_answers_400_and_changes_nothing[the-fake-gateway]
15 failed, 56 passed in 2.57s
```
Las causas, una muestra literal de cada una (se omiten las líneas intermedias):
```
_______ test_wompi_starts_with_the_three_keys_of_one_environment[test] ________
E       payment_gateway
E         Input should be 'fake' [type=literal_error]
__________ test_wompi_does_not_start_with_a_wrong_key[no-public-key] __________
E       AssertionError: assert ('literal_err...nt_gateway',)) == ('value_error', ())
______________ test_the_settings_choose_wompi_with_its_own_keys _______________
E        +  where False = isinstance(<app.adapters.fake_payment_gateway.FakePaymentGateway object at 0x0000015129883B10>, WompiPaymentGateway)
________ test_starting_a_payment_gives_wompis_page_and_again_the_same _________
E         At index 1 diff: 'pasarela-falsa.invalid' != 'checkout.wompi.co'
_______________ test_an_approved_event_confirms_the_reservation _______________
E       assert 400 == 200
```
Contraste con el RED deducido: coincide en las dos causas (los de `Settings` se topan con `literal_error`; los de rutas
reciben el adaptador falso). Tres casos nuevos ya pasaban, porque fijan algo que ya era cierto:
`test_the_fake_gateway_needs_no_wompi_key`, `test_the_settings_choose_the_fake_gateway` y
`test_an_event_wompi_did_not_sign_answers_400_and_changes_nothing[another-secret]` (el falso también rechaza ese aviso).
El caso `WOMPI` del test reescrito también pasa en RED: ese valor nunca fue válido.

GREEN: esos dos archivos, 71 passed. `ruff check`, `ruff format --check` y `mypy` sobre los cuatro `.py` tocados: sin
errores. De la "Verificación final": el comando 2, vacío; el 5, 3 líneas; el 6, 1; el 7, vacío.

Compuerta tras la fase y antes del commit (`./venv/Scripts/python.exe scripts/check.py`, exit 0; líneas extraídas de su
salida y bloque RESUMEN literal):
```
120 files already formatted
All checks passed!
Success: no issues found in 115 source files
Analyzed 80 files, 293 dependencies.
Contracts: 4 kept, 0 broken.
Documentación coherente (reglas: R1 comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).
TOTAL                                       1950     10    298      6  99.29%
Required test coverage of 92.0% reached. Total coverage: 99.29%
1517 passed, 61 warnings in 66.87s (0:01:06)

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```
`test-sanitizer` como checklist: sin mocks (solo `monkeypatch` del entorno y del reloj, y el override de `get_settings`),
usuarios, paquete, cabeceras y avisos salen de las fábricas de `tests/conftest.py`, nombres en inglés y ninguna aserción
sobre texto para el usuario; nada que reescribir.

## Residuales y dudas
- Ninguno nuevo. R1 a R7 siguen como los dejan el plan, E1 y E2.
- `app/adapters/fake_payment_gateway.py:3` todavía dice "until backlog BE-27": es de la fase F.
- Nada se probó contra Wompi. Antes de la fase F van las rondas 1 y 2 de David (su precondición); no se empezó.
- Context7 no conectó en esta sesión; la fase no lo necesitó.
