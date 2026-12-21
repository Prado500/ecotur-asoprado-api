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
