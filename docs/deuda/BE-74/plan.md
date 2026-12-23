# PLAN — BE-74: Servir los términos y condiciones y guardar qué versión acepta cada turista al registrarse

> Fuente: `docs/deuda/BE-74/verificacion.md` (confirmada; **rigen sus dos adendas del 23 dic, y la segunda
> donde difieran**). Base: `cce75cf`, rama `item/be-74`, árbol limpio (desde `1609492`, la línea base, solo cambian archivos
> de `docs/`).
> **Estado: aprobado por David el 23 dic 2026 (10:30), con E1** (al final: el plan como está, rehecho con la segunda adenda; con él acepta ADR-0037). Qué fases están ejecutadas lo dice `progress.json`.
> **Medición ligera** (adendas, D y G); ninguna fase pide la completa. Ver "Qué medí y qué no".
> **Context7 no conectó** (`CONNECT_TIMEOUT`): ninguna línea sale de Context7 ni de una página web.

**Lo que cambió respecto al plan de las 09:53** (segunda adenda, F y G). Las siete fases, su orden, sus 22 archivos y los
Anexos B, D, E y G son los mismos.

- **F1, el texto:** quedan las cuatro reglas (C3; Anexo C, `app/core/terms.py`), con su huella nueva (Anexo C,
  `tests/test_terms.py`). El docstring del módulo y el ADR (Anexo A, "Consecuencias") dicen que es provisional, y el ADR, que
  describe cancelaciones que todavía no existen. Cambia el mensaje de commit de la fase C. Salen el riesgo 4 y la parte (b)
  de R3.
- **F2, la fecha:** el ADR gana la regla de mostrarla en hora de Colombia (Anexo A, punto 1). El código no cambia. Nota para
  BE-77 (R7) y paso 7 de tu ronda.
- **F3, la auditoría:** la fila `CREATE` del registro lleva la versión (C8; Anexo F, `app/services/user_service.py` y
  `tests/test_user_service.py`; Anexo A, punto 8 y alternativa 7). Cambia el mensaje de commit de la fase F.
- **F4, la excepción a AGENTS §5:** una frase en el ADR (Anexo A, punto 3), otra en el docstring de `tests/test_terms.py`
  (Anexo C) y otra en R1.
- **F5, el bloque para el cliente:** el texto nuevo y dos líneas más (C11).
- **G:** tu ronda comprueba con `netstat` que el puerto está libre y espera el texto nuevo (paso 5). Rehechos: el resumen,
  "Qué medí y qué no" y el número esperado del comando 1 de la "Verificación final" (79, era 78).

**Tests que cambian (D).** Ninguno se borra y ninguna aserción se debilita. De 1548 pasan a 1570 (+22).

- `tests/test_email_case.py::_checks` (un ayudante) devuelve solo el `CHECK` que ese archivo prueba. **La verificación no
  lo tenía en su mapa:** dos de sus tests exigen que `users` se quede sin ningún `CHECK`, y fallan en cuanto entra el nuevo
  (medido).
- `tests/test_user_service.py::test_register_tourist_returns_registration_result` afirma hoy la fila `CREATE` sin `changes`
  (`:122-127`); pasa a exigir la versión aceptada (F3).
- Cuatro cuerpos de registro ganan una línea, y `tests/test_user_service.py::_tourist_payload` construye el DTO nuevo.
- `tests/test_unit_of_work.py:77-87` **no cambia,** contra lo que preveían la verificación y la adenda: con C5, `UserCreate`
  no recibe el campo. De los nueve archivos con un cuerpo de alta cambian cinco; los otros cuatro son de cuentas
  administrativas o de `UserCreate`.

## Resumen para aprobación

1. **Qué se hará.** Siete fases, 22 archivos. Una ruta pública, `GET /usuarios/terminos`, da el texto vigente y su
   versión; `POST /usuarios/registro` exige la versión que el cliente mostró; y la cuenta guarda la fecha y la versión en
   dos columnas nuevas de `users`. Una migración las añade vacías y no toca ninguna fila. La fila de auditoría del alta dice
   qué versión aceptó.
2. **Por qué.** Las cancelaciones con devolución (BE-71, BE-72) valen porque el turista aceptó sus reglas, y hoy no queda
   constancia de nada.
3. **Riesgo principal: el contrato se rompe en la fase F,** la única con `!`. Desde que llegue a `develop`, el cliente
   desplegado ahí no registra cuentas hasta que envíe el campo (B4, ya aceptado por ti).
4. **El texto de los términos es, letra por letra, el que decidiste a las 10:09** (C3): cuatro reglas y nada más. Hasta que
   existan BE-72, BE-71 y BE-85 describe cancelaciones que la aplicación no hace; ya aceptado por ti, solo en `develop`.
5. **Lo que decides: si apruebas este plan rehecho.** C1 a C13 ya las decidiste (segunda adenda). Las tres con más
   consecuencia: un solo campo, la versión, sin casilla aparte (C5); 409 para una versión que no es la vigente (C5); y las
   dos columnas vacías en toda cuenta que no pase por el registro (C1). **Una consecuencia de F3 que la adenda no dice:** los
   administradores leen `changes` en `GET /auditoria/`, así que ahí ven qué versión aceptó cada cuenta nueva (C7, C8).
6. **ADR-0037 nuevo** (C9). No supersede ninguno.
7. **Qué NO se toca:** el significado y la regla de `data_consent`, las cuentas que ya existen, `POST /usuarios/admin`,
   `bootstrap_superadmin`, las reservas, los pagos, `AGENTS.md` (R1) y `docs/CONTEXT.md`.

## Qué medí y qué no

**Dónde:** copias de `git archive HEAD` (`cce75cf`) en
`C:\Users\dalde\AppData\Local\Temp\claude\s\134511156978\scratchpad\be74r2\`, con
`C:\projects\ecotur-asoprado\venv\Scripts\python.exe` por ruta. Las copias no tienen `.env`. Nada se ejecutó sobre el árbol
del repositorio.

**Medido al rehacer el plan:**

- **RED y GREEN de las dos fases cuyos tests cambian, C y F** (sus números, en cada fase). El RED de
  `tests/test_user_service.py` es un `ImportError`, que tapa el de la aserción de F3: esa la corrí aparte, contra el código
  del plan de las 09:53, y falla ella sola (`1 failed, 32 passed`).
- **El texto:** la huella está calculada sobre el bloque de la segunda adenda (F1), y coincide con la de lo que responde
  `GET /usuarios/terminos` en la copia (200).
- **Los Anexos,** extraídos de este `plan.md` y aplicados en orden con `git apply` sobre una copia limpia de `HEAD`: sin
  error, y el resultado es igual, archivo por archivo, al estado del que salieron. En esa copia corrió **la compuerta
  completa, una vez:**

```text
125 files already formatted
All checks passed!
Success: no issues found in 120 source files
Analyzed 82 files, 298 dependencies.
Contracts: 4 kept, 0 broken.
Documentación coherente (reglas: R1 comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).
TOTAL                                       1978      9    302      5  99.39%
1570 passed, 68 warnings in 76.39s (0:01:16)
=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```

- **Los comandos 1 a 11 de la "Verificación final",** en esa copia.

**Medido para el plan de las 09:53 y no repetido,** porque sus Anexos no cambiaron: RED y GREEN de las fases B y E, y la
suite de D; la migración en SQLite (subir, bajar, volver a subir y `check`) y su SQL para PostgreSQL, sin ningún `UPDATE` de
`users`; las demás respuestas de C11; y el 405 de `GET /usuarios/terminos` antes de este ítem.

**No medido:** nada contra PostgreSQL (es tu ronda, C13); la compuerta completa de las fases intermedias, que corre quien
las ejecuta; mutantes y alternativas, por la medición ligera; el cliente; el envío real del correo. La línea base (1548
passed, 99,29 %) es la de la verificación: no la repetí.

## Objetivo y decisiones bloqueadas

Que el turista pueda leer los términos vigentes, que no pueda crear su cuenta sin aceptarlos y que quede guardado cuándo
los aceptó y qué versión.

1. Se guardan fecha y versión de cada aceptación (B1), al crear la cuenta (A2).
2. El backend sirve el texto y la versión por una ruta pública, y el registro envía la versión mostrada (B2).
3. Las cuentas que no pasan por el registro quedan sin aceptación, declarado (B3); las que ya existen, igual (A5).
4. Obligatorio desde este ítem: el contrato se rompe una sola vez, con `!` (B4).
5. `data_consent` es otra cosa y no cambia (A3). El texto definitivo es de ASOPRADO (A4).
6. El texto de `borrador-1` es el de C3, literal (F1). La fecha se guarda como instante y se muestra en hora de Colombia (F2).
   La fila `CREATE` del registro lleva la versión aceptada y nada más (F3).

## Propuestas (C1 a C13 de la adenda; decididas por David el 23 dic, 10:04 y 10:09)

Aprobadas como se proponían: C1, C2, C4 a C7, C9, C10, C12 y C13 (segunda adenda, E). C3, C8 y C11 son las de F. Ninguna
alternativa está medida.

### C1 — Dónde se guarda. Recomiendo dos columnas en `users`

`terms_accepted_at` (`DateTime(timezone=True)`) y `accepted_terms_version` (`String(40)`), las dos con nulo admitido. Se
escriben en el mismo `INSERT` que la cuenta (rincón 5). Una tabla aparte solo gana si se guarda más de una aceptación por
cuenta, que nadie ha decidido (R4). **Tres consecuencias, confirmadas por David (E1):**

- **(a)** quedan vacías en las filas que ya existen y en las cuentas que no pasan por el registro: vacío significa "no
  consta aceptación";
- **(b)** la fecha la pone el servidor, la misma que `verification_sent_at`. Es un instante; quien la muestre, la muestra en
  hora de Colombia (F2; ADR-0037, punto 1);
- **(c)** no hay fecha sin versión ni versión sin fecha, y **lo garantiza la base** con un `CHECK`,
  `ck_users_terms_accepted_with_version`.

Bajar la migración borra las aceptaciones guardadas.

### C2 — Dónde viven el texto y la versión. Recomiendo un módulo, `app/core/terms.py`

`CURRENT_TERMS`, con `version` y `text`. No en `Settings`: los tres entornos tienen que servir lo mismo, y un cambio de
texto merece un commit que se revise. Un borrador se llama `borrador-N`; el definitivo, por el día en que empieza a regir
(`2027-02-01`). **Lo que impide que cambie uno sin el otro** es `tests/test_terms.py`: guarda la huella SHA-256 del texto de
cada versión servida; tocar el texto sin cambiar la versión, o la versión sin el texto, deja la suite en rojo. Límite: quien
edite a mano una huella vieja se lo salta, y se ve en el diff. El texto de una versión pasada se recupera de git.

### C3 — El texto de los términos. El que decidió David (10:09)

Versión `borrador-1`. El texto, literal (el mismo del Anexo C), con una línea en blanco entre párrafos:

```text
1. Si usted cancela una reserva que no ha pagado, no hay dinero que devolver ni penalización.

2. Si usted cancela una reserva que ya pagó, se le devuelve el 80 % de lo que pagó si cancela hasta 36 horas antes, y nada si cancela después. Las 36 horas se cuentan hacia atrás desde las 23:59 del día anterior al de la reserva. Por ejemplo: para una reserva del día 3 de un mes, el límite es el día 1 a las 11:59. El 80 % se devuelve por la pasarela de pagos.

3. Si ASOPRADO cancela una reserva que usted ya pagó, se le devuelve el 100 % de lo que pagó, por la pasarela de pagos, y se le avisa por correo electrónico.

4. Si usted borra su cuenta y tiene una reserva pagada, se trata como una cancelación suya: se aplica la regla 2.
```

- **Es provisional y el texto no lo dice:** lo dicen su versión, el ADR y el docstring de `app/core/terms.py`.
- **Cancelaciones que no existen:** hasta BE-72, BE-71 y BE-85, el texto las describe y la aplicación no las hace. Aceptado
  por David; el ADR lo declara.
- **Lo que A6 no dice y no añadí:** la hora de qué país (la aplicación usa la de Colombia), qué pasa si ASOPRADO cancela una
  reserva sin pagar, y el derecho de retracto. Van en R2.
- Si cambias una palabra, cambia también la huella de `tests/test_terms.py`: dímelo y enmiendo el Anexo C.

### C4 — La ruta pública. Recomiendo `GET /usuarios/terminos`

Junto a `/usuarios/registro` y las demás del registro, en su mismo `public_router`: sin router ni módulo nuevos. La
alternativa, `/terminos`, sería más general, pero hoy los términos solo se aceptan al registrarse. Responde 200 con
`TermsResponse` (`app/schemas/terms.py`), `{"version", "text"}`, en texto plano con una línea en blanco entre párrafos.
Entra en `PUBLIC_ROUTES` y, con 200, en `_ANONYMOUS_ON_PUBLIC_ROUTE`. El router devuelve la constante: es un dato, no una
regla, así que no hay servicio en medio.

### C5 — El cuerpo del registro. Recomiendo un solo campo, `accepted_terms_version`

- **Un campo y no dos:** enviarlo es aceptar esa versión. Una casilla solo podría valer `true`. La casilla existe en la
  pantalla; no viaja.
- **Ausente, `null`, `false` o vacío: 422.**
- **Una versión que no es la vigente: 409,** `TermsVersionNotCurrentError`, registrada en `_DOMAIN_ERROR_STATUS`. Con
  ADR-0029: la misma petición vale mientras su versión rige, así que depende del estado. Además, el 400 de esta ruta ya
  significa "correo o cédula repetidos". Se comprueba antes de leer la base.
- **Que no llegue a `UserCreateByAdmin`:** el campo va en una clase nueva, `TouristRegistration(UserCreate)`, que solo usa el
  registro. `UserCreate` y `UserCreateByAdmin` no se tocan.
- **Los campos de más se siguen descartando sin aviso.** Prohibirlos rompería el contrato por segunda vez, y no sé qué manda
  hoy el cliente. Lo peligroso (que `terms_accepted: false` cree la cuenta) ya no pasa: sin la versión es 422. Va en R5.

### C6 — Las etiquetas del 422

`data_consent` pasa de "aceptación de términos" a **"tratamiento de datos personales"**, y `accepted_terms_version` es
**"términos y condiciones"**. `raw_field`, que es lo que lee el cliente, no cambia.

### C7 — Quién ve la aceptación. Recomiendo que nadie todavía

`UserResponse` no cambia. Un test comprueba que el 201 no la lleva. Mostrarla a un admin es BE-77. Con F3, la versión
(no la fecha guardada) se lee además en la fila de auditoría, que `GET /auditoria/` da a los administradores.

### C8 — La auditoría. La fila `CREATE` del registro dice qué versión aceptó (F3)

`changes` pasa de vacío a `{"accepted_terms_version": "borrador-1"}`, y nada más del alta. Es la forma de la otra fila
`CREATE` de una cuenta, la que escribe `create_administrative_account` (`{"role": …}`, `app/services/user_service.py:496-502`):
campo y valor guardado, sin `old`/`new` (ADR-0021, punto 6). Esa fila y la de `bootstrap_superadmin` no cambian.

### C9 — El ADR. ADR-0037 nuevo

Texto literal en el Anexo A, con `<fecha>` por la de aprobación. Lo escribe la fase A.

### C10 — Los tests. Recomiendo editar los cuerpos uno a uno

- **Una línea en cada uno de los cuatro cuerpos y no un cuerpo común en `tests/conftest.py`:** AGENTS §5 pide fábricas para
  usuarios y tokens, y pasar estos cuerpos a una reescribiría tests que no tienen que ver con los términos. Los casos nuevos
  van en `tests/test_auth.py`, que ya tiene su cuerpo, para no crear otra copia.
- **Reparto:** la fase D los prepara, con la suite en verde, porque hoy el campo de más se descarta; F lo vuelve obligatorio.
- **Rincón 4: el test que rechaza `data_consent` ausente, `null` y falso entra aquí** (tres casos). Es el mismo formulario, y
  cubre `app/schemas/user.py:126`.
- `POST /usuarios/admin` con rol turista: 201 y las dos columnas vacías, se envíe el campo o no.

### C11 — Lo que este ítem le pide al cliente

Para pasar tal cual a la otra sesión:

```text
BE-74: términos y condiciones en el registro. Rige cuando el PR de BE-74 esté en develop.

1. Ruta nueva, pública, sin token: GET /usuarios/terminos
   200 {"version": "borrador-1", "text": "1. Si usted cancela una reserva que no ha pagado, …\n\n2. Si usted…"}
   "text" es texto plano (no Markdown ni HTML), con una línea en blanco entre párrafos.
   Antes de BE-74 esa dirección responde 405.

2. POST /usuarios/registro gana un campo obligatorio, "accepted_terms_version".
   Antes:   {cedula, email, first_name, last_name, phone (opcional), password, data_consent}
   Después: los mismos y "accepted_terms_version": "<la version que devolvió la ruta>"
   data_consent sigue igual y es otra aceptación (datos personales, Ley 1581): son dos casillas.
   La respuesta 201 no cambia.

3. Qué hace la pantalla: pide los términos, muestra "text", y al registrar envía la "version" del
   texto que mostró. La versión no se escribe fija en el cliente. Sin la casilla marcada, no se envía
   el registro: enviar el campo es aceptar.
   La versión no se muestra al turista: en la pantalla va solo "text".
   La casilla está en la pantalla del registro; no viaja en el cuerpo.

4. Rechazos de POST /usuarios/registro:
   422 {"detalle": [{"raw_field": "accepted_terms_version", "message": "…"}]}
       el campo falta, es null, es false o está vacío.
   422 con "raw_field": "data_consent": falta o es false la autorización de datos personales.
   409 {"detail": "…"}: la versión enviada no es la vigente (el texto cambió). No se creó la cuenta.
       Volver a pedir los términos, mostrarlos, desmarcar la casilla y registrar con la nueva.
       Si la versión vigente es la misma que se envió, el 409 es otro: dos registros con el mismo
       correo o cédula llegaron a la vez; se trata como el 400.
   400 {"detail": "…"}: el correo o la cédula ya están registrados (como hoy).
```

### C12 — Los README y `AGENTS.md`

Los dos README ganan la ruta nueva, la regla del campo y el campo en el cuerpo de ejemplo (fase G). `AGENTS.md` §3 es R1.

### C13 — Tus pasos contra tu PostgreSQL

Una ronda, abajo, tras la auditoría de la fase F y antes de la G.

## Análisis del redactor

**Orden y dependencias.** A fija la regla que citan los docstrings. B abre el esquema. C crea la versión vigente y la sirve:
el cliente ya puede leerla. D necesita `CURRENT_TERMS` de C. E crea el 409 que lanza F. F necesita a B (las columnas), a C (la
versión), a D (los cuerpos) y a E (la excepción): es la única que rompe algo. G describe lo que F deja. Hasta F todo es
aditivo, y se puede parar entre fases sin romper `develop`.

**Tests que congelan algo relacionado:** `tests/test_models_schema.py` (columnas y `CHECK` de `users`), `tests/test_email_case.py`
(los `CHECK` de `users`), `tests/test_route_guards.py` (las rutas), `tests/test_user_response.py` (las claves de
`UserResponse`), `tests/test_user_service.py:122-127` (la auditoría del alta, sin `changes`: cambia en F)
y `tests/test_migration_chain.py` (una cabeza).

**Riesgos.** (1) El cliente de `develop`, ya aceptado. (2) El CD migra antes de desplegar: durante esos minutos el código
viejo escribe con las columnas vacías, que el `CHECK` admite. (3) Quien se registre hoy acepta un borrador: su versión lo dice.

## Regla de alcance

**Sí:** los 22 archivos de las fases, con el texto de los Anexos. **No:** lo del punto 7 del resumen; volver a pedir la
aceptación (R4); prohibir campos de más (R5); mostrar la aceptación (BE-77); el cliente; `docs/CONTEXT.md`, `docs/PLAN.md` y
`docs/backlog.md`.

## Fases

En orden, un commit por fase, con la compuerta completa en 0 antes de cada uno. Cada fase aplica su Anexo (el bloque `diff`,
copiado a un archivo fuera del repositorio, sin las dos líneas de la cerca, con `git apply`): así el hook de `ruff` no
reformatea la migración. La línea `Co-Authored-By` es la que dicte el sistema al ejecutar.

### Fase A — ADR-0037 (la más pequeña)
- **Archivos (1):** `docs/adr/0037-el-turista-acepta-una-version-de-los-terminos-al-crear-su-cuenta.md` (nuevo).
- **Cambios exactos:** Anexo A. **Antes del commit, `<fecha>` se sustituye** por la de aprobación, como `D mmm AAAA`. Si al
  aprobar cambias una propuesta, el ADR se enmienda antes que el código.
- **Tests (RED primero):** ninguno de código. RED: `ls docs/adr/0037-*` no encuentra nada; GREEN: existe, y
  `grep -c "<fecha>"` da 0.
- **Criterio de aceptación:** compuerta en 0, 1548 tests.
- **Fuera de alcance:** cualquier otro ADR; `AGENTS.md`.
- **Commit:**
  ```
  docs(adr): add ADR-0037, a tourist accepts a version of the terms

  Cancellations with a refund need the tourist to have accepted their
  rules, and nothing about the terms exists: no text, no acceptance on
  record (BE-74). data_consent is the Ley 1581 authorization, not this.

  The ADR decides what is stored (when and which version, on users),
  where the text lives (the code, served by a public route) and what
  the registration refuses: no version is a 422, one that is not the
  current one is a 409.

  Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
  ```

### Fase B — Las dos columnas de `users`
- **Archivos (5):** `alembic/versions/b74c5e1d8a30_users_terms_acceptance.py` (nuevo), `app/models/user.py`,
  `tests/test_migration_terms_acceptance.py` (nuevo), `tests/test_models_schema.py`, `tests/test_email_case.py`.
- **Cambios exactos:** Anexo B. Cuelga de `b91e4a7c2d68`; no toca ninguna fila.
- **Tests (RED primero):** cuatro de la migración, con tres cuentas ya escritas (columnas vacías y el resto de la fila igual;
  fecha sin versión y versión sin fecha, rechazadas; la bajada quita solo lo suyo), los literales del esquema y el ayudante
  `_checks`. RED medido: `2 failed, 39 passed, 4 errors` (los errores, la migración que no existe). GREEN: `46 passed`, con
  `tests/test_migration_chain.py`.
- **Criterio de aceptación:** compuerta en 0, 1552 tests; `alembic heads` da `b74c5e1d8a30 (head)`.
- **Fuera de alcance:** quién las escribe (F).
- **Commit:**
  ```
  feat(db): store when an account accepted the terms and which version

  A cancellation with a refund will have to show what its tourist
  accepted, also after the text changes (BE-74, ADR-0037).

  - alembic/versions/b74c5e1d8a30_...: two nullable columns on users
    and a CHECK that keeps them together. No row changes: nobody
    accepted the terms before they existed.
  - app/models/user.py: the same columns and CHECK.
  - tests: the migration on a table with accounts, the frozen schema,
    and the helper of test_email_case.py, which expected users to have
    no other CHECK than its own.

  Nothing writes the columns yet.

  Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
  ```

### Fase C — El texto vigente y su ruta pública
- **Archivos (5):** `app/core/terms.py` (nuevo), `app/schemas/terms.py` (nuevo), `app/api/routers/user.py`,
  `tests/test_terms.py` (nuevo), `tests/test_route_guards.py`.
- **Cambios exactos:** Anexo C.
- **Tests (RED primero):** la huella del texto; dos versiones no comparten texto; la versión cabe en su columna; la ruta, sin
  token, da 200 y exactamente las dos claves; y la ruta en el inventario. RED medido: `tests/test_terms.py` no se puede
  importar (`1 error`). GREEN: `92 passed`.
- **Criterio de aceptación:** compuerta en 0, 1557 tests; el texto es, letra por letra, el de C3.
- **Fuera de alcance:** el registro (F).
- **Commit:**
  ```
  feat(auth): serve the current terms and their version

  The client is a web and an Android app: if each carried the text, an
  old one would show terms that are no longer the current ones. The
  backend serves the text and its version, and both read the same
  (BE-74, ADR-0037).

  - app/core/terms.py: the text and its version, together. It is a
    draft until ASOPRADO delivers its own; its version says so, not
    the text.
  - app/schemas/terms.py and app/api/routers/user.py: the public route
    GET /usuarios/terminos.
  - tests: the fingerprint of each version, so the text cannot change
    without its version, and the route in the inventory.

  Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
  ```

### Fase D — Los tests del registro envían la versión
- **Archivos (4):** `tests/test_auth.py`, `tests/test_email_case.py`, `tests/test_user_response.py`,
  `tests/test_verification_resend.py`.
- **Cambios exactos:** Anexo D: en cada uno, el campo en su cuerpo y el import de `CURRENT_TERMS`.
- **Tests (RED primero):** no hay RED: es preparación, y la aplicación todavía descarta el campo. Medido: `85 passed`, y
  la suite recoge 1557 tests, los de C. Sin esta fase, F pasaría de cinco archivos.
- **Criterio de aceptación:** compuerta en 0, 1557 tests; ningún archivo de `app/` cambia.
- **Fuera de alcance:** casos nuevos (F).
- **Commit:**
  ```
  test(auth): send the accepted terms version when registering

  The registration is about to require it (BE-74, ADR-0037). Until then
  the app drops the field, so the suite stays green and the commit that
  breaks the contract carries only its own change.

  Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
  ```

### Fase E — El 409 y las etiquetas del 422
- **Archivos (3):** `app/core/exceptions.py`, `app/main.py`, `tests/test_domain_error_handler.py`.
- **Cambios exactos:** Anexo E (C5 y C6).
- **Tests (RED primero):** un caso nuevo de la tabla de códigos. RED medido: `ImportError` de `TermsVersionNotCurrentError`.
  GREEN: `37 passed`, con `tests/test_main.py`. La etiqueta de `data_consent` se comprueba por `grep` (número 2 de la
  "Verificación final"): la suite no afirma sobre texto en español.
- **Criterio de aceptación:** compuerta en 0, 1558 tests.
- **Fuera de alcance:** quién lanza la excepción (F).
- **Commit:**
  ```
  feat(auth): add the 409 for terms that are not the current ones

  A registration whose version was the current one yesterday and is not
  today depends on the state, not on what was sent: 409 (ADR-0029). The
  400 of that route already means a taken email or cedula.

  - app/core/exceptions.py: TermsVersionNotCurrentError.
  - app/main.py: its status, and the names of the two acceptances in
    the 422. data_consent was called "aceptación de términos", which
    would point at the wrong checkbox (BE-74).
  - tests: the status of the new error.

  Nothing raises it yet.

  Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
  ```

### Fase F — El registro exige la versión y la guarda (rompe el contrato)
- **Archivos (5):** `app/schemas/user.py`, `app/services/user_service.py`, `app/api/routers/user.py`, `tests/test_auth.py`,
  `tests/test_user_service.py`.
- **Cambios exactos:** Anexo F.
- **Tests (RED primero):** por la ruta: la versión que sirve la ruta pública se acepta y se guarda con su hora; ausente,
  `null` y `false`, 422 que nombra su campo, en las dos aceptaciones; vacía, 422; otra versión, 409 sin cuenta, sin auditoría y
  sin correo; `POST /usuarios/admin`, sin aceptación. Por el servicio: la versión que era la vigente cuando el cliente la
  mostró, rechazada sin leer la base; y la fila `CREATE` del alta, con la versión y nada más. RED medido:
  `6 failed, 41 passed` en `tests/test_auth.py`, e `ImportError` en `tests/test_user_service.py`. GREEN: `133 passed`, con los
  otros archivos de registro y `tests/test_unit_of_work.py`. Los tres casos de `data_consent` y los
  dos de `POST /usuarios/admin` pasan ya en RED: protegen lo que no debe cambiar.
- **Criterio de aceptación:** compuerta en 0, 1570 tests, cobertura ≥ 99,29 % (medido 99,39 %); `tests/test_config.py`,
  `tests/test_superadmin_bootstrap.py`, `tests/test_bootstrap_superadmin_command.py`, `tests/test_user_access_policy.py` y
  `tests/test_unit_of_work.py`, sin tocar y en verde.
- **Fuera de alcance:** `UserCreate`, `UserCreateByAdmin`, `create_administrative_account`, `app/cli/`.
- **Commit:**
  ```
  feat(auth)!: require the accepted terms version to register

  An account could be created without accepting any terms, and the
  refunds to come rest on that acceptance (BE-74, ADR-0037).

  - app/schemas/user.py: TouristRegistration, the body of the public
    registration, adds accepted_terms_version. It is not in UserCreate,
    so the accounts a superadmin creates do not inherit it: nobody
    accepts the terms for someone else.
  - app/services/user_service.py: refuses a version that is not the
    current one before reading the database, and stores the version and
    the server's time in the same INSERT as the account. The CREATE
    audit row, which had no changes, carries the version.
  - app/api/routers/user.py: takes the new body.
  - tests: each refusal through the route, the stored row, its audit
    row, and the first test that refuses a registration without
    data_consent.

  BREAKING CHANGE: POST /usuarios/registro answers 422 without
  accepted_terms_version, and 409 when it is not the version that
  GET /usuarios/terminos serves.

  Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
  ```

### Fase G — Los README
- **Precondición:** tu ronda está en la bitácora y no quedó detenida.
- **Archivos (2):** `README.md`, `README.es.md`.
- **Cambios exactos:** Anexo G.
- **Tests (RED primero):** ninguno. RED: `grep -c "accepted_terms_version" README.md README.es.md` da 0 y 0; GREEN: 2 y 2.
- **Criterio de aceptación:** compuerta en 0, 1570 tests; "Verificación final" completa.
- **Fuera de alcance:** `AGENTS.md` (R1).
- **Commit:**
  ```
  docs(readme): document the terms route and the version to register

  Registering now needs the version of the terms the tourist accepted,
  and the example body of both README would answer 422 (BE-74).

  Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
  ```

## Texto para el PR (lo que deja de funcionar)

> **Rompe `POST /usuarios/registro`.** Desde que este PR llegue a `develop`, el cliente desplegado ahí **no puede registrar
> cuentas**: recibe 422 porque no envía `accepted_terms_version`. Dura hasta que se despliegue el cliente que muestra los
> términos y envía su versión. Entrar, reservar y pagar con una cuenta que ya existe no cambia, ni crear cuentas desde
> `POST /usuarios/admin`. `staging` y `main` no cambian hasta que se promueva, y no deberían promoverse sin ese cliente.

## Pasos de David (`cmd`, una ronda corta)

**Cuándo:** tras la auditoría de la fase F y antes de la G. **Dónde:** dos ventanas en `C:\projects\ecotur-asoprado`. Un
comando por bloque. **Detiene la ronda solo lo que va en negrita.** Medido: las líneas de `alembic` (en SQLite) y las respuestas
de la aplicación. De memoria: las salidas de `docker`, `psql` y `netstat`, y el texto del error del paso 4. No corrí los
bloques en `cmd`.

**1. La base de la aplicación es la del contenedor** (ventana 1; los dos primeros no muestran nada útil):

```cmd
chcp 65001
```

```cmd
doskey Q=docker exec ecotur_postgres psql -U postgres -d ecotur_db -c $*
```

```cmd
venv\Scripts\python.exe -m alembic current
```

```cmd
Q "SELECT version_num FROM alembic_version;"
```

Esperado: los dos dicen `b91e4a7c2d68`. **Si no coinciden, se detiene.**

**2. Tus cuentas antes de migrar.** Anota los dos números:

```cmd
Q "SELECT count(*) AS cuentas, count(*) FILTER (WHERE data_consent) AS datos FROM users;"
```

**3. La migración:**

```cmd
venv\Scripts\python.exe -m alembic upgrade head
```

Esperado: `Running upgrade b91e4a7c2d68 -> b74c5e1d8a30, users: when each account accepted the terms and which version (BE-74)`.

```cmd
Q "SELECT count(*) AS cuentas, count(*) FILTER (WHERE data_consent) AS datos, count(terms_accepted_at) AS con_fecha, count(accepted_terms_version) AS con_version FROM users;"
```

Esperado: los dos números de antes, y `0` y `0`. **Si no, se detiene.**

**4. La base rechaza una fecha sin versión:**

```cmd
Q "UPDATE users SET terms_accepted_at = now() WHERE id = (SELECT min(id) FROM users);"
```

Esperado: `ERROR: … violates check constraint "ck_users_terms_accepted_with_version"`. **Si dice `UPDATE 1`, se detiene.**

**5. La aplicación** (ventana 2; se queda abierta). Antes, que el puerto esté libre:

```cmd
netstat -ano | findstr :8001
```

Esperado: ninguna línea. **Si sale una con `LISTENING`, se detiene:** las respuestas serían de otro programa.

```cmd
venv\Scripts\python.exe -m uvicorn app.main:app --port 8001
```

En la ventana 1:

```cmd
curl -s http://127.0.0.1:8001/usuarios/terminos
```

Esperado: `{"version":"borrador-1","text":"1. Si usted cancela una reserva que no ha pagado, no hay dinero que devolver ni
penalización.\n\n2. …"}`: las cuatro reglas de C3, con las tildes bien.

**6. Los registros.** Un correo tuyo sin cuenta (le llegará el enlace de verificación) y una cédula sin cuenta:

```cmd
set /p CORREO=Correo sin cuenta: 
```

```cmd
set /p CEDULA=Cedula de 10 digitos sin cuenta: 
```

```cmd
set D=\"cedula\": \"%CEDULA%\", \"email\": \"%CORREO%\", \"first_name\": \"Prueba\", \"last_name\": \"Terminos\", \"password\": \"Prueba12345\", \"data_consent\": true
```

Sin el campo:

```cmd
curl -s -i http://127.0.0.1:8001/usuarios/registro -H "Content-Type: application/json" -d "{%D%}"
```

Esperado: `422` y `{"detalle":[{"raw_field":"accepted_terms_version","message":"El campo 'términos y condiciones' es
obligatorio."}]}`.

Con otra versión:

```cmd
curl -s -i http://127.0.0.1:8001/usuarios/registro -H "Content-Type: application/json" -d "{%D%, \"accepted_terms_version\": \"borrador-0\"}"
```

Esperado: `409` y `{"detail":"Los términos y condiciones que aceptó no son los vigentes. …"}`.

```cmd
Q "SELECT count(*) FROM users WHERE cedula = '%CEDULA%';"
```

Esperado: `0`. **Si es 1, se detiene.** Con la vigente:

```cmd
curl -s -i http://127.0.0.1:8001/usuarios/registro -H "Content-Type: application/json" -d "{%D%, \"accepted_terms_version\": \"borrador-1\"}"
```

Esperado: `201` y la cuenta, sin ninguna de las dos columnas.

**7. La fila guardada:**

```cmd
Q "SELECT cedula, data_consent, terms_accepted_at AT TIME ZONE 'America/Bogota' AS aceptados_en_bogota, accepted_terms_version FROM users WHERE cedula = '%CEDULA%';"
```

Esperado: `t`, la hora de tu reloj en el paso 6 (hora de Bogotá, sin zona al final) y `borrador-1`. **Si una de las dos
está vacía, se detiene.** `Ctrl+C` en la ventana 2.

**Si vuelves a una rama sin esta migración,** antes: `venv\Scripts\python.exe -m alembic downgrade -1`, desde esta. Borra la
aceptación de la cuenta de prueba, no la cuenta.

## Verificación final

En la raíz, en Git Bash, tras la fase G. Del 1 al 11, medidos en la copia final; cuentan el texto que dictan los Anexos. Los
demás necesitan los commits.

```bash
# 1. Rastro de términos en el código (patrón 1; era 1) → 79
grep -rniE "terms_|_terms|tos_|t.{1,3}rminos|privacy|policy_version" app alembic/versions tests --include=*.py | wc -l
# 2. La etiqueta equivocada de data_consent (era 1) → 0
grep -rnE 'aceptaci.{1,3}n de t.{1,3}rminos' app --include=*.py | wc -l
# 3. data_consent en app/ (patrón 2; eran 8) → 9: el comentario del modelo que lo distingue
grep -rn "data_consent" app --include=*.py | wc -l
# 4. Construcciones de User (patrón 3) → 6, como antes
grep -rnE "\bUser\($" app tests --include=*.py | wc -l
# 5. La aceptación no llega a las cuentas administrativas → 0
grep -rn "accepted_terms_version\|terms_accepted_at" app/cli app/services/superadmin_bootstrap.py | wc -l
# 6. Quién la escribe: una línea por columna, las dos en register_tourist → 2
grep -rnE "terms_accepted_at=now|accepted_terms_version=user_data" app --include=*.py | wc -l
# 7. La excepción: su clase, su import y su código en main.py, y su import, su docstring y su raise → 6
grep -rn "TermsVersionNotCurrentError" app --include=*.py | wc -l
# 8. La ruta en los tests → 4: dos del inventario
grep -rn '"/usuarios/terminos"' tests --include=*.py | wc -l
# 9. El campo en los README → 2 y 2
grep -c "accepted_terms_version" README.md README.es.md
# 10. Una cabeza → b74c5e1d8a30 (head)
./venv/Scripts/python.exe -m alembic heads
# 11. La fecha del ADR, puesta → 0 (en la copia, 1: la pone la fase A)
grep -c "<fecha>" docs/adr/0037-*.md
# 12. Los archivos del ítem → 22
git diff --name-only 7a251ef..HEAD -- app alembic tests README.md README.es.md docs/adr | wc -l
# 13. Nada fuera del alcance → vacío
git diff --name-only 7a251ef..HEAD -- app/cli app/adapters app/repositories app/core/config.py app/services/superadmin_bootstrap.py pyproject.toml constraints.txt .env.example conftest.py tests/conftest.py tests/test_unit_of_work.py AGENTS.md
# 14. Un solo commit con ! → feat(auth)!: require the accepted terms version to register
git log --format=%s 7a251ef..HEAD | grep -E "^[a-z]+(\([^)]*\))?!:"
# Compuerta → exit 0; 1570 passed; cobertura ≥ 99,29 % (medido 99,39 %); 125 archivos; mypy 0 en 120; 4 kept
./venv/Scripts/python.exe scripts/check.py
```

El patrón 5 de la verificación (`data_consent` en falso) sigue dando 0: el test nuevo recibe el campo por parámetro. Lo que
demuestra que existe es que `app/schemas/user.py:126` sale cubierta.

## Residuales

- **R1 — `AGENTS.md` §3** (lo lees y lo commiteas tras la última auditoría). Propongo, después de "Reenvío del enlace":
  "**Términos y condiciones (ADR-0037):** el texto vigente y su versión viven juntos en `app/core/terms.py` y los sirve
  `GET /usuarios/terminos`; un texto nuevo lleva una versión nueva y su huella en `tests/test_terms.py`, donde ninguna línea
  se cambia ni se quita (ese test es la única excepción a la regla de §5 de no afirmar sobre texto en español).
  El registro exige `accepted_terms_version`: sin ella, 422; si no es la vigente, 409.
  `users.terms_accepted_at` y `users.accepted_terms_version` las escribe solo el registro, juntas (lo exige un `CHECK`);
  vacías significan que no consta aceptación, como en las cuentas que crea un superadmin. No son `data_consent`."
- **R2 — El texto definitivo de ASOPRADO,** con su comprobación legal: reemplaza el texto, la versión y añade su huella.
  Tiene que resolver lo que C3 dejó fuera (la hora de Colombia, la cancelación de una reserva sin pagar por ASOPRADO y el
  retracto). Destino: fila nueva (el siguiente libre es BE-93).
- **R3 — Nota en las filas BE-71, BE-72 y BE-85:** hay cuentas de turista sin aceptación (las que ya existen y las de B3), y
  cada una decide qué hace con ellas.
- **R4 — Volver a pedir la aceptación cuando cambie la versión.** Sin decidir. Destino: fila propia, si la quieres.
- **R5 — El registro descarta sin aviso los campos que no conoce** (`UserCreate`, `app/schemas/user.py:85`). Destino: fila
  nueva o nota, cuando se sepa qué envía el cliente.
- **R6 — `docs/CONTEXT.md`, `docs/PLAN.md` y el backlog** los pone al día la sesión Mentor en el cierre.
- **R7 — Nota en la fila BE-77:** la primera respuesta que muestre `terms_accepted_at` la muestra en hora de Colombia
  (ADR-0037, punto 1).

## Referencias

Context7 no estuvo disponible, y no consulté ninguna página web. Quedó sin consultar la documentación de las cuatro
librerías; me apoyo en precedentes del repositorio y en lo medido con las versiones instaladas (`constraints.txt`).

- Alembic · 1.18.4 · `batch_alter_table`, `create_check_constraint`, `drop_constraint`: precedente
  `alembic/versions/b51f3c9e2a64_…`; SQL y conducta en SQLite, medidos · https://alembic.sqlalchemy.org (sin abrir)
- SQLAlchemy · 2.0.48 · `CheckConstraint`, `mapped_column`: precedente `app/models/user.py` · https://docs.sqlalchemy.org/en/20/
  (sin abrir)
- Pydantic · 2.12.5 · `Field(min_length=…)`, herencia de modelos, `str` que rechaza `null` y `false`: medido ·
  https://docs.pydantic.dev (sin abrir)
- FastAPI · 0.135.1 · `response_model` sobre un `NamedTuple`: medido (200 con las dos claves) · https://fastapi.tiangolo.com
  (sin abrir)

## Anexos — parches exactos de cada fase

Cada Anexo es la salida de `git diff --no-index` entre el estado anterior y el de su fase. Se aplica desde la raíz con
`git apply <archivo>`, tras copiar el bloque a un archivo fuera del repositorio, sin las dos líneas de la cerca (cuatro acentos
graves).

### Anexo A — fase A (ADR-0037)

````diff
diff --git a/docs/adr/0037-el-turista-acepta-una-version-de-los-terminos-al-crear-su-cuenta.md b/docs/adr/0037-el-turista-acepta-una-version-de-los-terminos-al-crear-su-cuenta.md
new file mode 100644
index 0000000..4dc9684
--- /dev/null
+++ b/docs/adr/0037-el-turista-acepta-una-version-de-los-terminos-al-crear-su-cuenta.md
@@ -0,0 +1,99 @@
+# ADR-0037 — El turista acepta una versión concreta de los términos al crear su cuenta, y el backend sirve el texto
+
+- **Estado:** aceptado (David, <fecha>, al aprobar el plan de BE-74)
+- **Propuesta:** Claude, `plan-redactor` (23 dic 2026), sobre las decisiones de David del 30 nov (qué contiene, cuándo
+  se acepta, las cuentas que ya existen) y del 23 dic: 09:25 (B1 a B4 de la adenda de la verificación) y 10:04 y 10:09
+  (la segunda adenda, sobre las propuestas C1 a C13 del plan)
+- **Ubicación en el repo:** `docs/adr/0037-el-turista-acepta-una-version-de-los-terminos-al-crear-su-cuenta.md`
+- **Origen:** backlog BE-74; `docs/deuda/BE-74/verificacion.md` (y sus adendas); `docs/deuda/BE-74/plan.md`. No supersede
+  ningún ADR. Relación: ADR-0002 (las reglas críticas viven también en la base), ADR-0012 (inventario de rutas),
+  ADR-0013 (qué es configuración), ADR-0021 (auditoría), ADR-0022 (una fecha vacía significa "no ocurrió"), ADR-0024
+  (quién arma la respuesta), ADR-0025 (el commit que rompe un contrato) y ADR-0029 (409 o 400).
+
+## Contexto
+
+La aplicación va a cancelar reservas y a devolver dinero con reglas que el turista tiene que haber aceptado (`(backlog
+BE-71)` y `(backlog BE-72)`), y no guardaba ninguna aceptación. El registro guarda `data_consent`, la autorización de
+datos personales de la Ley 1581, que es otra cosa: un booleano sin fecha ni versión. El texto definitivo lo da ASOPRADO
+y no existe; el cliente es web y Android, y una aplicación sin actualizar mostraría un texto viejo si lo llevara dentro.
+
+## Decisión
+
+1. **De cada aceptación se guarda cuándo y qué versión** (David, B1), en dos columnas de `users`: `terms_accepted_at`
+   (con zona, la hora del servidor) y `accepted_terms_version` (40 caracteres). Se escriben en el mismo `INSERT` que la
+   cuenta, y solo en el registro. Un `CHECK`, `ck_users_terms_accepted_with_version`, impide que una fila tenga la una
+   sin la otra. **La columna guarda un instante, y toda respuesta o consulta que muestre `terms_accepted_at` la muestra
+   en hora de Colombia** (UTC−5; `COLOMBIA_TZ`, `app/services/availability_rules.py:15`; David, 23 dic). La primera será
+   la de `(backlog BE-77)`.
+2. **Las dos vacías significan "no consta aceptación".** Así quedan las cuentas que ya existían (la migración
+   `b74c5e1d8a30` no toca ninguna fila), y las que no pasan por el registro: `POST /usuarios/admin`, el cambio de rol y
+   `bootstrap_superadmin` (David, B3: se deja declarado). Qué se hace con ellas lo deciden BE-71 y BE-72.
+3. **El texto y su versión viven juntos en el código,** en `app/core/terms.py` (`CURRENT_TERMS`). No son configuración
+   (ADR-0013): los tres entornos sirven lo mismo, y cambiarlos es un commit revisado y un despliegue. Un borrador se
+   llama `borrador-N`; un texto definitivo, por el día en que empieza a regir (`2027-02-01`). `tests/test_terms.py`
+   guarda la huella (SHA-256) del texto de cada versión que se ha servido: cambiar el texto sin la versión, o la versión
+   sin el texto, rompe la suite. Una línea de esa tabla no se cambia ni se quita; el texto de una versión anterior se
+   lee en la historia de git de `app/core/terms.py`. Ese test afirma sobre un texto en español, que AGENTS §5 prohíbe:
+   es una excepción deliberada a esa regla, y la única, porque su fin es que el texto no cambie sin su versión.
+4. **`GET /usuarios/terminos`, pública, devuelve `{"version", "text"}`** (David, B2), en texto plano con una línea en
+   blanco entre párrafos. La ruta va junto a las demás del registro. El router devuelve `CURRENT_TERMS` bajo
+   `response_model=TermsResponse`: es un dato, no una regla ni un texto de éxito, y no hay servicio que lo intermedie.
+5. **`POST /usuarios/registro` exige `accepted_terms_version`,** la versión que el cliente mostró (David, B4). Un solo
+   campo: enviarlo es aceptar esa versión. Ausente, `null`, `false` o vacío es 422.
+   El campo está en `TouristRegistration`, que hereda de `UserCreate`; `UserCreateByAdmin` sigue heredando de
+   `UserCreate` y no lo recibe.
+6. **Una versión que no es la vigente se rechaza con 409** (`TermsVersionNotCurrentError`), antes de leer la base y sin
+   crear la cuenta. La misma petición vale mientras su versión es la vigente, así que el rechazo depende del estado
+   (ADR-0029, punto 1). El cliente vuelve a pedir el texto, lo muestra y registra con la versión nueva.
+7. **`data_consent` no cambia,** ni su regla ni su significado. Cambia su nombre en los 422, que lo llamaba "aceptación
+   de términos": ahora es "tratamiento de datos personales", y el campo nuevo, "términos y condiciones".
+8. **La fila `CREATE` del registro dice que la cuenta aceptó los términos y qué versión** (David, 23 dic): su `changes`
+   es `{"accepted_terms_version": "borrador-1"}`, y nada más del alta. Es un valor guardado, sin `old`/`new` (ADR-0021,
+   punto 6), con la forma que ya usa la fila de una cuenta que crea un superadmin, `{"role": …}`, que no cambia.
+   Ninguna ruta modifica después las dos columnas, y ninguna respuesta de una cuenta las muestra; la versión se lee en
+   esa fila, en `GET /auditoria/`, que es de administradores.
+
+## Consecuencias
+
+- **Rompe el contrato de `POST /usuarios/registro`** (ADR-0025: el commit lleva `!`). El cliente desplegado no registra
+  cuentas hasta que envíe el campo; David lo aceptó para `develop`.
+- Lo que se sirve hoy es un borrador, y el texto no lo dice (David, 23 dic): lo dicen su versión, este ADR y el docstring
+  de `app/core/terms.py`. Quien se registre con él queda con `borrador-1`, que se distingue del texto que dé ASOPRADO.
+- **Hasta que existan `(backlog BE-72)`, `(backlog BE-71)` y `(backlog BE-85)`, el texto describe cancelaciones que la
+  aplicación todavía no hace.** Aceptado por David (23 dic); pasa solo en `develop`.
+- Cambiar el texto pide tres líneas en un mismo commit (texto, versión y huella) y un despliegue. Quien tenga la
+  pantalla abierta en ese momento recibe un 409 y vuelve a leer.
+- **Sin decidir:** si se vuelve a pedir la aceptación a quien aceptó una versión anterior.
+- Bajar la migración borra las aceptaciones guardadas.
+- El registro puede responder también el 409 de la base, cuando dos registros con el mismo correo o la misma cédula
+  llegan a la vez (el manejador global de `IntegrityError`). Los dos llevan `{"detail"}`; el cliente los distingue
+  pidiendo otra vez la versión vigente.
+
+## Alternativas consideradas
+
+1. **Una tabla de aceptaciones.** No elegida: hoy una cuenta acepta una vez. Escrita después de la cuenta, en otro
+   `commit()`, podría faltar con la cuenta ya creada (el registro no es una sola transacción, `(backlog A3)`). Si se
+   decide volver a pedir la aceptación, guardar la historia será una razón para crearla.
+2. **Una casilla y la versión, dos campos.** No elegida: la casilla solo podría valer `true`, y no diría nada que la
+   versión no diga.
+3. **El campo en `UserCreate`.** No elegida: `UserCreateByAdmin` lo heredaría, y un superadmin aceptaría por otra
+   persona; además rompería el comando `bootstrap_superadmin`.
+4. **400 para la versión que no es la vigente.** No elegida: ese 400 sería igual que el de un correo ya registrado, y el
+   rechazo depende de qué versión rige.
+5. **El texto en una variable de entorno o en una tabla.** No elegida: cada entorno podría servir uno distinto, y el
+   cambio no pasaría por una revisión.
+6. **La versión calculada con la huella del texto.** No elegida: no podría cambiar el uno sin la otra, pero
+   `3f9c2a…` no dice a nadie que lo que aceptó era un borrador.
+7. **La fila `CREATE` del registro sin `changes`, como estaba, o con todos los campos del alta.** No elegidas (David, 23
+   dic): sin `changes`, la auditoría no dice que la cuenta aceptó los términos; y lo que tiene que decir es eso, no el
+   alta entera.
+
+Ninguna alternativa se midió: la medición de este ítem es ligera.
+
+## Evidencia
+
+- La verificación de BE-74 (23 dic 2026) y sus adendas, leídas enteras: no existía nada de los términos en `app/`,
+  `tests/` ni `alembic/`.
+- El plan de BE-74, "Qué medí y qué no": la suite con los casos de este ADR y la migración en SQLite.
+- ADR-0013, ADR-0021, ADR-0024 y ADR-0029, leídos el 23 dic 2026. Ninguna página externa se consultó.
+- Los pasos de David contra su PostgreSQL, en la bitácora del día en que los corre.
````

### Anexo B — fase B (las dos columnas de `users`)

````diff
diff --git a/alembic/versions/b74c5e1d8a30_users_terms_acceptance.py b/alembic/versions/b74c5e1d8a30_users_terms_acceptance.py
new file mode 100644
index 0000000..f962371
--- /dev/null
+++ b/alembic/versions/b74c5e1d8a30_users_terms_acceptance.py
@@ -0,0 +1,47 @@
+"""users: when each account accepted the terms and which version (BE-74)
+
+Revision ID: b74c5e1d8a30
+Revises: b91e4a7c2d68
+Create Date: 2026-12-23 10:00:00.000000
+
+"""
+from typing import Sequence, Union
+
+from alembic import op
+import sqlalchemy as sa
+
+
+# revision identifiers, used by Alembic.
+revision: str = 'b74c5e1d8a30'
+down_revision: Union[str, Sequence[str], None] = 'b91e4a7c2d68'
+branch_labels: Union[str, Sequence[str], None] = None
+depends_on: Union[str, Sequence[str], None] = None
+
+
+def upgrade() -> None:
+    """Adds users.terms_accepted_at and users.accepted_terms_version, NULL in every row (ADR-0037).
+
+    No row is filled: nobody accepted the terms before they existed, and the migration does not
+    invent it. The CHECK keeps the two together: a row has both or neither. batch_alter_table
+    emits plain ALTER TABLE statements on PostgreSQL and rebuilds the table on SQLite, which
+    cannot add a constraint in place; the suite runs this function on SQLite.
+    """
+    with op.batch_alter_table('users') as batch_op:
+        batch_op.add_column(
+            sa.Column('terms_accepted_at', sa.DateTime(timezone=True), nullable=True)
+        )
+        batch_op.add_column(
+            sa.Column('accepted_terms_version', sa.String(length=40), nullable=True)
+        )
+        batch_op.create_check_constraint(
+            'ck_users_terms_accepted_with_version',
+            '(terms_accepted_at IS NULL) = (accepted_terms_version IS NULL)',
+        )
+
+
+def downgrade() -> None:
+    """Drops the CHECK and the two columns: the acceptances stored in them are lost."""
+    with op.batch_alter_table('users') as batch_op:
+        batch_op.drop_constraint('ck_users_terms_accepted_with_version', type_='check')
+        batch_op.drop_column('accepted_terms_version')
+        batch_op.drop_column('terms_accepted_at')
diff --git a/app/models/user.py b/app/models/user.py
index cc49d23..9d744bc 100644
--- a/app/models/user.py
+++ b/app/models/user.py
@@ -35,7 +35,14 @@ class User(Base):
     __tablename__ = "users"
     # Every stored email is lowercase (BE-51, ADR-0016): the schemas lower what comes in, and
     # the database refuses any other spelling, whatever path writes it.
-    __table_args__ = (CheckConstraint("email = lower(email)", name="ck_users_email_lowercase"),)
+    # An acceptance of the terms has its time and its version, or neither (BE-74, ADR-0037).
+    __table_args__ = (
+        CheckConstraint("email = lower(email)", name="ck_users_email_lowercase"),
+        CheckConstraint(
+            "(terms_accepted_at IS NULL) = (accepted_terms_version IS NULL)",
+            name="ck_users_terms_accepted_with_version",
+        ),
+    )
 
     id: Mapped[int] = mapped_column(primary_key=True)
     cedula: Mapped[str] = mapped_column(String(13), unique=True, index=True)
@@ -59,3 +66,8 @@ class User(Base):
     # When the last verification link was issued: registration and every resend write it, so
     # a new link waits the configured interval (BE-64, ADR-0023). Empty: no link on record.
     verification_sent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
+    # When the account accepted the terms, and which version: only registration writes them.
+    # They are not data_consent, which is the Ley 1581 one (BE-74, ADR-0037). Empty: no
+    # acceptance on record, as in older accounts and in those a superadmin creates.
+    terms_accepted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
+    accepted_terms_version: Mapped[str | None] = mapped_column(String(40))
diff --git a/tests/test_email_case.py b/tests/test_email_case.py
index ff2d5e5..116de56 100644
--- a/tests/test_email_case.py
+++ b/tests/test_email_case.py
@@ -68,7 +68,9 @@ def _migrate(connection: Connection, step: str) -> None:
 
 
 def _checks(connection: Connection) -> list[str | None]:
-    return [check["name"] for check in inspect(connection).get_check_constraints("users")]
+    """Lists the CHECK under test if users has it; those of later migrations stay out."""
+    checks = inspect(connection).get_check_constraints("users")
+    return [check["name"] for check in checks if check["name"] == CHECK_NAME]
 
 
 def _add(connection: Connection, user: User) -> None:
diff --git a/tests/test_migration_terms_acceptance.py b/tests/test_migration_terms_acceptance.py
new file mode 100644
index 0000000..5b7a5b8
--- /dev/null
+++ b/tests/test_migration_terms_acceptance.py
@@ -0,0 +1,124 @@
+"""Tests for the BE-74 migration: the acceptance of the terms is born empty (ADR-0037).
+
+The migration runs on a SQLite database of its own, as the one of ADR-0023 does in
+test_migration_verification_sent_at.py: the accounts are written with the full schema, the
+downgrade removes the two columns and the upgrade adds them back, so the test reads what the
+upgrade leaves in existing rows. Empty means that no acceptance is on record.
+"""
+
+import runpy
+from collections.abc import Iterator
+from datetime import UTC, datetime
+from pathlib import Path
+
+import pytest
+from alembic.migration import MigrationContext
+from alembic.operations import Operations
+from sqlalchemy import Connection, create_engine, inspect, text
+from sqlalchemy.exc import IntegrityError
+from sqlalchemy.orm import Session
+
+from app.db.database import Base
+from app.models.user import UserRole
+
+COLUMNS = {"terms_accepted_at", "accepted_terms_version"}
+CHECK_NAME = "ck_users_terms_accepted_with_version"
+MIGRATION = (
+    Path(__file__).resolve().parents[1]
+    / "alembic"
+    / "versions"
+    / "b74c5e1d8a30_users_terms_acceptance.py"
+)
+
+
+def _migrate(connection: Connection, step: str) -> None:
+    """Runs upgrade() or downgrade() of the migration under test, with its own op."""
+    migration = runpy.run_path(str(MIGRATION))
+    with Operations.context(MigrationContext.configure(connection)):
+        migration[step]()
+
+
+def _columns(connection: Connection) -> dict[str, bool]:
+    """Maps each column of users to whether it admits NULL."""
+    columns = inspect(connection).get_columns("users")
+    return {column["name"]: column["nullable"] for column in columns}
+
+
+def _checks(connection: Connection) -> set[str | None]:
+    """Names the CHECK constraints of users."""
+    return {check["name"] for check in inspect(connection).get_check_constraints("users")}
+
+
+@pytest.fixture
+def pre_migration_db(make_user) -> Iterator[Connection]:
+    """A SQLite database of its own with three accounts, on the schema before the migration.
+
+    A pending tourist, a verified tourist and an admin: the upgrade invents no acceptance.
+    """
+    engine = create_engine("sqlite://")
+    with engine.connect() as connection:
+        Base.metadata.create_all(connection)
+        connection.commit()
+        with Session(connection) as session:
+            session.add_all(
+                [
+                    make_user(is_active=False),
+                    make_user(is_active=True, email_verified_at=datetime.now(UTC)),
+                    make_user(role=UserRole.admin, is_active=True),
+                ]
+            )
+            session.commit()
+        _migrate(connection, "downgrade")
+        connection.commit()
+        yield connection
+    engine.dispose()
+
+
+def test_migration_adds_the_columns_empty_in_every_row(pre_migration_db: Connection) -> None:
+    """Happy path: both columns come back nullable and NULL; the rows keep what they had."""
+    assert not COLUMNS & set(_columns(pre_migration_db))
+    rows = text("SELECT cedula, email, data_consent, email_verified_at FROM users ORDER BY id")
+    before = pre_migration_db.execute(rows).all()
+
+    _migrate(pre_migration_db, "upgrade")
+
+    columns = _columns(pre_migration_db)
+    assert {name: columns[name] for name in COLUMNS} == dict.fromkeys(COLUMNS, True)
+    acceptances = text("SELECT terms_accepted_at, accepted_terms_version FROM users")
+    assert pre_migration_db.execute(acceptances).all() == [(None, None)] * 3
+    assert pre_migration_db.execute(rows).all() == before
+
+
+@pytest.mark.parametrize(
+    "half",
+    ["terms_accepted_at = CURRENT_TIMESTAMP", "accepted_terms_version = 'borrador-1'"],
+    ids=["time-without-version", "version-without-time"],
+)
+def test_migration_adds_a_check_that_refuses_half_an_acceptance(
+    pre_migration_db: Connection, half: str
+) -> None:
+    """Unhappy path: the database refuses a time without its version, and the reverse."""
+    _migrate(pre_migration_db, "upgrade")
+
+    with pytest.raises(IntegrityError, match=CHECK_NAME):
+        pre_migration_db.execute(text(f"UPDATE users SET {half}"))
+
+
+def test_migration_downgrade_drops_only_its_columns_and_keeps_the_rows(
+    pre_migration_db: Connection,
+) -> None:
+    """Edge case: a stored acceptance goes away with its columns; the rest of users stays."""
+    _migrate(pre_migration_db, "upgrade")
+    pre_migration_db.execute(
+        text(
+            "UPDATE users SET terms_accepted_at = CURRENT_TIMESTAMP, "
+            "accepted_terms_version = 'borrador-1'"
+        )
+    )
+
+    _migrate(pre_migration_db, "downgrade")
+
+    assert not COLUMNS & set(_columns(pre_migration_db))
+    assert _checks(pre_migration_db) == {"ck_users_email_lowercase"}
+    assert "verification_sent_at" in _columns(pre_migration_db)
+    assert pre_migration_db.execute(text("SELECT count(*) FROM users")).scalar_one() == 3
diff --git a/tests/test_models_schema.py b/tests/test_models_schema.py
index b6d6311..a471039 100644
--- a/tests/test_models_schema.py
+++ b/tests/test_models_schema.py
@@ -84,6 +84,8 @@ EXPECTED: dict[str, dict[str, FrozenColumn]] = {
         "deleted_at": FrozenColumn(TZ, nullable=True),
         "email_verified_at": FrozenColumn(TZ, nullable=True),
         "verification_sent_at": FrozenColumn(TZ, nullable=True),
+        "terms_accepted_at": FrozenColumn(TZ, nullable=True),
+        "accepted_terms_version": FrozenColumn("VARCHAR(40)", nullable=True),
     },
     "tourist_services": {
         "id": FrozenColumn("INTEGER", primary_key=True),
@@ -160,7 +162,12 @@ EXPECTED_ENUMS: dict[str, list[str]] = {
 # The CHECK constraints, by table: alembic check does not compare them (ADR-0016), so this test
 # and pg_constraint on PostgreSQL are what notice one that goes missing.
 EXPECTED_CHECKS: dict[str, dict[str, str]] = {
-    "users": {"ck_users_email_lowercase": "email = lower(email)"},
+    "users": {
+        "ck_users_email_lowercase": "email = lower(email)",
+        "ck_users_terms_accepted_with_version": (
+            "(terms_accepted_at IS NULL) = (accepted_terms_version IS NULL)"
+        ),
+    },
     "tourist_services": {"ck_tourist_services_min_lead_days_at_least_one": "min_lead_days >= 1"},
     "service_availability_windows": {
         "ck_service_availability_windows_end_not_before_start": "end_date >= start_date"
````

### Anexo C — fase C (el texto y su ruta)

````diff
diff --git a/app/api/routers/user.py b/app/api/routers/user.py
index 6b3a194..05b8cec 100644
--- a/app/api/routers/user.py
+++ b/app/api/routers/user.py
@@ -11,7 +11,9 @@ from app.api.dependencies import (
 )
 from app.core.config import Settings, get_settings
 from app.core.email import send_verification_email
+from app.core.terms import CURRENT_TERMS, Terms
 from app.schemas.message import MessageResponse
+from app.schemas.terms import TermsResponse
 from app.schemas.token import TokenResponse
 from app.schemas.user import (
     UserCreate,
@@ -27,7 +29,7 @@ from app.services.user_service import UserService
 # -------------------------------------------------------------------
 # ROUTER SEGMENTATION (RBAC at the transport boundary, ADR-0012)
 # Each router's guard decides the role, once:
-#   - public_router: no auth dependency (registration, login, verification).
+#   - public_router: no auth dependency (terms, registration, login, verification).
 #   - self_service_router: requires an authenticated session; handlers inject
 #     the user only when the service needs the identity (audit, ABAC).
 #   - admin_router: requires admin/superadmin privileges; handlers inject the
@@ -64,6 +66,19 @@ superadmin_router = APIRouter(dependencies=[Depends(get_current_superadmin_user)
 # -------------------------------------------------------------------
 
 
+@public_router.get("/terminos", response_model=TermsResponse, status_code=status.HTTP_200_OK)
+async def get_current_terms() -> Terms:
+    """Public endpoint: the current terms and conditions, with their version.
+
+    The client shows the text and sends the version back when registering (ADR-0037). It
+    reads no database: the text is part of the code, the same in every environment.
+
+    Returns:
+        Terms: The version and the text; TermsResponse, the response_model, documents them.
+    """
+    return CURRENT_TERMS
+
+
 @public_router.post("/registro", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
 async def registrar_turista(
     usuario: UserCreate,
diff --git a/app/core/terms.py b/app/core/terms.py
new file mode 100644
index 0000000..2106abb
--- /dev/null
+++ b/app/core/terms.py
@@ -0,0 +1,45 @@
+"""The terms and conditions a tourist accepts when registering (BE-74, ADR-0037).
+
+The text and its version live together, in the code: the three environments serve the same one,
+and changing it is a commit and a deployment, never a setting. A new text always takes a new
+version: tests/test_terms.py keeps the fingerprint of every version ever served.
+
+The current text is a draft until ASOPRADO delivers its own. The text does not say so: its
+version does, and it tells the accounts that accepted the draft from those of the final text.
+"""
+
+from typing import NamedTuple
+
+
+class Terms(NamedTuple):
+    """One version of the terms and conditions.
+
+    Attributes:
+        version: Its name, stored with each acceptance (users.accepted_terms_version, 40
+            characters at most): "borrador-N" for a draft; for the final text, the day it takes
+            effect ("2027-02-01").
+        text: What the tourist reads: plain text, with a blank line between paragraphs.
+    """
+
+    version: str
+    text: str
+
+
+CURRENT_TERMS = Terms(
+    version="borrador-1",
+    text="\n\n".join(
+        (
+            "1. Si usted cancela una reserva que no ha pagado, no hay dinero que devolver ni "
+            "penalización.",
+            "2. Si usted cancela una reserva que ya pagó, se le devuelve el 80 % de lo que pagó "
+            "si cancela hasta 36 horas antes, y nada si cancela después. Las 36 horas se cuentan "
+            "hacia atrás desde las 23:59 del día anterior al de la reserva. Por ejemplo: para "
+            "una reserva del día 3 de un mes, el límite es el día 1 a las 11:59. El 80 % se "
+            "devuelve por la pasarela de pagos.",
+            "3. Si ASOPRADO cancela una reserva que usted ya pagó, se le devuelve el 100 % de lo "
+            "que pagó, por la pasarela de pagos, y se le avisa por correo electrónico.",
+            "4. Si usted borra su cuenta y tiene una reserva pagada, se trata como una "
+            "cancelación suya: se aplica la regla 2.",
+        )
+    ),
+)
diff --git a/app/schemas/terms.py b/app/schemas/terms.py
new file mode 100644
index 0000000..b742035
--- /dev/null
+++ b/app/schemas/terms.py
@@ -0,0 +1,16 @@
+from pydantic import BaseModel
+
+
+class TermsResponse(BaseModel):
+    """Body of GET /usuarios/terminos: the current terms and conditions (BE-74, ADR-0037).
+
+    Declared on BaseModel with no validators: an output DTO never re-applies input rules
+    (backlog A9).
+
+    Attributes:
+        version: What the registration sends back as accepted_terms_version.
+        text: Plain text for the end user, with a blank line between paragraphs.
+    """
+
+    version: str
+    text: str
diff --git a/tests/test_route_guards.py b/tests/test_route_guards.py
index 901e9a1..381eaee 100644
--- a/tests/test_route_guards.py
+++ b/tests/test_route_guards.py
@@ -98,6 +98,7 @@ _TOURIST_PAST_TOURIST_GUARD: dict[tuple[str, str], int] = {
 PUBLIC_ROUTES: frozenset[tuple[str, str]] = frozenset(
     {
         ("POST", "/usuarios/registro"),
+        ("GET", "/usuarios/terminos"),
         ("GET", "/usuarios/verificar-email"),
         ("POST", "/usuarios/reenviar-verificacion"),
         ("POST", "/usuarios/login"),
@@ -117,6 +118,7 @@ PUBLIC_ROUTES: frozenset[tuple[str, str]] = frozenset(
 # everywhere else. A guard would answer 401 first.
 _ANONYMOUS_ON_PUBLIC_ROUTE: dict[tuple[str, str], int] = {
     ("POST", "/usuarios/registro"): 422,
+    ("GET", "/usuarios/terminos"): 200,
     ("GET", "/usuarios/verificar-email"): 422,
     ("POST", "/usuarios/reenviar-verificacion"): 422,
     ("POST", "/usuarios/login"): 422,
diff --git a/tests/test_terms.py b/tests/test_terms.py
new file mode 100644
index 0000000..9ad4913
--- /dev/null
+++ b/tests/test_terms.py
@@ -0,0 +1,51 @@
+"""Tests for the current terms and conditions and the public route that serves them (BE-74).
+
+PUBLISHED_TERMS is the table that keeps text and version together (ADR-0037, point 3): a text
+changed without its version, or a version changed without its text, fails here.
+
+The fingerprint asserts on a text in Spanish for the end user, which AGENTS §5 forbids. It is a
+deliberate exception to that rule, and the only one: its purpose is that the text never changes
+without its version.
+"""
+
+from hashlib import sha256
+
+from sqlalchemy import String
+
+from app.core.terms import CURRENT_TERMS
+from app.models.user import User
+
+# SHA-256 of the text of every version ever served, by version. A new text adds a line; a line
+# already here never changes and never leaves: an account may have accepted that version.
+PUBLISHED_TERMS = {
+    "borrador-1": "0b0044bfb068ef4b4b1a5f23bdfcf4f8d4770275881d0880a66bf6972f74eb79",
+}
+
+
+def test_the_current_text_is_the_one_its_version_published() -> None:
+    """Unhappy path guarded: the text cannot change while its version stays."""
+    fingerprint = sha256(CURRENT_TERMS.text.encode()).hexdigest()
+
+    assert PUBLISHED_TERMS.get(CURRENT_TERMS.version) == fingerprint
+
+
+def test_no_two_versions_share_a_text() -> None:
+    """Unhappy path guarded: the version cannot change while its text stays."""
+    assert len(set(PUBLISHED_TERMS.values())) == len(PUBLISHED_TERMS)
+
+
+def test_every_version_fits_the_column_that_stores_it() -> None:
+    """Edge case: PostgreSQL refuses a longer value; SQLite, where the suite runs, does not."""
+    column_type = User.__table__.c.accepted_terms_version.type
+
+    assert isinstance(column_type, String)
+    assert column_type.length is not None
+    assert max(map(len, PUBLISHED_TERMS)) <= column_type.length
+
+
+async def test_the_route_serves_the_current_version_and_text_without_a_token(client) -> None:
+    """Happy path: 200 and exactly the two keys, with the text as it is stored in the code."""
+    response = await client.get("/usuarios/terminos")
+
+    assert response.status_code == 200
+    assert response.json() == {"version": CURRENT_TERMS.version, "text": CURRENT_TERMS.text}
````

### Anexo D — fase D (los cuerpos de los tests)

````diff
diff --git a/tests/test_auth.py b/tests/test_auth.py
index 615c9a4..6fb657d 100644
--- a/tests/test_auth.py
+++ b/tests/test_auth.py
@@ -12,6 +12,7 @@ from app.core.security import (
     create_verification_token,
     get_password_hash,
 )
+from app.core.terms import CURRENT_TERMS
 from app.main import app
 from app.models.audit import AuditAction, AuditLog
 from app.models.user import User, UserRole
@@ -24,6 +25,7 @@ USER_PAYLOAD: dict[str, Any] = {
     "phone": "3001234567",
     "password": "passwordSegura123",
     "data_consent": True,
+    "accepted_terms_version": CURRENT_TERMS.version,
 }
 PASSWORD = USER_PAYLOAD["password"]
 
diff --git a/tests/test_email_case.py b/tests/test_email_case.py
index 116de56..b0af439 100644
--- a/tests/test_email_case.py
+++ b/tests/test_email_case.py
@@ -24,6 +24,7 @@ from sqlalchemy.orm import Session
 from app.core.config import get_settings
 from app.core.exceptions import AlreadyExistsError
 from app.core.security import create_verification_token, get_password_hash
+from app.core.terms import CURRENT_TERMS
 from app.db.database import Base
 from app.models.audit import AuditLog
 from app.models.user import User, UserRole
@@ -46,6 +47,7 @@ REGISTRATION = {
     "last_name": "Perez",
     "password": PASSWORD,
     "data_consent": True,
+    "accepted_terms_version": CURRENT_TERMS.version,
 }
 
 MIGRATION = (
diff --git a/tests/test_user_response.py b/tests/test_user_response.py
index 5077ace..9e8d449 100644
--- a/tests/test_user_response.py
+++ b/tests/test_user_response.py
@@ -15,6 +15,7 @@ import pytest
 from sqlalchemy import func, select
 from sqlalchemy.ext.asyncio import AsyncSession
 
+from app.core.terms import CURRENT_TERMS
 from app.models.user import User, UserRole
 
 USER_RESPONSE_KEYS = {
@@ -37,6 +38,7 @@ REGISTRATION_PAYLOAD = {
     "phone": "3001234567",
     "password": "passwordSegura123",
     "data_consent": True,
+    "accepted_terms_version": CURRENT_TERMS.version,
 }
 
 
diff --git a/tests/test_verification_resend.py b/tests/test_verification_resend.py
index 018a151..169bfb9 100644
--- a/tests/test_verification_resend.py
+++ b/tests/test_verification_resend.py
@@ -15,6 +15,7 @@ from sqlalchemy import select
 
 from app.core.config import get_settings
 from app.core.security import EMAIL_VERIFICATION_SCOPE
+from app.core.terms import CURRENT_TERMS
 from app.main import app
 from app.models.audit import AuditLog
 from app.models.user import UserRole
@@ -150,6 +151,7 @@ async def test_registration_counts_as_the_first_link(client, mock_send_email):
         "phone": "3001234567",
         "password": "passwordSegura123",
         "data_consent": True,
+        "accepted_terms_version": CURRENT_TERMS.version,
     }
     registered = await client.post("/usuarios/registro", json=payload)
 
````

### Anexo E — fase E (el 409 y las etiquetas)

````diff
diff --git a/app/core/exceptions.py b/app/core/exceptions.py
index 302a244..a3563b3 100644
--- a/app/core/exceptions.py
+++ b/app/core/exceptions.py
@@ -332,6 +332,26 @@ class InvalidPaymentEventError(DomainError):
         super().__init__(detail)
 
 
+class TermsVersionNotCurrentError(DomainError):
+    """Signals that a registration accepts terms that are not the current ones (BE-74).
+
+    The same request is valid while its version is the current one, so the answer depends on
+    the state and not on what was sent: the global handler maps it to an HTTP 409 Conflict
+    response (ADR-0029, ADR-0037), and no account is created.
+
+    Attributes:
+        detail (str): Human-readable explanation of the refused version.
+    """
+
+    def __init__(self, detail: str):
+        """Initializes the error with a human-readable failure explanation.
+
+        Args:
+            detail (str): Reason exposed to the API consumer.
+        """
+        super().__init__(detail)
+
+
 class InvalidImageUrlError(DomainError):
     """Signals that an image URL is not an acceptable blob of the own storage account.
 
diff --git a/app/main.py b/app/main.py
index 4205713..5a20c3e 100644
--- a/app/main.py
+++ b/app/main.py
@@ -22,6 +22,7 @@ from app.core.exceptions import (
     PendingReservationExistsError,
     ReservationNotPayableError,
     StorageUnavailableError,
+    TermsVersionNotCurrentError,
     UnpaidReservationsCooldownError,
     UnsupportedMediaTypeError,
 )
@@ -49,7 +50,8 @@ async def validation_exception_handler(request: Request, exc: RequestValidationE
         "phone": "teléfono",
         "email": "correo electrónico",
         "password": "contraseña",
-        "data_consent": "aceptación de términos",
+        "data_consent": "tratamiento de datos personales",
+        "accepted_terms_version": "términos y condiciones",
         "name": "nombre del paquete",
         "base_price": "precio base",
         "party_size": "tamaño del grupo",
@@ -155,6 +157,7 @@ _DOMAIN_ERROR_STATUS: dict[type[DomainError], int] = {
     PendingReservationExistsError: status.HTTP_409_CONFLICT,
     UnpaidReservationsCooldownError: status.HTTP_409_CONFLICT,
     ReservationNotPayableError: status.HTTP_409_CONFLICT,
+    TermsVersionNotCurrentError: status.HTTP_409_CONFLICT,
 }
 
 
diff --git a/tests/test_domain_error_handler.py b/tests/test_domain_error_handler.py
index f9d3e65..8e162fc 100644
--- a/tests/test_domain_error_handler.py
+++ b/tests/test_domain_error_handler.py
@@ -21,6 +21,7 @@ from app.core.exceptions import (
     PendingReservationExistsError,
     ReservationNotPayableError,
     StorageUnavailableError,
+    TermsVersionNotCurrentError,
     UnpaidReservationsCooldownError,
     UnsupportedMediaTypeError,
 )
@@ -53,6 +54,7 @@ class UnknownDomainError(DomainError):
         (UnpaidReservationsCooldownError("cooldown"), 409),
         (ReservationNotPayableError("not payable"), 409),
         (InvalidPaymentEventError("event"), 400),
+        (TermsVersionNotCurrentError("terms"), 409),
     ],
 )
 async def test_known_domain_errors_map_to_documented_status(exc, expected_status):
````

### Anexo F — fase F (el registro exige la versión)

````diff
diff --git a/app/api/routers/user.py b/app/api/routers/user.py
index 05b8cec..e4cc49a 100644
--- a/app/api/routers/user.py
+++ b/app/api/routers/user.py
@@ -16,7 +16,7 @@ from app.schemas.message import MessageResponse
 from app.schemas.terms import TermsResponse
 from app.schemas.token import TokenResponse
 from app.schemas.user import (
-    UserCreate,
+    TouristRegistration,
     UserCreateByAdmin,
     UserLogin,
     UserRecoveryResponse,
@@ -81,7 +81,7 @@ async def get_current_terms() -> Terms:
 
 @public_router.post("/registro", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
 async def registrar_turista(
-    usuario: UserCreate,
+    usuario: TouristRegistration,
     background_tasks: BackgroundTasks,
     user_service: UserService = Depends(get_user_service),
     settings: Settings = Depends(get_settings),
@@ -94,7 +94,8 @@ async def registrar_turista(
     the email is dispatched, the service decides WHAT it carries.
 
     Args:
-        usuario (UserCreate): Validated payload describing the new tourist account.
+        usuario (TouristRegistration): Validated payload describing the new tourist account,
+            with the version of the terms its owner accepted.
         background_tasks (BackgroundTasks): Starlette task queue for email dispatch.
         user_service (UserService): Injected business-logic service.
         settings (Settings): Injected configuration; frontend_url is the base of the emailed link.
diff --git a/app/schemas/user.py b/app/schemas/user.py
index 7446c9a..7b1b1e8 100644
--- a/app/schemas/user.py
+++ b/app/schemas/user.py
@@ -127,6 +127,27 @@ class UserCreate(UserBase):
         return v
 
 
+class TouristRegistration(UserCreate):
+    """Body of POST /usuarios/registro: an account whose owner accepts the terms (BE-74).
+
+    The acceptance is here and not in UserCreate, so UserCreateByAdmin does not inherit it:
+    nobody accepts the terms for someone else (ADR-0037).
+
+    Attributes:
+        accepted_terms_version: The version the client showed and the tourist accepted. The
+            service refuses one that is not the current one.
+    """
+
+    accepted_terms_version: str = Field(
+        ...,
+        min_length=1,
+        description=(
+            "Versión de los términos y condiciones que el turista leyó y aceptó, tal como la "
+            "entrega GET /usuarios/terminos"
+        ),
+    )
+
+
 class UserCreateByAdmin(UserCreate):
     role: UserRole
     is_active: bool = False
diff --git a/app/services/user_service.py b/app/services/user_service.py
index 6ebea76..744d7dd 100644
--- a/app/services/user_service.py
+++ b/app/services/user_service.py
@@ -10,6 +10,7 @@ from app.core.exceptions import (
     InvalidCredentialsError,
     InvalidVerificationTokenError,
     NotFoundError,
+    TermsVersionNotCurrentError,
 )
 from app.core.security import (
     EMAIL_VERIFICATION_SCOPE,
@@ -18,11 +19,12 @@ from app.core.security import (
     get_password_hash,
     verify_password,
 )
+from app.core.terms import CURRENT_TERMS
 from app.models.audit import AuditAction
 from app.models.user import User, UserRole
 from app.repositories.user_repository import UserRepository
 from app.schemas.token import TokenResponse
-from app.schemas.user import UserCreate, UserCreateByAdmin, UserLogin, UserUpdate
+from app.schemas.user import TouristRegistration, UserCreateByAdmin, UserLogin, UserUpdate
 from app.services.audit_service import AuditService, changed_fields
 from app.services.user_access_policy import UserAccessPolicy
 
@@ -71,7 +73,7 @@ class UserService:
         self.audit_service = audit_service
         self.user_access_policy = user_access_policy
 
-    async def register_tourist(self, user_data: UserCreate) -> RegistrationResult:
+    async def register_tourist(self, user_data: TouristRegistration) -> RegistrationResult:
         """Registers a new tourist account and produces its verification token.
 
         The email dispatch is deliberately excluded: scheduling work belongs
@@ -79,23 +81,34 @@ class UserService:
         service decides what to send (the token) and persists the account.
         Registration counts as the first link sent: it stamps verification_sent_at, so a
         resend waits the configured interval (ADR-0023).
+        The accepted version of the terms has to be the current one, and it is stored with
+        the server's time in the same INSERT as the account. The CREATE audit row carries that
+        version and nothing else of the account (ADR-0037).
 
         Args:
-            user_data (UserCreate): Validated payload describing the new account.
+            user_data (TouristRegistration): Validated payload describing the new account.
 
         Returns:
             RegistrationResult: The persisted inactive account plus its
                 email-verification token.
 
         Raises:
+            TermsVersionNotCurrentError: When the accepted version is not the current one.
             AlreadyExistsError: When the email or cedula is already registered.
         """
+        if user_data.accepted_terms_version != CURRENT_TERMS.version:
+            raise TermsVersionNotCurrentError(
+                "Los términos y condiciones que aceptó no son los vigentes. "
+                "Léalos de nuevo y acéptelos para crear su cuenta."
+            )
+
         existing_user = await self.user_repo.get_user_by_email_or_cedula(
             email=user_data.email, cedula=user_data.cedula
         )
         if existing_user:
             raise AlreadyExistsError("Este usuario ya se encuentra registrado.")
 
+        now = datetime.now(UTC)
         new_user = User(
             cedula=user_data.cedula,
             email=user_data.email,
@@ -106,7 +119,9 @@ class UserService:
             role=UserRole.tourist,
             data_consent=user_data.data_consent,
             is_active=False,
-            verification_sent_at=datetime.now(UTC),
+            verification_sent_at=now,
+            terms_accepted_at=now,
+            accepted_terms_version=user_data.accepted_terms_version,
         )
 
         # 1. Persist the inactive user
@@ -118,6 +133,7 @@ class UserService:
             entity_id=saved_user.cedula,
             action=AuditAction.CREATE,
             performed_by=saved_user.cedula,
+            changes={"accepted_terms_version": saved_user.accepted_terms_version},
         )
 
         # 3. Generate the verification token (the transport decides when it is emailed)
diff --git a/tests/test_auth.py b/tests/test_auth.py
index 6fb657d..8c388cf 100644
--- a/tests/test_auth.py
+++ b/tests/test_auth.py
@@ -93,6 +93,106 @@ async def test_register_builds_the_verification_link_from_frontend_url(client, m
     )
 
 
+# ==========================================
+# BE-74: REGISTERING ACCEPTS THE CURRENT TERMS (ADR-0037)
+# ==========================================
+
+
+async def test_be74_registering_with_the_served_version_stores_its_time_and_version(
+    client, db_session
+):
+    """Happy path: the version the public route serves is accepted, and stored with the time."""
+    terms = (await client.get("/usuarios/terminos")).json()
+    before = datetime.now(UTC)
+
+    response = await client.post(
+        "/usuarios/registro", json={**USER_PAYLOAD, "accepted_terms_version": terms["version"]}
+    )
+
+    assert response.status_code == 201
+    assert not {"terms_accepted_at", "accepted_terms_version"} & set(response.json())
+    user = (await db_session.execute(select(User))).scalar_one()
+    assert user.accepted_terms_version == terms["version"]
+    # SQLite gives the time back without its zone; the app wrote it in UTC.
+    assert before <= user.terms_accepted_at.replace(tzinfo=UTC) <= datetime.now(UTC)
+
+
+@pytest.mark.parametrize("field", ["accepted_terms_version", "data_consent"])
+@pytest.mark.parametrize(
+    "sent", [{}, {"value": None}, {"value": False}], ids=["absent", "null", "false"]
+)
+async def test_be74_registering_without_an_acceptance_returns_422_and_names_it(
+    client, db_session, mock_send_email, field, sent
+):
+    """Unhappy path: each acceptance is required on its own, and the 422 names the missing one."""
+    payload = {key: value for key, value in USER_PAYLOAD.items() if key != field}
+    if sent:
+        payload[field] = sent["value"]
+
+    response = await client.post("/usuarios/registro", json=payload)
+
+    assert response.status_code == 422
+    [error] = response.json()["detalle"]
+    assert error["raw_field"] == field
+    assert field not in error["message"]
+    assert (await db_session.execute(select(User))).scalars().all() == []
+    mock_send_email.assert_not_called()
+
+
+async def test_be74_an_empty_version_returns_422(client, db_session):
+    """Edge case: an empty version, or one of blanks only, is no acceptance."""
+    for blank in ("", "  "):
+        response = await client.post(
+            "/usuarios/registro", json={**USER_PAYLOAD, "accepted_terms_version": blank}
+        )
+
+        assert response.status_code == 422
+        assert [e["raw_field"] for e in response.json()["detalle"]] == ["accepted_terms_version"]
+    assert (await db_session.execute(select(User))).scalars().all() == []
+
+
+async def test_be74_a_version_that_is_not_the_current_one_returns_409_without_account(
+    client, db_session, mock_send_email
+):
+    """Unhappy path: 409 with the domain error's body; no account, no audit row and no email."""
+    response = await client.post(
+        "/usuarios/registro", json={**USER_PAYLOAD, "accepted_terms_version": "otra-version"}
+    )
+
+    assert response.status_code == 409
+    body = response.json()
+    assert set(body) == {"detail"}
+    assert isinstance(body["detail"], str)
+    assert (await db_session.execute(select(User))).scalars().all() == []
+    assert (await db_session.execute(select(AuditLog))).scalars().all() == []
+    mock_send_email.assert_not_called()
+
+
+@pytest.mark.parametrize(
+    "extra",
+    [{}, {"accepted_terms_version": CURRENT_TERMS.version}],
+    ids=["not-sent", "sent-anyway"],
+)
+async def test_be74_a_tourist_a_superadmin_creates_has_no_acceptance(
+    client, db_session, persist_user, make_auth_headers, extra
+):
+    """Edge case: POST /usuarios/admin does not ask for the terms, nor accepts them for another."""
+    superadmin = await persist_user(role=UserRole.superadmin)
+    payload = {k: v for k, v in USER_PAYLOAD.items() if k != "accepted_terms_version"}
+
+    response = await client.post(
+        "/usuarios/admin",
+        json={**payload, "role": "tourist", "is_active": True, **extra},
+        headers=make_auth_headers(superadmin),
+    )
+
+    assert response.status_code == 201
+    stmt = select(User).where(User.cedula == USER_PAYLOAD["cedula"])
+    created = (await db_session.execute(stmt)).scalar_one()
+    assert created.role == UserRole.tourist
+    assert (created.terms_accepted_at, created.accepted_terms_version) == (None, None)
+
+
 async def test_verify_email_endpoint_activates_account(client, db_session, persist_user):
     """A valid verification token activates the account behind it."""
     user = await persist_user(is_active=False)
diff --git a/tests/test_user_service.py b/tests/test_user_service.py
index 75817ea..9dfbda8 100644
--- a/tests/test_user_service.py
+++ b/tests/test_user_service.py
@@ -15,6 +15,7 @@ from app.core.exceptions import (
     InvalidCredentialsError,
     InvalidVerificationTokenError,
     NotFoundError,
+    TermsVersionNotCurrentError,
 )
 from app.core.security import (
     EMAIL_VERIFICATION_SCOPE,
@@ -22,11 +23,12 @@ from app.core.security import (
     create_verification_token,
     get_password_hash,
 )
+from app.core.terms import CURRENT_TERMS, Terms
 from app.models.audit import AuditAction
 from app.models.user import UserRole
 from app.repositories.user_repository import UserRepository
 from app.schemas.user import (
-    UserCreate,
+    TouristRegistration,
     UserCreateByAdmin,
     UserLogin,
     UserUpdate,
@@ -37,7 +39,7 @@ from app.services.user_access_policy import UserAccessPolicy
 from app.services.user_service import RegistrationResult, UserService
 
 
-def _tourist_payload(**overrides) -> UserCreate:
+def _tourist_payload(**overrides) -> TouristRegistration:
     defaults = dict(
         cedula="1005911792",
         email="turista@example.com",
@@ -46,9 +48,10 @@ def _tourist_payload(**overrides) -> UserCreate:
         phone="3001234567",
         password="passwordSegura123",
         data_consent=True,
+        accepted_terms_version=CURRENT_TERMS.version,
     )
     defaults.update(overrides)
-    return UserCreate(**defaults)
+    return TouristRegistration(**defaults)
 
 
 def _admin_payload(**overrides) -> UserCreateByAdmin:
@@ -124,6 +127,7 @@ async def test_register_tourist_returns_registration_result(user_repo, audit_ser
         entity_id="1005911792",
         action=AuditAction.CREATE,
         performed_by="1005911792",
+        changes={"accepted_terms_version": CURRENT_TERMS.version},
     )
 
 
@@ -140,6 +144,23 @@ async def test_register_tourist_duplicate_raises_already_exists(user_repo, user_
     user_repo.create_user.assert_not_called()
 
 
+async def test_register_tourist_refuses_the_version_that_was_current_before(
+    monkeypatch, user_repo, audit_service, user_service
+):
+    """Edge case: the text changed after the client showed it; nothing is read or written."""
+    registration = _tourist_payload()
+    monkeypatch.setattr(
+        "app.services.user_service.CURRENT_TERMS", Terms(version="next", text="Another text.")
+    )
+
+    with pytest.raises(TermsVersionNotCurrentError):
+        await user_service.register_tourist(registration)
+
+    user_repo.get_user_by_email_or_cedula.assert_not_called()
+    user_repo.create_user.assert_not_called()
+    audit_service.log_transaction.assert_not_called()
+
+
 async def test_register_tourist_counts_as_the_first_link_sent(user_repo, user_service):
     """Edge case: registration stamps the send time, so a resend waits (ADR-0023)."""
     user_repo.get_user_by_email_or_cedula.return_value = None
````

### Anexo G — fase G (los README)

````diff
diff --git a/README.es.md b/README.es.md
index bdd8e56..80cc8ae 100644
--- a/README.es.md
+++ b/README.es.md
@@ -231,7 +231,8 @@ docker-compose exec web alembic upgrade head
 
 ### Rutas Públicas (No requieren token)
 
-* **`POST /usuarios/registro`**: Registro de usuarios exigiendo documento de identidad (`cedula`) y desencadenando el correo electrónico asíncrono de verificación.
+* **`GET /usuarios/terminos`**: Los términos y condiciones vigentes: `version` y `text` (texto plano). El cliente muestra el texto y devuelve la versión al registrar.
+* **`POST /usuarios/registro`**: Registro de usuarios exigiendo documento de identidad (`cedula`) y desencadenando el correo electrónico asíncrono de verificación. `accepted_terms_version` es la versión de los términos que el cliente mostró y el turista aceptó, aparte de `data_consent`, la autorización de datos personales: sin ella, 422; con una que no es la vigente, 409. En ningún caso se crea la cuenta (ADR-0037).
 
 
 * **`POST /usuarios/login`**: Retorna HTTP 403 si el usuario está inactivo, o HTTP 401 si las credenciales son inválidas.
@@ -250,7 +251,8 @@ docker-compose exec web alembic upgrade head
   "phone": "3111111111",
   "cedula": "1002345678",
   "password": "Ciscocisco123",
-  "data_consent": true
+  "data_consent": true,
+  "accepted_terms_version": "borrador-1"
 }
 
 ```
diff --git a/README.md b/README.md
index 5dc0343..b20ee0f 100644
--- a/README.md
+++ b/README.md
@@ -234,7 +234,8 @@ Run `git config blame.ignoreRevsFile .git-blame-ignore-revs` once per clone, so
 
 ###  Public Routes
 
-* **`POST /usuarios/registro`**: Registration enforcing national ID (`cedula`) and triggering the asynchronous verification email.
+* **`GET /usuarios/terminos`**: The current terms and conditions: `version` and `text` (plain text). The client shows the text and sends the version back when registering.
+* **`POST /usuarios/registro`**: Registration enforcing national ID (`cedula`) and triggering the asynchronous verification email. `accepted_terms_version` is the version of the terms the client showed and the tourist accepted, apart from `data_consent`, the personal data authorization: without it, 422; with one that is not the current one, 409. No account is created in either case (ADR-0037).
 
 
 * **`POST /usuarios/login`**: Returns HTTP 403 if the user is inactive or HTTP 401 for invalid credentials.
@@ -253,7 +254,8 @@ Run `git config blame.ignoreRevsFile .git-blame-ignore-revs` once per clone, so
   "phone": "3111111111",
   "cedula": "1002345678",
   "password": "Ciscocisco123",
-  "data_consent": true
+  "data_consent": true,
+  "accepted_terms_version": "borrador-1"
 }
 
 ```
````

## Enmiendas aprobadas

> Esta sección la escribe la sesión Mentor, al final del plan tal como lo entregó el planificador (10:25, hora del
> archivo; `md5` `19cec2d23812cb32cff5ab18428e6ceb`): de sus 1 836 líneas solo cambió la línea de estado de la cabecera.
> E1 rige sobre el cuerpo del plan y sobre las adendas de la verificación donde difieran.

### E1 — Aprobación: el plan como está, rehecho con la segunda adenda (23 dic 2026, 10:30)

Escrita por la sesión Mentor. **No vuelve al planificador:** no cambia ningún Anexo ni ninguna cifra (extraídos de este
archivo después de la enmienda, los siete Anexos son idénticos a los que llegaron).

**Texto de David, literal:**

~~~~
(10:30) apruebo be 74 asi como esta. avancemos con lo que sigue.
~~~~

**Qué aprueba.** El plan de las 10:25, que el planificador rehízo con la segunda adenda de la verificación: las
propuestas C1 a C13 como David las decidió a las 10:04 y a las 10:09 (secciones E y F de esa adenda); el texto de los
términos, que leyó entero antes de decidir; y **ADR-0037,** que la fase A escribe con `23 dic 2026` en el lugar de
`<fecha>`. De ese ADR, la sesión le llevó literales, antes de que aprobara, las cuatro frases que la segunda adenda
añadió (la hora de Colombia, la excepción a AGENTS §5, el borrador que el texto no nombra y las cancelaciones que
todavía no existen) y la línea de la auditoría; el resto lo había leído entero la sesión, que le dijo que coincide con
sus decisiones.

**Contraste de la sesión Mentor, de lectura** (regla de David del 17 dic; sin repetir la compuerta, que el planificador
corrió una vez sobre el estado final: 1570 passed, 99,39 %):

- El texto que arma `app/core/terms.py`, importado de una copia con los Anexos aplicados, es igual, carácter por
  carácter, al bloque de la segunda adenda (F1): cuatro párrafos, versión `borrador-1`. Su SHA-256,
  `0b0044bf…74eb79`, es la huella que lleva `tests/test_terms.py`.
- Los siete Anexos, extraídos de este archivo y aplicados en orden con `git apply` sobre una copia `git archive` de
  `cce75cf`, entran sin error y tocan 22 archivos distintos.
- Los Anexos B, D, E y G son idénticos, byte por byte, a los del plan de las 09:53 (commit `cce75cf`). En A, C y F
  cambia solo lo que nombra la segunda adenda: en A, las frases de F1, F2, F3 y F4; en C, el texto, su huella y dos
  docstrings; en F, la línea `changes={"accepted_terms_version": saved_user.accepted_terms_version}` de
  `register_tourist`, su docstring y la aserción de `tests/test_user_service.py`.
- El precedente que cita el punto 8 del ADR existe: `app/services/user_service.py:501`,
  `changes={"role": user_data.role.value}`.
- **No hecho:** la compuerta; la lectura línea por línea de los parches de `tests/` y de la migración; y los pasos de
  David, que no ejecutó nadie.

**Para quien ejecuta.** La fase A sustituye `<fecha>` por `23 dic 2026`. La aprobación se da también en la sesión de
Claude Code, remitiendo a la línea de estado de la cabecera y a esta enmienda.

### E2 — Opcional de la auditoría de la fase A: el commit `83b1865`, que no es del ítem, se nombra en el PR (23 dic 2026, 14:20)

Escrita por la sesión Mentor. **No vuelve al planificador:** no mueve ningún Anexo ni ninguna cifra. Cierra el único
opcional de las seis auditorías (`gaps.md`, fase A). David leyó este texto a las 11:26 y no lo objetó; a las 11:31 dijo
de dónde sale el commit y siguió con la fase B, y la sesión le dijo que lo colocaría en la pausa anterior a la fase G.

**Texto de David, literal:**

~~~~
(11:31) AHHH JAJAJA YA SE QUE PASO. ELOPCIONAL ES OTRA CONVERSACION QUE CORRIJIO UN DEFECTO CON EL SONIDO QUE HACE CLAUDE CODE CUANDO termina de hacer algo. por eso esta en español el commit. dicho eso, puedo seguir sin mas con la fase B?
~~~~

1. **"Texto para el PR" gana este párrafo,** después del que ya tiene:

   > **Lleva un commit que no es de BE-74:** `83b1865`, `fix(claude)`, tres líneas de `.claude/settings.json`. Los tres
   > hooks del flujo se llaman por `$CLAUDE_PROJECT_DIR` y no por una ruta relativa, que fallaba cuando la sesión
   > trabajaba fuera de la raíz. Lo hizo otra conversación de Claude Code, a pedido de David, para corregir el sonido
   > que avisa cuando Claude Code termina; quedó en esta rama porque era la que estaba abierta. No toca `app/`,
   > `tests/` ni `alembic/`. Su mensaje está en español, contra AGENTS §4; no se reescribe la historia para corregirlo.

2. **Los números 12 y 13 de la "Verificación final" no miran `.claude/`** y siguen dando 22 y vacío. Se añade:

   ```bash
   # 15. Lo que la rama lleva fuera del ítem → .claude/settings.json (83b1865, E2)
   git diff --name-only 1609492..HEAD -- .claude
   ```

   Medido por la sesión el 23 dic, sobre `fdb6944`: da esa línea y ninguna otra; y `git diff --name-only
   1609492..HEAD`, sin los archivos de `docs/`, daba solo ese archivo antes de la fase B.

### E3 — Los dos opcionales de la auditoría de la fase G, y los residuales R1, R2 y R4 (23 dic 2026, 15:31)

Escrita por la sesión Mentor, después de la última auditoría. **No vuelve al planificador:** no mueve ningún Anexo ni
ninguna cifra de la "Verificación final" (el número 9 sigue dando 2 y 2). David leyó los dos textos de abajo antes de
autorizarlos, y la sesión los colocó.

**Texto de David, literal:**

~~~~
(15:31) si, de acuerdo en todo contigo
~~~~

Respondía a tres preguntas de la sesión: si autorizaba la frase corregida de `README.es.md` y el texto de `AGENTS.md`;
si el primer opcional se quedaba en "Anotarlo donde se cambia el texto"; y si iba la fila BE-93 como se la proponía.

1. **Opcional 2, la frase de `README.es.md:235`.** "En ningún caso se crea la cuenta" pasa a "En ninguno de los dos
   casos se crea la cuenta". Es la única línea de `app/`, `tests/`, `alembic/` o los README que cambia después de la
   fase G. `README.md` no cambia.
2. **Opcional 1, la versión escrita a mano en el ejemplo de los dos README** (`README.md:258`, `README.es.md:255`):
   "Anotarlo donde se cambia el texto", sin test nuevo. Lo recogen el texto de `AGENTS.md` (punto 3) y la fila BE-93
   (punto 4). La otra opción, un test que compare el ejemplo con la versión vigente, no se eligió: sería una fase
   nueva después de la última auditoría.
3. **R1, el texto de `AGENTS.md` §3,** colocado después de "Reenvío del enlace". Es el del residual R1, con dos
   añadidos: la versión del cuerpo de ejemplo de los dos README entre lo que cambia con un texto nuevo; y que quien
   muestre la fecha la muestra en hora de Colombia.
4. **R2 y R4 van a una fila nueva, `(backlog BE-93)`,** en `B-FUTURO`, de severidad Media: el texto definitivo de
   ASOPRADO en lugar del borrador, con su versión, su huella y los README; y, sin decidir, si se vuelve a pedir la
   aceptación a quien aceptó una versión anterior.
5. **R3 y R7, como notas** en las filas BE-71, BE-72, BE-85 y BE-77. **R5, como nota** en la fila BE-74, sin fila
   propia. **R6,** hecho en este cierre.

**Medido por la sesión,** sobre copias de los archivos de `3b20436`: la frase del punto 1 aparece una vez en
`README.es.md` y, tras el cambio, el archivo difiere en esa sola línea; el texto del punto 3 entra después de la línea
83 de `AGENTS.md` y no toca ninguna otra; `scripts/check_docs.py`, exit 0, antes y después; y los siete Anexos,
extraídos de este archivo después de la enmienda, son idénticos a los que llegaron. **No medido:** la compuerta, que no
lee ninguno de esos dos archivos salvo por `check_docs`; la corre el CI del PR.
