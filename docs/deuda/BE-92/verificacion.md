# Verificación — BE-92: la antelación mínima de un paquete no se puede configurar

**Veredicto:** confirmada
**Fuente del ítem:** docs/backlog.md (fila BE-92, `:150`); criterio 4 de la HU-07 (`docs/ERS.md:190`). No remite a un tag del
informe de auditoría: no aplica.
**Fecha:** 2026-12-24

## Qué describe el ítem
`tourist_services.min_lead_days` existe, vale 1 por defecto y la leen la creación de una reserva y el calendario, pero
ninguna ruta la escribe ni la devuelve: solo cambia por SQL. Pide que el alta y la edición la reciban, con validación y
auditoría (ADR-0021), y que las respuestas de un paquete la muestren.

## Evidencia en el código
Lo que hay (la columna y quien la lee):
- `app/models/service.py:70` — `min_lead_days: Mapped[int] = mapped_column(server_default="1")`; `CHECK (min_lead_days >= 1)`
  en `:54-56`. No hay tope superior en la base.
- `app/services/reservation_service.py:141` — `check_reservation_day(day, today, package.min_lead_days)` (crear).
- `app/services/reservation_service.py:248-250` — `bookable_span(colombia_today(), package.min_lead_days)` (calendario).
- `app/services/availability_rules.py:104-128` y `:131-145` — la regla. Su docstring dice `no route writes it, so it is 1 in
  every package (ADR-0029)` (`:107-108`): deja de ser cierto con este ítem.

Lo que falta:
- `app/schemas/service.py` — ninguna aparición de `min_lead`. Sin el campo: `ServiceBase` (`:68-89`, del que hereda
  `ServiceCreate`), `ServiceUpdate` (`:232-253`), `ServiceListResponse` (`:150-170`) y `ServiceDetailResponse` (`:173-192`,
  del que hereda `ServiceUpdateResponse`, `:216`).
- `app/services/tourist_services_service.py:83-86` y `:333-338` — alta y edición copian solo lo que trae el DTO.

Comprobado ejecutando la API en una copia fuera del repositorio (SQLite de la suite):
- `POST /servicios/` con `min_lead_days: 5` → 201; se guarda 1, y la clave no sale en la respuesta ni en la fila `CREATE`.
- `PUT /servicios/{id}` con `min_lead_days` igual a `5`, `0`, `null` o `"x"` → 200 las cuatro; sigue en 1, sin fila de
  auditoría. **El cliente no recibe ningún aviso:** los DTO ignoran las claves desconocidas.

## Ficheros afectados (mapa completo)
Código, seguros:
- `app/schemas/service.py` — las cuatro clases donde falta (dos de entrada, dos de salida).
- `app/main.py:46-70` — `field_dict`: sin entrada, el 422 nombra al usuario `min_lead_days` en crudo.
- `app/services/availability_rules.py:107-108` — docstring que queda falso.

Código, según se decida:
- `app/services/availability_rules.py:121-124` y su docstring `:116-118`; `app/services/reservation_service.py:122` (docstring) —
  si el rechazo por antelación pasa a 409.
- `app/core/exceptions.py:213-223` y `app/main.py:155` — `PackageNotBookableError` ya da 409; solo cambian si se crea otra.
- `app/models/service.py:53-57`, migración nueva y `tests/test_models_schema.py:171` — solo si el tope va también en la base.

Código que no necesita cambio (comprobado en la copia con el campo en el DTO, opcional, `ge=1`, `le=365`):
- `app/services/tourist_services_service.py` — `model_dump`, `changed_fields` y la fila `CREATE` lo recogen solos: alta con 5 →
  auditada; `PUT` 7 → `{"min_lead_days": {"old": 5, "new": 7}}`; repetir 7 no deja fila; `0` y `null` → 422.
- `app/api/routers/service.py`, `app/repositories/service_repository.py` y `alembic/` (la columna ya existe).

Tests que fallan con el campo en las cuatro clases (medido: 10 casos en 5 funciones, por conjuntos exactos de claves):
- `tests/test_services.py:613-627` (`LIST_RESPONSE_KEYS` y derivados; se afirman en `:688`, `:735`, `:1369`) — 8 casos.
- `tests/test_services.py:486-496` — la fila `CREATE` exacta de `test_create_package_promotes_temporal_url`.
- `tests/test_package_availability.py:38-52` (`DETAIL_KEYS`, `UPDATE_KEYS`; se afirma en `:449`).

Tests que fallan además si cambia el código del rechazo (medido, dos variantes):
- 409 solo para un día posterior a hoy y anterior a la antelación (hoy y pasado siguen en 400): **uno**,
  `tests/test_availability_rules.py:192-196`.
- 409 para todo día anterior a la antelación, incluidos hoy y pasado: **seis** casos, en `tests/test_availability_rules.py`
  (`:178-196`), `tests/test_reservation_service.py:233-234` y `tests/test_reservations.py:181`.

Documentos que quedan falsos o incompletos:
- `README.md:311` y `README.es.md:308` — "antelación del paquete (1 día)"; sus cuerpos de ejemplo de `/servicios/`
  (`README.md:278-294`, `README.es.md:275-291`) no llevan el campo.
- `docs/adr/0029-*.md:57-60` (punto 6) y `:39-40` (punto 3); `docs/adr/0028-*.md:42` ("hoy, 1 en todos").

## Rincones no mencionados por la fuente
1. **Sin tope, un valor enorme rompe dos rutas.** Con 2 147 483 647 (máximo de `INTEGER`), `GET /servicios/{id}/disponibilidad`,
   pública, y `POST /reservas/` lanzan `OverflowError` sin tratar (`availability_rules.py:145`): por HTTP sería un 500.
   Con 2 900 000 no falla. Hoy solo se llega por SQL; con el campo abierto y sin tope, por la API.
2. **El horizonte ya pone un límite útil.** Con antelación 365 queda un solo día reservable; con 366, ninguno, y el paquete
   sigue activo (días medidos con el calendario; que siga activo, leído: nada lo desactiva; `availability_rules.py:18`).
3. **Subir la antelación no toca hoy ninguna reserva viva.** Medido: con una `pending` a 2 días y la antelación subida a 10, la
   edición responde `reservations_left_outside: []` y el turista puede iniciar el pago (201). `reservations_left_outside`
   (`reservation_service.py:214-220`) y `_still_offered` (`payment_service.py:62-67`) miran `offers_day`, que no lee la antelación.
4. **Franjas enteras dentro de la antelación.** Un paquete en `date_ranges` cuyas franjas caen todas antes de hoy más la
   antelación no se puede reservar y ninguna regla lo dice. ADR-0027, punto 4, ya acepta el caso de hoy ("impide
   reservarlo, no ofrecerlo"); con antelaciones mayores será más frecuente.
5. **Días de calendario, no horas.** El ERS dice "24 horas por defecto" (`:137-138`); el código cuenta días en Colombia. Ya
   está registrado para David `(CONTEXT §6)` y no bloquea.
6. **Decisiones anteriores que este ítem reemplaza:** "nadie la edita por ahora" (BE-19, adenda, decisión 4) y "un solo 400"
   porque "no se va a editar próximamente" (BE-70, adenda, B5).

## Patrones de detección (copiables)
```bash
# La deuda: vacío hoy; al cerrar, el campo en las dos clases de entrada y las dos de salida
grep -n "min_lead" app/schemas/service.py
# Todo el que la lee o la escribe
grep -rnE "min_lead_days|bookable_span|check_reservation_day" app tests alembic --include=*.py
# Frases que quedan falsas (hoy, 1 línea en app/ y 1 en cada README)
grep -rn "no route writes it" app --include=*.py
grep -nE "lead time \(1 day\)|antelación del paquete \(1 día\)" README.md README.es.md
# Etiqueta en español del 422 (vacío hoy)
grep -n "min_lead" app/main.py
# Conjuntos exactos de claves que hay que ampliar
grep -nE "(LIST_RESPONSE|DETAIL_RESPONSE|UPDATE_RESPONSE|DETAIL|UPDATE)_KEYS = " tests/test_services.py tests/test_package_availability.py
```

## Línea base (`scripts/check.py` con el Python del venv por ruta, AGENTS §6)
- Base develop: `2353859` (`git fetch origin` sin error; `git merge-base HEAD origin/develop` es ese mismo commit)
- Comando: `./venv/Scripts/python.exe scripts/check.py` (salida redirigida a un archivo) → código de salida 0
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
- pytest: `1570 passed, 68 warnings in 68.39s (0:01:08)` (0 failed)
- Cobertura: `Required test coverage of 92.0% reached. Total coverage: 99.39%`
- ruff format: `125 files already formatted` · ruff check: `All checks passed!`
- mypy: `Success: no issues found in 120 source files`
- import-linter: `Contracts: 4 kept, 0 broken.` (los cuatro KEPT)

## Conclusión para el planificador
- **Resolver:** el campo en las dos clases de entrada (en `ServiceUpdate` con `NoExplicitNull`: la columna es NOT NULL, ADR-0020)
  y en las dos de salida, sin validadores en estas (A9); la etiqueta del 422; el docstring y los README que quedan falsos.
  No hace falta migración, ruta ni cambio en el servicio de paquetes, salvo que el tope vaya también en la base.
- **Decide David antes del plan:** (1) si el rechazo sigue en 400 o pasa a 409, y si hoy y los días pasados siguen en 400;
  (2) el tope: hace falta alguno (rincón 1), y 365 es el último valor que deja un día reservable; (3) si subir la antelación
  deja intactas las reservas vivas, que es lo que ya pasa; (4) si el campo es opcional en el alta, con 1 por defecto (el
  ERS habla de un valor por defecto), u obligatorio como el modo.
- **Documento:** ADR-0029, punto 6, pide revisarse. Un addendum no puede invertir un punto (ADR-0009, punto 3): pasar a 409
  invierte el "un solo 400" de los puntos 3 y 6; quedarse en 400 cambia solo su razón.
- **No tocar:** `offers_day`, `reservations_left_outside`, el pago, el horizonte, ni la cuenta por días de calendario.
- **Riesgos:** opcional en el alta, el cambio de contrato es aditivo; obligatorio, rompe a quien crea paquetes (commit con
  `!`). La pantalla la lleva la sesión del cliente. Es un ítem chico: los tests que caen están contados arriba.

---

## Adenda — decisiones de David y calibre del plan (24 dic 2026; escrita por la sesión Mentor a las 14:22)

Rige sobre la "Conclusión para el planificador" de arriba donde digan cosas distintas. Lo anterior no se toca.

### A. Decidido antes de este ítem (se transcribe; no se propone)
1. El alta y la edición de un paquete reciben la antelación mínima, con validación y con su fila de auditoría
   (ADR-0021), y las respuestas de un paquete la muestran (fila BE-92, `docs/backlog.md:150`).
2. La antelación se sigue contando en días de calendario de Colombia. La frase "24 horas" del ERS la revisa David y no
   es de este ítem (David, 24 dic, 08:51).

### B. Decidido por David el 24 dic (14:16, 14:21 y 14:32)
1. **El rechazo de una fecha que no cumple la antelación se queda en 400.** Literal: "se queda en 400 y va a donde se
   consolidan esos codigos de respuesta http". `check_reservation_day` no cambia de excepción ni de código, y ningún
   test de rechazo cambia. Va en dos sitios: un **addendum fechado a ADR-0029** (su punto 6 decía que se revisaría si
   una ruta llegaba a escribir la columna: ya la escribe, y el 400 se mantiene a sabiendas, por ahora) y una nota en
   `(backlog BE-83)`, la fila que alinea esos códigos, que escribe la sesión Mentor al cerrar el ítem.
2. **Tope: 365,** en el DTO y no en la base. Es el último valor que deja un día reservable, porque el horizonte es de
   365 días (`app/services/availability_rules.py:18`). Fuera de rango, 422. Sin migración y sin `CHECK` nuevo.
3. **Subir la antelación no toca las reservas vivas.** Literal: "que el que alcanzo a comprar con la antelacion
   previamente configurada se le respete y pueda hacerlo". No se tocan `offers_day`, `reservations_left_outside` ni el
   pago.
4. **En el alta el campo es opcional, y sin él el paquete nace con 1.** Literal: "nos vamos con opcional, 1 por
   defecto". El cambio de contrato es aditivo: ningún commit lleva `!`.
5. **El paquete que la antelación dejaría sin ninguna fecha reservable se resuelve en este ítem, y no en una fila
   aparte.** Literal (14:32): "4 no es fila aparte se resuelve deuna con lo que mas haga sentido y mejor me deje enuna
   live demo". **Cómo, elegido por la sesión Mentor por ese encargo, y que David confirma al aprobar el plan:** la
   petición que fija la antelación (un alta o una edición que envían `min_lead_days`) se rechaza con 400 si, con el
   modo y las franjas con que el paquete quedaría, ningún día que ofrece se puede reservar desde hoy: ninguno entre
   hoy más la antelación y hoy más 365. El mensaje le dice al admin qué hacer: ampliar las fechas o bajar la
   antelación. Su caso: un paquete con una sola franja, del 1 al 5 de enero, al que hoy se le pone antelación 30. Un
   paquete en `always` nunca cae en esto, porque el tope es 365. La petición que no envía el campo no se juzga: sigue
   valiendo que hoy se puede abrir (ADR-0027, punto 4), y los paquetes guardados no cambian. Va con las reglas que
   dependen de hoy o de lo guardado (`app/services/availability_rules.py`, `BusinessRuleViolationError`, 400, como
   las demás de las rutas de paquetes). Pocos días reservables, pero alguno, no se rechaza ni se avisa. **Rige sobre
   lo que dice arriba la verificación de que el servicio de paquetes no cambia:** con esta regla, sí.

### C. Consecuencias que la sesión Mentor lee de lo anterior (David confirmó las tres primeras a las 14:32)
1. El mínimo es 1: un 0 o un negativo es 422 (la base ya lo exige con `ck_tourist_services_min_lead_days_at_least_one`).
2. En `ServiceUpdate` el campo va con `NoExplicitNull`: ausente significa "no cambia", y un `null` explícito es 422
   (ADR-0020), como `party_size` (`app/schemas/service.py:247`).
3. El 422 nombra el campo en español: la etiqueta de `field_dict` (`app/main.py`) es "antelación mínima".
4. Las dos clases de salida llevan el campo sin validadores (A9, `AGENTS.md` §3).

### D. Calibre: chico (regla de David del 24 dic, `docs/sesiones/mentor.md` 2.4)
Un campo y una regla, sin migración, sin dinero y sin concurrencia. Para el planificador:
- **Plan de una página,** con las fases justas; se esperan dos o tres (los schemas con sus tests; la regla del punto B5 con
  los suyos; los documentos). Sin parches
  dictados ni Anexos, sin mediciones en copia, sin mutantes y sin lista de propuestas: si ves algo que David deba
  decidir, va en una línea del "Resumen para aprobación".
- **Tests RED primero,** los de tu plantilla, por caso: el campo se guarda y sale en el alta y en la edición; 0, 366 y
  `null` son 422; sin el campo, el alta guarda 1; la edición que lo cambia deja su fila de auditoría con el valor
  anterior y el nuevo, y la que no lo cambia no deja fila; con el campo enviado, un alta o una edición que dejaría el
  paquete sin ningún día reservable es 400, no guarda nada y no deja fila; la misma petición sin el campo se acepta,
  como hoy; y un paquete en `always` con 365 se acepta. Y los 10 casos que caen por conjuntos exactos de claves
  (líneas 50 a 53 de arriba) se ajustan en la misma fase que añade el campo.
- **Ninguna fase lleva `Parada de David: sí`:** nada de este ítem lo ve solo PostgreSQL.
- **La cobertura no baja** de la línea base (99,39 %).
- **Documentos:** la frase y el cuerpo de ejemplo de `README.md` y `README.es.md`; el docstring de
  `app/services/availability_rules.py:107-108`; un **ADR nuevo, corto,** para la antelación configurable (su rango, su
  valor por defecto, el `null`, las reservas vivas que se respetan y la regla del punto B5), porque una regla nueva no
  cabe en un addendum (ADR-0009); y el addendum de ADR-0029 (punto 6), que remite a él. Los dos textos van **literales**
  en el plan, para que David los lea antes de aprobar. Di en una línea si la frase de ADR-0028 (`:42`) necesita el suyo.
- **Una sección corta "Lo que este ítem le pide al cliente":** el campo, opcional, de 1 a 365, en el alta y en la
  edición; sale en todas las respuestas de un paquete; fuera de rango, 422; y reservar una fecha que no cumple la
  antelación sigue respondiendo 400; y fijar una antelación que deja el paquete sin fechas reservables responde 400,
  con un mensaje para mostrarle al admin. David la pasa a la sesión del cliente.
- **Residuales:** el tope vive solo en el DTO (por SQL se puede superar, como hoy); y la nota de `(backlog BE-83)`.

### Fuera de este ítem
Migración o tope en la base; pasar el rechazo a 409; avisar de las reservas vivas al subir la antelación; mostrar en
las respuestas la primera fecha reservable de un paquete; contar en horas.

---

## Adenda 2 — decisiones de David sobre el plan (24 dic 2026, 15:10; escrita por la sesión Mentor a las 15:11)

Rige sobre la primera adenda y sobre el plan entregado a las 14:41 (`md5` `51689846230dc0d5de1dd78311f03da0`), que se
commitea tal como llegó antes de rehacerlo. Lo anterior no se toca.

### E. Se queda como lo propone el plan
1. Las decisiones B1 a B4 de la primera adenda, la fase A con sus tests, la estructura de la fase de documentos, las
   frases de los README salvo el código que nombran, y que ADR-0028 no necesita addendum.
2. **El addendum de ADR-0029, con su texto:** reservar una fecha que no cumple la antelación sigue respondiendo 400
   (B1). Es una regla anterior, no un rechazo nuevo.
3. Los residuales: la nota de `(backlog BE-83)`, el tope solo en el DTO y la línea de `AGENTS.md` §3, que es de David.

### F. Lo que cambia, con la frase literal de David
1. **En la edición, la regla nueva se juzga solo si la antelación cambia.** Literal: "pues sobre 1: nos vamos con solo
   si cambia." En el alta se juzga si la petición envía `min_lead_days`; en la edición, si lo envía con un valor
   distinto del guardado. Un formulario que reenvía el paquete entero no tropieza con ella. Test nuevo: una edición que
   reenvía la misma antelación y cambia otra cosa, sobre un paquete que ya no tiene ningún día reservable, responde 200.
   Fuera del bloque para el cliente la frase "enviarlo solo si el admin lo cambió": puede reenviarlo siempre.
2. **El rechazo nuevo responde 409, no 400.** Literal: "sobre 2: vamos con el 409. fin." Es lo que pide ADR-0029,
   punto 2 ("para todo rechazo nuevo de una ruta existente"). Con una **excepción de dominio nueva** (no
   `BusinessRuleViolationError`, que es 400; ni `PackageNotBookableError`, que habla de reservar una fecha), con su
   docstring y registrada en `_DOMAIN_ERROR_STATUS` en la misma fase que la crea (`AGENTS.md` §3). El nombre lo propones
   tú. Consecuencias en el plan: ADR-0038 **ya no supera** a ADR-0029 (fuera su línea "Supersede parcialmente", y la
   línea Estado de ADR-0029 no se toca: de ese archivo solo cambia el addendum, sin su paréntesis sobre la línea
   Estado); su punto 4 dice 409 y nombra la excepción; entre sus consecuencias, que `POST /servicios/` y
   `PUT /servicios/{id}` responden 400 a sus reglas anteriores (ADR-0027, punto 6) y 409 a esta, hasta
   `(backlog BE-83)`; y su alternativa 3 pasa a ser "400, como las demás reglas de esas rutas", no elegida por David.
   Los README, el bloque para el cliente y el mensaje de commit dicen 409.
3. **Un test que ata los dos 365.** Literal: "sobre 3: ok con el test." `MAX_LEAD_DAYS` (el tope del DTO) y
   `OFFER_HORIZON_DAYS` (`app/services/availability_rules.py:18`) valen lo mismo, y un test lo afirma: los schemas no
   pueden importar de los servicios (`pyproject.toml:133-138`), así que nada más los mantiene iguales.
4. **Los textos de ADR-0038 y del addendum, aceptados con esos cambios.** Literal: "sobre 4, ok con los textos del adr,
   pero ten en cuenta el 409". El punto 4 de ADR-0038 y su viñeta "Límites declarados" quedan así, con 409 y la
   excepción nueva donde hoy dicen 400 y `BusinessRuleViolationError`:
   - Punto 4: "**La petición que fija la antelación se rechaza si deja el paquete sin ningún día reservable:** ninguno
     de los que ofrece, con el modo y las franjas con que quedaría, entre hoy más la antelación y hoy más 365. En el
     alta se juzga si la petición envía `min_lead_days`; en la edición, si lo envía con un valor distinto del guardado.
     Responde 409 (la excepción nueva), antes de cualquier cambio o llamada al CDN. No cuenta si un día ya está
     reservado. La petición que no la fija no se juzga: hoy se puede seguir abriendo (ADR-0027, punto 4)."
   - Límites declarados: "Reenviar el mismo valor no se juzga: un formulario que reenvía el paquete entero no tropieza
     con esta regla. Recortar las franjas sin cambiar la antelación, o el paso de los días, pueden dejar un paquete
     sin días reservables, como antes. Por SQL se puede superar el tope."

### G. Para rehacerlo
- Cambia solo lo que nombra esta adenda. Calibre chico, como antes: sin Anexos, sin mediciones y sin mutantes.
- Cada fase, de cinco archivos como mucho: si la excepción y su registro no caben en la fase de la regla, van en una
  fase propia, antes. Ninguna fase lleva `Parada de David: sí`.
- La "Verificación final" se recalcula: su comando 8 ya no puede excluir `app/core`, y un comando comprueba que la
  excepción nueva está registrada con 409.
- Los dos textos de ADR van literales y enteros. En "Lo que confirmas al aprobar", solo lo que sea nuevo.
- Arriba del resumen, la lista de lo que cambió respecto al plan anterior.
