# Gaps — BE-91

## Auditoría Fase A — 2026-12-22
**Veredicto Fase A: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Evidencia de cada comprobación:

- Árbol: `git status --short` vacío antes de escribir este archivo; HEAD `dd4e9e2` (registro) sobre `abf1e7d` (fase A),
  cuyo padre es `30158e8` (la aprobación con E1).
- `progress.json`: `Fase_A` `completed` con `commit` `abf1e7d`, que `git show --stat` confirma (3 archivos, 153+/2-);
  `current_target` `Fase_B`; `last_handoff` presente; `edit_rules` y las otras cuatro fases, sin cambios.
- Contenido: sobre una copia de `30158e8` fuera del repositorio se aplicaron el Anexo A, el parche de la nota 3 de E1 y
  `<fecha>` por `22 dic 2026`, en ese orden. Los tres archivos salen idénticos a los de `abf1e7d` (blobs `a6abcfa`,
  `60313fb` y `acd3fe8`). Sobre ese resultado, los Anexos B a E se aplican en orden sin error.
- Archivos: solo los tres de la fase; el registro toca solo `handoff-A.md` y `progress.json`. De ADR-0034 y ADR-0035
  solo cambia la línea de estado.
- RED/GREEN: en `30158e8` no existe `docs/adr/0036-*` y ADR-0034 no nombra ADR-0036; ahora `grep -c "ADR-0036"` da 1 y
  2, y `grep -c "<fecha>"` da 0, 0 y 0. La fase no pide tests de código.
- Citas: siete frases que ADR-0036 supersede de ADR-0034 y dos de ADR-0035 están literales en esos archivos.
- Mensaje del commit: idéntico al del plan, salvo `Claude Opus 5.6` en lugar de `5.5` en `Co-Authored-By`, que el plan
  permite ("la que dicte el sistema al ejecutar").
- Compuerta re-ejecutada por el auditor (exit 0), igual a la línea base de `verificacion.md`: 1517 passed; cobertura
  99.29% (`1950 10 298 6`); ruff format 120 archivos; ruff check 0; mypy 0 en 115; import-linter 4 kept, 0 broken.
- "Verificación final" del plan: no aplica, A no es la última fase.

## Auditoría Fase B — 2026-12-22
**Veredicto Fase B: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Evidencia de cada comprobación:

- Árbol: `git status --short` vacío antes de escribir este bloque; HEAD `2dbdb66` (registro) sobre `a5bb602` (fase B),
  cuyo padre es `eb6992e`.
- `progress.json`: JSON válido; `Fase_B` `completed` con `commit` `a5bb602`, que `git show --stat` confirma (5 archivos,
  288+/11-); `current_target` `Fase_C`; `last_handoff` presente; `edit_rules` y las otras cuatro fases, sin cambios.
- Contenido: el Anexo B, extraído de `plan.md` y aplicado sobre una copia de `eb6992e` fuera del repositorio, da un árbol
  idéntico al de `a5bb602` (`diff -r` vacío). E1 no cambia el Anexo B. Sobre ese resultado, los Anexos C, D y E se
  aplican en orden sin error.
- Archivos: solo los cinco de la fase; el registro toca solo `handoff-B.md` y `progress.json`.
- RED, en una copia de `eb6992e` con solo los tests del Anexo: `5 failed, 33 passed, 6 errors`, como el plan. GREEN, en
  una copia de `a5bb602`: `44 passed`.
- Mutantes, en la copia: la subida deja la referencia única (5 fallan); la bajada crea un índice normal (4); la bajada
  borra filas antes de crear el índice (2); el modelo deja la referencia única (3). Ninguno sobrevive.
- `alembic heads`: `b91e4a7c2d68 (head)`. La migración no se aplicó a ninguna base real; contra PostgreSQL solo se comprobó
  el SQL que escribe Alembic (sus tests). La base real es la ronda 1 de David.
- Invariantes: `ix_payment_attempts_gateway_transaction_id`, `uq_payment_attempt_one_kept_approval` y
  `uq_payment_attempt_one_pending` siguen únicos en el modelo y tras la subida, fijados por tests.
- Mensaje del commit: idéntico al del plan, salvo `Claude Opus 5.6` en lugar de `5.5` en `Co-Authored-By`, que el plan
  permite ("la que dicte el sistema al ejecutar").
- Compuerta re-ejecutada por el auditor (exit 0): 1526 passed (línea base 1517, +9 como el plan); cobertura 99.29%
  (`1950 10 298 6`), igual a la línea base; ruff format 121 archivos; ruff check 0; mypy 0 en 116; import-linter 4 kept,
  0 broken. `mypy` sobre los cinco archivos de la fase, 0; `ruff` con la exclusión del proyecto (`alembic/versions`), 0.
- "Verificación final" del plan: no aplica, B no es la última fase.

## Auditoría Fase C — 2026-12-22
**Veredicto Fase C: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Evidencia de cada comprobación:

- Árbol: `git status --short` vacío antes de escribir este bloque; HEAD `6a28063` (registro) sobre `4f6f558` (fase C),
  cuyo padre es `945bfdc`. `plan.md` no cambió desde `945bfdc`.
- `progress.json`: JSON válido; `Fase_C` `completed` con `commit` `4f6f558`, que `git show --stat` confirma (2 archivos,
  88+/7-); `current_target` `Fase_D`; `last_handoff` presente; `edit_rules` y las otras cuatro fases, sin cambios.
- Contenido: el Anexo C, extraído de `plan.md` y aplicado sobre una copia de `945bfdc` fuera del repositorio, da los
  mismos blobs que `4f6f558` (`b568d50` y `67e8052`) y ningún otro archivo distinto. E1 no cambia el Anexo C. Sobre ese
  resultado, los Anexos D y E se aplican en orden sin error.
- Archivos: solo los dos de la fase; el registro toca solo `handoff-C.md` y `progress.json`.
- RED, en una copia de `945bfdc` con solo los tests del Anexo: `4 failed, 13 passed`, como el plan (el de la primera fila
  pasa ya en RED, como el plan avisa). GREEN, en una copia de `4f6f558`: `17 passed`.
- Mutantes, en la copia: orden por id descendente (2 fallan); sin `ORDER BY` (1); sin `LIMIT` (2); sin `FOR UPDATE` (2);
  buscar por referencia y no por transacción (1); la búsqueda bloquea (1); sin `populate_existing` (1). Ninguno sobrevive.
- Criterio de aceptación: `grep -rn holds_transaction app` da su definición y su mención en el docstring de
  `lock_by_reference`; ninguna llamada. El repositorio no hace `commit()`.
- Límite, ya declarado por el plan: el bloqueo y la lectura posterior a él no se ejercitan en SQLite; aquí solo se fija el
  SQL que recibiría PostgreSQL. Lo concurrente es la ronda 1 de David.
- Mensaje del commit: idéntico al del plan, salvo `Claude Opus 5.6` en lugar de `5.5` en `Co-Authored-By`, que el plan
  permite ("la que dicte el sistema al ejecutar").
- Compuerta re-ejecutada por el auditor (exit 0): 1531 passed (línea base 1517; +9 de B y +5 de C, como el plan);
  cobertura 99.29% (`1953 10 298 6`), igual a la línea base; ruff format 121 archivos; ruff check 0; mypy 0 en 116;
  import-linter 4 kept, 0 broken. `ruff` y `mypy` sobre los dos archivos de la fase, 0.
- "Verificación final" del plan: no aplica, C no es la última fase.

## Auditoría Fase D — 2026-12-22
**Veredicto Fase D: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Evidencia de cada comprobación:

- Árbol: `git status --short` vacío antes de escribir este bloque; HEAD `695f67b` (registro) sobre `37fcdd9` (fase D),
  cuyo padre es `19f63fc`. `plan.md` no cambió desde `19f63fc`.
- `progress.json`: JSON válido; `Fase_D` `completed` con `commit` `37fcdd9`, que `git show --stat` confirma (3 archivos,
  431+/24-); `current_target` `Fase_E`; `last_handoff` presente; `edit_rules` y las otras cuatro fases, sin cambios.
- Contenido: el Anexo D, extraído de `plan.md` y aplicado sobre una copia de `19f63fc` fuera del repositorio, da un árbol
  idéntico al de `37fcdd9` (`diff -r` vacío; blobs `e5bad0d`, `29a7445` y `fabc934`). E1 no cambia el Anexo D. Sobre ese
  resultado, `git apply --check` acepta el Anexo E.
- Archivos: solo los tres de la fase; el registro toca solo `handoff-D.md` y `progress.json`.
- RED, en una copia de `19f63fc` con solo los tests del Anexo: `16 failed, 36 passed`, como el plan (el del mismo aviso de
  otra transacción dos veces pasa ya en RED, como el plan avisa). GREEN, en una copia de `37fcdd9`: `52 passed`. Están los
  14 tests por el servicio y los 3 por la ruta; los dos de la deduplicación anterior no están en el diff.
- Mutantes, en la copia (tests que fallan; control sin mutar, `52 passed`): el corte viejo (16 si reemplaza la búsqueda,
  13 si se suma a ella: el 13 es la cifra del plan y explica la diferencia que anota el handoff); una transacción
  posterior no confirma (7); sin búsqueda (6); búsqueda antes del bloqueo (1); comparar solo con la fila bloqueada (4);
  el monto cobrado en la fila nueva (1); nunca por devolver (4); auditada como `UPDATE` (5); con otra referencia (6). Dos
  más, del auditor: la auditoría sin `refund_due` (4) y pisar la primera fila en vez de crear otra (12). Ninguno
  sobrevive.
- ADR-0036, leído contra `_settle`: el bloqueo va antes de la búsqueda, y la reserva después de las dos (punto 4); la fila
  nueva copia reserva, referencia y monto de la primera y nace con resultado (puntos 2 y 3; E1, nota 2); el `CREATE` lleva
  las ocho claves del punto 7; ningún `IntegrityError` de la fila nueva se captura (punto 4). `start_payment` no cambia.
- AGENTS §3 y §5: el servicio no importa FastAPI ni Starlette y cierra con `UnitOfWork`; ninguna excepción de dominio ni
  ruta nueva; tests sin mocks nuevos y sin aserciones sobre texto en español.
- Límite, ya declarado por el plan: dos avisos a la vez y la lectura tras el bloqueo no se ejercitan en SQLite; aquí solo
  se fija el orden del SQL que recibiría PostgreSQL. Es la ronda 1 de David; esta auditoría no tocó ninguna base real.
- Mensaje del commit: idéntico al del plan, salvo `Claude Opus 5.6` en lugar de `5.5` en `Co-Authored-By`, que el plan
  permite ("la que dicte el sistema al ejecutar"). Sin `!`, como decidió E1.
- Compuerta re-ejecutada por el auditor (exit 0): 1548 passed (línea base 1517; +9 de B, +5 de C y +17 de D, como el
  plan); cobertura 99.29% (`1957 10 300 6`), igual a la línea base; `payment_service.py` al 100 %; ruff format 121
  archivos; ruff check 0; mypy 0 en 116; import-linter 4 kept, 0 broken. `ruff` y `mypy` sobre los tres archivos, 0.
- "Verificación final" del plan: no aplica, D no es la última fase.

## Auditoría Fase E — 2026-12-22
**Veredicto Fase E: PASS (0 bloqueantes, 2 opcionales).**

- [OPCIONAL] — Fase E — El número 15 de la "Verificación final" no sale vacío como dice el plan: lista `docs/CONTEXT.md`,
  `docs/PLAN.md` y `docs/backlog.md` (7 líneas añadidas, 7 quitadas). No es deuda ni un archivo tocado por una fase: los
  cinco commits de fase dan 0 archivos de esa lista, y los cambios vienen de `f0e042c`, `30158e8` y `173a374`, commits
  documentales que ponen al día el estado de BE-91. El comando mide todo el rango desde `ea7cd02` y no descuenta esos
  commits. Nada que corregir en el repositorio; código, configuración y `AGENTS.md`, sin cambios en ese rango — evidencia:
  `git log --name-only ea7cd02..HEAD -- <lista del 15>` y `git diff --name-only <fase>~1 <fase> -- <lista del 15>`.
- [OPCIONAL] — Fase E — El "atrás" que la ronda 2 no pudo reproducir sigue escrito en `docs/adr/0036-*.md:39-40`
  ("volviendo atrás desde 'Pago rechazado'") y en el paso 3.2 del plan (`plan.md:950`), que David aún tiene que correr: en
  Brave, "atrás" no devuelve el formulario, y el segundo pago se hizo abriendo otra vez la misma dirección. Seguido al pie
  de la letra, 3.2 puede dejar la reserva `pending` y detener la ronda sin que falle el código. Los textos de la fase E no
  dicen "atrás". Ya está anotado como decisión pendiente de David — evidencia: `docs/bitacora/2026-12-22.md`, ronda 2,
  paso 2.5 y "Pendiente".

Evidencia de cada comprobación:

- Árbol: `git status --short` vacío antes de escribir este bloque; HEAD `915bc4e` (registro) sobre `44dc7c8` (fase E),
  cuyo padre es `35f29c5`. `plan.md` no cambió desde la aprobación (`30158e8`).
- `progress.json`: `Fase_E` `completed` con `commit` `44dc7c8`, que `git show --stat` confirma (3 archivos, 11+/8-);
  `current_target` `null`, por ser la última; `last_handoff` presente; `edit_rules` y las otras cuatro fases, sin cambios.
- Precondición: las rondas 1 y 2 están en `docs/bitacora/2026-12-22.md` (`35f29c5`, antes de la fase), y ninguna quedó
  detenida. Las dos desviaciones de la ronda 2 están declaradas; se leyó la bitácora, no se repitieron las rondas.
- Contenido: el Anexo E, extraído de `plan.md` y aplicado sobre una copia de `35f29c5` fuera del repositorio, da los mismos
  blobs que `44dc7c8` (`5dc0343`, `bdd8e56` y `65e5351`). E1 no cambia el Anexo E.
- Archivos: solo los tres de la fase; el registro toca solo `handoff-E.md` y `progress.json`. En `payment.py` solo cambian
  docstrings: el AST sin ellos es el mismo.
- RED/GREEN: los `grep -c` de la fase dan 1, 1 y 1 en `35f29c5`, y 0, 0 y 0 ahora. La fase no pide tests nuevos.
- El docstring, contra el código: el adaptador falso rechaza firmado otro tipo de aviso
  (`app/adapters/fake_payment_gateway.py:51`, `:144`) y el de Wompi, el de un pago cuya lista firmada no es la exacta
  (`app/adapters/wompi_payment_gateway.py:198`). El documento OpenAPI trae `of another kind`, la frase que busca el paso 3.1.
- Mensaje del commit: idéntico al del plan, salvo `Claude Opus 5.6` en lugar de `5.5` en `Co-Authored-By`, que el plan
  permite ("la que dicte el sistema al ejecutar"). Sin `!`.
- Compuerta re-ejecutada por el auditor, `Compuerta superada`: 1548 passed (línea base 1517, +31 como el plan); cobertura
  99.29% (`1957 10 300 6`), igual a la línea base; import-linter 4 kept, 0 broken; ruff format, ruff check, mypy y docs en
  verde. `ruff check` y `mypy` sobre `app/api/routers/payment.py`, 0.
- "Verificación final", corrida por el auditor sobre `915bc4e`: 1 → 0; 2 → 3; 3 → 5; 4 → 8; 5 → 3 y 3; 6 → 0; 7 → 0;
  8 → 2 y 1; 9 → 15; 10 → 27; 11 → `b91e4a7c2d68 (head)`; 12 → 0, 0 y 0; 13 → 0; 14 → 15; 15 → tres documentos (primer
  opcional); 16 → vacío; compuerta en verde. Quince de los dieciséis números coinciden, y el 15 no señala deuda.
- Límite: esta auditoría no tocó ninguna base real ni Wompi. Falta la ronda 3 de David, tras el merge y el CD.
