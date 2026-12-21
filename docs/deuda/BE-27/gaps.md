# Gaps — BE-27

## Auditoría Fase A — 2026-12-21
**Veredicto Fase A: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Evidencia de cada comprobación:

- Árbol: `git status --short` vacío antes de escribir este archivo; HEAD `b35419b` (progress) sobre `e886ccd` (fase A),
  cuyo padre es `09c85cb` (la aprobación con E2).
- `progress.json`: JSON válido; `Fase_A` `completed` con `commit` `e886ccd`, que `git show --stat` confirma (2 archivos,
  138+/1-); `current_target` `Fase_B`; `last_handoff` presente; `edit_rules` y las otras cinco fases, sin cambios
  desde `09c85cb`.
- Mensaje de commit: idéntico al bloque "Commit" de la fase A (extraído de `plan.md`, comparado con
  `git log -1 --format=%B e886ccd`).
- Archivos: `e886ccd` toca solo ADR-0034 (3+/1-) y ADR-0035 (nuevo, 135 líneas), los dos de la fase; `b35419b`, solo
  `handoff-A.md` y `progress.json`.
- Cambios exactos: el Anexo A extraído de `plan.md` (155 líneas), con `<fecha>` cambiada por `21 dic 2026` (E2, punto 1),
  y el diff de `e886ccd` solo difieren en las dos líneas `index` (los hashes de los blobs, que cambian con la fecha).
  El commit no lleva `\r`.
- RED/GREEN: el Anexo trae `<fecha>` en 2 líneas, una por archivo; `git grep -n "<fecha>" e886ccd -- docs/adr` sale vacío.
  El RED no se volvió a ejecutar: se deduce del Anexo.
- Criterio de aceptación: de ADR-0034 solo cambia su línea de estado (1 línea por 3); compuerta en 0 con 1413 tests.
- Contenido de ADR-0035 contra el repositorio: las cuatro frases que cita de ADR-0034 están en sus puntos 1, 2 y 7; el
  mínimo de 40 000 está en `app/schemas/service.py:82` y `:245`; que un aprobado con otro monto queda por devolver y que
  un intento con resultado no cambia, en `PaymentService._settle` (`app/services/payment_service.py`). El punto 7 (el
  orden de la lista) se recalculó con un script propio sobre la cadena firmada del ejemplo, no con el adaptador, que
  todavía no existe: el id cambia solo en dos de los seis órdenes, el monto que resulta tiene cinco cifras como mucho,
  y el estado no cambia en ninguno.
- Compuerta re-ejecutada (`./venv/Scripts/python.exe scripts/check.py`, exit 0): `117 files already formatted`,
  `All checks passed!`, `Success: no issues found in 112 source files`, `Contracts: 4 kept, 0 broken.`,
  `Documentación coherente`, `1413 passed, 61 warnings`, `99.25%`. Igual a la línea base de `verificacion.md`
  (1413 passed · 99,25 % · ruff 0 en 117 · mypy 0 en 112 · 4 kept) y a lo pegado en `handoff-A.md`.
- Tests: la fase no exige tests de código (documental); ningún `.py` tocado.
- No comprobado: lo que ADR-0035 dice de la documentación de Wompi se contrastó solo con `verificacion.md` y su adenda;
  no se abrió ninguna página.
- No es la última fase: la "Verificación final" no aplica todavía.

## Auditoría Fase B — 2026-12-21
**Veredicto Fase B: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Evidencia de cada comprobación:

- Árbol: `git status --short` vacío antes de escribir este bloque; HEAD `75895dc` (progress) sobre `0726f43` (fase B),
  cuyo padre es `5654b14` (la auditoría de la fase A).
- `progress.json`: JSON válido; `Fase_B` `completed` con `commit` `0726f43`, que `git show --stat` confirma (3 archivos,
  36+/10-); `current_target` `Fase_C`; `last_handoff` presente; frente a `5654b14` solo cambian esos campos:
  `edit_rules` y las otras cinco fases siguen igual.
- Mensaje de commit: idéntico al bloque "Commit" de la fase B (extraído de `plan.md`, comparado con
  `git log -1 --format=%B 0726f43`).
- Archivos: `0726f43` toca solo los tres de la fase; `75895dc`, solo `handoff-B.md` y `progress.json`. El adaptador
  falso, sus tests y el router no cambian.
- Cambios exactos: el Anexo B extraído de `plan.md` y `git diff 0726f43^ 0726f43` son iguales byte a byte (5618
  caracteres, incluidas las líneas `index`). El commit no lleva `\r`.
- RED, reproducido en una copia `git archive` de `0726f43` con los dos archivos de `app/` de su padre (`import app`
  resuelve a la copia): `1 failed, 24 passed`, con `AttributeError: 'NoneType' object has no attribute 'status'` en
  `_settle` (`app/services/payment_service.py:229` de ese estado). Es el que el plan dedujo.
- GREEN: `test_a_signed_notice_that_is_not_about_a_payment_changes_nothing` pasa; con el resto de su archivo y
  `tests/test_fake_payment_gateway.py`, 52 passed. Comprueba el argumento que recibe el puerto, el estado releído del
  intento y de la reserva, y que no hay filas de auditoría.
- Criterio de aceptación: 1414 tests, uno más que la línea base, y mypy acepta el adaptador falso sin tocarlo.
- `AGENTS.md`: el doble lleva `create_autospec(PaymentGateway, instance=True)`; el servicio no importa FastAPI ni un
  adaptador; ninguna excepción de dominio, ruta ni variable nueva; docstrings al día en los dos métodos que cambian. Que
  el docstring del webhook (`app/api/routers/payment.py`) todavía no nombre este aviso es de la fase F, según el plan.
- Compuerta re-ejecutada (`./venv/Scripts/python.exe scripts/check.py`, exit 0): `117 files already formatted`,
  `All checks passed!`, `Success: no issues found in 112 source files`, `Contracts: 4 kept, 0 broken.`,
  `Documentación coherente`, `1414 passed, 61 warnings`, `99.26%`. Línea base de `verificacion.md`: 1413 passed ·
  99,25 % · ruff 0 en 117 · mypy 0 en 112 · 4 kept. Igual a lo pegado en `handoff-B.md`. `ruff check`,
  `ruff format --check` y `mypy` sobre los tres archivos de la fase: sin errores.
- No comprobado: el 200 del webhook ante un aviso así, por HTTP. Ningún adaptador devuelve `None` todavía, y el test de
  esa ruta es de la fase E; aquí se leyó en el router, que responde 200 si `handle_event` no lanza.
- No es la última fase: la "Verificación final" no aplica todavía.

## Auditoría Fase C — 2026-12-21
**Veredicto Fase C: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Evidencia de cada comprobación:

- Árbol: `git status --short` vacío antes de escribir este bloque; HEAD `14d5776` (progress) sobre `bbe2883` (fase C),
  cuyo padre es `a9857b5` (la auditoría de la fase B).
- `progress.json`: JSON válido; `Fase_C` `completed` con `commit` `bbe2883`, que `git show --stat` confirma (3 archivos,
  717+); `current_target` `Fase_D`; `last_handoff` presente; frente a `a9857b5` solo cambian esos campos: `edit_rules` y
  las otras cinco fases siguen igual.
- Mensaje de commit: idéntico al bloque "Commit" de la fase C (extraído de `plan.md`, comparado con
  `git log -1 --format=%B bbe2883`).
- Archivos: `bbe2883` toca solo los tres de la fase; `14d5776`, solo `handoff-C.md` y `progress.json`.
- Cambios exactos: el Anexo C extraído de `plan.md` y `git diff bbe2883^ bbe2883` son iguales byte a byte (29511
  caracteres, incluidas las líneas `index`). El commit no lleva `\r`. E1 (la lista exacta) está en
  `app/adapters/wompi_payment_gateway.py:198`; el orden no se exige, como dice E2.
- RED, reproducido en una copia `git archive` de `bbe2883` sin el adaptador (`import app` resuelve a la copia):
  `ModuleNotFoundError: No module named 'app.adapters.wompi_payment_gateway'` al recoger el archivo. Es el que el plan
  dedujo.
- GREEN: `tests/test_wompi_payment_gateway.py`, 84 passed; con esos tests solos, el adaptador queda en 66 sentencias y 12
  ramas, 100 %.
- Los tests detectan el fallo: diez cambios del adaptador en esa copia (lista que admite más campos, repetidos o cualquiera;
  sin comparar la firma; sin distinguir mayúsculas; comparar texto y no bytes; hora sin zona; moneda libre; tope de 21;
  otro secreto) hacen fallar al menos un caso cada uno.
- Sonda propia, fuera de la suite: con sustitutos Unicode sueltos en la referencia, el id, el medio de pago o la firma,
  `NaN`, enteros de 5000 cifras, claves repetidas y anidamiento de 50 000 niveles, todo acaba en `InvalidPaymentEventError`
  y nada en otra excepción. La firma de integridad coincide con un SHA-256 calculado aparte. El ejemplo del punto 7 de
  ADR-0035 (id recortado al reordenar la lista) se comporta como el ADR lo declara: es el límite que David aceptó en E2.
- Criterio de aceptación: 1498 tests, los 1414 de la fase B más 84; adaptador al 100 %; import-linter, 4 kept.
- `AGENTS.md`: el adaptador no importa FastAPI, Starlette, un cliente HTTP ni la configuración; `InvalidPaymentEventError`
  ya estaba registrada (`app/main.py:151`); ninguna ruta, excepción ni variable nueva; los topes de `id` (64) y
  `payment_method_type` (50) son los de sus columnas (`app/models/payment.py:92-93`); la fábrica de avisos está en
  `tests/conftest.py`; ninguna aserción sobre texto en español. Ninguna llave de Wompi en el repositorio (comando 7 de la
  "Verificación final": vacío). Nadie construye el adaptador todavía, como dice el plan.
- Compuerta re-ejecutada (`./venv/Scripts/python.exe scripts/check.py`, seis pasos en verde): `119 files already
  formatted`, `Success: no issues found in 114 source files`, `Contracts: 4 kept, 0 broken.`, `Documentación coherente`,
  `1498 passed, 61 warnings`, `99.28%`. Línea base de `verificacion.md`: 1413 passed · 99,25 % · ruff 0 en 117 · mypy 0 en
  112 · 4 kept. Igual a lo pegado en `handoff-C.md`. `ruff check`, `ruff format --check` y `mypy` sobre los tres archivos
  de la fase: sin errores.
- No comprobado: nada contra Wompi (que su página acepte la firma y que un aviso real la pase son las rondas 1 y 2 de
  David), ni se abrió su documentación; el adaptador por HTTP, que es de la fase E; y nada contra PostgreSQL.
- No es la última fase: la "Verificación final" no aplica todavía.

## Auditoría Fase D — 2026-12-21
**Veredicto Fase D: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Evidencia de cada comprobación:

- Árbol: `git status --short` vacío antes de escribir este bloque; HEAD `aa4c3a8` (progress) sobre `3c35957` (fase D),
  cuyo padre es `32a6a14` (la auditoría de la fase C).
- `progress.json`: JSON válido; `Fase_D` `completed` con `commit` `3c35957`, que `git show --stat` confirma (4 archivos,
  44+/2-); `current_target` `Fase_E`; `last_handoff` presente; frente a `32a6a14` solo cambian esos campos: `edit_rules` y
  las otras cinco fases siguen igual.
- Mensaje de commit: idéntico al bloque "Commit" de la fase D (extraído de `plan.md`, comparado con
  `git log -1 --format=%B 3c35957`).
- Archivos: `3c35957` toca solo los cuatro de la fase; `aa4c3a8`, solo `handoff-D.md` y `progress.json`.
- Cambios exactos: el Anexo D extraído de `plan.md` (113 líneas) y `git diff 3c35957~1 3c35957` son iguales byte a byte
  (`cmp`), incluidas las líneas `index`. Los cuatro archivos del commit no llevan `\r`.
- RED, reproducido en una copia `git archive` de `3c35957` con `app/core/config.py` y `.env.example` de su padre
  (`import app` resuelve a la copia): `2 failed, 51 passed` en `tests/test_config.py`; fallan
  `test_optional_variables_keep_their_current_defaults` y `test_wompi_keys_are_read_from_the_environment`. Son los dos que
  el plan dedujo.
- GREEN: `tests/test_config.py`, 53 passed. Tres cambios de `config.py` en otra copia (llave pública obligatoria, una llave
  leída de la variable de otra, un valor por defecto no vacío) hacen fallar al menos un test cada uno.
- Criterio de aceptación: 1499 tests, los 1498 de la fase C más uno; `PAYMENT_GATEWAY=wompi` sigue rechazado
  (`literal_error` en `payment_gateway`), por el test que ya existía (`tests/test_config.py:211`) y por una sonda sobre la
  copia. La misma sonda: con `fake` y sin las tres variables, `Settings` se construye y las llaves quedan vacías.
- `AGENTS.md`: las tres variables son campos de `Settings`, con su línea en `.env.example` (`:75-77`, vacías) y su valor
  de prueba en el `conftest.py` de la raíz (`:23-25`); nadie más las lee; ninguna ruta, excepción ni dependencia nueva;
  ninguna aserción sobre texto en español. Ninguna llave de Wompi en el repositorio (comando 7 de la "Verificación final":
  vacío); `.env` no está versionado.
- Compuerta re-ejecutada (`./venv/Scripts/python.exe scripts/check.py`, exit 0): `119 files already formatted`,
  `All checks passed!`, `Success: no issues found in 114 source files`, `Contracts: 4 kept, 0 broken.`,
  `Documentación coherente`, `1499 passed, 61 warnings`, `99.28%`. Línea base de `verificacion.md`: 1413 passed ·
  99,25 % · ruff 0 en 117 · mypy 0 en 112 · 4 kept. Igual a lo pegado en `handoff-D.md`. `ruff check`,
  `ruff format --check` y `mypy` sobre los tres `.py` de la fase: sin errores.
- No comprobado: el arranque de la aplicación con el `.env` de David o con la configuración de `develop` (no se leyó
  ninguno); que los prefijos y el menú del panel que nombra `.env.example` sean los de Wompi, contrastados solo con el
  plan; y nada contra Wompi ni contra PostgreSQL.
- No es la última fase: la "Verificación final" no aplica todavía; de ella solo se corrieron los comandos 7, 10 y 12, los
  tres vacíos.

## Auditoría Fase E — 2026-12-21
**Veredicto Fase E: PASS (0 bloqueantes, 1 opcionales).**

[OPCIONAL] — Fase E — Una llave con el prefijo correcto y el resto mal pegado deja arrancar la aplicación: el validador solo mira cómo empieza (`app/core/config.py`, `_wompi_has_the_keys_of_one_environment`) — sonda con valores inventados en variables de entorno: `WOMPI_EVENTS_SECRET="test_events_X "` (espacio al final) y las tres llaves con el prefijo solo (`pub_test_`, `test_integrity_`, `test_events_`) construyen `Settings`. No incumple el plan: P5 y ADR-0035, punto 3, piden mirar "sus prefijos". Efecto deducido, no medido: el error se vería en la página de Wompi o en un 400 del webhook, no al arrancar.

Evidencia de cada comprobación:

- Árbol: `git status --short` vacío antes de escribir este bloque; HEAD `a67d543` (progress) sobre `23212d5` (fase E),
  cuyo padre es `c147a4f` (la auditoría de la fase D).
- `progress.json`: `Fase_E` `completed` con `commit` `23212d5`, que `git show --stat` confirma (5 archivos, 346+/15-);
  `current_target` `Fase_F`; `last_handoff` presente; frente a `c147a4f` solo cambian esos campos: `edit_rules` y las
  otras cinco fases siguen igual.
- Mensaje de commit: idéntico al bloque "Commit" de la fase E (extraído de `plan.md`, comparado con
  `git log -1 --format=%B 23212d5`).
- Archivos: `23212d5` toca solo los cinco de la fase; `a67d543`, solo `handoff-E.md` y `progress.json`.
- Cambios exactos: el Anexo E extraído de `plan.md`, aplicado con `git apply` sobre una copia `git archive` de `23212d5^`,
  da los cinco archivos del commit, iguales (`cmp`, sin contar `\r`). El diff del commit no lleva `\r`.
- RED, reproducido en una copia de `23212d5` con `app/core/config.py` y `app/api/dependencies.py` de su padre
  (`import app` resuelve a la copia): `15 failed, 56 passed`, los mismos 15 que nombra `handoff-E.md`.
- GREEN: `tests/test_config.py` y `tests/test_wompi_routes.py`, 71 passed. Están los 18 casos nuevos del plan (10 y 8), y
  el valor rechazado `wompi` pasó a `WOMPI`.
- Los tests detectan el fallo: nueve cambios en otra copia (sin validar; validar también con `fake`; un solo ambiente;
  nombrar las llaves del otro ambiente; prefijo público laxo; construir siempre el falso; secretos cambiados; usar
  `PAYMENT_EVENTS_SECRET`; `wompi` por defecto) hacen fallar al menos un caso cada uno.
- Arranque real, fuera de la suite (los tests de rutas usan `model_copy`, que no pasa por el validador): importando
  `app.main` en la copia con variables de entorno inventadas, `wompi` con llaves arranca y da `WompiPaymentGateway`; `wompi`
  sin llaves no arranca y nombra las tres; `fake` sin llaves arranca y da `FakePaymentGateway`.
- El error no enseña valores: con llaves ausentes, de otro ambiente o cambiadas por la privada, el texto solo nombra las
  variables; lo asegura además `hide_input_in_errors=True` (`app/core/config.py:42`), que ya existía.
- Criterio de aceptación: 1517 tests, los 1499 de la fase D más 18; `get_payment_gateway` tiene prueba directa con los dos
  valores (`tests/test_wompi_routes.py:90` y `:100`).
- `AGENTS.md`: el adaptador lo construye `get_payment_gateway` con la configuración inyectada; ninguna ruta, excepción,
  variable ni dependencia nueva; `InvalidPaymentEventError` sigue registrada (`app/main.py:151`); sin mocks, y ninguna
  aserción sobre texto en español. Que `AGENTS.md` diga "hoy solo admite `fake`" es el residual R1, de David.
- Compuerta re-ejecutada (`./venv/Scripts/python.exe scripts/check.py`, exit 0): `120 files already formatted`,
  `All checks passed!`, `Success: no issues found in 115 source files`, `Contracts: 4 kept, 0 broken.`,
  `Documentación coherente`, `1517 passed, 61 warnings`, `99.29%`. Línea base de `verificacion.md`: 1413 passed ·
  99,25 % · ruff 0 en 117 · mypy 0 en 112 · 4 kept. Igual a lo pegado en `handoff-E.md`. `ruff check` y `mypy` sobre los
  cuatro `.py` de la fase: sin errores.
- No comprobado: nada contra Wompi (rondas 1 y 2 de David, precondición de la fase F) ni contra PostgreSQL; el arranque
  con el `.env` de David o con la configuración de `develop`; y los prefijos de las llaves, contrastados solo con el plan.
- No es la última fase: la "Verificación final" no aplica todavía. De ella se corrieron los comandos 1, 2, 5 a 8, 10 y 12,
  con el resultado del plan; el 3 da una línea (`app/adapters/fake_payment_gateway.py:3`) y el 11 da 14 de 18, porque
  faltan los cuatro archivos de la fase F.

## Auditoría Fase F — 2026-12-21
**Veredicto Fase F: PASS (0 bloqueantes, 1 opcionales).**

[OPCIONAL] — Fase F — Los dos README y el docstring del webhook dicen, sin nombrar la pasarela, que todo aviso firmado responde 200, también el que no trata de un pago, y que solo es 400 el que no lleva firma válida o no se puede leer (`README.md:244`, `README.es.md:241`, `app/api/routers/payment.py:22-27`). Hay dos casos en que no es así: con `fake`, el valor por defecto, un aviso firmado que no es de un pago se rechaza; y con `wompi`, también un `transaction.updated` bien firmado cuya lista de campos no es exactamente id, estado y monto — sonda sobre una copia de la fase: `nequi_token.updated` firmado da `InvalidPaymentEventError` con el falso y `None` con Wompi; un `transaction.updated` firmado con cuatro campos da `InvalidPaymentEventError` con Wompi; esa excepción es 400 (`app/main.py:151`). No incumple el plan: es el texto literal del Anexo F, y las dos conductas están decididas (P3; E1 y ADR-0035, punto 5). El falso nunca manda ese aviso. El primer caso lo declara también `handoff-F.md`.

Evidencia de cada comprobación:

- Árbol: `git status --short` vacío antes de escribir este bloque; HEAD `1e8063f` (progress) sobre `73b55ba` (fase F),
  cuyo padre es `a145ef6` (la bitácora de David con el cierre de sus rondas).
- Precondición: `docs/bitacora/2026-12-21.md` registra las rondas 1 y 2 terminadas (paso 2.7) y ninguna detenida; se
  commiteó antes que la fase.
- `progress.json`: JSON válido; `Fase_F` `completed` con `commit` `73b55ba`, que `git show --stat` confirma (4 archivos,
  82+/11-); `current_target` `null`, porque no quedan fases; `last_handoff` presente; frente a `a145ef6` solo cambian esos
  campos: `edit_rules` y las otras cinco fases siguen igual, y sus hashes existen.
- Mensaje de commit: idéntico al bloque "Commit" de la fase F (extraído de `plan.md`, comparado con
  `git log -1 --format=%B 73b55ba`).
- Archivos: `73b55ba` toca solo los cuatro de la fase; `1e8063f`, solo `handoff-F.md` y `progress.json`.
- Cambios exactos: el Anexo F extraído de `plan.md` (193 líneas) y `git diff 73b55ba~1 73b55ba` son iguales byte a byte,
  incluidas las líneas `index`; aplicado además sobre una copia `git archive` del padre, da los cuatro archivos del commit.
  El diff no lleva `\r`. En los dos `.py` solo cambian docstrings: sin ellos, el árbol sintáctico es el mismo.
- RED y GREEN del plan (`git grep -cE "[/]pagos"`): en `73b55ba~1`, vacío (exit 1); en `73b55ba`, 4 y 4. La fase no lleva
  tests nuevos.
- Lo que dicen los README, leído contra el código: los cinco campos de la respuesta, el 201 y el 200, los 409 y 404 de
  `POST /reservas/{reservation_id}/pagos` (`app/services/payment_service.py`), los prefijos y el error de arranque
  (`app/core/config.py`), y la página de pago firmada coinciden. Las dos versiones dicen lo mismo.
- No es hallazgo de esta fase: los README no nombran el límite de `(backlog BE-91)`, un pago aprobado sobre una referencia
  ya rechazada que la aplicación ignora. E3 dice que no cambia ningún Anexo, y el arreglo es ese ítem.
- `AGENTS.md`: ninguna ruta, excepción, variable, dependencia ni test nuevo; docstrings en inglés. Que `AGENTS.md:111` diga
  "hoy solo admite `fake`" es el residual R1, de David, tras esta auditoría.
- Compuerta re-ejecutada (`./venv/Scripts/python.exe scripts/check.py`, exit 0): `120 files already formatted`,
  `All checks passed!`, `Success: no issues found in 115 source files`, `4 kept, 0 broken` (import-linter en verde),
  `Documentación coherente`, `1517 passed, 61 warnings`, `99.29%`. Línea base de `verificacion.md`: 1413 passed ·
  99,25 % · ruff 0 en 117 · mypy 0 en 112 · 4 kept. Igual a lo pegado en `handoff-F.md`. `ruff check`,
  `ruff format --check` y `mypy` sobre los dos `.py` de la fase: sin errores.
- "Verificación final" del plan, los trece comandos sobre `1e8063f`, todos con el valor esperado:

```text
1.  3 líneas: app/adapters/wompi_payment_gateway.py:23, :124 y :159
2.  vacío
3.  vacío
4.  README.es.md:4 · README.md:4
5.  3 líneas: tests/test_wompi_routes.py:18, :90 y :100
6.  1 línea: app/adapters/wompi_payment_gateway.py:15 (from urllib.parse import urlencode)
7.  vacío
8.  6 líneas: .env.example:75-77 · conftest.py:23-25
9.  vacío
10. vacío
11. 18
12. vacío
13. exit 0; 1517 passed; 99.29 %
```

- Fuera de los comandos del plan: en `app/`, `tests/` y `.env.example`, las menciones de BE-27 que quedan citan el origen;
  ninguna lo da por pendiente. El `openapi.json` generado en la copia contiene "not about a payment", el texto que busca
  el paso 3.1 de David.
- No comprobado: la ronda 3 de David, en `develop`, que va tras el merge y el CD; nada contra Wompi ni contra PostgreSQL:
  las rondas 1 y 2 constan por la bitácora y no se repitieron; los nombres del panel de Wompi y que guarde una URL de
  eventos por ambiente, contrastados solo con el plan y la bitácora; y cómo se ven los README en GitHub. Context7 no
  conectó.
