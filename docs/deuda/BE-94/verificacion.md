# Verificación — BE-94: la auditoría no filtra por usuario, acción ni fechas, y no respeta la jerarquía

**Veredicto:** confirmada
**Fuente del ítem:** `docs/backlog.md:152` (§A, fila BE-94, con sus notas (a) a (d) del 26 dic); `docs/ERS.md:295-316` (HU-12); `docs/CONTEXT.md:483-486`
**Fecha:** 26 dic 2026

## Qué describe el ítem
`GET /auditoria/` filtra solo por tipo de elemento y por su identificador. La HU-12 pide además filtrar por usuario, por
acción y por rango de fechas (criterio 5), y que un superadmin vea todos los registros y un admin solo "los cambios al
portafolio y a las cuentas de Turistas" (criterio 6).

## Evidencia en el código
**Un solo lector.** `select(AuditLog)` aparece una vez en `app/`, y una sola ruta lo expone.
- `app/api/routers/audit.py:12-21` — recibe `limit`, `offset`, `entity_name` y `entity_id`; nada más.
- `app/api/routers/audit.py:7` — el guard de admin es la única comprobación de rol; el handler no recibe quién pregunta (`:27`).
- `app/services/audit_service.py:119-142` — delega sin regla; su docstring lo declara (`:127-129`).
- `app/repositories/audit_repository.py:45-48` — los dos únicos `where`. `:51` — ordena solo por `timestamp`.
- `app/services/user_access_policy.py:139` — `visible_roles` (ADR-0039) existe, y solo la usan los listados de cuentas (`app/services/user_service.py:449`).

**Medido** (copia `git archive` del `HEAD`, SQLite, ocho filas de los cuatro tipos):

| Petición | Respuesta |
|---|---|
| Un admin y un superadmin, sin parámetros | La misma: las ocho filas, también la del alta del superadmin y la del cambio a otro admin |
| `performed_by=…`, `action=CREATE`, `action=NOPE`, `date_from=2026-12-05`, `date_from=x` | 200 y las ocho filas: el parámetro se ignora sin aviso |
| `entity_name=` o `entity_id=` vacíos | 200 y las ocho: vacío equivale a no filtrar |
| `entity_name=user` (minúscula), `Nope`, o 5000 caracteres | 200 y lista vacía: es texto libre, sin lista cerrada ni largo máximo |
| `offset` = 2**63 - 1 | 200 |
| `offset` = 2**63 o 10**30 | `OverflowError` sin capturar: 500 |
| Carácter nulo en `entity_name` o `entity_id` | 200 en SQLite |

**Sin medir en PostgreSQL:** el carácter nulo. En otras rutas, con la misma clase de comparación, dio 500 allí
(`docs/deuda/BE-97/ronda-postgres.md`, apartado 5).

**Quién escribe filas: 18 sitios, cuatro tipos.** Es lo que la regla del admin tiene que clasificar.

| `entity_name` | Sitios | `entity_id` | Autor (`performed_by`) |
|---|---|---|---|
| `User` | 7: `app/services/user_service.py:151`, `:224`, `:325`, `:405`, `:498`, `:552`; `app/services/superadmin_bootstrap.py:66` | La cédula de la cuenta | La propia cuenta, un admin o un superadmin |
| `TouristService` | 5: `app/services/tourist_services_service.py:119`, `:191`, `:221`, `:255`, `:426` | El id del paquete | Un admin o un superadmin |
| `Reservation` | 3: `app/services/reservation_service.py:184`; `app/services/reservation_expiry.py:37`; `app/services/payment_service.py:261` | El id de la reserva | Un turista en el alta; `system` en el vencimiento y en la confirmación |
| `PaymentAttempt` | 3: `app/services/payment_service.py:173`, `:282`, `:298` | El id del intento | Un turista al iniciar; `system` con el aviso |

## Afirmaciones de la fila, contrastadas
| Afirmación | Resultado |
|---|---|
| La ruta recibe cuatro parámetros (`audit.py:10-22`) y su único control de rol es el guard (`:7`) | Cierta |
| El repositorio filtra solo por dos campos (`:46-48`) | Cierta; el bloque empieza en `:45` |
| (a) ADR-0039 es el precedente | Cierta, con una diferencia: allí la cuenta es la fila leída y su rol está en ella; aquí hay que buscarlo en `users` |
| (b) La fila de auditoría no guarda el rol de nadie (`app/models/audit.py:36-49`) | Cierta: ni el del autor ni el del afectado |
| (b) El título habla del autor y el criterio 6, del elemento afectado | Cierta, y las dos lecturas dan resultados distintos (P1) |
| (c) Cuatro `entity_name` | Cierta. El comentario de `app/models/audit.py:35` y la descripción de `audit.py:17` nombran solo dos |
| (d) `offset` sin máximo y dos textos que admiten el carácter nulo | Cierta: el `offset`, medido aquí; el carácter nulo se admite, y su 500 en PostgreSQL es inferencia |

## Ficheros afectados (mapa completo)
**`app/`**
- `app/api/routers/audit.py` — los parámetros, quién pregunta (`AdminDep`, ADR-0012 punto 5) y el docstring.
- `app/schemas/audit.py` — no hay DTO de consulta. El precedente es `PageQuery` (`app/schemas/reservation.py`), que ya limita `offset`.
- `app/services/audit_service.py` — `retrieve_audit_history` y su docstring.
- `app/repositories/audit_repository.py` — los filtros, la visibilidad y el orden.
- `app/services/user_access_policy.py` — la regla de qué ve cada rol (ADR-0012, punto 2).
- `app/api/dependencies.py:51-54` — si el servicio recibe la política. `AuditService(` se construye en 5 sitios de `app/` y 18 de `tests/`: un argumento obligatorio los toca todos.
- `app/main.py:47-75` — las etiquetas de los 422: faltan las de los parámetros de auditoría; `date_from` y `date_to` ya están.
- `app/models/audit.py:35` — comentario desactualizado.
- `alembic/` — ninguna migración, salvo que P2 pida guardar el rol. `performed_by` y `timestamp` ya tienen índice; `action`, no.

**`tests/`**
- `tests/test_audit.py` — el único que lee la ruta, además del inventario. Fallan 4 o 6 tests (tabla de sondas).
- `tests/test_user_access_policy.py` — la regla nueva. `tests/test_route_guards.py:54` — no cambia si la ruta y su guard siguen.

**Documentos** — `README.md:273` y `README.es.md:270`; un ADR si David lo decide (siguiente libre: 0041); `AGENTS.md` §3, que cambia un humano por PR.

## Rincones no mencionados por la fuente
1. **La paginación no es estable.** `app/repositories/audit_repository.py:51` ordena por `timestamp` sin desempate, y es el único
   listado paginado sin él: los de cuentas y reservas terminan en `id`. Hay empates reales: `timestamp` es `now()`, que en
   PostgreSQL es la hora de inicio de la transacción, y tres escritores guardan varias filas en una (vencimientos, alta de
   una reserva con su barrido, pago aprobado). Una página puede repetir u omitir una fila. El empate se midió en SQLite; el
   salto entre páginas no se ha reproducido.
2. **El rol de una cuenta cambia, y con él lo que un admin vería.** Medido con una sonda que usa el rol actual: al ascender a
   un turista a admin, sus filas anteriores desaparecen para el admin; al degradar a un admin a turista, aparecen las de
   cuando era admin, y también la del cambio de rol. Que la fila guarde el rol exige una migración, y las filas viejas no lo tendrían.
3. **Una fila puede apuntar a una cédula sin cuenta.** No hay clave foránea, y antes de ADR-0021 un alta fallida dejaba su
   `CREATE`. Con la regla por rol actual, un admin no la ve.
4. **Con la regla por elemento, la cédula de un superadmin sigue a la vista** en `performed_by`, cuando él cambió un paquete o
   una cuenta de turista. Un admin no la encuentra hoy en los listados de cuentas (ADR-0039).
5. **Un admin dejaría de ver los cambios a su propia cuenta** y los de otros admins, igual que en los listados.
6. **El precedente de fechas trae un defecto conocido.** `_creation_bounds` (`app/services/reservation_service.py:59-76`) falla con
   `9999-12-31` (`OverflowError`; fila BE-99). Copiarlo tal cual lo lleva a la auditoría.
7. **Fuera de este ítem:** `audit_logs.timestamp` admite `NULL` y `AuditLogResponse` no (`app/schemas/audit.py:29`): ya es `(backlog BE-30)`.
8. **Documentos por poner al día:** `docs/PLAN.md:97` y `docs/backlog.md:156` dicen que el PR de BE-98 está por abrir; el `HEAD` es su merge (#131).

## Patrones de detección (copiables)
Con Git Bash, desde la raíz. Entre paréntesis, lo que dan hoy.
```bash
# 1. Lectores de la tabla en la aplicación (1: audit_repository.py)
grep -rnE "select\(AuditLog\)" app --include=*.py
# 2. Filtros que faltan (hoy 0 líneas; tras el arreglo debe haber)
grep -nE "AuditLog\.(performed_by|action)|AuditLog\.timestamp (>=|<)" app/repositories/audit_repository.py
# 3. Orden sin desempate por id (1 línea; tras el arreglo, 0)
grep -nE "order_by\(AuditLog\.timestamp\.desc\(\)\)" app/repositories/audit_repository.py
# 4. Parámetros sueltos en la firma, sin DTO (4, todos en audit.py; tras el arreglo, 0)
grep -rnE "= Query\(" app/api --include=*.py
# 5. Tipos de elemento que escribe el código (7 User, 5 TouristService, 3 Reservation, 3 PaymentAttempt)
grep -rhoE 'entity_name="[A-Za-z]+"' app --include=*.py | sort | uniq -c
# 6. Quién usa la visibilidad por rol (la definición y user_service.py; la auditoría no)
grep -rn "visible_roles" app --include=*.py
# 7. Sitios que construyen el servicio (5 en app/, 18 en tests/)
grep -rn "AuditService(" app tests --include=*.py
```

## Línea base (`scripts/check.py` con el Python del venv por ruta, AGENTS §6)
- Base develop: `36b0c0b` (refrescada con `git fetch origin`; `git merge-base HEAD origin/develop` coincide, y es también el `HEAD`).
- Comando: `./venv/Scripts/python.exe scripts/check.py` → código de salida 0. La compuerta pasa antes de tocar nada.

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
- pytest: `1733 passed, 102 warnings in 70.05s (0:01:10)`; 0 failed.
- Cobertura total: 99.49% (`TOTAL 2035 8 314 4 99.49%`).
- ruff: `133 files already formatted`; `All checks passed!`.
- mypy: `Success: no issues found in 128 source files`.
- import-linter: `Contracts: 4 kept, 0 broken.` (las cuatro, KEPT).

## Lo que rompe cada cambio, medido
Dos copias desechables del `HEAD`, con los tests sin tocar y la suite completa en SQLite. No son una propuesta de diseño.

| Sonda | Fallan | Dónde |
|---|---|---|
| S1. Un admin ve solo paquetes y cuentas cuyo rol actual es turista | 6 | `tests/test_audit.py`: los 4 de `TestAuditServiceHistory`, `test_audit_trail_accessible_for_admin` y `test_audit_history_filters_by_entity_name_and_id` |
| S2. Dos filtros nuevos que el servicio pasa al repositorio | 4 | Los 4 de `TestAuditServiceHistory`, que fijan los argumentos exactos |

Los dos tests HTTP que caen en S1 leen como admin filas de cuentas que no existen (`entity_id` "1" y "2").

## Preguntas abiertas para David
Ninguna está decidida.
- **P1. ¿Qué rige para un admin, el elemento afectado o el autor?** El criterio 6 habla del elemento; el título de la fila, del autor.
  Por elemento, ve que un superadmin cambió un paquete; por autor, no lo ve.
- **P2. ¿Con qué rol se decide si una cuenta es de turista?** Con el actual (sin migración, con el efecto del rincón 2) o con el del momento.
- **P3. ¿Ve un admin las filas de `Reservation` y `PaymentAttempt`?** El criterio 6 no las nombra: al pie de la letra, no. Hoy las ve, y
  un admin sí lista las reservas (`GET /reservas/`). Resuelve también las de autor `system`, que solo existen en esos dos tipos.
- **P4. ¿Qué responde a un admin que filtra por algo que no ve?** El precedente de ADR-0039 es 200 y lista vacía.
- **P5. ¿Filtrar "por usuario" es por la cédula exacta del autor, o también por nombre o correo?** La fila solo guarda la cédula.
- **P6. ¿Ve un admin la cédula del superadmin que hizo el cambio?** (Rincón 4.) El criterio 2 pide que cada registro diga quién lo hizo.
- **P7. ¿Un `entity_name` desconocido sigue en 200 con lista vacía, o pasa a 422?** Pasarlo a 422 cambia el contrato.
- **P8. ¿Los días del rango son de Colombia, con los dos extremos incluidos y opcionales?** Es lo que hacen las reservas (ADR-0031).

## Conclusión para el planificador
- **Debe resolver:** los tres filtros en la consulta; la visibilidad por rol, decidida en la política y aplicada en la misma consulta,
  antes de cortar la página; el máximo de `offset` y el carácter nulo; y el desempate por `id`, sin el cual filtrar y paginar no es fiable.
- **No debe tocar:** los 18 sitios que escriben, la forma de `changes` (ADR-0021), el guard de la ruta ni el `NULL` de `timestamp` (BE-30).
- **Riesgos:** `entity_id` es texto y sirve a cuatro tipos: toda comparación con `users.cedula` tiene que ir junto a
  `entity_name = 'User'`, porque el id de un paquete puede coincidir con una cédula. El límite del rango no puede heredar el defecto de BE-99.
- **Contrato:** un admin deja de recibir filas que hoy recibe. El cliente tiene que saberlo, y conocer los nombres de los filtros.
- **Antes de planear** hacen falta P1, P2 y P3: cambian la consulta y deciden si hay migración. Las demás tienen precedente en el repositorio.

## Adenda — decisiones de David y calibre del plan (26 dic 2026; escrita por la sesión Mentor a las 16:40)

Rige sobre "Preguntas abiertas para David" y sobre la "Conclusión para el planificador" donde digan cosas distintas:
**P1 a P8 quedan decididas aquí.** Lo anterior no se toca. Tu prompt no lee `docs/backlog.md` ni las bitácoras: la
sección A transcribe lo ya decidido. El texto literal de cada mensaje de David está en `docs/bitacora/2026-12-26.md`.

Contraste de la sesión Mentor contra el código de `36b0c0b` (de lectura; no repitió la compuerta, los siete patrones, la
tabla de peticiones ni las sondas S1 y S2): coinciden `app/api/routers/audit.py:7` y `:12-21`,
`app/services/audit_service.py:119-142`, `app/repositories/audit_repository.py:45-51`, `app/models/audit.py:35-49`,
`app/schemas/audit.py`, `app/services/user_access_policy.py:139`, `app/schemas/reservation.py:92-103`, los 18 sitios que
escriben filas y `docs/ERS.md:309-312`.

### A. Decidido antes de este ítem (se transcribe; no se propone)
1. **El ítem:** la consulta filtra por quien hizo el cambio, por acción y por rango de fechas; un superadmin ve todos los
   registros y un admin, menos (fila BE-94, aprobada por David el 24 dic, 11:26; criterios 5 y 6 de la HU-12,
   `docs/ERS.md:309-312`).
2. **Qué ve cada rol es una regla de dato: la decide la política, y se aplica en la misma consulta, antes de cortar la
   página** (ADR-0012, punto 2; ADR-0039, punto 6).
3. **El rol lo sigue decidiendo el guard del router, y nadie lo repite;** la ruta recibe quién pregunta con `AdminDep`
   (ADR-0012, puntos 1, 3 y 5).
4. **El máximo de `offset` y el carácter nulo de los textos de `GET /auditoria/` se cierran en este ítem** (fila BE-99
   del backlog y enmiendas del plan de BE-97, 26 dic). El modelo es `PageQuery` (`app/schemas/reservation.py:92-103`) y el patrón de
   `search` (`app/schemas/user.py:251`).
5. **No se tocan** los 18 sitios que escriben filas ni la forma de `changes` (ADR-0021).
6. **El cliente lo lleva otra sesión,** en su repositorio; este ítem dice qué le pide.

### B. Decidido por David el 26 dic (16:35)
Literal: "de acuerdo con todos tus Recomendaciones". Las once, como se las llevó la sesión Mentor, con el caso y las
opciones delante:
1. **Rige el elemento afectado, no el autor (P1).** Un admin ve un cambio a un paquete o a una cuenta de turista, lo haya
   hecho quien lo haya hecho, también un superadmin. Es la letra del criterio 6.
2. **Una cuenta es de turista por su rol actual (P2).** Sin migración: la fila no guarda el rol de nadie. Lo que un admin
   ve cambia cuando cambia el rol de una cuenta (rincón 2), y se declara.
3. **Un admin ve también las filas de `Reservation` y de `PaymentAttempt` (P3),** con el autor que tengan, `system`
   incluido. Va más allá de la letra del criterio 6, y se declara.
4. **Quien filtra por algo que no ve recibe 200 y una lista vacía (P4),** como en ADR-0039, punto 5.
5. **"Por usuario" es el valor exacto de `performed_by` (P5):** una cédula o `system`. Ni nombre ni correo.
6. **Un admin ve la cédula de quien hizo el cambio, también la de un superadmin (P6).** Nada se oculta dentro de una fila
   que se ve.
7. **`entity_name` pasa a lista cerrada (P7):** los cuatro tipos que el código escribe. Otro valor, también vacío o en
   otra grafía, 422. Cambia el contrato.
8. **Las fechas son días de Colombia, con los dos extremos incluidos y opcionales (P8),** como las de creación de las
   reservas (ADR-0031).
9. **El orden termina en `id`** (rincón 1): `timestamp` descendente y, a igualdad, `id` descendente.
10. **Un ADR nuevo, el 0041,** con su texto literal en el plan.
11. **Una ronda de David contra su PostgreSQL local,** después de la última fase de código.

### C. Consecuencias que la sesión Mentor lee de lo anterior (David las confirma al aprobar el plan)
1. De B1, B2 y B3, **la regla entera:** un superadmin ve todas las filas. Un admin ve toda fila que no sea de `User`, y
   de las de `User`, solo aquellas cuyo `entity_id` es la cédula de una cuenta que hoy es de turista, esté o no en la
   papelera. Una fila de `User` cuya cédula no tiene cuenta (rincón 3) la ve solo un superadmin.
2. De C1 (rincón 5): **un admin deja de ver los cambios a su propia cuenta y a las de los demás admins.**
3. De A2: `visible_roles` ya dice qué roles de cuenta ve cada quien (ADR-0039). Di si la regla de C1 la reutiliza o por
   qué no. La comparación con `users.cedula` va siempre junto a `entity_name = 'User'`: el id de un paquete puede
   coincidir con una cédula.
4. De B6: **`AuditLogResponse` no cambia.**
5. De A4: los parámetros van en un DTO de consulta, y su forma es suya (422). `offset`, de 0 a 2**63 - 1; los textos, sin
   carácter nulo y con el largo de su columna como máximo (50).
6. De B5 y B7: `action` es `AuditAction`; una desconocida, 422. Di cómo se entera la lista cerrada de `entity_name` de
   un quinto tipo sin tocar los 18 sitios (A5).
7. De B8: un día de Colombia sobre `timestamp`, que se guarda con zona. Un rango con el inicio después del fin, 422. El
   precedente, `_creation_bounds` (`app/services/reservation_service.py:59-76`), falla con `9999-12-31` (rincón 6): aquí
   ese día no puede dar 500, y `reservation_service.py` no se toca. Las etiquetas `date_from` y `date_to` ya existen en
   `app/main.py:68-69`; faltan las de los parámetros nuevos.
8. De B1 y B7: **rompe el contrato de `GET /auditoria/`** (un admin recibe menos filas; un `entity_name` desconocido o
   vacío y un texto de más de 50 caracteres pasan de 200 a 422). **Un solo commit con `!`,** y el plan dice cuál.
9. De la sonda S1: caen seis tests de `tests/test_audit.py`, dos de ellos porque leen como admin filas de cuentas que
   no existen. Di arriba del resumen qué tests cambian; ninguno se borra y ninguna aserción se debilita.
10. `AuditService(` se construye en 5 sitios de `app/` y en 18 de `tests/`: si tu diseño le añade un argumento
    obligatorio, dilo en el resumen, con los sitios que toca.

### D. Calibre: chico, con una ronda al final (reglas de David del 17 y del 24 dic; dicho a David antes de sus decisiones)
Siete archivos de `app/` (ocho si el servicio recibe la política), dos de `tests/`, los dos README y un ADR. Sin
migración, sin dinero y sin concurrencia. Para el planificador:
- **Las fases justas,** de 5 archivos como mucho; se esperan tres: los filtros, la página y el orden; la jerarquía; y los
  documentos. Sin parches dictados ni Anexos, sin mediciones en copia, sin mutantes y sin lista de propuestas: lo que
  David deba decidir va en una línea del "Resumen para aprobación".
- **Los nombres son tuyos** (los parámetros, el DTO, el método de la política): los de las sondas no son una propuesta.
- **`Parada de David: sí` después de la última fase de código,** y solo en ella. La ronda es de solo lectura (`GET`),
  contra su PostgreSQL local; el guion lo escribe la sesión Mentor, y David lo corre con un comando. El plan dice qué
  tiene que mostrar: el carácter nulo en cada texto y un `offset` de 2**63, 422 y no 500 (hoy, sin medir allí); los
  extremos de un rango de fechas, con la zona; y lo que ven un admin y un superadmin sobre las filas que ya hay. Su
  constancia (`ronda-postgres.md`) se escribe en esa parada, antes de la fase de documentos.
- **Tests RED primero,** por caso: cada filtro solo y combinado; el autor `system`; una acción desconocida, 422; el
  `entity_name` desconocido, vacío y en minúscula, 422; el carácter nulo y el texto de 51 caracteres, 422 con su
  `raw_field`; `offset` de 2**63 - 1, 200, y de 2**63, 422; los dos extremos de un día de Colombia, el rango invertido y
  `9999-12-31`; dos filas con la misma hora, en orden de `id` y sin repetirse entre dos páginas; un superadmin ve todo;
  un admin ve los paquetes, las reservas, los pagos y las cuentas de turista, también una borrada, y no ve las de un
  admin, la suya, las de un superadmin ni la de una cédula sin cuenta; un paquete cuyo id coincide con la cédula de un
  admin se ve; un admin que filtra por la cédula de un admin, 200 y lista vacía; una página se llena con filas visibles
  (el corte va después del filtro); la cuenta que cambia de rol; y la regla de la política, en su test unitario. La
  ruta sigue en el inventario con su guard: turista, 403; sin token, 401.
- **La cobertura no baja** de 99,49 % **y los tests no bajan** de 1733.
- **Documentos:** **ADR-0041,** con su texto **literal** en el plan: qué decide (B1 a B9 y C1), que responde la pregunta
  abierta desde el 12 nov, lo que queda declarado (B2, B3, C2 y la fila sin cuenta) y sus alternativas (por autor; el rol
  del momento, con migración; solo lo que nombra el ERS; ocultar la cédula del autor; `entity_name` como texto libre).
  Las líneas de `README.md:273` y `README.es.md:270`. El comentario de `app/models/audit.py:35`, que nombra dos tipos de
  cuatro. Y, como residual, el texto para la viñeta de auditoría de `AGENTS.md` §3, que David lee y coloca la sesión
  Mentor.
- **Una sección corta "Lo que este ítem le pide al cliente":** los parámetros, con sus valores y sus 422; que un admin
  recibe menos filas, y cuáles; que `entity_name` vacío ya no equivale a no filtrar; y que el nombre de un autor se busca
  en `GET /usuarios/` y aquí se envía su cédula.
- **Residuales:** `timestamp` admite `NULL` `(backlog BE-30)`; el defecto de `_creation_bounds` en las reservas
  `(backlog BE-99)`; `action` no tiene índice; y lo que un admin ve cambia con el rol de la cuenta (B2).

### Fuera de este ítem
Guardar en la fila el rol del autor o el del afectado; filtrar por el nombre o el correo del autor; ocultar datos dentro
de una fila visible; los 18 sitios que escriben y la forma de `changes`; el `NULL` de `timestamp`; `reservation_service.py`;
índices nuevos; el cliente.
