# Handoff — BE-70 · Fase L (los README muestran cómo se reserva)

- **Commit de la fase:** `1c69b94` — `docs(readme): show how a tourist books a package` (el mensaje exacto del plan,
  `plan.md:831-844`, con el trailer `Co-Authored-By`, escrito a un archivo y pasado con `git commit -F`).
- **Contrato:** Fase L de `docs/deuda/BE-70/plan.md` (líneas 824-843) y su Anexo L (líneas 4828-4879), aprobado en E2.
- **Pasos de David:** P0, P1, P2 y P3 corridos antes de esta fase (bitácora `docs/bitacora/2026-12-12.md`; P3 en el
  tramo "Fase K de BE-70 auditada y paso P3 de David", commit `e64b52e`). La fase L no tiene paso de David y no queda
  ninguno contra PostgreSQL.
- **Es la última fase del plan:** `current_target` queda en `null`.

## Ritual de arranque

- `git status --short` limpio; `git log --oneline -1` → `e64b52e`. `current_target` = `Fase_L`.
- Línea base: `Base develop` de `verificacion.md:193` = `0f34c7c`. `git fetch origin` correcto;
  `git rev-parse --short origin/develop` → `0f34c7c`; `git rev-parse --short $(git merge-base HEAD origin/develop)` →
  `0f34c7c`. Vigente.
- Compuerta antes de tocar nada: exit 0 · `91 files already formatted` · `All checks passed!` · mypy
  `Success: no issues found in 86 source files` · `Analyzed 65 files, 200 dependencies.` · `Contracts: 4 kept, 0
  broken.` · `Documentación coherente` · `TOTAL 1422 10 214 6 99.02%` · `1111 passed, 45 warnings` ·
  `Compuerta superada.` Igual que la salida del handoff de K.

## Cómo se aplicó

Bloque del Anexo L extraído de `plan.md` (entre `~~~~diff` y `~~~~`, desde la línea 4828) a
`…\scratchpad\be70-L.diff` (48 líneas). Sin tests (la fase dice "no aplica"), así que una sola aplicación:

1. Antes: `grep -c "/reservas/" README.md README.es.md` → `0` y `0`.
2. `git -c core.autocrlf=false apply --check` sin error; `git -c core.autocrlf=false apply` → aplicado.
3. Después: `grep -c "/reservas/" README.md README.es.md` → `README.md:2`, `README.es.md:2` (lo que pide la fase).
4. `git apply -R --check` del Anexo sin error: el árbol es el Anexo, sin retoques.

Contraste de los nombres que cita el texto (solo lectura, no cambia nada): `RESERVATION_PAYMENT_MINUTES`,
`UNPAID_RESERVATIONS_LIMIT` y `UNPAID_RESERVATIONS_WINDOW_HOURS` están en `.env.example:59-63` y en
`app/core/config.py:56-60`; `service_id` y `reservation_date` en `app/schemas/reservation.py:22-23`;
`min_lead_days` con `server_default="1"` en `app/models/service.py:71`; `reservations_left_outside` en
`app/schemas/service.py:225`.

## Archivos tocados (`git show --stat --format= 1c69b94`)

```
 README.es.md | 13 +++++++++++++
 README.md    | 13 +++++++++++++
 2 files changed, 26 insertions(+)
```

Los dos que nombra la fase; ninguno más. En cada README, tras el párrafo de `availability_mode`: la viñeta de
`POST /reservas/` (solo turistas; admin y superadmin → 403), el cuerpo de ejemplo (`service_id`,
`reservation_date`) y un párrafo con la respuesta 201, el 400 de la fecha, el 404 de la papelera, los cuatro 409
(ADR-0029) y la clave `reservations_left_outside` del `PUT /servicios/{id}` (ADR-0028).

## Compuerta de salida (`./venv/Scripts/python.exe scripts/check.py`, exit 0)

```
91 files already formatted
All checks passed!
Success: no issues found in 86 source files
Analyzed 65 files, 200 dependencies.
Contracts: 4 kept, 0 broken.
Documentación coherente (reglas: R1 comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).
TOTAL                                       1422     10    214      6  99.02%
Required test coverage of 92.0% reached. Total coverage: 99.02%
1111 passed, 45 warnings in 44.49s

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```

Criterio de aceptación de la fase: compuerta en 0 con `1111 passed` (sin cambios) → cumplido. Ratchet: cobertura
99,02 % = 99,02 % de entrada (≥ 98,89 % de la verificación); 4 kept = 4; ruff 0 y mypy 0, como antes. La fase no toca
ningún `.py`, así que no hay `ruff`/`mypy` por archivo que correr.

## Verificación final del plan (`plan.md:1085-1142`), corrida tras el commit

```
1 217        2 6        3 2        4 4        5 16 5      6 8        7 5        8 9
9 16         10 14 14 5 11 13      12 2       13 7 1      14 3       15 25      16 0
17 2         18 2 3 0   19 13      20 9       21 3 y <fecha> 0 en los cuatro ADR
22 README.md:2 README.es.md:2      23 37      25 0
```

Todas coinciden con lo esperado. Dos notas: en el 5, `grep -rn` sobre `alembic/versions/` escribe por stderr
"binary file matches" de los `.pyc` de `__pycache__`; no entran en el conteo (`16`). En el 19 corrí solo el `ls`
(`13`); `alembic heads` no lo corrí porque lee `DATABASE_URL` del `.env` (el plan lo dice: "en el repo lo da el
.env"). El 24 es la compuerta de arriba.

## Residuales

- Ninguno nuevo de esta fase. Los del plan (R1 a R12) siguen como el plan los deja; R7 (cierre del ítem: CONTEXT,
  PLAN §2b, backlog BE-70, BE-13, A3 y la nota de BE-73) es de la sesión de cierre.
- Fuera de alcance, como dice la fase: las notas de versión (PR `chore(release)`, ADR-0025).

## Dudas

- Ninguna.
