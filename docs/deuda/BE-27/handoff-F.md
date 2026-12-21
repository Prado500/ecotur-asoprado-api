# Handoff BE-27 · Fase F

Commit: `73b55ba` `docs(readme): describe the payment routes and how to use Wompi`

## Archivos tocados
```
 README.es.md                         | 37 +++++++++++++++++++++++++++++++++++-
 README.md                            | 37 +++++++++++++++++++++++++++++++++++-
 app/adapters/fake_payment_gateway.py | 10 +++++-----
 app/api/routers/payment.py           |  9 +++++----
 4 files changed, 82 insertions(+), 11 deletions(-)
```

## Cómo se aplicó
Bloque `diff` del Anexo F extraído de `plan.md` sin las cercas (193 líneas), a un archivo del scratchpad fuera del repo, y
aplicado con `git -c core.autocrlf=false apply`. Los blobs del commit son los que nombra el Anexo: `6c6b8a6`, `a95d061`,
`8b1eae9` y `0735558`. Ninguna otra edición. En los dos `.py`, solo docstrings.

## Evidencia
Precondición: las rondas 1 y 2 de David constan terminadas en `docs/bitacora/2026-12-21.md` (paso 2.7); ninguna detenida.

Ritual de arranque: HEAD `0952e0f`; `docs/bitacora/2026-12-21.md` y `docs/commit-msg.txt` pendientes, de David, sin tocar
(David commiteó la bitácora, `a145ef6`, durante el arranque). `current_target` = `Fase_F`; `git fetch origin` OK;
`origin/develop` = `7c19516` y `merge-base HEAD origin/develop` = `7c19516`, igual a `Base develop` de `verificacion.md`.

Línea base antes (igual a la de cierre de la fase E): exit 0, 1517 passed, 99.29 %, los seis pasos en verde. La de
`verificacion.md` es 1413 passed y 99.25 %.

RED y GREEN del plan (`git grep -cE "[/]pagos" -- README.md README.es.md`): antes, vacío (exit 1); después,
`README.es.md:4` y `README.md:4`. La fase no lleva tests nuevos.

`ruff check`, `ruff format --check` y `mypy` sobre los dos `.py` tocados: sin errores.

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
1517 passed, 61 warnings in 66.58s (0:01:06)

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```

"Verificación final" del plan, comandos 1 a 12 sobre `73b55ba`, todos con el valor esperado: 1 → 3 líneas; 2 → vacío;
3 → vacío; 4 → 4 y 4; 5 → 3; 6 → 1 (`urlencode`); 7 → vacío; 8 → 6; 9 → vacío; 10 → vacío; 11 → 18; 12 → vacío. El 13 es
la compuerta de arriba.

`test-sanitizer`: no aplica, la fase no toca ningún test.

## Residuales y dudas
- **Los README y el docstring del webhook dicen, sin distinguir pasarela, que un aviso firmado que no trata de un pago
  responde 200.** Es cierto con `wompi`. El adaptador falso lo rechaza con `InvalidPaymentEventError`, que es 400 (caso
  `other-event` de `tests/test_fake_payment_gateway.py`; P3 lo deja así a propósito). Es el texto del Anexo F y no se
  cambió. No bloquea: el falso nunca manda ese aviso.
- **Los README no mencionan el límite de `(backlog BE-91)`:** un pago aprobado sobre una referencia ya rechazada se ignora
  (medido por David en 2.5b). El Anexo es anterior a ese hallazgo, y E3 dice que no cambia ningún Anexo.
- R1 a R7 siguen como los dejan el plan, E1 y E2. R1 (`AGENTS.md`, viñeta de Pagos) es de David.
- Sin comprobar: nada se probó contra Wompi en esta fase, y los nombres del panel que citan los README ("Desarrollo >
  Programadores") se copiaron del Anexo. Falta la ronda 3 de David, en `develop`, tras el merge y el CD.
- Context7 no conectó en esta sesión; la fase no lo necesitó.
