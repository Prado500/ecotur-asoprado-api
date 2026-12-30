# Handoff BE-105 · Fase G

Commit: `b2e0200` `docs(readme): say where a tourist returns to after paying`

Siguiente: ninguna. G es la última fase del plan.

## Archivos tocados
```
 README.es.md | 7 ++++++-
 README.md    | 7 ++++++-
 2 files changed, 12 insertions(+), 2 deletions(-)
```

Lo mismo en los dos, cada uno en su idioma:
- "Usar Wompi en un entorno": un paso 3, qué tiene que ser `FRONTEND_URL` y qué le añade la vuelta; y un párrafo con qué hace `PAYMENT_RETURN_ENABLED`, que en un
  entorno desplegado no se configura, y cuándo la aplicación no arranca.
- Junto a `checkout_url`: un párrafo con la vuelta a esa reserva, el `id` de la transacción, y que volver no es haber pagado.
- `mias/{reservation_id}`: `unapproved_payments`, con `gateway_transaction_id` y `status`. La frase de los campos de `payments` se unió a la suya, para que no
  parezca que valen para las dos listas.

## Evidencia
Arranque: árbol limpio en `973d959`; `current_target` = `Fase_G`; `git fetch origin` sin error; `origin/develop` y
`merge-base HEAD origin/develop` = `4a19778`, igual a `Base develop`.

| | Verificación | Antes de tocar nada | Con la fase |
|---|---|---|---|
| pytest | 1977 passed, 0 failed | 2000 passed, 0 failed | 2000 passed, 0 failed |
| Cobertura | 99,55 % | 99,55 % | 99,55 % |
| ruff check | 0 errores | 0 errores | 0 errores |
| mypy | 0 errores en 139 archivos | 0 errores en 139 archivos | 0 errores en 139 archivos |
| import-linter | 4 kept, 0 broken | 4 kept, 0 broken | 4 kept, 0 broken |

RED/GREEN y `test-sanitizer` no aplican: solo documentos, ningún `.py` tocado. mypy pasó a la primera en todas las corridas.

Compuerta antes del commit, sobre el texto final (`./venv/Scripts/python.exe scripts/check.py`, código 0):
```
144 files already formatted
All checks passed!
Success: no issues found in 139 source files
Contracts: 4 kept, 0 broken.
TOTAL                                       2327      8    358      4  99.55%
Required test coverage of 92.0% reached. Total coverage: 99.55%
2000 passed, 129 warnings in 102.93s (0:01:42)

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```

"Verificación final" del plan, puntos 1 a 14, con el commit hecho: todos dan lo que el plan espera. La 5 y la 7, sin salida; la 6, 22 (E3); la 9, los dos README las
dos veces; la 13, los términos en `borrador-1` y la política en `borrador-2` en los dos. La 15 es la compuerta de arriba.

## Residuales
Ninguno nuevo. Siguen los del plan, y sus condiciones de despliegue: la `FRONTEND_URL` de `develop` se mira antes del merge.

## Dudas
Ninguna.
