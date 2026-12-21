# PLAN — BE-27: Cobrar con Wompi en su ambiente de pruebas, con un adaptador que no llama a nadie

> Fuente: `docs/deuda/BE-27/verificacion.md` (confirmada; **rige su adenda del 21 dic** y, sobre ella y
> sobre este cuerpo, **E1**, al final). Base: `6db4622`, rama `item/be-27`, árbol limpio.
> **Estado: aprobado por David el 21 dic 2026 (10:15), con E1 y E2; y con E3 (12:36), un paso más en su ronda 2.** Qué fases están ejecutadas lo dice `progress.json`.
> **Medición ligera** (B5). No creo que el ítem ni ninguna fase merezca la completa: lo que falta por saber está en
> Wompi, y lo ven tus rondas, no más mutantes.
> **Context7 no conectó** (`CONNECT_TIMEOUT`): nada se contrastó con él. Sin red, no abrí ninguna página de Wompi, de
> ngrok ni de Pydantic: ver "Referencias".

## Resumen para aprobación

1. **Qué se hará.** Seis fases, 18 archivos. Un adaptador de Wompi arma la dirección de su página de pago, firmada, y
   comprueba y lee sus avisos. `PAYMENT_GATEWAY` admite además `wompi`, con tres llaves propias. El adaptador falso sigue.
2. **Qué no cambia:** rutas, cuerpos, códigos, modelo, migraciones y dependencias. Sin red, sin librería nueva y sin
   llave privada. Ningún commit lleva `!`. `develop` arranca tras el merge sin tocar su configuración.
3. **Un caso de test se reescribe:** en `tests/test_config.py:194`, el valor rechazado `wompi` pasa a `WOMPI`, porque
   `wompi` ya es válido. Ninguno se quita. Tests: 1413 → 1517; cobertura: 99,25 % → 99,29 %.
4. **Un aviso de pago firma exactamente tres campos (P2, decidido por ti en E1).** La lista de lo firmado viaja en el aviso
   **sin firmar,** y los valores se firman pegados: con uno de menos, un pago rechazado podría pasar por `APPROVED`; con
   uno de más, el id se podría cambiar. El plan exige el id, el estado y el monto, cada uno una vez y ninguno más; si no,
   400. **Algo que E1 no trae y te pido mirar (R7):** el orden se sigue leyendo de cada aviso, y con solo reordenar los
   tres el id todavía se puede recortar. Lo declara el ADR, punto 7. El límite de B3 (la referencia) sigue como lo
   aceptaste.
5. **Una desviación (P8):** el ejemplo de firma de integridad que publica Wompi sí se reproduce, pero no va a la suite:
   su texto lleva un secreto con el prefijo `prod_integrity_`, y pediste que ninguna llave entre al repositorio.
6. **ADR-0035 nuevo,** que supersede en parte a ADR-0034 (P7).
7. **Riesgo principal:** nadie ha comprobado la firma de los avisos contra Wompi, y su ejemplo publicado no se reproduce.
   Lo resuelve tu ronda 2. Por eso las rondas 1 y 2 van **antes de la fase F**: si algo difiere, se corrige antes de
   describirlo en los README.
8. **P1 a P11 ya las decidiste (E1). Te toca aprobar el plan enmendado.**

## Qué medí y qué no

**Dónde:** una copia `git archive` de `b2bf84a` (de `6db4622` a ella solo cambian archivos de `docs/`) en
`C:\Users\dalde\AppData\Local\Temp\claude\s\526779444893\scratchpad\be27-e1`, con
`C:\projects\ecotur-asoprado\venv\Scripts\python.exe` por ruta (Python 3.14.3, Pydantic 2.12.5, pydantic-settings
2.13.1, FastAPI 0.135.1). La copia no tiene `.env`. Nada se ejecutó sobre el árbol.

**Medido tras E1:**

- **Los Anexos,** extraídos de este `plan.md` y aplicados en orden con `git apply` sobre una copia limpia: sin error, y
  el resultado es igual al estado del que salieron.
- **La compuerta completa del estado final, una vez, en esa copia;** `import app` desde ella da
  `C:\Users\dalde\AppData\Local\Temp\claude\s\526779444893\scratchpad\be27-e1\final\app\__init__.py`:

```text
120 files already formatted
All checks passed!
Success: no issues found in 115 source files
Analyzed 80 files, 293 dependencies.
Contracts: 4 kept, 0 broken.
Documentación coherente (reglas: R1 comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).
TOTAL                                       1950     10    298      6  99.29%
1517 passed, 61 warnings in 66.80s (0:01:06)
=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```

  Hubo otra corrida antes, sobre un borrador que solo difería en la prosa del ADR, con el mismo resultado.

- El ejemplo de firma de integridad de Wompi, con la función del adaptador: `37c84077…3bf5`, el que cita la
  verificación. El texto del ejemplo lo puse de memoria; que el resultado coincida es lo que lo valida.
- **El orden de la lista (ADR-0035, punto 7):** sobre un aviso firmado con un secreto inventado, el adaptador acepta el id
  recortado; probados todos los cortes de esa cadena en los seis órdenes, el id solo cambia en dos y el estado, en ninguno.
- Una sonda con 15 cuerpos mal formados (JSON sin fin, enteros de 5000 cifras, `NaN`, texto que no es UTF-8…): todos
  acaban en `InvalidPaymentEventError`, ninguno en otra excepción.
- En `cmd`, la línea de Python que diagnostica un aviso (2.6), con uno bueno, uno mal firmado, uno en `USD` y
  uno que firma un cuarto campo.
- Los comandos 1 a 9 de la "Verificación final", en la copia.

**Medido en la versión anterior del plan y sin repetir** (E1 no toca ese código): el error de arranque al faltar llaves
(nombra las variables, no los valores) y, en `cmd`, la línea que saca `checkout_url` de un archivo, sin llegar a abrir el
navegador.

**No medido:** nada contra Wompi ni contra PostgreSQL; el RED de cada fase (lo que se dice de él es deducido) ni la
compuerta de los estados intermedios (en la versión anterior corrí ruff, mypy y sus archivos de test; el de B, ya con C); lo
que un id recortado deja en la base (leído en `payment_service.py`); mutantes, alternativas y la tabla contra la línea
base (B5). La línea base es la de la verificación, sin repetir.

## Objetivo y decisiones bloqueadas

Que un entorno pueda cobrar con el Web Checkout de Wompi en Sandbox, y que un aviso real confirme la reserva.

1. Solo adaptador, en `app/adapters/`, sin FastAPI; lo elige `get_payment_gateway` (A1, A2).
2. El webhook conserva sus códigos, y cuenta el primer resultado (A3, A4).
3. Sin llave privada, sin petición de salida, puerto síncrono; que la firma no cubra la referencia se declara (B3).
4. Un aviso firmado que no es `transaction.updated` responde 200 y no cambia nada (B4).
5. `fake` sigue siendo el valor por defecto (A11); nada para simular pagos desde el cliente (B7).
6. Ninguna llave de Wompi en el repositorio, ni de prueba (A5); los valores de los tests son inventados.
7. Las rondas: tu máquina, tu máquina con ngrok, y `develop` tras el merge (B1, B2).
8. La lista firmada de un `transaction.updated` es exactamente id, estado y monto, en cualquier orden; otra es 400 (E1).

## Propuestas (C1 a C11 de la adenda; decididas por David en E1)

Ninguna alternativa se midió.

### P1 — El adaptador y la dirección de pago (C1)

`WompiPaymentGateway`, en `app/adapters/wompi_payment_gateway.py`. La dirección es `https://checkout.wompi.co/p/?` y seis
datos: los cinco obligatorios y `expiration-time`, codificados con `urlencode`. **Hora:** un `expires_at` sin zona se lee
como UTC; con zona, se pasa a UTC; se escribe con tres decimales y `Z`, truncando, para no pasar del plazo. El mismo
texto va en la dirección y en la firma. **Monto:** `int(amount * 100)`, exacto porque la columna es `Numeric(10, 2)`.
**Determinista:** no usa el reloj ni nada al azar. No envía el correo del turista: el puerto no lo trae.

### P2 — Verificar y leer el aviso (C2)

- **Orden:** interpretar el cuerpo con Pydantic, armar la firma con lo que nombra `properties`, comparar, y solo entonces
  usarlo. Un único `except ValueError` convierte todo rechazo en 400.
- **La firma sale de `signature.checksum`,** no de la cabecera. Son equivalentes según Wompi; una sola fuente evita decidir
  qué hacer si difieren: la cabecera no se mira. Además, un cuerpo guardado basta para diagnosticar.
- **Un aviso de pago firma exactamente id, estado y monto** (David, E1; punto 4 del resumen): cada uno una vez, ninguno más,
  en el orden que traiga. Costo: si Wompi firmara un cuarto campo, o dejara de firmar uno, sus avisos serían 400 hasta
  cambiar el adaptador. Se vería en tu ronda 2 o en su "Debugger". Lo que queda abierto con la lista exacta: ADR-0035,
  punto 7, y R7.
- **20 campos firmados como mucho:** la ruta es pública, y sin tope un cuerpo pequeño podría pedir un trabajo enorme. Los
  valores firmados son textos o enteros; otro tipo es 400, porque la página no dice cómo lo escribiría Wompi.

### P3 — El aviso firmado de otro tipo (C3)

`interpret_event` devuelve `PaymentEvent | None`; `None` es "firmado, y no es de un pago". Toca la firma y el docstring
del puerto, y dos líneas de `handle_event` (`if event is None: return`). **El adaptador falso y sus tests no cambian:**
sigue rechazando `nequi_token.updated`, que él nunca manda, y así ningún código que hoy responde el webhook cambia.
**Un `transaction.updated` con un estado que no es uno de los cinco: 400.** Trata de dinero: con un 200 se perdería en
silencio; con un 400, Wompi lo reintenta durante 24 horas y su "Debugger" lo enseña.

### P4 — `environment` y `currency` (C4)

`environment`, no: cada ambiente firma con su secreto, así que un aviso del otro ya falla. Coincido con la sesión Mentor.
`currency`, sí: el puerto promete pesos, y es una línea (`Literal["COP"]`). Ninguno de los dos va firmado.

### P5 — Los campos de `Settings` (C5)

- `WOMPI_PUBLIC_KEY`, `WOMPI_INTEGRITY_SECRET` y `WOMPI_EVENTS_SECRET`, `str` vacíos por defecto.
- **`PAYMENT_EVENTS_SECRET` no se reutiliza** y sigue obligatoria en todos los entornos. Si fuera la misma, olvidar el
  valor viejo al cambiar de pasarela dejaría arrancar la aplicación y rechazar todos los avisos. Costo: un entorno con
  Wompi conserva una variable que no usa.
- **Se exigen solo con `wompi`,** en un `model_validator`: comprueba que estén, que ninguna ocupe el lugar de otra y que
  las tres sean del mismo ambiente, por sus prefijos. Es el error más fácil de cometer al pegarlas, y así lo dice el
  arranque y no el primer turista que paga. El error nombra las variables, no los valores.
- **`str` y no `SecretStr`,** como los demás secretos de esa clase; cambiarlos es la fila BE-44.
- **Condición de B1, cumplida:** con `fake`, o sin la variable, las llaves no se miran. Hay un test con ese caso.

### P6 — `redirect-url` (C6)

**Fuera, y declarado.** No hay pantalla que reciba al turista, y apuntarlo a `frontend_url` lo dejaría en una página que no
sabe qué hacer con `?id=`. Añadirlo después es un parámetro del adaptador, y no entra en la firma. En la ronda 1 anotas qué
ve el turista al terminar.

### P7 — El ADR (C7)

**ADR-0035 nuevo, no un addendum:** hay reglas que ADR-0034 no trataba (las llaves, qué debe cubrir la firma) y cambia un
punto; ADR-0009 (punto 3, y su addendum, punto 6) lo manda a un ADR propio. Frases de ADR-0034 que quedan inexactas, tras
leerlo entero:

- punto 1: `interpret_event(...) -> PaymentEvent`;
- punto 2: "hoy solo admite `fake`";
- punto 7: "porque la firma lo cubre" y "la comprueba antes de leer nada";
- puntos 1, 2, 11 y 12, Contexto y Evidencia: "es de `(backlog BE-27)`", que ahora remite a ADR-0035;
- punto 11: "la firma es la única prueba de origen" sigue siendo cierto y gana el límite de B3.

La fase A añade además una línea al "Estado" de ADR-0034, como se hizo con ADR-0002.

### P8 — Los tests (C8)

- **104 casos más:** 84 del adaptador, 8 de las rutas con Wompi (incluidos los dos de `get_payment_gateway`), 11 de
  `Settings` y 1 del servicio.
- **Los avisos** los arma y firma una fábrica de `tests/conftest.py`, que no usa el adaptador. Los campos del sobre y los
  que la aplicación lee son los de la adenda; `customer_email` y `redirect_url`, que ningún test usa, son de memoria.
- **La lista exacta (E1):** un caso con el id partido entre dos campos, que comprueba además que la firma sigue coincidiendo,
  y tres con una lista que no es la de los tres campos. El que admitía un cuarto campo ahora solo cambia el orden, y el del
  tope de 20 usa un aviso que no es de un pago.
- **Un test fija el límite de B3** (otra referencia pasa la firma): si un día falla, sus textos caducaron.
- **El ejemplo de integridad de Wompi, medido y fuera de la suite** (punto 5 del resumen). La suite comprueba la misma
  cadena con un secreto inventado. Si lo quieres dentro, dilo al aprobar: es un test de cuatro líneas en la fase C.

### P9 — Tus tres rondas (C9)

Las rondas 1 y 2, después de la auditoría de la fase E y antes de la F; la 3, después del merge y del CD. La ronda 1
comprueba A10 (a), (b) y (c); la 2, el aviso real; la 3, lo mismo en `develop`. Los pasos, abajo.

### P10 — Los README y los textos que caducan (C10)

Los dos README ganan las dos rutas, "Pagos: usar Wompi en un entorno", la línea de `adapters/` y las tres variables. Los
textos de `config.py`, `.env.example` y `get_payment_gateway` cambian en las fases D y E; el del adaptador falso y el
docstring del webhook, en la F. `AGENTS.md:111`, residual R1.

### P11 — Lo que este ítem le pide al cliente, para FE-13 (C11)

1. Llevar al turista a `checkout_url` tal como viene, sin leerla ni cambiarla: sus datos van firmados.
2. Decir a qué ruta debe volver el turista desde Wompi; con ella se añade `redirect-url` (R2). Volver no es haber pagado: el
   estado lo da `GET /reservas/mias`, y el aviso puede tardar.
3. Mientras el aviso no llegue, "Pagar" devuelve la misma página: decir "estamos confirmando tu pago" en vez de invitar a
   pagar otra vez. Qué muestra Wompi con esa referencia lo dirá la ronda 1.
4. En un entorno con `fake`, `checkout_url` no abre ninguna página.

## Análisis del redactor

**Orden y dependencias.** A fija las reglas que los docstrings citan. B amplía el puerto, y C lo necesita para devolver
`None`. D añade los campos sin que nadie los lea. E admite `wompi`, exige las llaves y elige el adaptador **en el mismo
commit:** separarlo dejaría un estado en el que `PAYMENT_GATEWAY=wompi` arranca con el adaptador falso. F describe lo que
tus rondas ya vieron funcionar.

**Tests que congelan algo relacionado:** `tests/test_config.py:131` (el conjunto exacto de campos), `:194` (`wompi`
rechazado), `:333-342` (cada campo en `.env.example` y en `conftest.py`); `tests/test_payment_start_route.py:86` (la misma
dirección al repetir); `tests/test_fake_payment_gateway.py:139` (el falso rechaza otros tipos).

**Riesgos.** (1) La firma real de un aviso, sin comprobar: ronda 2. (2) La página podría escribir la hora o el monto de
otra forma: ronda 1. (3) Un precio con centavos (45 200,50) es válido en la aplicación; no sé si Wompi lo acepta. (4)
Mientras un aviso no llegue, una reserva ya pagada sigue `pending` y puede vencer; lo que pasa entonces es ADR-0034,
punto 8.

## Regla de alcance

**Sí:** los 18 archivos de las fases, con el texto de los Anexos. **No:** `app/models/`, `alembic/`, `app/repositories/`,
`app/schemas/`, `app/main.py`, `pyproject.toml`, `constraints.txt`, `docker-compose.yml`, `AGENTS.md`, el comportamiento
del adaptador falso, las filas BE-71, BE-72, BE-77, BE-85, BE-88 y BE-89, `staging`, `main` ni las llaves de Producción.

## Fases

En orden, un commit por fase, con la compuerta completa en 0 antes de cada uno. Cada fase aplica su Anexo (el bloque
`diff`, copiado a un archivo fuera del repositorio, con `git apply`) o lo transcribe: el resultado es el mismo byte a byte.
Las cuentas de tests de A a E son sumas de los casos recogidos por archivo; la de F, medida. La línea `Co-Authored-By` es
la que dicte el sistema al ejecutar.

### Fase A — ADR-0035 y la línea de estado de ADR-0034 (la más pequeña)
- **Archivos (2):** `docs/adr/0035-el-adaptador-de-wompi-arma-la-pagina-de-pago-y-lee-el-aviso-antes-de-darlo-por-bueno.md`
  (nuevo) y `docs/adr/0034-el-pago-pasa-por-un-puerto-y-cada-intento-queda-guardado.md`.
- **Cambios exactos:** Anexo A. **Antes del commit, `<fecha>` se sustituye en los dos** por la fecha de aprobación de este
  plan, como `D mmm AAAA`. Si al aprobar cambias una propuesta, el ADR se enmienda antes que el código.
- **Tests (RED primero):** ninguno de código. RED: `grep -c "<fecha>"` da 1 y 1; GREEN: 0 y 0.
- **Criterio de aceptación:** `scripts/check.py` en 0 con 1413 tests; de ADR-0034 solo cambia su línea de estado.
- **Fuera de alcance:** el resto de ADR-0034; `AGENTS.md`; `docs/CONTEXT.md`.
- **Commit:**
  ```
  docs(adr): add ADR-0035, the Wompi adapter

  ADR-0034 left the real gateway to BE-27 and said that an adapter
  checks the signature before reading anything. Wompi signs some of
  the values of the body, and the body itself names them, so it has
  to be parsed first. That, the keys and the events that are not
  about a payment need rules ADR-0034 does not have.

  - docs/adr/0035-...: the payment page built without a network, the
    three keys, how an event is checked, what its signature has to
    cover, and the limit David accepted: not the reference.
  - docs/adr/0034-...: its status line says what is superseded.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase B — El puerto puede decir "firmado, y no es de un pago"
- **Archivos (3):** `app/services/payment_gateway.py`, `app/services/payment_service.py`,
  `tests/test_payment_settlement.py`.
- **Cambios exactos:** Anexo B. `interpret_event(...) -> PaymentEvent | None`; `handle_event` termina si recibe `None`.
- **Tests (RED primero):** `test_a_signed_notice_that_is_not_about_a_payment_changes_nothing`. RED deducido: falla con
  `AttributeError` al leer `status` de `None`.
- **Criterio de aceptación:** compuerta en 0, 1414 tests; el adaptador falso no cambia y mypy lo acepta (devolver siempre
  un evento cumple el puerto).
- **Fuera de alcance:** el adaptador falso, sus tests y el router.
- **Commit:**
  ```
  feat(payments): let a gateway say an event is not about a payment

  Wompi also notifies events of saved payment methods. They are
  signed, so ADR-0034 answers them 200, but the port could only give
  a PaymentEvent or raise the error the webhook turns into 400, and
  Wompi would send them again for a day (BE-27, ADR-0035).

  - app/services/payment_gateway.py: interpret_event may return None.
  - app/services/payment_service.py: handle_event then does nothing.
  - tests: nothing is written and nothing is raised.

  The fake gateway keeps refusing any other kind: it never sends one.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase C — El adaptador de Wompi
- **Archivos (3):** `app/adapters/wompi_payment_gateway.py` (nuevo), `tests/test_wompi_payment_gateway.py` (nuevo),
  `tests/conftest.py`.
- **Cambios exactos:** Anexo C (P1 a P4). Nadie lo construye todavía.
- **Tests (RED primero):** 84 casos: la dirección y su firma, la misma con y sin zona, los centavos; los cinco estados; la
  firma en mayúsculas y con los tres campos en otro orden; el aviso de otro tipo; el alterado, el de otro secreto, el que
  apunta la lista a copias, el del id partido entre dos campos y las listas que no son los tres; los cuerpos, sobres y
  firmas mal formados; y los firmados que la aplicación no sabe leer. RED deducido: `ModuleNotFoundError` al recoger el
  archivo.
- **Criterio de aceptación:** compuerta en 0, 1498 tests; el adaptador, al 100 % de sentencias y ramas (medido);
  import-linter, 4 kept.
- **Fuera de alcance:** `Settings` y quién elige el adaptador (D y E); red; `redirect-url`.
- **Commit:**
  ```
  feat(payments): add the Wompi adapter

  The port had only a fake gateway. This one takes the tourist to
  Wompi's Web Checkout and reads the events Wompi sends, without
  calling its API: no private key, no HTTP client (BE-27, ADR-0035).

  - app/adapters/wompi_payment_gateway.py: the signed address of the
    page, the same for the same attempt; and the event, parsed before
    it can be authenticated, so whatever it brings ends in the domain
    error and never in a 500. The list of signed fields is not signed
    itself, so a payment's has to be exactly the id, the status and
    the amount.
  - tests/conftest.py: a factory of events signed as Wompi does,
    which does not use the adapter.
  - tests/test_wompi_payment_gateway.py: both directions, the forged
    and malformed events, and the declared limit of the reference.

  Nothing builds it yet: the settings come next.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase D — Las tres llaves en `Settings`
- **Archivos (4):** `app/core/config.py`, `.env.example`, `conftest.py`, `tests/test_config.py`.
- **Cambios exactos:** Anexo D. Tres campos `str` vacíos por defecto, con sus líneas y sus valores inventados.
- **Tests (RED primero):** los tres en `OPTIONAL_DEFAULTS` y `test_wompi_keys_are_read_from_the_environment`. RED
  deducido: fallan ese test y `test_optional_variables_keep_their_current_defaults`.
- **Criterio de aceptación:** compuerta en 0, 1499 tests; `PAYMENT_GATEWAY=wompi` sigue rechazado.
- **Fuera de alcance:** admitir `wompi` y exigir las llaves (E); `SecretStr` (BE-44).
- **Commit:**
  ```
  feat(config): add the three keys of Wompi

  The Wompi adapter needs a public key, an integrity secret and an
  events secret, and configuration lives in Settings (ADR-0013). They
  are empty by default, so an environment with the fake gateway keeps
  starting as it is (BE-27, ADR-0035).

  - app/core/config.py: the three fields; payment_events_secret stays
    required and signs only the events of the fake gateway.
  - .env.example and conftest.py: the variables; the values of the
    suite are invented.
  - tests/test_config.py: their defaults, and that they are read.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase E — `PAYMENT_GATEWAY=wompi`
- **Archivos (5):** `app/core/config.py`, `app/api/dependencies.py`, `.env.example`, `tests/test_config.py`,
  `tests/test_wompi_routes.py` (nuevo).
- **Cambios exactos:** Anexo E. El valor `wompi`, el validador de las llaves y la rama de `get_payment_gateway`.
- **Tests (RED primero):** en `test_config.py`, las tres llaves de un ambiente arrancan (2), `fake` sin llaves arranca (1),
  y una llave ausente, cambiada o de otro ambiente no arranca y se nombra (7); **el valor `wompi` del test que lo exigía
  rechazado pasa a `WOMPI`.** En `test_wompi_routes.py`, 8: qué adaptador se construye (2), iniciar dos veces da la misma
  página, aprobado, rechazado, de otro tipo, y los dos falsificados. RED deducido: los que usan `wompi` fallan con
  `literal_error` o reciben el adaptador falso.
- **Criterio de aceptación:** compuerta en 0, 1517 tests; `get_payment_gateway` tiene prueba directa con los dos valores.
- **Fuera de alcance:** los README y los docstrings del falso y del webhook (F); distinguir Sandbox de Producción.
- **Commit:**
  ```
  feat(payments): choose Wompi with PAYMENT_GATEWAY

  The adapter and its keys were there and nothing used them. Accepting
  the value, requiring the keys and building the adapter go together:
  apart, an app configured for Wompi would start with the fake one
  (BE-27, ADR-0035).

  - app/core/config.py: "wompi" is a gateway, and with it the app does
    not start if a key is missing, swapped or of another environment;
    the error names the variables and never their values.
  - app/api/dependencies.py: get_payment_gateway builds the adapter
    the settings name.
  - .env.example: the two values.
  - tests: the start-up, the choice, and both payment routes with
    Wompi. The case that asked for "wompi" to be refused now asks it
    of "WOMPI".

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

### Fase F — Los README y los docstrings que caducan
- **Precondición:** las rondas 1 y 2 de David están en la bitácora y ninguna quedó detenida.
- **Archivos (4):** `README.md`, `README.es.md`, `app/adapters/fake_payment_gateway.py`, `app/api/routers/payment.py`.
- **Cambios exactos:** Anexo F (P10). En los dos `.py`, solo docstrings.
- **Tests (RED primero):** ninguno nuevo. RED: `git grep -cE "[/]pagos" -- README.md README.es.md` sale vacío; GREEN: 4 y 4.
- **Criterio de aceptación:** compuerta en 0, 1517 tests, cobertura ≥ 99,25 %; "Verificación final" completa.
- **Fuera de alcance:** `AGENTS.md` (R1); la versión y el alcance que declaran los README.
- **Commit:**
  ```
  docs(readme): describe the payment routes and how to use Wompi

  Neither README named the two payment routes of BE-16, nor how an
  environment starts charging with Wompi (BE-27, ADR-0035).

  - README.md and README.es.md: both routes, the four variables and
    the events URL, and the adapters folder.
  - app/adapters/fake_payment_gateway.py: it no longer waits for the
    Wompi adapter.
  - app/api/routers/payment.py: an event that is not about a payment
    also answers 200, which the OpenAPI document shows.

  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```

## Pasos de David (`cmd`, tres rondas)

**Cuándo:** 1 y 2, tras la auditoría de la fase E y antes de la F; 3, tras el merge y el CD. **Dónde:** las ventanas se
abren en `C:\projects\ecotur-asoprado`. La 1 es la de los comandos; la 2, la de la aplicación; la 3, la del túnel. Un comando
por bloque. **Detiene la ronda solo lo que va en negrita.** Las salidas van a la bitácora, sin llaves, claves ni tokens.

**Medido por este plan:** la aplicación en la suite (SQLite), las líneas de Python y, en `cmd` con archivos propios, los
`findstr` y el `fc`. **De memoria:** las salidas de `docker` y `psql`, lo que muestra Wompi, los menús de Azure y, de ngrok,
el texto de su ventana y su inspector en el puerto 4040. Los bloques de `Q`, reservar y entrar repiten los de BE-16, que ya corriste.

### Preparación (rondas 1 y 2)

**0.1 — La aplicación y el contenedor ven la misma base (ventana 1).** Este no imprime nada; define `Q`:

```cmd
doskey Q=docker exec ecotur_postgres psql -U postgres -d ecotur_db -c $*
```

```cmd
venv\Scripts\python.exe -m alembic current
```

Esperado: `b16d2a7c4e91 (head)`.

```cmd
Q "SELECT version_num FROM alembic_version;"
```

Esperado: ` b16d2a7c4e91` y `(1 row)`. **Si no dicen lo mismo, se detiene.**

**0.2 — El `.env`, a mano.** Copia las tres llaves del panel de Wompi ("Desarrollo > Programadores") **con la franja
"Estás en Sandbox (modo de pruebas)" a la vista.** "Rotación de llaves privadas" no se toca. Cada variable, una sola vez:

```
PAYMENT_GATEWAY=wompi
WOMPI_PUBLIC_KEY=<llave pública>
WOMPI_INTEGRITY_SECRET=<secreto de integridad>
WOMPI_EVENTS_SECRET=<secreto de eventos>
RESERVATION_PAYMENT_MINUTES=3
UNPAID_RESERVATIONS_LIMIT=20
```

```cmd
findstr /b "PAYMENT_GATEWAY= RESERVATION_PAYMENT_MINUTES= UNPAID_RESERVATIONS_LIMIT=" .env
```

Esperado: tres líneas, con esos valores. Si alguna sale dos veces, borra la vieja. Los tres siguientes no enseñan la llave:

```cmd
findstr /b "WOMPI_PUBLIC_KEY=pub_test_" .env >nul && echo publica-de-prueba
```

```cmd
findstr /b "WOMPI_INTEGRITY_SECRET=test_integrity_" .env >nul && echo integridad-de-prueba
```

```cmd
findstr /b "WOMPI_EVENTS_SECRET=test_events_" .env >nul && echo eventos-de-prueba
```

Esperado: el texto de cada `echo`. **Si uno no imprime nada, se detiene:** falta la llave, es otra o es de Producción.

```cmd
venv\Scripts\python.exe -c "from app.core.config import get_settings as s; print(s().payment_gateway)"
```

Esperado: `wompi`. Si es un error, su texto nombra la variable.

**0.3 — La aplicación (ventana 2, abierta hasta el final).**

```cmd
venv\Scripts\python.exe -m uvicorn app.main:app --port 8001
```

Esperado: `Uvicorn running on http://127.0.0.1:8001 (Press CTRL+C to quit)`.

**0.4 — El paquete y dos turistas (ventana 1).**

```cmd
set BASE=http://127.0.0.1:8001
```

```cmd
Q "SELECT id, base_price, is_available, availability_mode FROM tourist_services WHERE id = 65;"
```

Esperado: ` 65 | 45200.00 | t | always`. Si cambió, usa otro activo en `always`.

```cmd
set PKG=65
```

Para T1 y para T2 (los de BE-16 sirven), estos cinco:

```cmd
set /p CORREO=Correo del turista: 
```

```cmd
set /p CLAVE=Su clave: 
```

```cmd
set J={\"email\": \"%CORREO%\", \"password\": \"%CLAVE%\"}
```

```cmd
curl -s %BASE%/usuarios/login -H "Content-Type: application/json" -d "%J%"
```

```cmd
set CLAVE=
```

Esperado del `curl`: `{"access_token":"eyJ…","token_type":"bearer"}`. Copia el valor, sin comillas, en `set T1=…` (y en `set
T2=…`). Los dos `set` no imprimen nada. Después:

```cmd
echo [%T1:~0,3%] [%T2:~0,3%]
```

Esperado: `[eyJ] [eyJ]`. Duran 30 minutos: ante un 401, se repite. Luego `cls`.

**0.5 — La línea que abre la página de pago.** Los dos `set` no imprimen nada:

```cmd
set O=import json, sys, webbrowser as w
```

```cmd
set O=%O%; w.open(json.load(open(sys.argv[1]))['checkout_url'])
```

### Ronda 1 — La salida, sin túnel

**1.1 — Wompi acepta la firma, y A10 (a): pagar después del plazo.** T1 reserva el 2 mar 2027:

```cmd
set J={\"service_id\": %PKG%, \"reservation_date\": \"2027-03-02\"}
```

```cmd
curl -s %BASE%/reservas/ -H "Authorization: Bearer %T1%" -H "Content-Type: application/json" -d "%J%"
```

Esperado: el JSON de la reserva, con `"status":"pending"`. Anota **solo el número** de su `"id"`:

```cmd
set R=pegue-el-numero
```

```cmd
curl -s -o "%TEMP%\p1.txt" -X POST %BASE%/reservas/%R%/pagos -H "Authorization: Bearer %T1%"
```

No imprime nada: deja la respuesta en ese archivo.

```cmd
venv\Scripts\python.exe -c "%O%" "%TEMP%\p1.txt"
```

Esperado (sin comprobar): el navegador abre la página de Wompi, con 45.200 pesos y una cuenta atrás. **Si da un error de
firma, de llave o de datos, o muestra otro monto, se detiene:** copia el texto del error, no la dirección. **No pagues
todavía:** espera a que pasen los 3 minutos e intenta pagar con la tarjeta que aprueba (está en "Datos de prueba en
Sandbox" de Wompi). **Anota:** qué dice la página, y si en "Transacciones" del panel hay una y en qué estado. Ningún
resultado detiene: si Wompi cobra después del plazo, ADR-0034, punto 8, ya lo cubre.

**1.2 — Plazo de 10 minutos.** En el `.env`, `RESERVATION_PAYMENT_MINUTES=10`; `Ctrl+C` en la ventana 2 y el comando de 0.3.

```cmd
findstr /b "RESERVATION_PAYMENT_MINUTES=" .env
```

Esperado: `RESERVATION_PAYMENT_MINUTES=10`, una vez.

**1.3 — A10 (c): la referencia que se devuelve.** T1 reserva el 3 mar 2027 (los bloques de 1.1 hasta `p1.txt`, con
`2027-03-03`). Pagar otra vez, en otro archivo; no imprime nada:

```cmd
curl -s -o "%TEMP%\p2.txt" -X POST %BASE%/reservas/%R%/pagos -H "Authorization: Bearer %T1%"
```

```cmd
fc "%TEMP%\p1.txt" "%TEMP%\p2.txt"
```

Esperado (medido): `FC: no differences encountered`. **Si difieren, se detiene.** Abre la página dos
veces, con el último bloque de 1.1. En la primera pestaña paga con Nequi, `3991111111`; **enseguida,** en la segunda,
intenta pagar con la tarjeta que aprueba. **Anota:** qué ve el turista al terminar, qué dice la segunda pestaña, y cuántas
transacciones hay en el panel con esa referencia y en qué estado. **Si hay dos `APPROVED` con la misma referencia, se
detiene:** Wompi cobró dos veces. Si la primera terminó antes de que intentaras la segunda, anótalo: el caso `PENDING`
queda sin ver.

**1.4 — A10 (b): la referencia usada y rechazada.** T2 reserva el 4 mar 2027 (`%T2%` y `2027-03-04` en los bloques de 1.1).
Abre la página, paga con la tarjeta que **rechaza,** ciérrala, ábrela otra vez e intenta pagar con la que aprueba.
**Anota** el texto literal: es lo que verá un turista si su aviso de rechazo se retrasa. Ningún resultado detiene.

La aplicación no se entera de nada de esto: no hay URL de eventos. Esas reservas siguen `pending` hasta que vencen.

### Ronda 2 — La entrada, con ngrok

Espera 10 minutos desde la última reserva: cada turista tiene una sola sin pagar a la vez (409). La primera vez, instala
ngrok y crea la cuenta. El `authtoken` es un secreto: se escribe en la pregunta y no se copia a ninguna parte.

```cmd
set /p NGT=Authtoken de ngrok: 
```

```cmd
ngrok config add-authtoken %NGT%
```

```cmd
set NGT=
```

El segundo dice dónde guardó su configuración; los otros no imprimen nada.

**2.1 — El túnel (ventana 3, abierta hasta el final).**

```cmd
ngrok http 8001
```

Esperado: `Forwarding  https://<tu dominio> -> http://localhost:8001`. En la ventana 1:

```cmd
set TUNEL=https://pegue-el-dominio
```

```cmd
curl -s -X POST %TUNEL%/pagos/eventos
```

Esperado: `{"detail":"El evento de pago no es válido."}`; la `á` puede salir mal en `cmd`. Es la aplicación rechazando un
aviso vacío. **Si sale otra cosa, se detiene:** el túnel no llega.

**2.2 — La URL de eventos.** En el panel, con la franja de Sandbox a la vista: `https://<tu dominio>/pagos/eventos`. Guarda.

**2.3 — Un pago aprobado.** T1 reserva el 5 mar 2027, abre la página y paga con la tarjeta que aprueba (los bloques de
1.1, con `2027-03-05`).

```cmd
Q "SELECT r.status, a.status, a.refund_due, a.payment_method FROM reservations r JOIN payment_attempts a ON a.reservation_id = r.id WHERE r.id = %R%;"
```

Esperado: ` confirmed | approved | f | CARD`.

```cmd
Q "SELECT entity_name, count(*) FROM audit_logs WHERE action = 'UPDATE' AND performed_by = 'system' AND ((entity_name = 'Reservation' AND entity_id = '%R%') OR (entity_name = 'PaymentAttempt' AND entity_id IN (SELECT id::text FROM payment_attempts WHERE reservation_id = %R%))) GROUP BY entity_name ORDER BY entity_name;"
```

Esperado: ` PaymentAttempt | 1` y ` Reservation | 1`. En `http://127.0.0.1:4040`, el `POST /pagos/eventos` con `200 OK`; en
el panel, "Desarrollo > Debugger", el aviso con su estado. **Si la aplicación respondió 400, se detiene la ronda y se va a
2.6.** Si no llegó ningún aviso en unos minutos, revisa la URL de 2.2.

**2.4 — El mismo aviso otra vez.** En el inspector, sobre ese `POST`, "Replay". Esperado: `200 OK`, y la consulta de
auditoría de 2.3 sigue dando 1 y 1. **Si da 2, se detiene.**

**2.5 — Un pago rechazado.** T2 reserva el 6 mar 2027 y paga con la tarjeta que rechaza. La primera consulta de 2.3 da
` pending | declined | f | CARD`. **Si la reserva no sigue `pending`, se detiene.** Pagar otra vez da otra referencia:

```cmd
curl -s -i -X POST %BASE%/reservas/%R%/pagos -H "Authorization: Bearer %T2%"
```

Esperado: `HTTP/1.1 201 Created`. No copies su `checkout_url`.

**2.6 — Solo si hubo un 400.** En el inspector, copia el cuerpo del `POST` y la cabecera `X-Event-Checksum`. No llevan
ningún secreto; el cuerpo puede llevar tu correo, tu nombre o tu teléfono: tápalos al pegarlo en la conversación, no en el
archivo. Guarda el cuerpo en `%TEMP%\aviso.json`. Los cuatro `set` no imprimen nada:

```cmd
set C=import sys; from app.core.config import get_settings as s
```

```cmd
set C=%C%; from app.api.dependencies import get_payment_gateway as g
```

```cmd
set C=%C%; b = open(sys.argv[1], 'rb').read()
```

```cmd
set C=%C%; print(g(s()).interpret_event({}, b))
```

```cmd
venv\Scripts\python.exe -c "%C%" "%TEMP%\aviso.json"
```

La primera línea que empieza por `ValueError` o `pydantic_core` dice la causa (medido): `the signature does not match`, la
firma; `the signature does not cover exactly what decides the payment`, P2: la lista que mandó Wompi está en
`signature.properties` del cuerpo; o el campo que falta. No sigas hasta entender la diferencia: el
arreglo es una enmienda a este plan, antes de la fase F.

**2.7 — Fin de las rondas 1 y 2.** `Ctrl+C` en las ventanas 3 y 2. La URL de eventos del panel se queda como está: la cambia
la ronda 3. En el `.env`: `PAYMENT_GATEWAY=fake`, `RESERVATION_PAYMENT_MINUTES=30` y `UNPAID_RESERVATIONS_LIMIT=3`. Las tres
llaves se quedan: con `fake` no se miran.

```cmd
findstr /b "PAYMENT_GATEWAY= RESERVATION_PAYMENT_MINUTES= UNPAID_RESERVATIONS_LIMIT=" .env
```

Esperado: esas tres líneas, una vez cada una.

```cmd
del "%TEMP%\p1.txt" "%TEMP%\p2.txt"
```

No imprime nada; borra los archivos de la prueba. Si creaste `aviso.json`, bórralo también.

### Ronda 3 — `develop`, después del merge y del CD

**3.1 — Corre el código nuevo,** antes de tocar la configuración (ventana 1):

```cmd
set BASE=https://api-ecoturasoprado-dev-f2aaejf9cdc0e3er.canadacentral-01.azurewebsites.net
```

```cmd
curl -s -o "%TEMP%\api.json" %BASE%/openapi.json
```

```cmd
venv\Scripts\python.exe -c "import sys; print('not about a payment' in open(sys.argv[1], encoding='utf-8').read())" "%TEMP%\api.json"
```

Esperado: `True` (medido en la copia; con el código de hoy, `False`). **Si da `False` o un error, se detiene:** el CD no ha
terminado o la aplicación no arrancó.

**3.2 — La configuración de la Web App** (la pones tú; el CD no): `WOMPI_PUBLIC_KEY`, `WOMPI_INTEGRITY_SECRET`,
`WOMPI_EVENTS_SECRET`, las de Sandbox, y `PAYMENT_GATEWAY=wompi`, las cuatro en el mismo guardado. `PAYMENT_EVENTS_SECRET` no
se toca. Azure la reinicia:

```cmd
curl -s %BASE%/
```

Esperado: `{"status":"ok",…}`. **Si no responde en unos minutos, vuelve `PAYMENT_GATEWAY` a `fake`,** que la deja como
estaba, y busca en el registro la variable que nombra el error.

**3.3 — La URL de eventos de Sandbox,** en el panel:
`https://api-ecoturasoprado-dev-f2aaejf9cdc0e3er.canadacentral-01.azurewebsites.net/pagos/eventos`. Se queda ahí.

**3.4 — Un pago de punta a punta.** Con un turista de `develop` (los cinco bloques de entrar, 0.4) y un paquete activo
(`set PKG=` y su id, de `GET /servicios/`), los bloques 0.5 y 1.1, con una fecha libre y la tarjeta que aprueba. Después:

```cmd
curl -s %BASE%/reservas/mias -H "Authorization: Bearer %T1%"
```

Esperado: esa reserva, con `"status":"confirmed"`; en el "Debugger", el aviso entregado. **Si sigue `pending` tras unos
minutos, se detiene:** mira el estado del aviso en el "Debugger".

```cmd
del "%TEMP%\api.json" "%TEMP%\p1.txt"
```

## Verificación final

En la raíz, tras la fase F. Los números 1 a 9 se midieron en la copia final, y cuentan los textos que dictan los Anexos.

```bash
# 1. El adaptador existe (patrón 2 de la verificación; eran 0) → 3
git grep -nE "class Wompi|checkout\.wompi\.co|signature:integrity" -- app
# 2. Ya no hay una sola pasarela (patrón 3; era 1) → 0
git grep -nE 'Literal\["fake"\]' -- app/core/config.py
# 3. Ningún texto espera al adaptador (eran 6) → 0
git grep -nE "until (backlog )?BE-27|until the Wompi|until$|\(backlog BE-27\)" -- app/adapters app/core app/api tests .env.example
# 4. Los README describen las rutas de pagos (patrón 5; eran 0) → 4 y 4
#    Con corchete: Git Bash convierte "/pagos" en una ruta de Windows y ese grep sale vacío siempre
git grep -cE "[/]pagos" -- README.md README.es.md
# 5. La elección del adaptador tiene prueba directa (patrón 6; eran 0) → 3
git grep -n "get_payment_gateway" -- tests
# 6. Sin cliente HTTP (patrón 7; eran 0) → 1, urllib.parse.urlencode en el adaptador, que no abre conexiones
git grep -nE "^\s*(import|from)\s+(httpx|aiohttp|requests|urllib)" -- app scripts
# 7. Ninguna llave de Wompi en todo el repositorio → 0
git grep -nE "(pub|prv)_(test|prod)_[A-Za-z0-9]{12,}|(test|prod)_(events|integrity)_[A-Za-z0-9]{12,}"
# 8. Las tres variables, en .env.example y en el conftest.py de la raíz → 6
git grep -nE "^WOMPI_|\"WOMPI_" -- .env.example conftest.py
# 9. Ninguna fecha sin poner en los ADR → 0
git grep -n "<fecha>" -- docs/adr
# 10. Nada fuera del alcance → vacío
git diff --name-only 6db4622..HEAD -- alembic app/models app/repositories app/schemas app/main.py pyproject.toml constraints.txt docker-compose.yml AGENTS.md
# 11. Los archivos del ítem → 18
git diff --name-only 6db4622..HEAD -- app tests conftest.py .env.example README.md README.es.md docs/adr | wc -l
# 12. Ningún commit con ! → vacío
git log --format=%s 6db4622..HEAD | grep -E "^[a-z]+(\([^)]*\))?!:"
# 13. Compuerta → exit 0; 1517 passed; cobertura ≥ 99,25 %
./venv/Scripts/python.exe scripts/check.py
```

El 9 da 0 en el repositorio porque la fase A pone la fecha; en la copia da 2. Los comandos 10 a 12 necesitan los commits: no se
corrieron.

## Residuales

- **R1 — `AGENTS.md:111`** (lo lees y lo commiteas tú, tras la última auditoría). Donde dice "según
  `Settings.payment_gateway`, que hoy solo admite `fake`.", propongo: "según `Settings.payment_gateway`, `fake` o `wompi`
  (ADR-0035): con `wompi` la aplicación no arranca sin sus tres llaves, del mismo ambiente; un adaptador devuelve `None`
  ante un aviso firmado que no es de un pago; el de Wompi rechaza el de un pago cuya lista firmada no sea exactamente el
  id, el estado y el monto de la transacción; y ninguna llave de Wompi va al repositorio." Y, en el título de la viñeta,
  "(ADR-0034, ADR-0035)".
- **R2 — `redirect-url`** (P6). Destino: nota en la fila FE-13, con P11.
- **R3 — Un aviso rechazado no deja rastro del motivo.** La aplicación responde 400 y no registra la causa; no usa
  `logging` en ninguna parte (grep vacío en `app/`). En tu máquina la da 2.6; en `develop`, solo el "Debugger", sin el
  motivo. No lo meto aquí porque estrenar registro es una decisión de toda la aplicación. Si la ronda 2 falla, yo lo
  adelantaría. Destino: fila nueva.
- **R4 — Un aviso firmado con la transacción de otro intento** acabaría en 409 y no en 200: el índice único de
  `gateway_transaction_id` rechaza el guardado y responde el handler global de `IntegrityError` (leído, sin medir). No
  escribe nada, y solo ocurre con un aviso alterado como en B3. Destino: nota en la fila BE-89.
- **R5 — `PAYMENT_EVENTS_SECRET` obligatoria con `wompi`** (P5). Destino: ninguno, salvo que quieras hacerla condicional.
- **R6 — `sent_at` no se guarda:** nada de este ítem lo necesita. Sigue como nota de la fila BE-77.
- **R7 — Reordenar los tres campos recorta el id** (medido; ADR-0035, punto 7). El índice único no detiene ese aviso, tampoco
  uno ya contado: E1 y la fila BE-89 dan esa cota por entera con la lista exacta. Con ids como los de ejemplo de Wompi no
  confirma una reserva; sí cierra un intento ajeno con un resultado que no es el suyo. Exigir también el orden del ejemplo (id, estado,
  monto) lo cerraría, porque el estado separa el id de las cifras; costo: 400 si Wompi cambia el orden. No lo hago: E1 dice
  que el orden se lee de cada aviso. Destino: decisión tuya al aprobar; si se queda así, precisar la fila BE-89.

## Referencias

Context7 no conectó: **ninguna línea sale de Context7.** No tuve red: ninguna página web de esta lista la leí yo.

- Wompi · documentación de Colombia, sin versión · "Eventos", "Widget & Checkout Web", "Ambientes y llaves" y "Datos de
  prueba en Sandbox", leídas enteras el 21 dic 2026 por la sesión Mentor; aquí, sobre su transcripción en la adenda ·
  https://docs.wompi.co/docs/colombia/eventos/ · https://docs.wompi.co/docs/colombia/widget-checkout-web/ ·
  https://docs.wompi.co/docs/colombia/ambientes-y-llaves/ ·
  https://docs.wompi.co/docs/colombia/datos-de-prueba-en-sandbox/ · tras E1, del texto que guardó el verificador:
  "Eventos" en español, leído entero; en las demás, solo los ids de ejemplo
- ngrok · "Free Plan Limits" y "Get Started with ngrok", leídas enteras ese día por la sesión Mentor; aquí, sobre su
  resumen · https://ngrok.com/docs/pricing-limits/free-plan-limits · https://ngrok.com/docs/start
- Pydantic · 2.12.5 · `model_validator(mode="after")`, `StringConstraints` y `BaseModel.model_validate_json`: **leídos los
  docstrings del código instalado** en `venv/`, no la página · https://docs.pydantic.dev/2.12/concepts/validators/
- Python · 3.14.3 · `urllib.parse.urlencode`, `hmac.compare_digest`, `hashlib.sha256` y `datetime.isoformat`: conocimiento
  base, sin consultar su página; lo que el plan usa de ellas lo comprueban los tests.

## Anexos — parches exactos de cada fase

Cada Anexo es la salida de `git diff --no-index` entre el estado anterior y el de su fase, con los archivos ya formateados
por `ruff`. Se aplica desde la raíz con `git apply <archivo>`, tras copiar el bloque a un archivo fuera del repositorio, sin las
dos líneas de la cerca (cuatro acentos graves).

### Anexo A — fase A (ADR-0035 y la línea de estado de ADR-0034)

````diff
diff --git a/docs/adr/0034-el-pago-pasa-por-un-puerto-y-cada-intento-queda-guardado.md b/docs/adr/0034-el-pago-pasa-por-un-puerto-y-cada-intento-queda-guardado.md
index 193dd19..248365d 100644
--- a/docs/adr/0034-el-pago-pasa-por-un-puerto-y-cada-intento-queda-guardado.md
+++ b/docs/adr/0034-el-pago-pasa-por-un-puerto-y-cada-intento-queda-guardado.md
@@ -1,6 +1,8 @@
 # ADR-0034 — El pago de una reserva pasa por un puerto de dos sentidos, cada intento queda guardado y un pago que ya no puede confirmar queda por devolver
 
-- **Estado:** aceptado (David, 18 dic 2026, al aprobar el plan de BE-16)
+- **Estado:** aceptado (David, 18 dic 2026, al aprobar el plan de BE-16). **Superado parcialmente por ADR-0035**
+  (<fecha>): el puerto puede decir que un aviso no es de un pago, la pasarela puede ser Wompi, y la firma de Wompi
+  cubre algunos valores del cuerpo y se comprueba después de interpretarlo. El resto sigue vigente.
 - **Propuesta:** Claude, `plan-redactor` (18 dic 2026), sobre las decisiones de David en la fila BE-16 del backlog y en
   las que la citan (30 nov a 3 dic), en la adenda de la verificación (18 dic, de las 10:36 a las 11:31: A1 a A13 y B1
   a B9), las propuestas P1 a P12 del plan y la enmienda E1 del plan (18 dic, de las 14:30 a las 15:17), donde David
diff --git a/docs/adr/0035-el-adaptador-de-wompi-arma-la-pagina-de-pago-y-lee-el-aviso-antes-de-darlo-por-bueno.md b/docs/adr/0035-el-adaptador-de-wompi-arma-la-pagina-de-pago-y-lee-el-aviso-antes-de-darlo-por-bueno.md
new file mode 100644
index 0000000..47dc263
--- /dev/null
+++ b/docs/adr/0035-el-adaptador-de-wompi-arma-la-pagina-de-pago-y-lee-el-aviso-antes-de-darlo-por-bueno.md
@@ -0,0 +1,135 @@
+# ADR-0035 — El adaptador de Wompi arma la página de pago sin llamar a nadie, y lee el aviso antes de poder darlo por bueno
+
+- **Estado:** aceptado (David, <fecha>, al aprobar el plan de BE-27)
+- **Propuesta:** Claude, `plan-redactor` (21 dic 2026), sobre las decisiones de David del 21 dic (B1 a B7 de la adenda de
+  la verificación de BE-27), las propuestas P1 a P11 del plan y su enmienda E1 (21 dic, 09:37), donde David decidió
+  sobre ellas y fijó la lista exacta del punto 5
+- **Ubicación en el repo:**
+  `docs/adr/0035-el-adaptador-de-wompi-arma-la-pagina-de-pago-y-lee-el-aviso-antes-de-darlo-por-bueno.md`
+- **Supersede parcialmente:** ADR-0034, en cuatro frases que con Wompi no se cumplen:
+  1. punto 1, `interpret_event(headers, body) -> PaymentEvent`: ahora puede devolver también `None` (punto 6);
+  2. punto 2, `Settings.payment_gateway` "hoy solo admite `fake`": admite además `wompi`, como ese punto anunciaba;
+  3. punto 7, "porque la firma lo cubre", dicho del cuerpo: la de Wompi cubre algunos de sus valores (puntos 4 y 5);
+  4. punto 7, "el adaptador la comprueba antes de leer nada": con Wompi hay que interpretar el cuerpo para poder
+     comprobarla (punto 4).
+
+  Lo demás de ADR-0034 sigue vigente, también para Wompi: los códigos del webhook, la idempotencia, un intento abierto
+  por reserva y lo que hace un pago aprobado. Donde dice "`(backlog BE-27)`", léase este ADR; lo que dejaba por
+  comprobar en el entorno de pruebas de Wompi está en el punto 8.
+- **Origen:** backlog BE-27; `docs/deuda/BE-27/verificacion.md` (y su adenda del 21 dic); `docs/deuda/BE-27/plan.md`.
+  Relación: ADR-0009 (una regla que el ADR anterior no trataba va en un ADR nuevo, no en un addendum), ADR-0013 (la
+  configuración).
+
+## Contexto
+
+ADR-0034 dejó hechos el puerto de pagos, un adaptador falso y las dos rutas, y el adaptador real para BE-27. El falso
+firma el cuerpo entero, así que comprueba la firma sin leer nada. Wompi no: su firma se calcula con valores que van
+dentro del cuerpo, y es el propio cuerpo el que dice cuáles. Wompi manda además avisos que no son de un pago. Y pide
+tres llaves que un entorno con el adaptador falso no tiene.
+
+## Decisión
+
+1. **`WompiPaymentGateway` (`app/adapters/wompi_payment_gateway.py`) no llama a nadie.** Usa el Web Checkout de Wompi:
+   la página de pago es una dirección que se arma en la aplicación, y el resultado llega por el webhook. El puerto sigue
+   siendo síncrono, y la aplicación no tiene la llave privada de Wompi ni un cliente HTTP.
+2. **La dirección de pago** lleva `public-key`, `currency` (`COP`), `amount-in-cents`, `reference`, `expiration-time` y
+   `signature:integrity`: el SHA-256 de la referencia, el monto, la moneda, la hora límite y el secreto de integridad.
+   La hora límite es la del plazo de la reserva, en UTC, con milésimas truncadas y `Z`; sin zona, como la devuelve
+   SQLite, se lee como UTC. La misma petición da siempre la misma dirección, porque un intento abierto se devuelve
+   pidiéndola otra vez (ADR-0034, punto 6). No lleva `redirect-url`: el cliente todavía no tiene una pantalla que
+   reciba al turista, y Wompi pide no usar la redirección para dar por bueno un pago.
+3. **Las llaves son tres campos de `Settings`,** vacíos por defecto: `WOMPI_PUBLIC_KEY`, `WOMPI_INTEGRITY_SECRET` y
+   `WOMPI_EVENTS_SECRET`. Con `PAYMENT_GATEWAY=wompi` la aplicación no arranca si falta una, si una está en el lugar de
+   otra o si no son las tres del mismo ambiente, según sus prefijos; el error nombra las variables y nunca sus valores.
+   Con `fake` no se miran: un entorno que no cambia de pasarela arranca sin ellas. `PAYMENT_EVENTS_SECRET` sigue siendo
+   obligatoria en todos y solo firma los avisos del adaptador falso.
+4. **El aviso se interpreta antes de poder autenticarlo,** y nada de lo que trae se usa ni se devuelve hasta que la firma
+   coincide. La firma es el SHA-256 de los valores que nombra `signature.properties`, en su orden, el `timestamp` y el
+   secreto de eventos. La lista se lee de cada aviso, como pide Wompi. Se compara con `signature.checksum`, sin
+   distinguir mayúsculas y en tiempo constante; la cabecera `X-Event-Checksum`, que Wompi da por equivalente, no se lee.
+   Todo cuerpo que no se deje interpretar es `InvalidPaymentEventError` (400) y nunca un 500. La lista admite 20
+   campos como mucho, para que un cuerpo sin autenticar no pueda pedir un trabajo sin límite.
+5. **La firma de un aviso de pago cubre exactamente lo que lo decide** (David, 21 dic: E1 del plan): el id de la
+   transacción, su estado y su monto, cada uno una vez y ningún otro campo, en el orden que traiga cada aviso. Un
+   `transaction.updated` con cualquier otra lista es 400. La lista de campos firmados no va firmada, y los valores se
+   firman uno tras otro, sin separador. Si se admitiera una lista sin uno de los tres, quien tuviera un aviso de un pago
+   rechazado podría apuntarla a copias de los valores firmados y escribir `APPROVED` en el estado de verdad. Si se
+   admitiera una con más, quien tuviera uno aprobado podría pasar el final del id a un campo añadido y nombrarlo detrás
+   del id: la cadena firmada sería la misma, y el id, otro.
+6. **Un aviso firmado que no es de un pago responde 200 y no cambia nada** (David, 21 dic: B4). El puerto lo dice
+   devolviendo `None`, y el servicio no hace nada con él. Hoy son `nequi_token.updated` y
+   `bancolombia_transfer_token.updated`, y la lista puede crecer. En cambio, un `transaction.updated` firmado que la
+   aplicación no sabe leer (un estado que no es uno de los cinco, otra moneda, un campo que falta) es 400: trata de
+   dinero, y un 200 lo perdería en silencio. `environment` no se comprueba: cada ambiente firma con su propio secreto.
+7. **Límite aceptado por David (21 dic: B3): la firma no cubre la referencia,** por la que la aplicación busca el
+   intento. Con la lista exacta del punto 5, quien tuviera un aviso real y firmado todavía podría, sin romper la firma:
+   - cambiar la referencia, el medio de pago o la moneda, que no van firmados;
+   - mover cifras entre el monto y el `timestamp`, que en el orden del ejemplo de Wompi se firman seguidos: nada acota
+     el `timestamp`;
+   - **recortar el id, si reordena la lista,** porque el orden tampoco va firmado. De un aviso con el id
+     `1234-1610641025-49201`, `APPROVED`, su monto y su `timestamp`, la lista id, monto, estado lee el id
+     `1234-1610641025-4`, el monto `9201` y, como `timestamp`, las cifras del monto verdadero seguidas de las del
+     `timestamp` verdadero: la cadena firmada es la misma. Con la lista monto, id, estado, el id se recorta por delante.
+
+   El estado no lo puede cambiar: el id, el monto y el `timestamp` no llevan letras de las que sacarlo.
+
+   **Qué lo acota, y qué no.** El aviso viaja por HTTPS de Wompi a la aplicación. Una transacción se guarda una sola vez
+   (ADR-0034, punto 4): eso detiene un aviso ya contado que conserve su id, **no uno con el id recortado.** Y un pago
+   solo confirma la reserva si su monto es el del intento (ADR-0034, punto 8). Con el id recortado, el monto son las
+   cifras que el id pierde: cinco como mucho en los ids de ejemplo de Wompi, menos de 1000 pesos, y la aplicación no
+   admite un paquete de menos de 40 000. Con ids de esa forma no confirma nada. Sí cierra el intento de la otra
+   referencia, con una transacción que no existe: `approved` y por devolver si el aviso era de un pago aprobado, o con su
+   mismo resultado si no lo era; y el aviso verdadero de ese intento ya no cuenta (ADR-0034, punto 7). Contrastar el
+   aviso preguntándole a Wompi por la transacción es `(backlog BE-89)`.
+8. **Leído en la documentación de Wompi y sin probar al escribir este ADR.** Lo comprueba David en el ambiente de
+   pruebas, con el resultado en la bitácora del día: que Wompi acepta la firma de la página y que un aviso real pasa la
+   comprobación; qué pasa con un pago que se intenta después de `expiration-time`; qué hace la página con una
+   referencia ya usada, también si su transacción se rechazó o sigue `PENDING`; y que una referencia devuelta no se
+   cobra dos veces.
+
+## Consecuencias
+
+- **Ningún contrato cambia** (ADR-0025): ni las rutas, ni sus cuerpos, ni sus códigos. El adaptador falso responde como
+  antes, también con 400 a un aviso firmado de otro tipo, que él nunca manda.
+- **Recibir este código no pide configuración nueva.** Usar Wompi en un entorno es poner cuatro variables y, en el panel
+  de Wompi, la URL de eventos.
+- **Si Wompi firmara un cuarto campo, o dejara de firmar uno de los tres del punto 5,** todos sus avisos de pago serían
+  400: ningún pago se confirmaría hasta cambiar el adaptador. Su página avisa de que la lista puede variar en cada
+  aviso; David lo acepta (E1). Se vería en el "Debugger" de su panel. Lo mismo si cambiara los prefijos de las llaves,
+  al arrancar.
+- **Wompi guarda una sola URL de eventos por ambiente,** y la aplicación tiene tres entornos: el de pruebas avisa a uno
+  solo a la vez.
+- Al terminar de pagar, el turista se queda en la página de Wompi hasta que el cliente tenga adónde recibirlo (FE-13).
+
+## Alternativas consideradas
+
+Ninguna se midió: el plan de BE-27 fue de medición ligera (David, 21 dic: B5).
+
+1. **Crear la transacción por la API de Wompi.** No elegida: pide la llave privada, un cliente HTTP y un puerto
+   asíncrono, y el Web Checkout da lo mismo sin ellos.
+2. **Consultar a Wompi la transacción de cada aviso.** No elegida para este ítem por David (B3): es `(backlog BE-89)`.
+3. **Usar `PAYMENT_EVENTS_SECRET` también para Wompi.** No elegida: al cambiar de pasarela, olvidar el valor viejo dejaría
+   arrancar la aplicación y rechazar todos los avisos.
+4. **Aceptar cualquier `signature.properties`, o cualquiera que contenga los tres campos.** No elegidas: son los dos
+   casos del punto 5. La segunda es la que traía el plan; David la cambió por la lista exacta (E1).
+5. **Una excepción nueva, o un tipo de evento nuevo, para el aviso que no es de un pago.** No elegidas: no es un error, y
+   el servicio no necesita saber nada más de él.
+6. **Un addendum a ADR-0034.** No elegida: un addendum no cambia un punto ni trae reglas nuevas (ADR-0009, punto 3 y su
+   addendum del 1 dic, punto 6).
+
+## Evidencia
+
+- Wompi, documentación de Colombia en español, leída entera el 21 dic 2026 por la sesión Mentor de BE-27: "Eventos"
+  (https://docs.wompi.co/docs/colombia/eventos/), "Widget & Checkout Web"
+  (https://docs.wompi.co/docs/colombia/widget-checkout-web/) y "Ambientes y llaves"
+  (https://docs.wompi.co/docs/colombia/ambientes-y-llaves/). El verificador de BE-27 declara haber leído ese
+  mismo día enteras las tres ("Eventos", en inglés; de la versión en español, un extracto). Quien redactó este ADR no
+  tuvo acceso a la red: trabajó sobre la transcripción de la adenda y no abrió las páginas.
+- Los cortes del punto 7 se enumeraron con el adaptador el 21 dic 2026, sobre un aviso firmado con un secreto inventado;
+  lo que deja cada uno en la base se leyó en el código, sin ejecutarlo. Los ids de ejemplo de Wompi (ese y otros cuatro)
+  salen del texto de sus páginas que guardó el verificador: el de "Eventos" en español, leído entero al enmendar el
+  plan; en los demás solo se buscaron los ids.
+- El ejemplo de firma de integridad que publica "Widget & Checkout Web" (`37c84077…3bf5`) se reproduce con la función del
+  adaptador. El de "Eventos" no se reproduce: el SHA-256 de la cadena que publica no es el que publica (verificación de
+  BE-27, rincón 6). La primera comprobación de esa firma contra Wompi es la de David.
+- La suite: `tests/test_wompi_payment_gateway.py`, `tests/test_wompi_routes.py` y `tests/test_config.py`.
````

### Anexo B — fase B (el puerto y el servicio)

````diff
diff --git a/app/services/payment_gateway.py b/app/services/payment_gateway.py
index 822e9ad..da6dce0 100644
--- a/app/services/payment_gateway.py
+++ b/app/services/payment_gateway.py
@@ -71,15 +71,17 @@ class PaymentGateway(Protocol):
             Where the client takes the tourist to pay it.
         """
 
-    def interpret_event(self, headers: Mapping[str, str], body: bytes) -> PaymentEvent:
+    def interpret_event(self, headers: Mapping[str, str], body: bytes) -> PaymentEvent | None:
         """Checks that an event comes from the gateway, and reads it.
 
         Args:
             headers: The headers of the request that brought the event.
-            body: The body of that request, exactly as it arrived: its signature covers it.
+            body: The body of that request, exactly as it arrived: its signature is checked
+                over it, or over values it carries.
 
         Returns:
-            The event, in the app's terms.
+            The event, in the app's terms; None if the gateway signed it but it is not about a
+            payment: there is nothing to apply, and it is not an error (ADR-0035).
 
         Raises:
             InvalidPaymentEventError: If the gateway did not sign it, or it cannot be read.
diff --git a/app/services/payment_service.py b/app/services/payment_service.py
index 461a12d..ec9e76f 100644
--- a/app/services/payment_service.py
+++ b/app/services/payment_service.py
@@ -190,10 +190,11 @@ class PaymentService:
         """Applies a gateway's notice about an attempt; a notice that arrives twice counts once.
 
         The gateway reads the notice first: one it did not sign, or cannot read, raises before
-        anything is read or written. A notice whose transaction has not ended, of an attempt
-        nobody started, or of an attempt that already has its result, changes nothing. When
-        the index of live dates refuses a confirmation, everything is undone and the notice is
-        applied again, as a payment that waits to be refunded (ADR-0034).
+        anything is read or written. A notice that is not about a payment (ADR-0035), whose
+        transaction has not ended, of an attempt nobody started, or of an attempt that already
+        has its result, changes nothing. When the index of live dates refuses a confirmation,
+        everything is undone and the notice is applied again, as a payment that waits to be
+        refunded (ADR-0034).
 
         Args:
             headers: The headers of the request that brought the notice.
@@ -203,6 +204,8 @@ class PaymentService:
             InvalidPaymentEventError: If the gateway did not sign the notice, or cannot read it.
         """
         event = self.gateway.interpret_event(headers, body)
+        if event is None:
+            return
         now = availability_rules.utc_now()
         if not await self._settle(event, now, may_confirm=True):
             await self.unit_of_work.rollback()
diff --git a/tests/test_payment_settlement.py b/tests/test_payment_settlement.py
index 6e0d3ca..7a69172 100644
--- a/tests/test_payment_settlement.py
+++ b/tests/test_payment_settlement.py
@@ -2,12 +2,14 @@
 
 A tourist starts an attempt at noon in Bogotá, 15 Dec 2026, with the window ending at 12:20;
 the gateway's notice arrives at NOW or, for B1, at LATER, after the window. The fake gateway
-signs each notice as the real fake does; nothing is mocked. Two notices at the same instant are
-PostgreSQL's to test (David's steps); here they arrive one after the other.
+signs each notice as the real fake does; only the notice that is not about a payment, which the
+fake never sends, comes from a double. Two notices at the same instant are PostgreSQL's to test
+(David's steps); here they arrive one after the other.
 """
 
 from datetime import UTC, date, datetime, timedelta
 from decimal import Decimal
+from unittest.mock import create_autospec
 
 import pytest
 from sqlalchemy import inspect, select, text
@@ -31,7 +33,7 @@ from app.repositories.reservation_repository import ReservationRepository
 from app.repositories.unit_of_work import UnitOfWork
 from app.services import availability_rules
 from app.services.audit_service import AuditService
-from app.services.payment_gateway import PaymentEvent
+from app.services.payment_gateway import PaymentEvent, PaymentGateway
 from app.services.payment_service import PaymentService
 from app.services.reservation_expiry import expire_overdue_reservations
 
@@ -246,6 +248,25 @@ async def test_a_notice_of_an_attempt_nobody_started_changes_nothing(
     assert await _audit(db_session) == []
 
 
+async def test_a_signed_notice_that_is_not_about_a_payment_changes_nothing(
+    db_session, payment_service, booked
+):
+    """Edge case (ADR-0035): the gateway signed it and there is nothing to apply: no error, and
+    nothing is written."""
+    _, tourist, reservation = booked
+    attempt = await _start(payment_service, reservation, tourist)
+    other_gateway = create_autospec(PaymentGateway, instance=True)
+    other_gateway.interpret_event.return_value = None
+    payment_service.gateway = other_gateway
+
+    await payment_service.handle_event({"x-any": "header"}, b"any body")
+
+    other_gateway.interpret_event.assert_called_once_with({"x-any": "header"}, b"any body")
+    assert (await _state(db_session, attempt)).status is PaymentStatus.pending
+    assert (await _state(db_session, reservation)).status is PENDING
+    assert await _audit(db_session) == []
+
+
 async def test_a_notice_the_gateway_did_not_sign_is_refused_before_reading(
     db_session, payment_service, booked
 ):
````

### Anexo C — fase C (el adaptador de Wompi)

````diff
diff --git a/app/adapters/wompi_payment_gateway.py b/app/adapters/wompi_payment_gateway.py
new file mode 100644
index 0000000..99eeb0b
--- /dev/null
+++ b/app/adapters/wompi_payment_gateway.py
@@ -0,0 +1,209 @@
+"""The Wompi payment gateway: the page where a tourist pays, and the events Wompi sends (BE-27).
+
+It calls nothing (ADR-0035). The page is Wompi's Web Checkout: an address built here, whose data
+is signed with the integrity secret. The result arrives later, as an event signed with the events
+secret. Which environment answers, Sandbox or Production, is decided by the keys: the addresses
+are the same.
+"""
+
+import hashlib
+import hmac
+from collections.abc import Mapping
+from datetime import UTC, datetime
+from decimal import Decimal
+from typing import Annotated, Any, Literal
+from urllib.parse import urlencode
+
+from pydantic import BaseModel, Field, StrictInt, StringConstraints
+
+from app.core.exceptions import InvalidPaymentEventError
+from app.models.payment import PaymentStatus
+from app.services.payment_gateway import Checkout, PaymentEvent, PaymentRequest
+
+CHECKOUT_PAGE = "https://checkout.wompi.co/p/"
+CURRENCY = "COP"
+TRANSACTION_UPDATED = "transaction.updated"
+"""The only kind of event about a payment; Wompi sends others and may add more."""
+
+_DECIDES_THE_PAYMENT = sorted(
+    ["transaction.id", "transaction.status", "transaction.amount_in_cents"]
+)
+"""What the signature of a payment's event has to cover: these three, each once, and no other. The
+event itself says what it covers, and that list is not signed. With one missing, the list could be
+pointed at copies of the signed values and the real ones changed; with one more, the end of the id
+could be moved to it, because the values are signed with nothing between them."""
+
+_MAX_SIGNED_FIELDS = 20
+"""Bounds the work an event nobody has authenticated yet can ask for; Wompi's page shows three."""
+
+_REFUSED = "El evento de pago no es válido."
+
+# PostgreSQL stores no NUL character: a text that carries one is refused here, not by the database.
+_Text = Annotated[str, StringConstraints(min_length=1, pattern=r"^[^\x00]+$")]
+
+
+class _Signature(BaseModel):
+    """How an event is signed: the fields of its data, in order, and the result."""
+
+    properties: list[str] = Field(min_length=1, max_length=_MAX_SIGNED_FIELDS)
+    checksum: str
+
+
+class _Event(BaseModel):
+    """What every event carries, whatever its kind; nothing here is trusted until it is checked."""
+
+    event: str
+    data: dict[str, Any]
+    signature: _Signature
+    timestamp: StrictInt
+
+
+class _Transaction(BaseModel):
+    """The fields the app needs of the transaction an event is about."""
+
+    id: Annotated[_Text, Field(max_length=64)]
+    reference: _Text
+    status: Literal["PENDING", "APPROVED", "DECLINED", "VOIDED", "ERROR"]
+    amount_in_cents: StrictInt = Field(gt=0)
+    currency: Literal["COP"]
+    payment_method_type: Annotated[_Text, Field(max_length=50)]
+
+
+def signature_of(*parts: str) -> str:
+    """Signs as Wompi does in both directions: SHA-256 of the parts, one after another.
+
+    Args:
+        parts: The texts to sign, in Wompi's order; the secret goes last.
+
+    Returns:
+        The signature, in lower-case hexadecimal.
+    """
+    return hashlib.sha256("".join(parts).encode()).hexdigest()
+
+
+def _deadline(moment: datetime) -> str:
+    """Writes an instant as Wompi's expiration-time: UTC, with milliseconds and a Z.
+
+    PostgreSQL gives the instant back with its zone and SQLite without one; both are UTC, and
+    both have to give the same text, because the text is signed.
+
+    Args:
+        moment: The instant; without a zone, it is read as UTC.
+
+    Returns:
+        The instant, such as 2023-06-09T20:28:50.000Z.
+    """
+    aware = moment if moment.tzinfo else moment.replace(tzinfo=UTC)
+    return aware.astimezone(UTC).isoformat(timespec="milliseconds").replace("+00:00", "Z")
+
+
+def _signed_value(data: dict[str, Any], path: str) -> str:
+    """Reads a field that the signature names, as the text Wompi signed.
+
+    Args:
+        data: The event's data.
+        path: The field, from data, such as transaction.id.
+
+    Returns:
+        Its value, as text.
+
+    Raises:
+        ValueError: If there is no such field, or it is neither a text nor a whole number: how
+            Wompi would write any other value is not documented.
+    """
+    value: Any = data
+    for key in path.split("."):
+        if not isinstance(value, dict) or key not in value:
+            raise ValueError("the signature names a field the event does not have")
+        value = value[key]
+    if isinstance(value, bool) or not isinstance(value, str | int):
+        raise ValueError("the signature names a field that is neither a text nor a whole number")
+    return str(value)
+
+
+class WompiPaymentGateway:
+    """Wompi, by its Web Checkout and its events, without calling its API.
+
+    Attributes:
+        public_key: Identifies the business; it travels in the address of the page.
+        integrity_secret: Signs what the page charges, so nobody changes it on the way.
+        events_secret: Wompi signs its events with it; it is another secret.
+    """
+
+    def __init__(self, *, public_key: str, integrity_secret: str, events_secret: str) -> None:
+        self.public_key = public_key
+        self.integrity_secret = integrity_secret
+        self.events_secret = events_secret
+
+    def start_payment(self, request: PaymentRequest) -> Checkout:
+        """Builds the address of the page where an attempt is paid.
+
+        The same attempt gives the same address, since an open attempt is given back by asking
+        for its page again (ADR-0034, point 6).
+
+        Args:
+            request: The attempt to pay.
+
+        Returns:
+            Wompi's page, with the attempt's data and their signature.
+        """
+        cents = str(int(request.amount * 100))
+        deadline = _deadline(request.expires_at)
+        query = urlencode(
+            {
+                "public-key": self.public_key,
+                "currency": CURRENCY,
+                "amount-in-cents": cents,
+                "reference": request.reference,
+                "expiration-time": deadline,
+                "signature:integrity": signature_of(
+                    request.reference, cents, CURRENCY, deadline, self.integrity_secret
+                ),
+            }
+        )
+        return Checkout(url=f"{CHECKOUT_PAGE}?{query}")
+
+    def interpret_event(self, headers: Mapping[str, str], body: bytes) -> PaymentEvent | None:
+        """Checks the signature of an event, and reads it.
+
+        Wompi signs the values that the event itself names, its timestamp and the events secret,
+        so the body is parsed before it is authenticated: nothing in it is trusted, and nothing
+        of it is returned, until the signature matches. The signature is the one of the body,
+        in any case; Wompi repeats it in the X-Event-Checksum header, which is not read. Of a
+        payment, it has to cover exactly the id, the status and the amount, in any order (ADR-0035,
+        point 5). It does not cover the reference, one of the limits declared there (point 7).
+
+        Args:
+            headers: The headers of the request that brought the event; not used.
+            body: The body of that request, exactly as it arrived.
+
+        Returns:
+            The event, in the app's terms; None if Wompi signed it but it is not about a payment.
+
+        Raises:
+            InvalidPaymentEventError: If the signature is missing or does not match, or the event
+                is about a payment and signs other fields or lacks something the app needs.
+        """
+        # Whatever an unauthenticated body brings has to end in a 400, never in a 500: every
+        # refusal below is a ValueError, and so is pydantic's ValidationError.
+        try:
+            event = _Event.model_validate_json(body)
+            signed = [_signed_value(event.data, path) for path in event.signature.properties]
+            expected = signature_of(*signed, str(event.timestamp), self.events_secret)
+            received = event.signature.checksum.lower()
+            if not hmac.compare_digest(received.encode(), expected.encode()):
+                raise ValueError("the signature does not match")
+            if event.event != TRANSACTION_UPDATED:
+                return None
+            if sorted(event.signature.properties) != _DECIDES_THE_PAYMENT:
+                raise ValueError("the signature does not cover exactly what decides the payment")
+            transaction = _Transaction.model_validate(event.data.get("transaction"))
+        except ValueError as error:
+            raise InvalidPaymentEventError(detail=_REFUSED) from error
+        return PaymentEvent(
+            reference=transaction.reference,
+            transaction_id=transaction.id,
+            status=PaymentStatus(transaction.status.lower()),
+            amount=Decimal(transaction.amount_in_cents).scaleb(-2),
+            payment_method=transaction.payment_method_type,
+        )
diff --git a/tests/conftest.py b/tests/conftest.py
index 17ffb5b..04fb5ef 100644
--- a/tests/conftest.py
+++ b/tests/conftest.py
@@ -1,3 +1,4 @@
+import hashlib
 import itertools
 from collections.abc import Iterator
 from datetime import UTC, date, datetime, timedelta
@@ -442,3 +443,67 @@ def reservation_service(db_session) -> ReservationService:
         UnitOfWork(db_session),
         get_settings(),
     )
+
+
+# ==========================================
+# WOMPI EVENT FACTORY (BE-27)
+# ==========================================
+
+
+@pytest.fixture
+def make_wompi_event():
+    """
+    Centralized factory that builds an event as Wompi sends it, signed as its page says.
+
+    It signs by itself, without the adapter: SHA-256 of the values that properties names, in
+    their order, the timestamp and the events secret. The secret is always an invented one.
+
+    Returns:
+        Callable[..., dict]: Factory taking the events secret; keyword arguments change the
+        kind of the event, what its signature covers, its whole data, or any field of its
+        transaction, all before signing. The caller writes the dict as JSON, and may change
+        it first to break the signature.
+    """
+
+    def _make(
+        events_secret: str,
+        *,
+        kind: str = "transaction.updated",
+        properties: tuple[str, ...] = (
+            "transaction.id",
+            "transaction.status",
+            "transaction.amount_in_cents",
+        ),
+        data: dict[str, Any] | None = None,
+        **changes: Any,
+    ) -> dict[str, Any]:
+        transaction = {
+            "id": "11-1797354000-10001",
+            "amount_in_cents": 5000000,
+            "reference": "a" * 32,
+            "customer_email": "tourist@test.com",
+            "currency": "COP",
+            "payment_method_type": "CARD",
+            "redirect_url": None,
+            "status": "APPROVED",
+            **changes,
+        }
+        content = {"transaction": transaction} if data is None else data
+        timestamp = 1797354000
+        signed = ""
+        for path in properties:
+            value: Any = content
+            for key in path.split("."):
+                value = value[key]
+            signed += str(value)
+        checksum = hashlib.sha256(f"{signed}{timestamp}{events_secret}".encode()).hexdigest()
+        return {
+            "event": kind,
+            "data": content,
+            "environment": "test",
+            "signature": {"properties": list(properties), "checksum": checksum},
+            "timestamp": timestamp,
+            "sent_at": "2026-12-15T17:00:00.000Z",
+        }
+
+    return _make
diff --git a/tests/test_wompi_payment_gateway.py b/tests/test_wompi_payment_gateway.py
new file mode 100644
index 0000000..279d64a
--- /dev/null
+++ b/tests/test_wompi_payment_gateway.py
@@ -0,0 +1,443 @@
+"""Unit tests of the Wompi adapter (BE-27, ADR-0035): the page it builds, the events it reads.
+
+No database and no network: the adapter calls nothing. The events have the shape of Wompi's page
+and are signed by the test (make_wompi_event), with invented secrets. Each refusal raises
+InvalidPaymentEventError, the one error the webhook turns into 400, whatever the body brings.
+"""
+
+import hashlib
+import json
+from collections.abc import Callable
+from datetime import UTC, datetime, timedelta, timezone
+from decimal import Decimal
+from typing import Any
+from urllib.parse import parse_qsl, urlsplit
+
+import pytest
+
+from app.adapters.wompi_payment_gateway import WompiPaymentGateway
+from app.core.exceptions import InvalidPaymentEventError
+from app.models.payment import PaymentStatus
+from app.services.payment_gateway import PaymentEvent, PaymentGateway, PaymentRequest
+
+PUBLIC_KEY = "unit-test-public-key"
+INTEGRITY_SECRET = "unit-test-integrity-secret"
+EVENTS_SECRET = "unit-test-events-secret"
+REFERENCE = "a" * 32
+REQUEST = PaymentRequest(
+    REFERENCE, Decimal("50000.00"), datetime(2026, 12, 15, 17, 20, 0, 123456, tzinfo=UTC)
+)
+
+EventFactory = Callable[..., dict[str, Any]]
+
+
+@pytest.fixture
+def gateway() -> WompiPaymentGateway:
+    return WompiPaymentGateway(
+        public_key=PUBLIC_KEY, integrity_secret=INTEGRITY_SECRET, events_secret=EVENTS_SECRET
+    )
+
+
+def _query(url: str) -> dict[str, str]:
+    """The data the address of a page carries, decoded."""
+    return dict(parse_qsl(urlsplit(url).query, strict_parsing=True))
+
+
+def _read(gateway: WompiPaymentGateway, event: object) -> PaymentEvent | None:
+    """Gives the adapter an event as its body arrives, with no header."""
+    return gateway.interpret_event({}, json.dumps(event).encode())
+
+
+# --- The page where a tourist pays ---
+
+
+def test_the_wompi_gateway_implements_the_port(gateway: WompiPaymentGateway) -> None:
+    """Happy path: the adapter has the port's two methods; mypy checks their signatures."""
+    port: PaymentGateway = gateway
+
+    assert callable(port.start_payment)
+    assert callable(port.interpret_event)
+
+
+def test_the_page_carries_the_attempt_signed(gateway: WompiPaymentGateway) -> None:
+    """Happy path: Wompi's address with its five required data and the deadline, signed in
+    Wompi's order: reference, amount, currency, deadline and secret."""
+    url = gateway.start_payment(REQUEST).url
+
+    signed = f"{REFERENCE}5000000COP2026-12-15T17:20:00.123Z{INTEGRITY_SECRET}"
+    assert url.startswith("https://checkout.wompi.co/p/?")
+    assert _query(url) == {
+        "public-key": PUBLIC_KEY,
+        "currency": "COP",
+        "amount-in-cents": "5000000",
+        "reference": REFERENCE,
+        "expiration-time": "2026-12-15T17:20:00.123Z",
+        "signature:integrity": hashlib.sha256(signed.encode()).hexdigest(),
+    }
+
+
+def test_the_page_never_carries_a_secret(gateway: WompiPaymentGateway) -> None:
+    """Unhappy path guarded: the address reaches the browser; only the public key may go in it."""
+    url = gateway.start_payment(REQUEST).url
+
+    assert INTEGRITY_SECRET not in url
+    assert EVENTS_SECRET not in url
+
+
+@pytest.mark.parametrize(
+    "expires_at",
+    [
+        REQUEST.expires_at,
+        REQUEST.expires_at.replace(tzinfo=None),
+        REQUEST.expires_at.astimezone(timezone(timedelta(hours=-5))),
+    ],
+    ids=["utc", "without-zone-as-sqlite", "bogota"],
+)
+def test_the_same_attempt_gives_the_same_page(
+    gateway: WompiPaymentGateway, expires_at: datetime
+) -> None:
+    """Edge case: an open attempt is given back by asking again, and each database writes the
+    same instant its own way: the address, and its signature, do not change."""
+    again = gateway.start_payment(REQUEST._replace(expires_at=expires_at))
+
+    assert again == gateway.start_payment(REQUEST)
+
+
+@pytest.mark.parametrize(
+    ("moment", "text"),
+    [
+        (datetime(2026, 12, 15, 17, 20, tzinfo=UTC), "2026-12-15T17:20:00.000Z"),
+        (datetime(2026, 12, 31, 23, 59, 59, 999999, tzinfo=UTC), "2026-12-31T23:59:59.999Z"),
+    ],
+    ids=["no-fraction", "never-rounds-up"],
+)
+def test_the_deadline_always_has_three_decimals(
+    gateway: WompiPaymentGateway, moment: datetime, text: str
+) -> None:
+    """Edge case: the format of Wompi's page, without going past the reservation's window."""
+    url = gateway.start_payment(REQUEST._replace(expires_at=moment)).url
+
+    assert _query(url)["expiration-time"] == text
+
+
+@pytest.mark.parametrize(
+    ("amount", "cents"),
+    [("40000.00", "4000000"), ("123.45", "12345"), ("99999999.99", "9999999999")],
+)
+def test_pesos_become_cents_exactly(gateway: WompiPaymentGateway, amount: str, cents: str) -> None:
+    """Edge case: no decimal is lost, up to the largest amount the column stores."""
+    url = gateway.start_payment(REQUEST._replace(amount=Decimal(amount))).url
+
+    assert _query(url)["amount-in-cents"] == cents
+
+
+# --- The events Wompi sends ---
+
+
+@pytest.mark.parametrize("status", list(PaymentStatus))
+def test_a_signed_transaction_is_read(
+    gateway: WompiPaymentGateway, make_wompi_event: EventFactory, status: PaymentStatus
+) -> None:
+    """Happy path: each of Wompi's five results, in the app's terms, the cents in pesos."""
+    event = make_wompi_event(EVENTS_SECRET, status=status.value.upper(), amount_in_cents=5000050)
+
+    assert _read(gateway, event) == PaymentEvent(
+        reference=REFERENCE,
+        transaction_id="11-1797354000-10001",
+        status=status,
+        amount=Decimal("50000.50"),
+        payment_method="CARD",
+    )
+
+
+def test_the_signature_is_read_in_any_case(
+    gateway: WompiPaymentGateway, make_wompi_event: EventFactory
+) -> None:
+    """Edge case: Wompi's page writes its example in upper case."""
+    event = make_wompi_event(EVENTS_SECRET)
+    event["signature"]["checksum"] = event["signature"]["checksum"].upper()
+
+    assert _read(gateway, event) is not None
+
+
+def test_the_order_of_what_is_signed_is_read_from_each_event(
+    gateway: WompiPaymentGateway, make_wompi_event: EventFactory
+) -> None:
+    """Edge case: Wompi may sign the three fields in another order, without telling."""
+    properties = ("transaction.amount_in_cents", "transaction.status", "transaction.id")
+
+    assert _read(gateway, make_wompi_event(EVENTS_SECRET, properties=properties)) is not None
+
+
+@pytest.mark.parametrize(
+    "headers",
+    [{}, {"X-Event-Checksum": "f" * 64}],
+    ids=["missing", "another-signature"],
+)
+def test_the_checksum_header_is_not_read(
+    gateway: WompiPaymentGateway, make_wompi_event: EventFactory, headers: dict[str, str]
+) -> None:
+    """Edge case: the signature of the body decides; the header is only a copy of it."""
+    body = json.dumps(make_wompi_event(EVENTS_SECRET)).encode()
+
+    assert gateway.interpret_event(headers, body) is not None
+
+
+def test_a_reference_the_app_never_gives_is_read(
+    gateway: WompiPaymentGateway, make_wompi_event: EventFactory
+) -> None:
+    """Edge case: longer than any of the app's, it names no attempt: the service ignores it."""
+    event = _read(gateway, make_wompi_event(EVENTS_SECRET, reference="r" * 300))
+
+    assert event is not None
+    assert event.reference == "r" * 300
+
+
+@pytest.mark.parametrize("kind", ["nequi_token.updated", "bancolombia_transfer_token.updated"])
+def test_a_signed_event_of_another_kind_is_not_about_a_payment(
+    gateway: WompiPaymentGateway, make_wompi_event: EventFactory, kind: str
+) -> None:
+    """Edge case (B4): Wompi signed it and there is nothing to apply: no event, and no error."""
+    data = {"token": {"id": "token-1", "status": "APPROVED"}}
+    event = make_wompi_event(
+        EVENTS_SECRET, kind=kind, data=data, properties=("token.id", "token.status")
+    )
+
+    assert _read(gateway, event) is None
+
+
+def test_an_unsigned_event_of_another_kind_is_refused(
+    gateway: WompiPaymentGateway, make_wompi_event: EventFactory
+) -> None:
+    """Unhappy path: the signature is checked before the kind; an impostor always gets a 400."""
+    event = make_wompi_event("another-secret", kind="nequi_token.updated")
+
+    with pytest.raises(InvalidPaymentEventError):
+        _read(gateway, event)
+
+
+@pytest.mark.parametrize(
+    ("field", "value"),
+    [("status", "APPROVED"), ("amount_in_cents", 100), ("id", "11-1797354000-10002")],
+)
+def test_a_signed_field_changed_on_the_way_is_refused(
+    gateway: WompiPaymentGateway, make_wompi_event: EventFactory, field: str, value: object
+) -> None:
+    """Unhappy path: a declined payment cannot be passed off as approved, nor its amount."""
+    event = make_wompi_event(EVENTS_SECRET, status="DECLINED")
+    event["data"]["transaction"][field] = value
+
+    with pytest.raises(InvalidPaymentEventError):
+        _read(gateway, event)
+
+
+def test_an_event_signed_with_another_secret_is_refused(
+    gateway: WompiPaymentGateway, make_wompi_event: EventFactory
+) -> None:
+    """Unhappy path: the integrity secret is another one, and it does not sign events."""
+    with pytest.raises(InvalidPaymentEventError):
+        _read(gateway, make_wompi_event(INTEGRITY_SECRET))
+
+
+def test_a_signature_pointed_at_copies_of_the_signed_values_is_refused(
+    gateway: WompiPaymentGateway, make_wompi_event: EventFactory
+) -> None:
+    """Unhappy path: the list of signed fields is not signed. Whoever holds a declined event
+    could point it at copies of its values and write APPROVED in the real field: the signature
+    matches, and it is refused because it does not cover what decides the payment."""
+    event = make_wompi_event(EVENTS_SECRET, status="DECLINED")
+    transaction = event["data"]["transaction"]
+    event["data"]["copy"] = dict(transaction)
+    transaction["status"] = "APPROVED"
+    event["signature"]["properties"] = ["copy.id", "copy.status", "copy.amount_in_cents"]
+
+    with pytest.raises(InvalidPaymentEventError):
+        _read(gateway, event)
+
+
+def test_an_id_split_between_two_fields_is_refused(
+    gateway: WompiPaymentGateway, make_wompi_event: EventFactory
+) -> None:
+    """Unhappy path: the values are signed with nothing between them. Whoever holds an approved
+    event could move the end of its id to a field of their own, named right after it: the signed
+    text is the same and the id is another, so the app would not know it has already counted it."""
+    event = make_wompi_event(EVENTS_SECRET)
+    transaction = event["data"]["transaction"]
+    transaction["id"], event["data"]["rest"] = transaction["id"][:-1], transaction["id"][-1]
+    properties = ("transaction.id", "rest", "transaction.status", "transaction.amount_in_cents")
+    event["signature"]["properties"] = list(properties)
+    signed_anew = make_wompi_event(EVENTS_SECRET, data=event["data"], properties=properties)
+    assert signed_anew == event, "the signature has to match, or the list is not what is tested"
+
+    with pytest.raises(InvalidPaymentEventError):
+        _read(gateway, event)
+
+
+@pytest.mark.parametrize(
+    "properties",
+    [
+        ("transaction.id", "transaction.status"),
+        (
+            "transaction.id",
+            "transaction.status",
+            "transaction.amount_in_cents",
+            "transaction.amount_in_cents",
+        ),
+        (
+            "transaction.id",
+            "transaction.status",
+            "transaction.amount_in_cents",
+            "transaction.reference",
+        ),
+    ],
+    ids=["one-missing", "one-twice", "a-fourth"],
+)
+def test_a_payment_signed_over_other_fields_is_refused(
+    gateway: WompiPaymentGateway, make_wompi_event: EventFactory, properties: tuple[str, ...]
+) -> None:
+    """Unhappy path: well signed, but a payment signs its id, its status and its amount, each
+    once, and nothing else; Wompi may change the list, and then the adapter has to change."""
+    with pytest.raises(InvalidPaymentEventError):
+        _read(gateway, make_wompi_event(EVENTS_SECRET, properties=properties))
+
+
+def test_the_signature_does_not_cover_the_reference(
+    gateway: WompiPaymentGateway, make_wompi_event: EventFactory
+) -> None:
+    """Declared limit (B3, ADR-0035, backlog BE-89): with the fields of Wompi's example, another
+    reference passes. If this fails one day, the limit is gone and its texts have to go too."""
+    event = make_wompi_event(EVENTS_SECRET)
+    event["data"]["transaction"]["reference"] = "b" * 32
+
+    read = _read(gateway, event)
+
+    assert read is not None
+    assert read.reference == "b" * 32
+
+
+@pytest.mark.parametrize(
+    "body",
+    [b"", b"status=APPROVED", "ñ".encode("latin-1"), b"[]", b"null", b"{}", b"[" * 100_000],
+    ids=["empty", "form", "not-utf-8", "list", "null", "no-fields", "nested-without-end"],
+)
+def test_a_body_that_is_not_an_event_is_refused(gateway: WompiPaymentGateway, body: bytes) -> None:
+    """Unhappy path: the body is parsed before it is authenticated, and none of these crashes."""
+    with pytest.raises(InvalidPaymentEventError):
+        gateway.interpret_event({}, body)
+
+
+@pytest.mark.parametrize("field", ["event", "data", "signature", "timestamp"])
+@pytest.mark.parametrize("value", ["absent", None, True, ["x"]], ids=str)
+def test_an_event_without_what_every_event_has_is_refused(
+    gateway: WompiPaymentGateway, make_wompi_event: EventFactory, field: str, value: object
+) -> None:
+    """Unhappy path: each field of the envelope, absent or of another type."""
+    event = make_wompi_event(EVENTS_SECRET)
+    if value == "absent":
+        del event[field]
+    else:
+        event[field] = value
+
+    with pytest.raises(InvalidPaymentEventError):
+        _read(gateway, event)
+
+
+@pytest.mark.parametrize(
+    "signature",
+    [
+        {"properties": ["transaction.id"]},
+        {"properties": ["transaction.id"], "checksum": None},
+        {"properties": ["transaction.id"], "checksum": ""},
+        {"properties": ["transaction.id"], "checksum": "ñ" * 64},
+        {"checksum": "f" * 64},
+        {"properties": "transaction.id", "checksum": "f" * 64},
+        {"properties": [1], "checksum": "f" * 64},
+        {"properties": [], "checksum": "f" * 64},
+        {"properties": ["transaction.unknown"], "checksum": "f" * 64},
+        {"properties": ["transaction.id.deeper"], "checksum": "f" * 64},
+        {"properties": ["transaction"], "checksum": "f" * 64},
+        {"properties": ["transaction.redirect_url"], "checksum": "f" * 64},
+        {"properties": [""], "checksum": "f" * 64},
+    ],
+    ids=[
+        "no-checksum",
+        "null-checksum",
+        "empty-checksum",
+        "checksum-not-ascii",
+        "no-properties",
+        "properties-as-text",
+        "properties-of-numbers",
+        "nothing-signed",
+        "unknown-field",
+        "field-inside-a-text",
+        "field-is-an-object",
+        "field-is-null",
+        "empty-field-name",
+    ],
+)
+def test_a_signature_that_cannot_be_checked_is_refused(
+    gateway: WompiPaymentGateway, make_wompi_event: EventFactory, signature: dict[str, object]
+) -> None:
+    """Unhappy path: whoever sends the body chooses what it says is signed; none crashes."""
+    event = make_wompi_event(EVENTS_SECRET)
+    event["signature"] = signature
+
+    with pytest.raises(InvalidPaymentEventError):
+        _read(gateway, event)
+
+
+@pytest.mark.parametrize(("named", "accepted"), [(20, True), (21, False)])
+def test_a_signature_names_twenty_fields_at_most(
+    gateway: WompiPaymentGateway, make_wompi_event: EventFactory, named: int, accepted: bool
+) -> None:
+    """Edge case: an event that is not about a payment may sign any fields, but the list bounds
+    the work an unauthenticated body asks for."""
+    event = make_wompi_event(
+        EVENTS_SECRET, kind="nequi_token.updated", properties=("transaction.id",) * named
+    )
+
+    if accepted:
+        assert _read(gateway, event) is None
+    else:
+        with pytest.raises(InvalidPaymentEventError):
+            _read(gateway, event)
+
+
+@pytest.mark.parametrize(
+    "changes",
+    [
+        {"status": "REFUNDED"},
+        {"status": "approved"},
+        {"currency": "USD"},
+        {"currency": None},
+        {"amount_in_cents": "5000000"},
+        {"amount_in_cents": 0},
+        {"reference": ""},
+        {"reference": None},
+        {"reference": "a\x00b"},
+        {"id": "i" * 65},
+        {"payment_method_type": None},
+        {"payment_method_type": "M" * 51},
+    ],
+    ids=[
+        "unknown-status",
+        "status-in-lower-case",
+        "another-currency",
+        "no-currency",
+        "amount-as-text",
+        "zero-amount",
+        "empty-reference",
+        "no-reference",
+        "nul-in-reference",
+        "id-too-long",
+        "no-method",
+        "method-too-long",
+    ],
+)
+def test_a_signed_transaction_the_app_cannot_read_is_refused(
+    gateway: WompiPaymentGateway, make_wompi_event: EventFactory, changes: dict[str, object]
+) -> None:
+    """Unhappy path: signed and about a payment, but it lacks something the app stores or
+    decides with. It is a 400: Wompi sends it again, and its Debugger shows it."""
+    with pytest.raises(InvalidPaymentEventError):
+        _read(gateway, make_wompi_event(EVENTS_SECRET, **changes))
````

### Anexo D — fase D (las tres llaves)

````diff
diff --git a/.env.example b/.env.example
index 3905f27..7321852 100644
--- a/.env.example
+++ b/.env.example
@@ -67,8 +67,14 @@ UNPAID_RESERVATIONS_WINDOW_HOURS=24
 # ==========================================
 # Gateway: only "fake", local and without network, until the Wompi adapter exists (BE-27).
 PAYMENT_GATEWAY=fake
-# Secret that signs the gateway's events. Write your own; the webhook refuses what it did not sign.
+# Secret that signs the events of the fake gateway. Required whatever the gateway; write your own.
 PAYMENT_EVENTS_SECRET=DIGITAR_SECRETO_DE_EVENTOS
+# Wompi's keys (BE-27, ADR-0035), from "Desarrollo > Programadores" of its panel; leave them empty with "fake".
+# In Sandbox they start with pub_test_, test_integrity_ and test_events_, in this order. Never commit
+# them. The private key (prv_) is not used: do not write it here.
+WOMPI_PUBLIC_KEY=
+WOMPI_INTEGRITY_SECRET=
+WOMPI_EVENTS_SECRET=
 
 # ==========================================
 # First superadmin (read only by: python -m app.cli.bootstrap_superadmin; ADR-0015)
diff --git a/app/core/config.py b/app/core/config.py
index 66f4fee..372ccc7 100644
--- a/app/core/config.py
+++ b/app/core/config.py
@@ -62,8 +62,14 @@ class Settings(DatabaseSettings):
     # The payment gateway the app talks to (BE-16, ADR-0034). Only the local fake exists until
     # the Wompi adapter (backlog BE-27): any other value stops the app at startup.
     payment_gateway: Literal["fake"] = "fake"
-    # Signs the gateway's events: the webhook refuses an event this secret did not sign.
+    # Signs the events of the fake gateway: the webhook refuses one this secret did not sign.
+    # Required whatever the gateway; Wompi's events have their own secret, below.
     payment_events_secret: str = Field(min_length=1)
+    # Wompi's keys (BE-27, ADR-0035), the three of one environment, Sandbox or Production.
+    # Empty where the gateway is not Wompi.
+    wompi_public_key: str = ""
+    wompi_integrity_secret: str = ""
+    wompi_events_secret: str = ""
 
     mail_username: str = Field(min_length=1)
     mail_password: str = Field(min_length=1)
diff --git a/conftest.py b/conftest.py
index a3644fc..b97f212 100644
--- a/conftest.py
+++ b/conftest.py
@@ -19,6 +19,10 @@ TEST_ENVIRONMENT = {
     "UNPAID_RESERVATIONS_WINDOW_HOURS": "24",
     "PAYMENT_GATEWAY": "fake",
     "PAYMENT_EVENTS_SECRET": "test-only-payment-events-secret",
+    # Invented: only their prefixes are Wompi's (ADR-0035).
+    "WOMPI_PUBLIC_KEY": "pub_test_invented-for-the-suite",
+    "WOMPI_INTEGRITY_SECRET": "test_integrity_invented-for-the-suite",
+    "WOMPI_EVENTS_SECRET": "test_events_invented-for-the-suite",
     "MAIL_USERNAME": "smtp-account@test.com",
     "MAIL_PASSWORD": "test-mail-password",
     "MAIL_FROM": "sender@test.com",
diff --git a/tests/test_config.py b/tests/test_config.py
index 8004861..6464d30 100644
--- a/tests/test_config.py
+++ b/tests/test_config.py
@@ -42,6 +42,9 @@ OPTIONAL_DEFAULTS = {
     "unpaid_reservations_limit": 3,
     "unpaid_reservations_window_hours": 24,
     "payment_gateway": "fake",
+    "wompi_public_key": "",
+    "wompi_integrity_secret": "",
+    "wompi_events_secret": "",
     "mail_from": None,
     "mail_port": 465,
     "mail_server": "smtp.gmail.com",
@@ -65,6 +68,13 @@ VALID_REQUIRED = {
     "payment_events_secret": "config-test-payment-events-secret",
 }
 
+# Invented keys of one Wompi environment: only their prefixes are Wompi's (BE-27, ADR-0035).
+WOMPI_KEYS = {
+    "wompi_public_key": "pub_test_invented",
+    "wompi_integrity_secret": "test_integrity_invented",
+    "wompi_events_secret": "test_events_invented",
+}
+
 BOOTSTRAP_VALUES = {
     "database_url": "sqlite+aiosqlite:///:memory:",
     "superadmin_cedula": "900000001",
@@ -81,6 +91,12 @@ def _set_required(monkeypatch: pytest.MonkeyPatch) -> None:
         monkeypatch.setenv(name.upper(), value)
 
 
+def _set_wompi_keys(monkeypatch: pytest.MonkeyPatch, **changes: str) -> None:
+    """Gives Wompi's three keys an invented value of one environment, except the given ones."""
+    for name, value in {**WOMPI_KEYS, **changes}.items():
+        monkeypatch.setenv(name.upper(), value)
+
+
 def _set_bootstrap(monkeypatch: pytest.MonkeyPatch) -> None:
     """Gives every bootstrap credential, and the database URL, a valid value."""
     for name, value in BOOTSTRAP_VALUES.items():
@@ -221,6 +237,16 @@ def test_payment_settings_are_read_from_the_environment(monkeypatch: pytest.Monk
     )
 
 
+def test_wompi_keys_are_read_from_the_environment(monkeypatch: pytest.MonkeyPatch) -> None:
+    """Happy path: each of Wompi's keys comes from its own variable."""
+    _set_required(monkeypatch)
+    _set_wompi_keys(monkeypatch)
+
+    settings = Settings(_env_file=None)
+
+    assert {name: getattr(settings, name) for name in WOMPI_KEYS} == WOMPI_KEYS
+
+
 def test_mail_sender_defaults_to_mail_username(monkeypatch: pytest.MonkeyPatch) -> None:
     """Edge case: with no mail_from, the sender is the SMTP account."""
     _set_required(monkeypatch)
````

### Anexo E — fase E (`PAYMENT_GATEWAY=wompi`)

````diff
diff --git a/.env.example b/.env.example
index 7321852..9e45f99 100644
--- a/.env.example
+++ b/.env.example
@@ -63,9 +63,9 @@ UNPAID_RESERVATIONS_LIMIT=3
 UNPAID_RESERVATIONS_WINDOW_HOURS=24
 
 # ==========================================
-# Payments (BE-16, ADR-0034)
+# Payments (ADR-0034, ADR-0035)
 # ==========================================
-# Gateway: only "fake", local and without network, until the Wompi adapter exists (BE-27).
+# Gateway: "fake", local and without network, or "wompi", which needs the three keys below.
 PAYMENT_GATEWAY=fake
 # Secret that signs the events of the fake gateway. Required whatever the gateway; write your own.
 PAYMENT_EVENTS_SECRET=DIGITAR_SECRETO_DE_EVENTOS
diff --git a/app/api/dependencies.py b/app/api/dependencies.py
index 793dc09..1c53270 100644
--- a/app/api/dependencies.py
+++ b/app/api/dependencies.py
@@ -6,6 +6,7 @@ from fastapi.security import OAuth2PasswordBearer
 from sqlalchemy.ext.asyncio import AsyncSession
 
 from app.adapters.fake_payment_gateway import FakePaymentGateway
+from app.adapters.wompi_payment_gateway import WompiPaymentGateway
 from app.core.config import Settings, get_settings
 from app.core.security import ACCESS_TOKEN_SCOPE
 from app.core.storage import AzureStorageClient
@@ -119,18 +120,24 @@ def get_reservation_service(
 
 
 def get_payment_gateway(settings: Settings = Depends(get_settings)) -> PaymentGateway:
-    """Builds the payment gateway that Settings.payment_gateway names (ADR-0034).
+    """Builds the payment gateway that Settings.payment_gateway names (ADR-0034, ADR-0035).
 
-    Only the fake exists until the Wompi adapter (backlog BE-27), and Settings refuses any other
-    value at startup, so there is nothing to choose yet. Its events are checked with the secret
-    of the injected settings, so overriding get_settings changes it (ADR-0013).
+    Settings has already refused, at startup, any other value and a Wompi without its keys. The
+    secrets come from the injected settings, so overriding get_settings changes them (ADR-0013),
+    and each gateway has its own: with Wompi, an event of the fake one is refused.
 
     Args:
-        settings (Settings): Application settings; supplies the events secret.
+        settings (Settings): Application settings; supplies the name and the secrets.
 
     Returns:
         PaymentGateway: The adapter, behind the port the payment service knows.
     """
+    if settings.payment_gateway == "wompi":
+        return WompiPaymentGateway(
+            public_key=settings.wompi_public_key,
+            integrity_secret=settings.wompi_integrity_secret,
+            events_secret=settings.wompi_events_secret,
+        )
     return FakePaymentGateway(settings.payment_events_secret)
 
 
diff --git a/app/core/config.py b/app/core/config.py
index 372ccc7..df51078 100644
--- a/app/core/config.py
+++ b/app/core/config.py
@@ -8,15 +8,22 @@ HTTP layer injects them with ``Depends(get_settings)``; code with no request cal
 
 from functools import lru_cache
 from pathlib import Path
-from typing import Literal
+from typing import Literal, Self
 
-from pydantic import Field, SecretStr
+from pydantic import Field, SecretStr, model_validator
 from pydantic_settings import BaseSettings, SettingsConfigDict
 
 # Repository-root .env, located by this file and not by the working directory. Optional:
 # process environment variables take priority over it.
 ENV_FILE = Path(__file__).resolve().parents[2] / ".env"
 
+# How each of Wompi's keys starts; the gap is the environment, "test" or "prod" (ADR-0035).
+WOMPI_KEY_PREFIXES = {
+    "wompi_public_key": "pub_{}_",
+    "wompi_integrity_secret": "{}_integrity_",
+    "wompi_events_secret": "{}_events_",
+}
+
 
 class DatabaseSettings(BaseSettings):
     """Settings the database layer needs, and the only ones database migrations need.
@@ -43,7 +50,8 @@ class Settings(DatabaseSettings):
 
     Required (no default, non-empty): jwt_secret_key, mail_username, mail_password,
     azure_storage_connection_string, payment_events_secret and the inherited database_url. The
-    rest keep the defaults the app had before this module existed.
+    rest keep the defaults the app had before this module existed. Wompi's three keys are
+    required only when payment_gateway is wompi.
     """
 
     jwt_secret_key: str = Field(min_length=1)
@@ -59,9 +67,9 @@ class Settings(DatabaseSettings):
     # other until the oldest of them leaves it (BE-70, ADR-0028).
     unpaid_reservations_limit: int = Field(default=3, gt=0)
     unpaid_reservations_window_hours: int = Field(default=24, gt=0)
-    # The payment gateway the app talks to (BE-16, ADR-0034). Only the local fake exists until
-    # the Wompi adapter (backlog BE-27): any other value stops the app at startup.
-    payment_gateway: Literal["fake"] = "fake"
+    # The payment gateway the app talks to (ADR-0034, ADR-0035): the local fake, or Wompi. Any
+    # other value stops the app at startup.
+    payment_gateway: Literal["fake", "wompi"] = "fake"
     # Signs the events of the fake gateway: the webhook refuses one this secret did not sign.
     # Required whatever the gateway; Wompi's events have their own secret, below.
     payment_events_secret: str = Field(min_length=1)
@@ -93,6 +101,38 @@ class Settings(DatabaseSettings):
         """
         return self.mail_from or self.mail_username
 
+    @model_validator(mode="after")
+    def _wompi_has_the_keys_of_one_environment(self) -> Self:
+        """Refuses to start with Wompi unless its three keys are there and belong together.
+
+        A missing key, one in another's place or one of another environment would otherwise be
+        found by the first tourist who pays. The environment is the one most of the keys belong
+        to, so the error names the odd ones.
+
+        Returns:
+            Self: The same settings.
+
+        Raises:
+            ValueError: Naming the wrong variables and never their values.
+        """
+        if self.payment_gateway != "wompi":
+            return self
+        wrong_by_environment = [
+            [
+                name.upper()
+                for name, prefix in WOMPI_KEY_PREFIXES.items()
+                if not getattr(self, name).startswith(prefix.format(environment))
+            ]
+            for environment in ("test", "prod")
+        ]
+        wrong = min(wrong_by_environment, key=len)
+        if wrong:
+            raise ValueError(
+                "PAYMENT_GATEWAY=wompi needs Wompi's three keys, of one environment. "
+                f"Missing or with another prefix: {', '.join(wrong)}"
+            )
+        return self
+
 
 class SuperadminBootstrapSettings(DatabaseSettings):
     """Credentials of the first superadmin, read only by the bootstrap command (ADR-0015).
diff --git a/tests/test_config.py b/tests/test_config.py
index 6464d30..13fb9e8 100644
--- a/tests/test_config.py
+++ b/tests/test_config.py
@@ -207,11 +207,11 @@ def test_reservation_settings_reject_zero_and_negatives(
     assert [(e["type"], e["loc"]) for e in exc_info.value.errors()] == [("greater_than", (field,))]
 
 
-@pytest.mark.parametrize("value", ["wompi", "FAKE", ""])
+@pytest.mark.parametrize("value", ["WOMPI", "FAKE", ""])
 def test_payment_gateway_refuses_one_the_app_does_not_have(
     monkeypatch: pytest.MonkeyPatch, value: str
 ) -> None:
-    """Unhappy path: only the fake exists until BE-27, so any other value stops the app."""
+    """Unhappy path: the gateways are fake and wompi, in lower case; any other stops the app."""
     _set_required(monkeypatch)
     monkeypatch.setenv("PAYMENT_GATEWAY", value)
 
@@ -247,6 +247,84 @@ def test_wompi_keys_are_read_from_the_environment(monkeypatch: pytest.MonkeyPatc
     assert {name: getattr(settings, name) for name in WOMPI_KEYS} == WOMPI_KEYS
 
 
+@pytest.mark.parametrize("environment", ["test", "prod"])
+def test_wompi_starts_with_the_three_keys_of_one_environment(
+    monkeypatch: pytest.MonkeyPatch, environment: str
+) -> None:
+    """Happy path: the three keys of Sandbox, or the three of Production."""
+    _set_required(monkeypatch)
+    _set_wompi_keys(
+        monkeypatch,
+        **{name: value.replace("test", environment) for name, value in WOMPI_KEYS.items()},
+    )
+    monkeypatch.setenv("PAYMENT_GATEWAY", "wompi")
+
+    assert Settings(_env_file=None).payment_gateway == "wompi"
+
+
+def test_the_fake_gateway_needs_no_wompi_key(monkeypatch: pytest.MonkeyPatch) -> None:
+    """Edge case (B1): an environment that has not changed its gateway starts without the keys,
+    as develop does after the merge."""
+    _set_required(monkeypatch)
+    _clear(monkeypatch, ("payment_gateway", *WOMPI_KEYS))
+
+    assert Settings(_env_file=None).payment_gateway == "fake"
+
+
+@pytest.mark.parametrize(
+    ("changes", "named"),
+    [
+        ({"wompi_public_key": ""}, {"WOMPI_PUBLIC_KEY"}),
+        ({"wompi_integrity_secret": ""}, {"WOMPI_INTEGRITY_SECRET"}),
+        ({"wompi_events_secret": ""}, {"WOMPI_EVENTS_SECRET"}),
+        ({"wompi_public_key": "prv_test_sentinel"}, {"WOMPI_PUBLIC_KEY"}),
+        ({"wompi_events_secret": "prod_events_sentinel"}, {"WOMPI_EVENTS_SECRET"}),
+        (
+            {
+                "wompi_integrity_secret": "test_events_sentinel",
+                "wompi_events_secret": "test_integrity_sentinel",
+            },
+            {"WOMPI_INTEGRITY_SECRET", "WOMPI_EVENTS_SECRET"},
+        ),
+    ],
+    ids=[
+        "no-public-key",
+        "no-integrity-secret",
+        "no-events-secret",
+        "private-key-instead-of-public",
+        "secret-of-another-environment",
+        "secrets-swapped",
+    ],
+)
+def test_wompi_does_not_start_with_a_wrong_key(
+    monkeypatch: pytest.MonkeyPatch, changes: dict[str, str], named: set[str]
+) -> None:
+    """Unhappy path: one error that names the wrong variables, only them, and no value."""
+    _set_required(monkeypatch)
+    _set_wompi_keys(monkeypatch, **changes)
+    monkeypatch.setenv("PAYMENT_GATEWAY", "wompi")
+
+    with pytest.raises(ValidationError) as exc_info:
+        Settings(_env_file=None)
+
+    [error] = exc_info.value.errors()
+    assert (error["type"], error["loc"]) == ("value_error", ())
+    assert {name.upper() for name in WOMPI_KEYS if name.upper() in error["msg"]} == named
+    assert "sentinel" not in str(exc_info.value)
+
+
+def test_wompi_does_not_start_without_any_key(monkeypatch: pytest.MonkeyPatch) -> None:
+    """Unhappy path: only the gateway was changed; the error names the three variables."""
+    _set_required(monkeypatch)
+    _clear(monkeypatch, tuple(WOMPI_KEYS))
+    monkeypatch.setenv("PAYMENT_GATEWAY", "wompi")
+
+    with pytest.raises(ValidationError) as exc_info:
+        Settings(_env_file=None)
+
+    assert all(name.upper() in str(exc_info.value) for name in WOMPI_KEYS)
+
+
 def test_mail_sender_defaults_to_mail_username(monkeypatch: pytest.MonkeyPatch) -> None:
     """Edge case: with no mail_from, the sender is the SMTP account."""
     _set_required(monkeypatch)
diff --git a/tests/test_wompi_routes.py b/tests/test_wompi_routes.py
new file mode 100644
index 0000000..63863c5
--- /dev/null
+++ b/tests/test_wompi_routes.py
@@ -0,0 +1,206 @@
+"""Integration tests of the two payment routes with Wompi as the gateway (BE-27, ADR-0035).
+
+The settings name Wompi, with the suite's invented keys, and the test signs each event as Wompi
+does (make_wompi_event); there is no network. What the routes do with a payment is the same with
+any gateway and is tested with the fake one (test_payment_start_route, test_payment_webhook_route).
+The clock is fixed at 15 Dec 2026, noon in Bogotá.
+"""
+
+from datetime import UTC, date, datetime
+from decimal import Decimal
+from urllib.parse import parse_qsl, urlsplit
+
+import pytest
+from sqlalchemy import select
+
+from app.adapters.fake_payment_gateway import FakePaymentGateway
+from app.adapters.wompi_payment_gateway import WompiPaymentGateway
+from app.api.dependencies import get_payment_gateway
+from app.core.config import Settings, get_settings
+from app.main import app
+from app.models.audit import AuditAction, AuditLog
+from app.models.payment import PaymentAttempt, PaymentStatus
+from app.services import availability_rules
+from app.services.payment_gateway import PaymentEvent
+
+NOW = datetime(2026, 12, 15, 17, 0, tzinfo=UTC)  # noon in Bogotá
+DAY = date(2027, 1, 20)
+
+
+def _wompi_settings() -> Settings:
+    """The suite's settings with Wompi as the gateway (ADR-0013, form b)."""
+    return get_settings().model_copy(update={"payment_gateway": "wompi"})
+
+
+@pytest.fixture(autouse=True)
+def now_is_december_15_noon_in_bogota(monkeypatch: pytest.MonkeyPatch) -> None:
+    """Fixes the rules' clock, the one the reservation and payment services read."""
+    monkeypatch.setattr(availability_rules, "utc_now", lambda: NOW)
+
+
+@pytest.fixture
+def wompi_client(client):
+    """The suite's client, over an app whose settings name Wompi; client clears the override."""
+    app.dependency_overrides[get_settings] = _wompi_settings
+    return client
+
+
+@pytest.fixture
+async def paying(wompi_client, persist_package, persist_user, make_auth_headers):
+    """A tourist books a package and starts paying it: their headers, the reservation's id and
+    the answer of the start."""
+    headers = make_auth_headers(await persist_user())
+    package = await persist_package()
+    booked = await wompi_client.post(
+        "/reservas/",
+        json={"service_id": package.id, "reservation_date": DAY.isoformat()},
+        headers=headers,
+    )
+    reservation_id = booked.json()["id"]
+    started = await wompi_client.post(f"/reservas/{reservation_id}/pagos", headers=headers)
+    return headers, reservation_id, started
+
+
+async def _reservation_status(client, headers) -> str:
+    """The status the tourist sees of their only reservation."""
+    [row] = (await client.get("/reservas/mias", headers=headers)).json()
+    status: str = row["status"]
+    return status
+
+
+async def _attempt_status(db_session) -> PaymentStatus:
+    """The stored status of the only attempt."""
+    [attempt] = (await db_session.execute(select(PaymentAttempt))).scalars().all()
+    status: PaymentStatus = attempt.status
+    return status
+
+
+async def _audit_updates(db_session) -> list[tuple[str, str]]:
+    """The UPDATE audit rows, as (entity, author), in order."""
+    rows = await db_session.execute(
+        select(AuditLog).where(AuditLog.action == AuditAction.UPDATE).order_by(AuditLog.id)
+    )
+    return [(log.entity_name, log.performed_by) for log in rows.scalars()]
+
+
+def test_the_settings_choose_the_fake_gateway() -> None:
+    """Happy path: fake, the suite's value, with the secret of the fake's events."""
+    settings = get_settings()
+
+    gateway = get_payment_gateway(settings)
+
+    assert isinstance(gateway, FakePaymentGateway)
+    assert gateway.events_secret == settings.payment_events_secret
+
+
+def test_the_settings_choose_wompi_with_its_own_keys() -> None:
+    """Happy path: wompi, each key in its place; none is the fake's secret."""
+    settings = _wompi_settings()
+
+    gateway = get_payment_gateway(settings)
+
+    assert isinstance(gateway, WompiPaymentGateway)
+    assert (gateway.public_key, gateway.integrity_secret, gateway.events_secret) == (
+        settings.wompi_public_key,
+        settings.wompi_integrity_secret,
+        settings.wompi_events_secret,
+    )
+
+
+async def test_starting_a_payment_gives_wompis_page_and_again_the_same(wompi_client, paying):
+    """Happy path: 201 with Wompi's page for the attempt; the open one is given back, 200, with
+    the same address, though the database wrote its deadline."""
+    headers, reservation_id, started = paying
+
+    again = await wompi_client.post(f"/reservas/{reservation_id}/pagos", headers=headers)
+
+    assert (started.status_code, again.status_code) == (201, 200)
+    assert again.json() == started.json()
+    page = urlsplit(started.json()["checkout_url"])
+    assert (page.scheme, page.netloc, page.path) == ("https", "checkout.wompi.co", "/p/")
+    carried = dict(parse_qsl(page.query))
+    assert carried["reference"] == started.json()["reference"]
+    assert carried["amount-in-cents"] == "5000000"
+    assert carried["expiration-time"] == "2026-12-15T17:30:00.000Z"
+
+
+async def test_an_approved_event_confirms_the_reservation(
+    wompi_client, db_session, paying, make_wompi_event
+):
+    """Happy path: Wompi notifies the approval; the tourist sees the reservation paid."""
+    headers, _, started = paying
+    event = make_wompi_event(
+        get_settings().wompi_events_secret, reference=started.json()["reference"]
+    )
+
+    response = await wompi_client.post("/pagos/eventos", json=event)
+
+    assert response.status_code == 200
+    assert set(response.json()) == {"success", "message"}
+    assert response.json()["success"] is True
+    assert await _reservation_status(wompi_client, headers) == "confirmed"
+    assert await _attempt_status(db_session) is PaymentStatus.approved
+    assert await _audit_updates(db_session) == [
+        ("Reservation", "system"),
+        ("PaymentAttempt", "system"),
+    ]
+
+
+async def test_a_declined_event_leaves_the_reservation_pending(
+    wompi_client, db_session, paying, make_wompi_event
+):
+    """Edge case: the attempt says it was declined, and the reservation waits for another."""
+    headers, _, started = paying
+    event = make_wompi_event(
+        get_settings().wompi_events_secret,
+        reference=started.json()["reference"],
+        status="DECLINED",
+    )
+
+    response = await wompi_client.post("/pagos/eventos", json=event)
+
+    assert response.status_code == 200
+    assert await _reservation_status(wompi_client, headers) == "pending"
+    assert await _attempt_status(db_session) is PaymentStatus.declined
+
+
+async def test_a_signed_event_of_another_kind_answers_200_and_changes_nothing(
+    wompi_client, db_session, paying, make_wompi_event
+):
+    """Edge case (B4): it is not about a payment; a 200, so that Wompi does not send it again."""
+    headers, _, _ = paying
+    event = make_wompi_event(get_settings().wompi_events_secret, kind="nequi_token.updated")
+
+    response = await wompi_client.post("/pagos/eventos", json=event)
+
+    assert response.status_code == 200
+    assert response.json()["success"] is True
+    assert await _reservation_status(wompi_client, headers) == "pending"
+    assert await _attempt_status(db_session) is PaymentStatus.pending
+    assert await _audit_updates(db_session) == []
+
+
+@pytest.mark.parametrize("forger", ["another-secret", "the-fake-gateway"])
+async def test_an_event_wompi_did_not_sign_answers_400_and_changes_nothing(
+    wompi_client, db_session, paying, make_wompi_event, forger
+):
+    """Unhappy path: signed with another secret, or by the fake gateway with its real secret,
+    which confirms nothing where the gateway is Wompi."""
+    headers, _, started = paying
+    reference = started.json()["reference"]
+    if forger == "another-secret":
+        response = await wompi_client.post(
+            "/pagos/eventos", json=make_wompi_event("another-secret", reference=reference)
+        )
+    else:
+        fake = FakePaymentGateway(get_settings().payment_events_secret)
+        notice_headers, body = fake.notice(
+            PaymentEvent(reference, "fake-1", PaymentStatus.approved, Decimal("50000.00"), "CARD")
+        )
+        response = await wompi_client.post("/pagos/eventos", content=body, headers=notice_headers)
+
+    assert response.status_code == 400
+    assert set(response.json()) == {"detail"}
+    assert await _reservation_status(wompi_client, headers) == "pending"
+    assert await _attempt_status(db_session) is PaymentStatus.pending
+    assert await _audit_updates(db_session) == []
````

### Anexo F — fase F (los README y dos docstrings)

````diff
diff --git a/README.es.md b/README.es.md
index a3d3c24..6c6b8a6 100644
--- a/README.es.md
+++ b/README.es.md
@@ -12,7 +12,7 @@ Versión menor según [Semantic Versioning](https://semver.org/), prepublicada e
 
 * **`POST /usuarios/reenviar-verificacion`** (pública): un turista que no ha verificado su correo pide otro enlace. Responde siempre 200 con el mismo cuerpo, salga o no un correo, y entre dos enlaces pasan al menos 60 segundos (ADR-0023).
 * **Primer superadmin por comando de operador:** `python -m app.cli.bootstrap_superadmin`, una vez por entorno. No es una ruta HTTP ni corre al arrancar (ADR-0015).
-* **Configuración validada al arrancar:** una clase `Settings` lee todas las variables de entorno. Seis son obligatorias (`DATABASE_URL`, `JWT_SECRET_KEY`, `MAIL_USERNAME`, `MAIL_PASSWORD`, `AZURE_STORAGE_CONNECTION_STRING`, `PAYMENT_EVENTS_SECRET`); si falta una, la aplicación no arranca (ADR-0013).
+* **Configuración validada al arrancar:** una clase `Settings` lee todas las variables de entorno. Seis son obligatorias (`DATABASE_URL`, `JWT_SECRET_KEY`, `MAIL_USERNAME`, `MAIL_PASSWORD`, `AZURE_STORAGE_CONNECTION_STRING`, `PAYMENT_EVENTS_SECRET`); si falta una, la aplicación no arranca (ADR-0013). Con `PAYMENT_GATEWAY=wompi`, también lo son las tres llaves de Wompi (ADR-0035).
 * **Toda ruta de los enrutadores declara su schema de respuesta** en el OpenAPI. Los servicios devuelven datos del dominio y los enrutadores arman la respuesta (ADR-0024).
 
 **Contratos que cambiaron**
@@ -66,6 +66,7 @@ La arquitectura impone estrictamente la **Separación de Responsabilidades (SoC)
  ┣ 📂 .azure-pipelines/  # Definición de flujos CI/CD (Pipeline as Code)
  ┣ 📂 alembic/           # Scripts y control de versiones de la base de datos
  ┣ 📂 app/               # Código fuente principal de la aplicación
+ ┃ ┣ 📂 adapters/        # Pasarelas de pago detrás del puerto de los servicios: la falsa y Wompi
  ┃ ┣ 📂 api/             # Enrutadores (Slim Controllers) e Inyección de Dependencias
  ┃ ┣ 📂 cli/             # Comandos que ejecuta un operador o un planificador (segundo adaptador junto al HTTP)
  ┃ ┣ 📂 core/            # Configuraciones globales, seguridad (JWT), clientes de almacenamiento y correos
@@ -149,6 +150,23 @@ SELECT count(*) FROM reservations WHERE status = 'pending' AND expires_at <= now
 
 El job de `develop` se creó con estos bloques el 16 dic 2026; el 17 dic sus corridas terminaban en `Succeeded` cada 10 minutos, y venció una reserva dejada sin pagar en `develop`, con su fila de auditoría de autor `system`. Los jobs de `staging` y `main` no se han creado. Un cron con horas fijas se lee en UTC. Los registros están apagados, así que una corrida fallida no deja salida: para ver el error se corre el comando a mano (`docker run --rm -e DATABASE_URL=... <imagen> expire-reservations` o, en local, `python -m app.cli.expire_reservations`). Si el job se detiene, ninguna respuesta de la API es falsa: todo lector decide por la hora (ADR-0028), y la siguiente creación marca lo que haya vencido.
 
+### Pagos: usar Wompi en un entorno
+
+`PAYMENT_GATEWAY` nombra la pasarela de cada entorno (ADR-0034, ADR-0035): `fake`, el valor por defecto, no cobra ni llama a nadie; `wompi` lleva al turista al Web Checkout de Wompi. Para usar Wompi, con su panel en el modo que corresponda (Sandbox para pruebas):
+
+1. Poner cuatro variables en ese entorno, con las llaves de "Desarrollo > Programadores". Son secretas, salvo la pública, y nunca van al repositorio. La llave privada no se usa.
+
+| Variable | Valor | Prefijo en Sandbox |
+| --- | --- | --- |
+| `PAYMENT_GATEWAY` | `wompi` | |
+| `WOMPI_PUBLIC_KEY` | Llave pública | `pub_test_` |
+| `WOMPI_INTEGRITY_SECRET` | Secreto de integridad: firma la página de pago | `test_integrity_` |
+| `WOMPI_EVENTS_SECRET` | Secreto de eventos: firma los avisos | `test_events_` |
+
+2. En el mismo panel, poner como URL de eventos `<URL base de la API>/pagos/eventos`. Wompi guarda una URL para Sandbox y otra para Producción, así que Sandbox avisa a un solo entorno a la vez.
+
+Si una llave falta, está en el lugar de otra o es de un modo distinto al de las otras dos, la aplicación no arranca y el error nombra la variable, nunca su valor. `PAYMENT_EVENTS_SECRET` sigue siendo obligatoria: firma los avisos de la pasarela falsa, y los de Wompi nunca se comprueban con ella.
+
 ---
 
 ## Stack Tecnológico
@@ -220,6 +238,7 @@ docker-compose exec web alembic upgrade head
 * **`POST /usuarios/reenviar-verificacion`**: Pide un nuevo enlace de verificación; responde siempre 200 con el mismo cuerpo.
 * **`GET /servicios/`**: Catálogo público (omite automáticamente los servicios borrados lógicamente mediante filtros del ORM).
 * **`GET /servicios/{id}/disponibilidad?date_from=2027-01-01&date_to=2027-01-31`**: Los días del rango en que se puede reservar un paquete, como una lista de fechas. Los días anteriores a su antelación o a más de 365 días se omiten, no se rechazan; un paquete inactivo, o sin ningún día libre, responde `[]`; uno en la papelera, 404; un rango que termina antes de empezar, 422. Solo lee (ADR-0031).
+* **`POST /pagos/eventos`**: El webhook: aquí la pasarela de pagos avisa del resultado de un pago; nunca lo llama el cliente. Sin token: la pasarela firma cada aviso. Todo aviso firmado responde 200, también el repetido, el de un pago que nadie empezó y el que no trata de un pago; uno sin firma válida, o que no se puede leer, responde 400 y no cambia nada (ADR-0034, ADR-0035).
 
 **Ejemplo de Payload (`/usuarios/registro`):**
 
@@ -286,6 +305,22 @@ docker-compose exec web alembic upgrade head
 
 La respuesta (201) es la reserva `pending`, con la `cedula` del turista, el precio y el tamaño del grupo del paquete congelados y `expires_at`, el instante (UTC) en que vence su plazo para pagar; la duración del plazo es el ajuste `RESERVATION_PAYMENT_MINUTES`. La fecha debe cumplir la antelación del paquete (1 día) y estar como mucho a 365 días, en hora de Colombia (400). Un paquete en la papelera responde 404, igual que uno que no existe. El paquete debe estar activo y ofrecer la fecha; un turista tiene una sola reserva sin pagar a la vez; quien dejó vencer `UNPAID_RESERVATIONS_LIMIT` reservas sin pagar en las últimas `UNPAID_RESERVATIONS_WINDOW_HOURS` horas espera; una fecha que ocupa otra reserva viva está tomada (todos 409, ADR-0029). `PUT /servicios/{id}` responde además `reservations_left_outside`: las reservas vivas, de hoy en adelante, en fechas que el paquete ya no ofrece (ADR-0028).
 
+* **`POST /reservas/{reservation_id}/pagos`**: Empieza a pagar una reserva `pending` propia de quien llama (Solo Turistas). Sin cuerpo. Responde 201 con un intento nuevo, o 200 con el mismo cuerpo si hay uno que espera su resultado: los dos se tratan igual.
+
+**Ejemplo de Respuesta (`/reservas/{reservation_id}/pagos`):**
+
+```json
+{
+  "reference": "0f8fad5bd9cb469fa16570867728950e",
+  "status": "pending",
+  "amount": "85000.00",
+  "expires_at": "2026-12-21T15:30:00Z",
+  "checkout_url": "https://checkout.wompi.co/p/?public-key=..."
+}
+```
+
+El cliente lleva al turista a `checkout_url` tal como viene: sus datos van firmados. `expires_at` es el instante (UTC) en que vence el plazo para pagar la reserva. El resultado no vuelve en esta respuesta ni cuando el turista regresa: llega al webhook, y lo muestra `GET /reservas/mias`. Después de un pago rechazado, llamar otra vez empieza otro intento mientras la reserva siga viva. Una reserva pagada, cancelada o vencida, o cuyo paquete ya no ofrece su fecha, responde 409; una que no existe o es de otro turista, 404 (ADR-0034).
+
 * **`GET /reservas/mias?group=upcoming&limit=20&offset=0`**: Las reservas de quien llama, por grupo (Solo Turistas): `upcoming` (el valor por defecto) y `past` son las vivas según su día en Colombia; `cancelled` y `expired`, las que no ocurrieron.
 * **`GET /reservas/?status=live&date_from=2027-01-01&date_to=2027-01-31`**: Las reservas de la plataforma, de la más nueva a la más antigua, con cinco filtros opcionales que se combinan: `cedula`, `service_id`, `status` (`pending`, `confirmed`, `cancelled`, `expired` o `live`), el día del servicio (`date_from`, `date_to`) y el día de creación (`created_from`, `created_to`) (Solo Admins/Superadmins). Un filtro que no se usa no se envía: vacío responde 422, y `cedula` vacía, `[]`.
 * **`GET /reservas/por-estado?created_from=2026-12-01&created_to=2026-12-31`**: Cuántas reservas hay en cada estado; sin período, todas (Solo Admins/Superadmins).
diff --git a/README.md b/README.md
index ca93330..a95d061 100644
--- a/README.md
+++ b/README.md
@@ -12,7 +12,7 @@ Minor version under [Semantic Versioning](https://semver.org/), pre-released to
 
 * **`POST /usuarios/reenviar-verificacion`** (public): a tourist who has not verified their email asks for a new link. It always answers 200 with the same body, whether or not an email is sent, and waits at least 60 seconds between two links (ADR-0023).
 * **First superadmin by operator command:** `python -m app.cli.bootstrap_superadmin`, run once per environment. It is not an HTTP route and does not run at start-up (ADR-0015).
-* **Configuration validated at start-up:** one `Settings` class reads every environment variable. Six are required (`DATABASE_URL`, `JWT_SECRET_KEY`, `MAIL_USERNAME`, `MAIL_PASSWORD`, `AZURE_STORAGE_CONNECTION_STRING`, `PAYMENT_EVENTS_SECRET`); if one is missing the app does not start (ADR-0013).
+* **Configuration validated at start-up:** one `Settings` class reads every environment variable. Six are required (`DATABASE_URL`, `JWT_SECRET_KEY`, `MAIL_USERNAME`, `MAIL_PASSWORD`, `AZURE_STORAGE_CONNECTION_STRING`, `PAYMENT_EVENTS_SECRET`); if one is missing the app does not start (ADR-0013). With `PAYMENT_GATEWAY=wompi`, Wompi's three keys are required too (ADR-0035).
 * **Every route of the routers declares its response schema** in the OpenAPI. Services return domain data and routers build the answer (ADR-0024).
 
 **Changed contracts**
@@ -66,6 +66,7 @@ The architecture strictly enforces the **Separation of Concerns (SoC)** through
  ┣ 📂 .azure-pipelines/  # CI/CD flow definition (Pipeline as Code)
  ┣ 📂 alembic/           # Database version control and scripts
  ┣ 📂 app/               # Main application source code
+ ┃ ┣ 📂 adapters/        # Payment gateways behind the port of the services: the fake one and Wompi
  ┃ ┣ 📂 api/             # Routers (Slim Controllers) and Dependency Injection
  ┃ ┣ 📂 cli/             # Commands run by an operator or a scheduler (a second adapter next to HTTP)
  ┃ ┣ 📂 core/            # Global configs, security (JWT), storage clients, and emails
@@ -149,6 +150,23 @@ SELECT count(*) FROM reservations WHERE status = 'pending' AND expires_at <= now
 
 The `develop` job was created with these blocks on 16 Dec 2026; on 17 Dec its runs ended in `Succeeded` every 10 minutes, and it expired a reservation left unpaid in `develop`, with its audit row by `system`. The jobs of `staging` and `main` have not been created. A cron with fixed hours is read in UTC. The logs are off, so a failed run leaves no output: run the command by hand to see its error (`docker run --rm -e DATABASE_URL=... <image> expire-reservations`, or locally `python -m app.cli.expire_reservations`). If the job stops, no answer of the API is wrong: every reader decides by the clock (ADR-0028), and the next booking marks what is overdue.
 
+### Payments: use Wompi in an environment
+
+`PAYMENT_GATEWAY` names the gateway of each environment (ADR-0034, ADR-0035): `fake`, the default, charges nothing and calls nobody; `wompi` takes the tourist to Wompi's Web Checkout. To use Wompi, with its panel in the mode that matches (Sandbox for tests):
+
+1. Set four variables in that environment, with the keys of "Desarrollo > Programadores". They are secrets, except the public key, and never go in the repository. The private key is not used.
+
+| Variable | Value | Prefix in Sandbox |
+| --- | --- | --- |
+| `PAYMENT_GATEWAY` | `wompi` | |
+| `WOMPI_PUBLIC_KEY` | Public key | `pub_test_` |
+| `WOMPI_INTEGRITY_SECRET` | Integrity secret: signs the payment page | `test_integrity_` |
+| `WOMPI_EVENTS_SECRET` | Events secret: signs the notices | `test_events_` |
+
+2. In the same panel, set the events URL to `<API Base URL>/pagos/eventos`. Wompi keeps one URL for Sandbox and one for Production, so Sandbox notifies a single environment at a time.
+
+If a key is missing, is in the place of another or belongs to another mode than the other two, the app does not start and the error names the variable, never its value. `PAYMENT_EVENTS_SECRET` is still required: it signs the notices of the fake gateway, and Wompi's are never checked with it.
+
 ---
 
 ##  Tech Stack
@@ -223,6 +241,7 @@ Run `git config blame.ignoreRevsFile .git-blame-ignore-revs` once per clone, so
 * **`POST /usuarios/reenviar-verificacion`**: Asks for a new verification link; always answers 200 with the same body.
 * **`GET /servicios/`**: Public catalog (automatically omits soft-deleted services via ORM filters).
 * **`GET /servicios/{id}/disponibilidad?date_from=2027-01-01&date_to=2027-01-31`**: The days of the range a package can be booked on, as a list of dates. Days before its lead time or more than 365 days ahead are left out, not refused; an inactive package, or one with no free day, answers `[]`; a package in the recycle bin answers 404; a range that ends before it starts, 422. It only reads (ADR-0031).
+* **`POST /pagos/eventos`**: The webhook: the payment gateway notifies here the result of a payment, never the client. No token: the gateway signs each notice. Every signed notice answers 200, also a repeated one, one of a payment nobody started and one that is not about a payment; one without a valid signature, or that cannot be read, answers 400 and changes nothing (ADR-0034, ADR-0035).
 
 **Payload Example (`/usuarios/registro`):**
 
@@ -289,6 +308,22 @@ Run `git config blame.ignoreRevsFile .git-blame-ignore-revs` once per clone, so
 
 The answer (201) is the `pending` reservation, with the tourist's `cedula`, the package's price and party size frozen, and `expires_at`, the instant (UTC) its payment window ends; the window's length is the `RESERVATION_PAYMENT_MINUTES` setting. The date must be past the package's lead time (1 day) and at most 365 days ahead, in Colombian time (400). A package in the recycle bin answers 404, as one that does not exist. The package must be active and offer the date; a tourist holds one unpaid reservation at a time; one who let `UNPAID_RESERVATIONS_LIMIT` reservations expire unpaid within `UNPAID_RESERVATIONS_WINDOW_HOURS` hours waits; a date held by another live reservation is taken (all 409, ADR-0029). `PUT /servicios/{id}` also answers `reservations_left_outside`: the live reservations, from today on, on dates the package no longer offers (ADR-0028).
 
+* **`POST /reservas/{reservation_id}/pagos`**: Starts paying one of the caller's own `pending` reservations (Tourists Only). No body. It answers 201 with a new attempt, or 200 with the same body if one still waits for its result: treat both alike.
+
+**Answer Example (`/reservas/{reservation_id}/pagos`):**
+
+```json
+{
+  "reference": "0f8fad5bd9cb469fa16570867728950e",
+  "status": "pending",
+  "amount": "85000.00",
+  "expires_at": "2026-12-21T15:30:00Z",
+  "checkout_url": "https://checkout.wompi.co/p/?public-key=..."
+}
+```
+
+The client takes the tourist to `checkout_url` as it is: its data is signed. `expires_at` is the instant (UTC) the reservation's payment window ends. The result does not come back in this answer nor when the tourist returns: it reaches the webhook, and `GET /reservas/mias` shows it. After a declined payment, calling again starts another attempt while the reservation is alive. A reservation that is paid, cancelled or expired, or whose package no longer offers its date, answers 409; one that does not exist or is another tourist's, 404 (ADR-0034).
+
 * **`GET /reservas/mias?group=upcoming&limit=20&offset=0`**: The caller's own reservations, by group (Tourists Only): `upcoming` (the default) and `past` are the live ones by their day in Colombia; `cancelled` and `expired` the ones that did not happen.
 * **`GET /reservas/?status=live&date_from=2027-01-01&date_to=2027-01-31`**: The platform's reservations, newest first, with five optional filters that combine: `cedula`, `service_id`, `status` (`pending`, `confirmed`, `cancelled`, `expired` or `live`), the day of the service (`date_from`, `date_to`) and the day of creation (`created_from`, `created_to`) (Admins/Superadmins Only). A filter not in use is not sent: an empty one answers 422, and an empty `cedula`, `[]`.
 * **`GET /reservas/por-estado?created_from=2026-12-01&created_to=2026-12-31`**: How many reservations have each status; without a period, all of them (Admins/Superadmins Only).
diff --git a/app/adapters/fake_payment_gateway.py b/app/adapters/fake_payment_gateway.py
index 2f71e3b..8b1eae9 100644
--- a/app/adapters/fake_payment_gateway.py
+++ b/app/adapters/fake_payment_gateway.py
@@ -1,10 +1,10 @@
 """The fake payment gateway: local and without network, for the suite and for development.
 
-It stands in for Wompi until backlog BE-27 (ADR-0034). It charges nothing: whoever simulates a
-payment decides its result, and ``notice`` builds the event the gateway would send about it,
-signed as ``interpret_event`` checks. The event has the shape of Wompi's transaction.updated;
-its signature is simpler than Wompi's: an HMAC-SHA256 of the whole body with the events
-secret, in the X-Event-Checksum header.
+It stands in for Wompi where PAYMENT_GATEWAY is fake (ADR-0034). It charges nothing: whoever
+simulates a payment decides its result, and ``notice`` builds the event the gateway would send
+about it, signed as ``interpret_event`` checks. The event has the shape of Wompi's
+transaction.updated; its signature is simpler than Wompi's: an HMAC-SHA256 of the whole body with
+the events secret, in the X-Event-Checksum header.
 """
 
 import hashlib
diff --git a/app/api/routers/payment.py b/app/api/routers/payment.py
index 55d8f37..0735558 100644
--- a/app/api/routers/payment.py
+++ b/app/api/routers/payment.py
@@ -19,11 +19,12 @@ async def receive_payment_event(
 ) -> MessageResponse:
     """Public endpoint: the payment gateway notifies the result of an attempt (webhook).
 
-    No token: the gateway signs each event, and its adapter checks the signature over the body
+    No token: the gateway signs each event, and its adapter checks the signature on the body
     exactly as it arrived, so the route reads the raw body and not a schema. Every event the
-    gateway signed answers 200, also one it sends again, one of an attempt nobody started and
-    one that has not ended, because the gateway sends again whatever does not get a 200
-    (ADR-0034). One it did not sign, or that cannot be read, answers 400 and changes nothing.
+    gateway signed answers 200, also one it sends again, one of an attempt nobody started, one
+    that has not ended and one that is not about a payment, because the gateway sends again
+    whatever does not get a 200 (ADR-0034, ADR-0035). One it did not sign, or that cannot be
+    read, answers 400 and changes nothing.
 
     Args:
         request (Request): The gateway's request; its headers and its body.
````

## Enmiendas aprobadas

> Esta sección la escribe la sesión Mentor, al final del plan tal como lo entregó el planificador: las 2557 líneas
> de arriba no se han tocado (commit `92bb3aa`). **E1 no aprueba el plan:** recoge lo que David decidió sobre las once
> propuestas y sobre dos residuales. El planificador enmienda en sitio lo que E1 mueve y vuelve a medir (regla del
> retoque, README de sesiones); la aprobación va después, en su propia enmienda. E1 rige sobre el cuerpo del plan y
> sobre la adenda de la verificación donde difieran.

### E1 — Decisiones de David sobre P1 a P11, R3 y R5: la lista firmada, exactamente tres campos (21 dic 2026, 09:37 y 09:43)

Sus frases literales, con su hora, están en `docs/bitacora/2026-12-21.md`. Lo que va entre corchetes es de la sesión
Mentor, no de David.

1. **P2 — la lista de campos firmados tiene que ser exactamente los tres (09:37).** En sus palabras: "vamos con
   "exactamente los 3"". Un `transaction.updated` es de un pago solo si su `signature.properties` nombra
   `transaction.id`, `transaction.status` y `transaction.amount_in_cents`, cada uno una vez, y ningún otro campo; con
   cualquier otra lista, 400. El plan exigía que la lista los contuviera y admitía otros
   (`_DECIDES_THE_PAYMENT.issubset(...)`).
   - **Por qué** [hallazgo de la sesión Mentor, leído en el Anexo C y sin ejecutar; David decidió sobre él]: Wompi
     firma los valores uno tras otro, sin separador. Con campos de más admitidos, quien tuviera un aviso real,
     firmado y aprobado, podría pasar el último carácter del id de la transacción a un campo añadido y nombrarlo en la
     lista entre el id y el estado: la cadena firmada es la misma y el id es otro. El índice único de
     `gateway_transaction_id` ya no lo detendría, y es una de las tres cotas que el punto 7 de ADR-0035 da al límite
     que David aceptó (B3). Con la lista exacta, esa cota vuelve a valer.
   - **Lo que no cambia:** el orden de la lista se sigue leyendo de cada aviso, y la firma se arma en ese orden; la
     comparación, el tope de campos de la lista para los avisos que no son de un pago, el 200 del aviso de otro tipo
     y todo lo demás de P2.
   - **Lo que David sabe que acepta:** si Wompi firmara un cuarto campo, o dejara de firmar uno de los tres, sus
     avisos de pago serían 400 hasta cambiar el adaptador; su ronda 2 enseña la lista real antes del PR.
   - [Lo que esto mueve, al menos: `app/adapters/wompi_payment_gateway.py` (la comprobación, su constante y su
     docstring); `tests/test_wompi_payment_gateway.py` (`test_what_is_signed_is_read_from_each_event` afirma hoy que
     una lista de cuatro campos se acepta; y falta un caso con el id partido entre dos campos, que con el código de
     hoy pasaría la firma); ADR-0035, puntos 5 y 7, su consecuencia "Si Wompi dejara de firmar…" y su alternativa 4;
     el punto 4 del resumen, P2, las cuentas de tests de P8 y de las fases C y E, las de "Qué medí y qué no" y de la
     Verificación final si cambian; el texto del diagnóstico del paso 2.6 si cambia; y el residual R1. En el punto 7
     del ADR, di qué queda del límite con la lista exacta: la referencia, el medio de pago y la moneda, sin firmar,
     y las cifras que pueden pasar del `timestamp` al monto; y di, razonado, si reordenar los tres campos puede dar
     la misma cadena con otros valores.]
2. **P1 y P3 a P11 — como las recomienda el plan (09:37).** En sus palabras: "doy el visto bueno para las otras 10
   desiciones del plan."
3. **R5 — se queda así (09:37).** `PAYMENT_EVENTS_SECRET` sigue obligatoria en todos los entornos y no se hace nada
   con ella por ahora. En sus palabras: "se indica que se usa solo para el adaptador falso, y que su item be 88
   quedo en trabajo futuro". [Lectura de la sesión Mentor, por confirmar con él: el plan ya lo indica en
   `app/core/config.py`, en `.env.example`, en los dos README y en el punto 3 de ADR-0035, y no hay que cambiar
   ningún Anexo; el destino del residual es una nota en la fila BE-88 del backlog, que escribe la sesión.]
4. **R3 — fila nueva, de severidad Alta, en `B-FUTURO` (09:43).** En sus palabras: "sobre R3, entonces fila nueva,
   severidad alta confirmada y va a B-FUTURO". Es la fila BE-90 del backlog. A las 09:37 lo veía como trabajo de
   verificación dentro de la fase. [Dicho por la sesión Mentor antes de que decidiera: dentro del ítem, ese trabajo
   es el paso 2.6, que ya está en el plan; estrenar un registro en la aplicación es lo que va a la fila. Este plan
   no cambia por R3.]

### E2 — Aprobación de David, con el orden de los tres campos sin exigir y un añadido a su ronda 2 (21 dic 2026, 10:11 y 10:15)

Sus frases literales, con su hora, están en `docs/bitacora/2026-12-21.md`. Lo que va entre corchetes es de la sesión
Mentor, no de David.

1. **Aprobado (10:15).** A la pregunta de la sesión Mentor, "¿Apruebas el plan de BE-27, con ese añadido en la ronda
   2?", David respondió: "si, Apruebas el plan de BE-27, con ese añadido en la ronda 2". Aprueba el plan tal como
   está en el commit `386ce0b` (el cuerpo que el planificador enmendó según E1), con E1 y con esta enmienda. **Con la
   aprobación queda aceptado ADR-0035,** que escribe la fase A: `<fecha>` es `21 dic 2026` en los dos archivos de su
   Anexo. La aprobación se da también en Claude Code, remitiendo a la cabecera y a E1 y E2.
2. **R7 — el orden de los tres campos no se exige; el límite queda declarado (10:11).** En sus palabras: "dejarlo
   declarado, es un mvp y necesio qu e funcione." El planificador y la sesión Mentor le recomendaron exigir también
   el orden id, estado, monto. El adaptador se queda como lo dicta el Anexo C: los tres campos, una vez cada uno, en
   el orden que traiga cada aviso. El límite es el del punto 7 de ADR-0035, tal como está en el Anexo A. **Ningún
   Anexo cambia.** Destino del residual: la fila BE-89 del backlog, precisada el 21 dic por la sesión.
   - [Una frase de E1 que deja de ser exacta: su punto 1 dice "Con la lista exacta, esa cota vuelve a valer". El
     planificador midió que no del todo (R7). Rige el punto 7 de ADR-0035.]
3. **Un añadido a la ronda 2, en el paso 2.3 (10:15).** Después de ver el `POST /pagos/eventos` con `200 OK` en el
   inspector de ngrok, David anota de ese aviso, sin copiar su cuerpo entero:
   - la lista `signature.properties` tal como llegó, en su orden;
   - la forma del `id` de la transacción: cuántos tramos separados por guiones tiene y cuántas cifras cada uno, no
     su valor;
   - y cuántas cifras tiene `timestamp`.

   Ningún resultado detiene: si la lista no fuera esos tres campos, la aplicación ya habría respondido 400 y la ronda
   estaría en el paso 2.6. [Lo sugirió el planificador al entregar la versión enmendada y lo propuso la sesión
   Mentor. Con R7 declarado, es el dato que dice si Wompi firma como su página describe y cuántas cifras del id
   podrían pasar al monto. Es un texto de los pasos de David: no mueve ningún Anexo ni ninguna cifra, y no vuelve al
   planificador.]
4. **Lo que no cambia:** los seis Anexos, las cifras, la Verificación final, los residuales y `progress.json`, como
   están en `386ce0b`.
5. **Contraste de la sesión Mentor, de lectura, con los Anexos aplicados** (`mentor.md` 2.3): el texto de E1,
   idéntico al de `b2bf84a`; los seis Anexos del plan enmendado, extraídos del archivo, aplican en orden con
   `git apply` sobre una copia `git archive` de `b2bf84a` fuera del repositorio; los Anexos B, D, E y F son byte a
   byte los de `92bb3aa`. Leídos: el resumen, las propuestas, las fases, los pasos de David, la Verificación final,
   los residuales, ADR-0035 y el adaptador. No leídos: los tests de los Anexos ni los README. **No corrida por la
   sesión:** la compuerta; las cifras son las que declara el planificador.

### E3 — Un paso más en la ronda 2, después de 2.5: pagar otra vez la referencia rechazada, con el túnel abierto (21 dic 2026, 12:36)

Sus frases literales, con su hora, están en `docs/bitacora/2026-12-21.md`. Lo que va entre corchetes es de la sesión
Mentor, no de David.

1. **De dónde sale.** En el paso 1.4 de la ronda 1, Wompi aceptó un pago aprobado sobre una referencia cuya
   transacción anterior se había rechazado. Lo que la aplicación hace con el aviso de ese segundo pago está leído en
   el código y sin ejecutar, y arreglarlo es `(backlog BE-91)`, el ítem siguiente a este por decisión de David
   (12:06). [En la ronda 1 no llega ningún aviso: no hay URL de eventos. La ronda 2 sí puede medirlo.]
2. **Aprobado (12:36).** La sesión Mentor le preguntó "si después de 2.5 va el paso de más (pagar otra vez la misma
   referencia rechazada, con el túnel abierto)". David respondió: "si, despues de 2.5 hagamos el paso "de mas"".
3. **El paso, 2.5b.** Va después del `201 Created` de 2.5 y antes de que pasen los 10 minutos de la reserva de T2:
   pasado el plazo, Wompi cierra la página (visto en 1.1). `%TEMP%\p1.txt` guarda todavía la respuesta del primer
   "Pagar" de 2.5, con la referencia que se rechazó. Abre esa página otra vez:

   ```cmd
   venv\Scripts\python.exe -c "%O%" "%TEMP%\p1.txt"
   ```

   Paga con la tarjeta que aprueba. Después:

   ```cmd
   Q "SELECT a.id, r.status, a.status, a.refund_due, a.payment_method FROM reservations r JOIN payment_attempts a ON a.reservation_id = r.id WHERE r.id = %R% ORDER BY a.id;"
   ```

   Esperado, **leído en el código y sin medir:** dos filas, la del intento rechazado, `pending | declined | f | CARD`
   detrás de su id, y la del intento nuevo de 2.5, `pending | pending | f |`; y en el inspector, un `POST
   /pagos/eventos` nuevo con `200 OK`. **Anota:** qué dice la página de Wompi, las dos filas, lo que muestra el
   inspector y, en "Transacciones" del panel, cuántas transacciones tiene esa referencia y en qué estado. **Ningún
   resultado detiene.** Si Wompi no deja pagar, anótalo: sería distinto de lo visto en 1.4.
4. **Para qué sirve.** Es la evidencia medida que abre la verificación de `(backlog BE-91)`. No cambia nada de
   BE-27: el adaptador no se toca por lo que salga.
5. **Lo que no cambia:** los seis Anexos, las cifras, la Verificación final, los residuales y `progress.json`. Es un
   texto de los pasos de David: no vuelve al planificador.
