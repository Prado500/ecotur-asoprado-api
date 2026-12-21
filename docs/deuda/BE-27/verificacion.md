# Verificación — BE-27: el adaptador de Wompi (sandbox) no existe

**Veredicto:** confirmada
**Fuente del ítem:** `docs/backlog.md` (fila BE-27, línea 85). Sin tag de auditoría: nace del replan del 30 oct,
partido de BE-16. Reglas que lo rodean: ADR-0034 (puntos 1, 2, 7 y 11).
**Fecha:** 2026-12-21

## Qué describe el ítem

Falta el adaptador real de la pasarela: crear el checkout de Wompi en sandbox, verificar la firma de sus avisos y
traducir un aviso de Wompi al `PaymentEvent` del puerto. Es solo adaptador, sin lógica de negocio. BE-16 dejó hechos el
puerto, el adaptador falso y las dos rutas. La fila pide además a esta verificación: confirmar que no hay nada de Wompi
en `app/` ni en `tests/`; el mapa de archivos; qué da por supuesto el adaptador falso que un aviso real no cumpliría;
con qué se haría una petición HTTP de salida; y la línea base.

## Evidencia en el código

**Nada de Wompi está implementado.** Las 10 líneas de `app/`, `tests/` y `.env.example` que lo nombran son comentarios,
docstrings, un nombre de test o el valor rechazado de un test:

- `.env.example:68` — comentario: solo `fake` hasta BE-27.
- `app/adapters/fake_payment_gateway.py:3`, `:5`, `:6`, `:24` — docstrings.
- `app/api/dependencies.py:124` — docstring de `get_payment_gateway`.
- `app/core/config.py:63` — comentario.
- `tests/test_config.py:194` — `["wompi", "FAKE", ""]`: **la suite exige hoy que `wompi` se rechace.**
- `tests/test_fake_payment_gateway.py:81`, `:84` — nombre y docstring de un test del adaptador falso.

En `alembic/`, `scripts/`, `pyproject.toml`, `constraints.txt` y los dos README, ninguna.

**Lo que impide usar Wompi hoy:**

- `app/core/config.py:64` — `payment_gateway: Literal["fake"] = "fake"`: otro valor detiene la aplicación.
- `app/core/config.py:66` — `payment_events_secret` es el único campo de pagos además del anterior: no hay llave
  pública ni secreto de integridad.
- `app/api/dependencies.py:134` — `return FakePaymentGateway(settings.payment_events_secret)`, sin rama. Ningún test
  nombra `get_payment_gateway` (grep vacío en `tests/`): la elección del adaptador no tiene prueba directa.
- `app/adapters/` — solo `__init__.py` y `fake_payment_gateway.py`.

**Lo que el ítem encuentra hecho:**

- `app/services/payment_gateway.py:61-86` — el puerto. `start_payment` (`:64`) es síncrono y recibe `reference`,
  `amount` y `expires_at` (`:17-30`); `interpret_event` (`:74`) recibe cabeceras y cuerpo en bytes.
- `app/services/payment_service.py:185` y `:205` — los dos únicos sitios que llaman al puerto, sin `await`.
- `app/api/routers/payment.py:35` — el webhook entrega las cabeceras y el cuerpo sin tocar.
- `app/main.py:151` — `InvalidPaymentEventError` ya está registrada como 400: el adaptador no necesita una excepción nueva
  para un aviso que rechaza.
- `app/models/payment.py:43-47` — los cinco estados coinciden con los de Wompi.
- `pyproject.toml`, contratos "Capas" y "Los servicios y los adaptadores no conocen el transporte HTTP" — un archivo
  nuevo en `app/adapters/` queda cubierto sin tocar nada.

## Ficheros afectados (mapa completo)

**Código y configuración:**

- `app/adapters/wompi_payment_gateway.py` (nuevo; el nombre lo decide el plan) — el adaptador.
- `app/core/config.py:42-47`, `:62-66` — el valor `wompi`, los campos nuevos y el docstring de obligatorias.
- `app/api/dependencies.py:8`, `:121-134` — la rama que elige el adaptador, y su docstring.
- `.env.example:65-71` — las variables nuevas y el comentario. Lo exige `tests/test_config.py:333-335`.
- `conftest.py:20-21` (raíz) — un valor de prueba por campo nuevo. Lo exige `tests/test_config.py:338-342`.

**Tests:**

- `tests/test_wompi_payment_gateway.py` (nuevo).
- `tests/test_config.py:27-52` (`REQUIRED` y `OPTIONAL_DEFAULTS`; `:131` compara el conjunto exacto de campos),
  `:59-66` (`VALID_REQUIRED`) y `:194-207` (`wompi` deja de ser un valor rechazado).
- Un test de `get_payment_gateway`, que no existe, y uno del webhook con un aviso de Wompi, en un archivo que decida el
  plan (hoy el webhook se prueba en `tests/test_payment_webhook_route.py`, solo con el falso).

**Documentación:**

- `README.md:15` y `README.es.md:15` — las variables; después de `README.md:294` y `README.es.md:291`, las dos rutas de
  pagos, que ningún README describe (grep de `/pagos`: vacío).
- `app/adapters/fake_payment_gateway.py:3` — "It stands in for Wompi until backlog BE-27" deja de ser cierto.
- `AGENTS.md:111` — "que hoy solo admite `fake`" deja de ser cierto. Lo cambia un humano por PR, no un agente.

**Solo si el puerto pasara a ser asíncrono** (ver "Petición HTTP de salida"): `app/services/payment_gateway.py`,
`app/services/payment_service.py:153`, `:164`, `:175-187`, `:205`, `app/adapters/fake_payment_gateway.py`,
`tests/test_fake_payment_gateway.py`, `tests/test_payment_service.py:43-47` y `tests/test_payment_settlement.py`.

**No cambian:** el modelo, `alembic/`, `app/repositories/payment_repository.py`, los routers, los schemas de pagos ni
`tests/test_route_guards.py` (no hay ruta nueva).

## Rincones no mencionados por la fuente

Fuente de lo que sigue sobre Wompi: sus páginas públicas de Colombia, descargadas y leídas el 21 dic 2026: "Events" en
inglés, entera; de su versión en español, el cuerpo del aviso, la lista de tipos y las líneas sobre la firma; "Widget &
Checkout Web", "Transactions" y "Environments and Keys", enteras; de "Test Data for Sandbox", casi toda. **Leído, sin
probar contra el sandbox.** "Medido" es lo que se ejecutó en local, sin red.

### Qué da por supuesto el adaptador falso que un aviso real no cumple

1. **La firma es otra (medido).** El falso firma el cuerpo entero con HMAC-SHA256
   (`app/adapters/fake_payment_gateway.py:98`). Wompi: SHA256 simple de los valores que nombra `signature.properties`,
   en ese orden, más `timestamp`, más el secreto. Un aviso con forma y firma de Wompi da `InvalidPaymentEventError`.
2. **Para verificar hay que leer antes el cuerpo.** El falso comprueba antes de leer (`:140-144`) y ADR-0034, punto 7,
   dice que el adaptador comprueba la firma "antes de leer nada". Con Wompi, `properties`, `timestamp` y los valores
   están dentro del JSON: hay que interpretar un cuerpo aún no autenticado. Un cuerpo mal formado, `properties` que
   apunta a un campo inexistente o un `timestamp` ausente deben acabar en 400 y no en 500.
3. **`properties` no es fija:** la página pide leerla de cada aviso y no escribirla en el código.
4. **La firma no cubre la referencia ni el medio de pago.** En el ejemplo de la página, `properties` es
   `transaction.id`, `transaction.status` y `transaction.amount_in_cents`. La aplicación busca el intento por
   `reference` (`app/services/payment_service.py:231`). Quien tuviera un aviso firmado podría cambiarle la referencia
   sin romper la firma. Con el falso eso es imposible, porque firma todo el cuerpo.
5. **La firma puede venir en mayúsculas (medido).** El ejemplo de la página la muestra así; el falso compara con
   minúsculas y de forma exacta (`:141`), y rechaza su propia firma pasada a mayúsculas.
6. **El ejemplo de firma de "Events" no se reproduce (medido).** El SHA256 de la cadena que publica da `5a18ec5e…aefbe`
   y la página dice `3476DDA5…8BD0`. No sirve como caso de prueba. El ejemplo de la firma de integridad sí se
   reproduce: `37c84077…3bf5`.
7. **La página en inglés está incompleta:** su cuerpo de ejemplo no trae `signature`, `timestamp` ni `environment`; la
   versión en español (https://docs.wompi.co/docs/colombia/eventos/) sí.
8. **`environment` (`test` o `prod`) y `currency`:** el falso no los tiene y acepta un aviso en `USD` como pesos
   (medido). Wompi dice que solo cobra en `COP`.
9. **Otros tipos de aviso.** Wompi manda además `nequi_token.updated` y `bancolombia_transfer_token.updated`, y avisa de
   que la lista puede crecer. El falso los rechaza aunque estén firmados (`:51`; medido; `tests/test_fake_payment_gateway.py:139`),
   y eso es 400: Wompi lo reintentaría tres veces. El puerto no tiene forma de decir "firmado, pero no es para mí".
10. **Los campos de más no son un problema (medido):** un aviso con todos los campos de la página, firmado como el
    falso, se lee bien (`44900.00`, `NEQUI`).

### Lo que pide crear el checkout

- **Petición HTTP de salida: no hace falta para el Web Checkout.** Es un formulario `GET` a `https://checkout.wompi.co/p/`
  con `public-key`, `currency`, `amount-in-cents`, `reference` y `signature:integrity`, y el opcional
  `expiration-time`: la dirección se arma en local. El puerto puede seguir siendo síncrono y la llave privada no hace
  falta. Sí la piden crear la transacción por la API (`POST /v1/transactions`) y consultar su estado.
- **Si hiciera falta red:** ningún módulo de `app/` ni de `scripts/` importa un cliente HTTP. `aiohttp` es dependencia
  directa (`pyproject.toml:26`, `3.14.3`), sin importarse en `app/`; `httpx` (`0.28.1`) solo está en el extra `test`
  (`pyproject.toml:34`) y llega a producción como transitiva de `fastapi-mail`; `requests` es transitiva.
- **La firma de integridad** es SHA256 de referencia, monto, moneda, `expiration-time` (solo si se envía) y secreto de
  integridad. Es un secreto distinto del de eventos: `PAYMENT_EVENTS_SECRET` no sirve para esto.
- **`expires_at` llega sin zona en SQLite y con zona en PostgreSQL** (`tests/test_payment_service.py:74-76` ya lo
  compensa). El texto de `expiration-time` va dentro de la firma: tiene que ser el mismo en las dos partes y en UTC.
- **Un intento abierto se devuelve llamando otra vez al adaptador** (`app/services/payment_service.py:151-154`), y
  `tests/test_payment_start_route.py:86` exige el mismo cuerpo: la dirección tiene que ser determinista.
- **La referencia** (`uuid4().hex`, 32 caracteres, `payment_service.py:159`) cabe en lo que Wompi admite.

### Configuración

- `tests/test_config.py:131` compara el conjunto exacto de campos: cada campo nuevo va en `REQUIRED` o en
  `OPTIONAL_DEFAULTS`. Si las llaves de Wompi fueran obligatorias siempre, ningún entorno con `fake` arrancaría sin
  ellas; si fueran opcionales sin más, `wompi` arrancaría sin llaves. No hay hoy ningún campo que dependa de otro.
- Las llaves llevan el ambiente en el prefijo (`pub_test_`, `test_events_`, `test_integrity_`; con `prod` en
  producción). Nada en el código distingue sandbox de producción.
- `payment_events_secret` es `str` y no `SecretStr` (`config.py:66`): aparece en el `repr` de `Settings`. Es la forma
  de los demás secretos de esa clase; solo la contraseña del superadmin usa `SecretStr` (`:111`).

Fuera de alcance y ya en el backlog: sin `.dockerignore`, una imagen construida en local lleva el `.env`, y
`docker-compose.yml` no pasa las variables de pagos (BE-43).

## Patrones de detección (copiables)

```bash
# Hoy: 10 líneas, ninguna de implementación
git grep -niE "wompi" -- app tests alembic .env.example conftest.py README.md README.es.md pyproject.toml
# Hoy vacío; tras el ítem debe encontrar el adaptador
git grep -nE "class Wompi|checkout\.wompi\.co|signature:integrity" -- app
# Hoy encuentra la línea 64; tras el ítem, vacío
git grep -nE 'Literal\["fake"\]' -- app/core/config.py
# Textos que caducan con el ítem
git grep -nE "BE-27" -- app tests .env.example
# Hoy vacío: ningún README describe las rutas de pagos
git grep -nE "/pagos" -- README.md README.es.md
# Hoy vacío: ningún test directo de la elección del adaptador
git grep -n "get_payment_gateway" -- tests
# Hoy vacío: sin cliente HTTP en la aplicación
git grep -nE "^\s*(import|from)\s+(httpx|aiohttp|requests|urllib)" -- app scripts
```

## Línea base (`scripts/check.py` con el Python del venv por ruta, AGENTS §6)

- Base develop: `7c19516` (refrescada con `git fetch origin`; `git merge-base HEAD origin/develop` coincide). Corrida en
  la rama `item/be-27`, que solo añade documentación sobre esa base.
- Comando: `./venv/Scripts/python.exe scripts/check.py` — exit 0

```text
=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```

- pytest: `1413 passed, 61 warnings in 64.37s (0:01:04)`; 0 failed
- Cobertura total: `99.25%`
- ruff: `117 files already formatted`; `All checks passed!`
- mypy: `Success: no issues found in 112 source files`
- Contratos: 4 KEPT, 0 BROKEN

## Conclusión para el planificador

El plan resuelve tres cosas: un adaptador nuevo que arma la dirección del Web Checkout con su firma de integridad y
verifica y traduce el aviso; los campos de `Settings`, exigidos solo cuando la pasarela es `wompi`; y la rama de
`get_payment_gateway`, con su prueba. Incluye los dos README. Con el Web Checkout no hace falta red, librería nueva ni
tocar el puerto.

**No debe tocar** el servicio de pagos, el modelo, las migraciones, las rutas ni la firma del adaptador falso, del que
dependen la suite y los entornos con `fake`.

**Decisiones que necesitan a David:** qué responde un aviso firmado de otro tipo (hoy 400, que Wompi reintenta; un 200
pide cambiar el puerto o su contrato); si se acepta que la firma no cubra la referencia o se contrasta el aviso
consultando la transacción, lo que sí pide llave privada, red y un puerto asíncrono; si se rechaza un aviso de otro
`environment`; y qué dirección pública recibe los avisos. La primera y la segunda tocan ADR-0034, punto 7: un ADR
aceptado no se edita.

**Riesgos:** interpretar un cuerpo sin autenticar sin que ningún caso acabe en 500; comparar la firma sin distinguir
mayúsculas y en tiempo constante; no usar como caso de prueba el ejemplo de firma de "Events", que no se reproduce; y
la hora sin zona de SQLite dentro de la firma. Quedan por comprobar en el sandbox los puntos que lista la fila BE-27.

## Adenda — decisiones de David antes de planear (21 dic 2026, de las 08:02 a las 08:52; escrita el 21 dic; sesión Mentor)

Resuelve lo que la conclusión deja abierto. Donde la "Conclusión para el planificador" y esta adenda difieran, rige la
adenda. El planificador toma como dadas las líneas que dicen "Decidido"; donde dice "propón", espera una propuesta
razonada, con tu recomendación y sin alternativas medidas, y la elección la aprueba David en el plan; lo demás (fases,
tests, commits) es suyo. Regla del verificador: no reescribir, añadir. **Veredicto aceptado: confirmada. Línea base
aceptada:** `7c19516`, con la compuerta completa en verde (1413 passed · 99,25 % · ruff 0 en 117 · mypy 0 en 112 ·
4 kept).

**Tu prompt no lee `docs/backlog.md` ni las bitácoras.** Por eso la sección A transcribe lo que David ya había
decidido en la fila BE-27 y en las filas y los ADR que la citan (`docs/backlog.md:74`, `:85`, `:130` y `:146`;
ADR-0034). La sección B son sus decisiones del 21 dic. El texto literal de cada mensaje suyo está en
`docs/bitacora/2026-12-21.md`.

Contraste de la sesión Mentor contra el código de `409a773` (solo lectura; no repitió la compuerta, lo que la
verificación marca como "medido" sobre el adaptador falso ni tres de sus siete `grep`): coinciden
`tests/test_config.py:131`, `:194` y `:333-342`; `app/services/payment_service.py:151-154`, `:159`, `:185`, `:205` y
`:231`; `app/main.py:151`; `app/models/payment.py:43-47`; `AGENTS.md:111`; `app/adapters/fake_payment_gateway.py:51`;
`tests/test_fake_payment_gateway.py:139`; `tests/test_payment_start_route.py:86`; los dos contratos de
`pyproject.toml:113-127`; y cuatro `grep` (diez líneas, y tres vacíos). Repetido además: el SHA256 de la cadena que
publica "Eventos" da `5a18ec5e…aefbe`, y la página dice `3476DDA5…8BD0`; el ejemplo no se reproduce. Las páginas de
Wompi, en D.

**Calibre de este ítem, según el mapa de archivos de la verificación: mediano,** por dos archivos nuevos (el
adaptador y sus tests) y ocho que se tocan (`app/core/config.py`, `app/api/dependencies.py`, `.env.example`, el
`conftest.py` de la raíz, `tests/test_config.py`, los dos README y un docstring del adaptador falso), sin modelo,
migración ni ruta nueva. Su riesgo está fuera del repositorio, en lo que Wompi hace de verdad: lo ven los pasos de
David, no la suite. **Medición decidida por David: ligera** (B5). Si al planear crees que el ítem, o una fase,
merece medición completa, dilo arriba del resumen, con la razón; no la hagas por tu cuenta.

### A. Decidido antes de esta adenda (transcrito de las filas del backlog y de los ADR)

- **A1. Qué contiene** (fila BE-27; `docs/PLAN.md:97`): el adaptador real de Wompi para su ambiente de pruebas.
  Prepara el checkout, verifica la firma del aviso y lo traduce al `PaymentEvent` del puerto. Solo adaptador, sin
  lógica de negocio; en un PR propio.
- **A2. Dónde vive y qué no conoce** (ADR-0034, punto 2; `AGENTS.md:108-111`): en `app/adapters/`, sin FastAPI ni
  Starlette; importa el puerto y ningún servicio lo importa; lo construye `get_payment_gateway` según
  `Settings.payment_gateway`, que con este ítem admite además `wompi`.
- **A3. El webhook no cambia sus códigos** (ADR-0034, punto 7): un aviso sin firma válida, o que no se puede leer,
  responde 400 (`InvalidPaymentEventError`) y no escribe nada; todo aviso firmado responde 200, también el repetido,
  el de un intento que nadie empezó y el de una transacción que no terminó; cuenta el primer resultado final de cada
  intento. Ante una firma que no coincide, la página de Wompi dice ignorar el evento; ADR-0034 responde 400.
- **A4. Un cambio posterior del resultado de una transacción no se aplica:** cuenta el primero (ADR-0034, punto 11).
- **A5. Los secretos de Wompi no pasan por ninguna conversación ni por el repositorio** (David, 19 dic; AGENTS §2):
  van al `.env` de David y a la configuración de cada entorno. Hoy existen solo en su panel de Wompi.
- **A6. Lo leído en la documentación de Wompi se vuelve a consultar cuando se va a usar** (David, 18 y 19 dic;
  ADR-0034, punto 11). Hecho el 21 dic por el verificador y por la sesión Mentor: está en D.
- **A7. Criterio de David** (19 dic, 12:25): lo que más le interesa es evitar tropiezos con la integración del
  sandbox de Wompi; lo que la proteja no se deja para después.
- **A8. Una variable nueva es un campo de `Settings`,** con su línea en `.env.example` y su valor de prueba en el
  `conftest.py` de la raíz (ADR-0013; lo exige `tests/test_config.py`).
- **A9. Los dos README** no describen las dos rutas de pagos (`POST /reservas/{reservation_id}/pagos` y
  `POST /pagos/eventos`): este ítem lo hereda (fila BE-27, 19 dic), junto con sus variables nuevas.
- **A10. Leído en las páginas de Wompi y sin probar: se comprueba en su ambiente de pruebas** (fila BE-27; ADR-0034,
  punto 11; residual R11 del plan de BE-16). Van a los pasos de David (C9):
  (a) qué pasa con un pago que se intenta después de la hora de `expiration-time`;
  (b) que una referencia ya usada no se puede volver a usar, tampoco si su transacción se rechazó, y qué ve el
  turista cuando Wompi la rechaza;
  (c) que una referencia que la aplicación devuelve otra vez (el intento abierto) no se cobra dos veces, y qué hace
  la página de Wompi con una referencia que ya tiene una transacción `PENDING`.
- **A11. El adaptador falso sigue:** `fake` sigue siendo un valor de `PAYMENT_GATEWAY`, y de él dependen la suite y
  los entornos que no usan Wompi.

### B. Decidido por David el 21 dic

- **B1. A dónde avisa Wompi, y dónde se prueba** (08:37 y 08:47). Wompi tiene dos ambientes, Sandbox y Producción,
  con una URL de eventos cada uno; la aplicación tiene tres entornos. El campo de Sandbox apunta a uno solo a la vez.

  | Cuándo | Dónde corre la aplicación | Qué se prueba | URL de eventos de Sandbox |
  |---|---|---|---|
  | Antes del PR | La máquina de David, en la rama del ítem, contra su PostgreSQL local | La salida: abrir la página de pago y pagar con la tarjeta de prueba | No hace falta |
  | Antes del PR | La misma, con un túnel abierto | La entrada: el aviso real llega y confirma la reserva | La del túnel |
  | Después del merge y del CD | La Web App de `develop` | Lo mismo, desplegado | La de `develop`, que queda |

  Su razón (08:37): es la primera vez que integra Wompi, y si cada fallo pide otro PR, probar solo en `develop` no
  ahorra el tiempo que pensaba. `staging` y `main` no son de este ítem.
- **B2. El túnel se abre con ngrok** (08:52), entre tres herramientas que la sesión Mentor le trajo. Lo que pesó,
  dicho por la sesión: su dirección no cambia de un día a otro y deja ver y repetir la petición recibida.
- **B3. La firma del aviso no cubre la referencia: se acepta y se declara como límite** (08:47; rincón 4 de la
  verificación). Contrastar cada aviso consultándole la transacción a Wompi es otra fila, BE-89, de severidad Alta,
  en `B-FUTURO`. **Consecuencia para este plan:** sin llave privada, sin petición de salida, con el puerto síncrono
  y sin el bloque "Solo si el puerto pasara a ser asíncrono" del mapa de archivos.
- **B4. Un aviso firmado que no es `transaction.updated` responde 200 y no cambia nada** (08:47), como consecuencia
  de A3. Hoy son `nequi_token.updated` y `bancolombia_transfer_token.updated`, y la lista puede crecer. Un pago hecho
  por Bancolombia o por Nequi no es uno de esos avisos: llega como `transaction.updated`. Cómo lo expresa el puerto
  es C3.
- **B5. El plan va con medición ligera** (08:37), avisada antes por la sesión Mentor con su razón.
- **B6. La dirección a la que Wompi devuelve al turista al terminar (`redirect-url`) va al plan como propuesta**
  (08:37): C6.
- **B7. La fila BE-88 se queda en `B-FUTURO`** (08:02): este ítem no añade ninguna forma de simular desde el cliente
  el resultado de un pago con el adaptador falso.

### C. Propón (propuesta razonada, sin alternativas medidas; la elección la aprueba David en el plan)

Nada de esta sección es decisión de David: donde la sesión Mentor lee o sugiere algo, es suyo.

- **C1. El adaptador y la dirección de pago:** el nombre del archivo y de la clase; y cómo arma la dirección del Web
  Checkout (los parámetros, en D). Tiene que ser determinista: la misma petición da la misma dirección, porque un
  intento abierto se devuelve llamando otra vez al adaptador (`tests/test_payment_start_route.py:86`). Di cómo
  escribes `expiration-time`, que va en la dirección y dentro de la firma de integridad con el mismo texto y en UTC,
  cuando `expires_at` llega sin zona en SQLite y con zona en PostgreSQL; y cómo pasas el monto a centavos.
- **C2. Verificar y leer el aviso.** La firma de Wompi se calcula con campos que van dentro del cuerpo: hay que
  interpretar un cuerpo que aún no está autenticado. Ningún caso puede acabar en 500: un cuerpo que no es JSON, un
  `properties` que apunta a un campo que no existe, un `timestamp` o un `checksum` ausentes, o un tipo inesperado son
  400. `properties` se lee de cada aviso; la comparación es en tiempo constante y no distingue mayúsculas. Di de
  dónde tomas la firma (la cabecera `X-Event-Checksum` o `signature.checksum`; la página las da por equivalentes) y
  qué haces si difieren.
- **C3. El aviso firmado de otro tipo** (B4). El puerto hoy solo sabe devolver un `PaymentEvent` o lanzar
  `InvalidPaymentEventError`, que es 400, y `tests/test_fake_payment_gateway.py:139` exige que el falso rechace
  `nequi_token.updated`. Propón el cambio más pequeño que dé el 200 sin escribir nada, y di qué toca del puerto, de
  `handle_event` (`app/services/payment_service.py:205`), del adaptador falso y de sus tests; la conclusión de la
  verificación pedía no tocar el servicio de pagos, y aquí rige B4. Di también qué haces con un
  `transaction.updated` cuyo estado no es uno de los cinco de `app/models/payment.py:43-47`.
- **C4. `environment` y `currency`:** si el adaptador rechaza un aviso de otro ambiente o en otra moneda. Lectura de
  la sesión Mentor: la firma ya separa los ambientes, porque cada uno tiene su secreto de eventos.
- **C5. Los campos de `Settings`:** sus nombres (llave pública, secreto de integridad y secreto de eventos de Wompi);
  si el secreto de eventos de Wompi es `PAYMENT_EVENTS_SECRET` u otro campo, y qué pasa con `PAYMENT_EVENTS_SECRET`,
  hoy obligatoria, cuando la pasarela es `wompi`; cómo se exigen solo con `wompi` (hoy ningún campo depende de otro,
  y `tests/test_config.py:131` compara el conjunto exacto de campos); si el arranque comprueba que los prefijos de
  las llaves son de un mismo ambiente; y `str` o `SecretStr` (los secretos de `Settings` son hoy `str`; ADR-0013,
  alternativa 4). **Condición que sale de B1:** el merge no puede impedir que `develop` arranque. Hoy esa Web App
  tiene `PAYMENT_EVENTS_SECRET` y no tiene ninguna llave de Wompi; David pone las llaves y cambia la pasarela después
  del CD.
- **C6. `redirect-url`** (B6): si la dirección de pago la lleva y a dónde apunta, o si se deja fuera y se declara.
  Hoy no hay pantalla en el cliente que la reciba; `Settings` tiene `frontend_url`. La página de Wompi pide no usar
  la redirección para validar el pago.
- **C7. El ADR.** Di si este ítem pide un ADR nuevo o un addendum fechado a ADR-0034 (ADR-0009), y qué frases de
  ADR-0034 deja inexactas: al menos el punto 2 ("hoy solo admite `fake`"), el punto 7 ("la comprueba antes de leer
  nada", que con Wompi no es posible: C2) y el punto 11, que gana el límite de B3. Busca cada frase, no solo esas
  tres. Lo escribe una fase.
- **C8. Los tests.** Avisos con la forma real de Wompi (el cuerpo completo está en la página en español), firmados
  en el test con un secreto de prueba inventado; un test de `get_payment_gateway`, que no existe; uno del webhook
  con un aviso de Wompi; y `tests/test_config.py`. El ejemplo de firma de "Eventos" no sirve como caso de prueba; el
  de la firma de integridad, sí (`37c84077…3bf5`).
- **C9. Los pasos de David, en tres rondas** (B1), con lo que cada una comprueba de A10 y en qué momento del plan
  va. Su contenido mínimo, en D.
- **C10. Los README y los textos que caducan:** las dos rutas de pagos, las variables nuevas, y cómo se configura
  Wompi en un entorno (las llaves y la URL de eventos); `app/adapters/fake_payment_gateway.py:3`,
  `app/core/config.py:63`, `.env.example:68` y el docstring de `get_payment_gateway`. `AGENTS.md:111` lo propones
  como residual: David lo lee y lo commitea después de la última auditoría.
- **C11. Lo que este ítem le pide al cliente,** para la fila FE-13.

### D. Avisos para planear y ejecutar

- **Medición ligera (B5):** sin mutantes, sin alternativas medidas y sin la tabla del estado final contra la línea
  base. Sí: los Anexos, extraídos de `plan.md`, aplicados en orden con `git apply` sobre una copia `git archive` del
  `HEAD`, nunca sobre el árbol; y la compuerta completa del estado final en esa copia, una sola vez, con
  `./venv/Scripts/python.exe` por ruta. Declara qué mediste y qué no.
- **La cobertura no baja de 99,25 % y los tests no bajan** (regla de David del 15 dic). `tests/test_config.py:194`
  exige hoy que `wompi` se rechace: si quitas o reescribes un caso, dilo arriba del resumen.
- **Sin red en la suite, sin librería nueva y sin tocar el modelo ni las migraciones.** Si crees que algo de eso
  hace falta, dilo arriba del resumen y no lo hagas (AGENTS §2).
- **No leas `.env`.** Ninguna llave de Wompi, tampoco de prueba, va en el repositorio, en el plan, en un handoff ni
  en lo que David pega: los valores de los tests y del `conftest.py` son inventados.
- **Wompi, leído entero el 21 dic 2026** por la sesión Mentor, con el navegador integrado de la aplicación, que da
  el texto de la página, en su versión en español; el verificador declara las suyas en "Rincones":
  - "Eventos" (https://docs.wompi.co/docs/colombia/eventos/). Una URL de eventos por ambiente, Sandbox y
    Producción. Wompi hace un `POST` y espera un 200; si no, reintenta como mucho tres veces en 24 horas: a los 30
    minutos, a las 3 horas y a las 24 horas. Todo aviso trae `event`, `data`, `environment` (`test` o `prod`),
    `signature` (con `properties` y `checksum`), `timestamp` (entero, tiempo UNIX) y `sent_at`. Tipos:
    `transaction.updated`, `nequi_token.updated` y `bancolombia_transfer_token.updated`; la lista puede crecer. La
    firma viaja en la cabecera `X-Event-Checksum` y en `signature.checksum`. Se calcula con SHA256 sobre la
    concatenación, en este orden, de los valores de los campos que nombra `properties` (apuntan a campos de `data`),
    el `timestamp` y el secreto de eventos; `properties` puede variar en el tiempo y en cada aviso. El ejemplo lleva
    `transaction.id`, `transaction.status` y `transaction.amount_in_cents`, y su `checksum` va en mayúsculas.
  - "Widget & Checkout Web" (https://docs.wompi.co/docs/colombia/widget-checkout-web/). El Web Checkout es un
    formulario `GET` a `https://checkout.wompi.co/p/`. Obligatorios: `public-key`, `currency` (solo `COP`),
    `amount-in-cents`, `reference` y `signature:integrity`. Opcionales, entre otros: `redirect-url`,
    `expiration-time` y `customer-data:email`. La firma de integridad es el SHA256 de
    `<Referencia><Monto><Moneda><SecretoIntegridad>`, o de
    `<Referencia><Monto><Moneda><FechaExpiracion><SecretoIntegridad>` cuando se envía `expiration-time`, cuyo ejemplo
    es `2023-06-09T20:28:50.000Z`; la página dice de él que activa una cuenta atrás con el tiempo que queda para
    iniciar el pago. Una referencia no se puede reutilizar una vez completada una transacción. `redirect-url` recibe
    al turista con `?id=<id de la transacción>`, y la página pide validar el pago con el evento, no con la
    redirección.
  - "Ambientes y llaves" (https://docs.wompi.co/docs/colombia/ambientes-y-llaves/). La llave que se usa decide el
    ambiente. Prefijos de Sandbox: `pub_test_`, `prv_test_`, `test_events_` y `test_integrity_`; de Producción:
    `pub_prod_`, `prv_prod_`, `prod_events_` y `prod_integrity_`.
  - "Datos de prueba en Sandbox" (https://docs.wompi.co/docs/colombia/datos-de-prueba-en-sandbox/). Hay un número
    de tarjeta que aprueba y otro que rechaza, con cualquier fecha futura y cualquier código de tres dígitos;
    cualquier otra tarjeta termina en `ERROR`. La herramienta de la sesión ocultó los dos números: David los lee de
    la página. Para Nequi, `3991111111` aprueba y `3992222222` rechaza.
  - **No releída el 21 dic por la sesión Mentor:** "Transacciones" (la leyó entera otra sesión Mentor el 18 dic; el
    verificador la declara leída entera hoy).
- **ngrok** (B2), **leído entero el 21 dic 2026** por la sesión Mentor: "Free Plan Limits"
  (https://ngrok.com/docs/pricing-limits/free-plan-limits) y "Get Started with ngrok" (https://ngrok.com/docs/start).
  Pide una cuenta y un `authtoken`, que es un secreto y no se pega en ningún sitio:
  `ngrok config add-authtoken <authtoken>` y después `ngrok http <puerto>`. En Windows el programa se descarga; lo
  instala David. El plan gratuito da un dominio de desarrollo que no cambia al reiniciar y que `ngrok http` usa
  solo; incluye inspección de las peticiones y repetirlas; y admite 20 000 peticiones HTTP al mes. Su página
  intermedia de aviso sale solo ante peticiones `GET` de un navegador: un webhook no la ve. Lo demás que escribas de
  ngrok, márcalo "de memoria".
- **Los pasos de David** van para `cmd`: un comando por bloque y cada `set` en el suyo, líneas cortas, lo esperado
  aparte y escrito con la forma en que va a salir, la ventana de cada bloque dicha en él, y de un bloque que no
  imprime nada se dice qué hace. Ninguna clave, token ni llave en lo que se pega: el token de la aplicación se
  comprueba con `echo [%TOKEN:~0,3%]`, que da `[eyJ]`, y dura 30 minutos; de una llave de Wompi se comprueba que la
  variable existe y que su prefijo dice `test`, sin imprimir su valor. El primer paso comprueba, con una lectura
  desde la app y otra desde el contenedor, que las dos ven la misma base. Todo cambio del `.env` se comprueba antes
  de seguir, y el plan dice cómo queda el `.env` al terminar. En su Windows un PostgreSQL instalado escucha en el
  puerto 5433 y `docker-compose.yml` reserva el 8000 (en BE-16 la app corrió en el 8001); su contenedor es
  `ecotur_postgres`, en el 5432, y su base está en la revisión `b16d2a7c4e91`. En el panel de Wompi, cada paso se
  hace con la franja "Estás en Sandbox (modo de pruebas)" a la vista, y "Rotación de llaves privadas" no se toca.
- **Contenido mínimo de las tres rondas** (C9; propuesta de la sesión Mentor):
  1. **Salida, sin túnel, antes del PR.** Las tres llaves de prueba en el `.env` y `PAYMENT_GATEWAY=wompi`; un
     turista reserva e inicia el pago; la `checkout_url` se abre en el navegador y la página de Wompi muestra el
     monto: su firma de integridad fue aceptada. Aquí van (a), (b) y (c) de A10.
  2. **Entrada, con ngrok, antes del PR.** El túnel hacia el puerto de la app; en el panel, la URL de eventos de
     Sandbox con esa dirección y `/pagos/eventos`; un pago aprobado deja la reserva `confirmed` con sus filas de
     auditoría de `system`, y uno rechazado deja el intento `declined` y la reserva `pending`; el "Debugger" del
     panel (Desarrollo > Debugger) lista cada aviso con su estado. **Si la aplicación responde 400 a un aviso real,
     la ronda se detiene:** David copia de la inspección de ngrok el cuerpo y la cabecera `X-Event-Checksum` de ese
     aviso, que no llevan ningún secreto, y no se sigue hasta entender la diferencia. Es la primera vez que la
     firma de los avisos se comprueba contra Wompi: su ejemplo publicado no se reproduce. Al terminar, el túnel se
     cierra.
  3. **`develop`, después del merge y del CD.** Las llaves de prueba y la pasarela en la configuración de la Web
     App, que pone David (el CD no las pone); la URL de eventos de Sandbox pasa a la de `develop`; y un pago
     aprobado de punta a punta contra la aplicación desplegada. Va después de la última auditoría: el plan la deja
     escrita como paso posterior al merge.
- **Las fuentes del ADR o del addendum:** ninguna se cita de memoria; cada una, leída entera o marcada como
  extracto, con su fecha y con quién la leyó. Bajo "decidido por David" va solo lo suyo.
- **Los commits:** di si alguno cambia un código que el webhook ya responde (B4, si alcanza al adaptador falso) y
  lleva `!` (ADR-0025). Ningún agente cambia el número de versión.

### Fuera de este ítem

Contrastar el aviso consultándole la transacción a Wompi (fila BE-89); simular un pago con el adaptador falso (fila
BE-88); devolver o anular un pago por la pasarela (fila BE-71) y las cancelaciones (filas BE-72 y BE-85); guardar la
hora que da la pasarela, `sent_at` (residual R5 del plan de BE-16: solo si la fila BE-77 la necesita; si lo crees
necesario, proponlo como residual); el cliente y la pantalla que reciba la redirección (fila FE-13); las llaves de
Producción, `staging` y `main`; y el `.dockerignore` (fila BE-43).
