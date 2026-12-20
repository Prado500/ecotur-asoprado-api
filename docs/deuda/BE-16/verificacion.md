# Verificación — BE-16: pasarela de pagos (puerto, `FakeAdapter`, webhook idempotente, transiciones)

**Veredicto:** confirmada
**Fuente del ítem:** docs/backlog.md (fila BE-16, sección B; tag "Sprint planning"; sin sección en el informe de auditoría por ser `BE-nn`)
**Fecha:** 2026-12-18

## Qué describe el ítem
Un ítem de construcción, no de deuda en código existente: falta todo el módulo de pagos. Pide un puerto
`PaymentGateway` de dos sentidos (iniciar un pago; interpretar un evento), un `FakeAdapter` que también notifica, una
ruta de webhook idempotente (por id de transacción + estado) y las transiciones de estado de la reserva. Las notas de
David añaden reglas para la adenda (no pagar la reserva de un paquete desactivado ni una `pending` cuya fecha salió
de la franja; el pago tardío sobre una reserva vencida, sin decidir; una fila por intento de pago, también el
rechazado). El adaptador real es BE-27. La fila pide a esta verificación cinco cosas: confirmar que nada de pagos
existe, el mapa de archivos, el `grep` de `ReservationStatus.pending`, qué lectores y tests cuentan con que ninguna
reserva esté `confirmed`, y la línea base.

## Evidencia en el código

**1. Nada de pagos existe (grep global en `app/`, `tests/`, `alembic/`).**
- `grep -rniE "payment|pago|wompi|gateway|webhook|pasarela|checkout|transaction_id|refund|reembolso" app alembic tests --include=*.py`
  no devuelve ningún módulo, clase, ruta, modelo ni migración de pagos. Todas las apariciones son la "ventana de
  pago" de la reserva (`payment window`) que ya existe desde BE-70, o textos de `tests/test_check_docs.py`:
  - `app/core/config.py:56` — `reservation_payment_minutes: int = Field(default=30, gt=0)` (la ventana, no una pasarela).
  - `app/models/reservation.py:27-30` — docstring del enum: `pending: ... waiting for its payment`, `confirmed: Paid.`
  - `app/services/reservation_service.py:165` — `expires_at=now + timedelta(minutes=self.settings.reservation_payment_minutes)`.
  - `app/cli/expire_reservations.py:1`, `app/services/reservation_expiry.py:3,21`, `app/api/dependencies.py:98`,
    `app/api/routers/reservation.py:46,137`, `app/repositories/reservation_repository.py` (docstrings) — solo la ventana.
  - `tests/test_config.py:40,159`, `tests/test_reservations.py:110-144`, `tests/test_reservation_service.py:147-192` — la ventana.
  - `tests/test_check_docs.py:230,250,970-971` — cadenas `B-PAGOS` de fixtures del verificador de documentos.
- Directorios: `app/models/` = `audit, reservation, service, user`; `app/repositories/` = `audit_repository,
  reservation_repository, service_repository, unit_of_work, user_repository`; `app/services/` = `audit_service,
  availability_rules, reservation_expiry, reservation_service, superadmin_bootstrap, tourist_services_service,
  user_access_policy, user_service`; `app/api/routers/` = `audit, reservation, service, user`; `app/schemas/` sin
  `payment`. Ningún módulo de pagos.
- `app/models/__init__.py:7-19` — `__all__` sin ningún modelo de pago.
- `alembic/versions/` — 15 migraciones; cabeza `b81a3e6f0c52` (ninguna tiene `down_revision = 'b81a3e6f0c52'`);
  ninguna crea una tabla de pagos. El tipo `reservation_status` ya trae `confirmed` desde
  `alembic/versions/b19c3f5a7b32_reservations.py:21`.
- `app/core/config.py:40-73` (`Settings`) — ningún campo de pasarela (llave, secreto de firma, URL de retorno, plazo).
  `.env.example` — ninguna variable de pasarela (claves leídas: `POSTGRES_*`, `DATABASE_URL`, `JWT_*`, `ALGORITHM`,
  `ACCESS_TOKEN_EXPIRE_MINUTES`, `VERIFICATION_*`, `MAIL_*`, `AZURE_*`, `FRONTEND_URL`, `CORS_ORIGINS`,
  `RESERVATION_PAYMENT_MINUTES`, `UNPAID_RESERVATIONS_*`, `SUPERADMIN_*`).
- `app/main.py:137-153` (`_DOMAIN_ERROR_STATUS`) — 14 excepciones, ninguna de pagos; `app/core/exceptions.py`
  (clases en l.4-292) — ninguna de pagos.
- `tests/test_route_guards.py:40-61,95-108` — el inventario no tiene ninguna ruta de pago ni de webhook; las de
  reservas son `GET /reservas/`, `GET /reservas/por-estado` (admin), `POST /reservas/`, `GET /reservas/mias`
  (tourist) y `GET /servicios/{service_id}/disponibilidad` (pública).
- No hay ningún puerto ni adaptador en el código: `grep -rnE "Protocol|ABC|abstractmethod|class .*Adapter" app` no
  devuelve nada. El único adaptador externo es una clase concreta, `app/core/storage.py:33` (`AzureStorageClient`),
  inyectada por `app/api/dependencies.py:63` (`get_storage_client`); es el único precedente de integración externa.
- `app/models/audit.py:13-21` — `AuditAction` = `CREATE, UPDATE, SOFT_DELETE, RECOVER, ACTIVATE, DEACTIVATE`;
  ninguna acción de pago (el barrido audita el vencimiento como `UPDATE` con `{"status": {"old","new"}}`,
  `tests/test_reservation_service.py:47`).
- Dependencias: `pyproject.toml` no declara cliente HTTP propio (`aiohttp` está por Azure); `httpx==0.28.1` y
  `requests==2.34.2` solo aparecen en `constraints.txt` como transitivas. No afecta a BE-16 (sin red), sí a BE-27.

**2. Ningún código escribe `confirmed` ni `cancelled`.** Las dos únicas escrituras de `status` en `app/`:
- `app/services/reservation_service.py:162` — `status=ReservationStatus.pending,` (el alta).
- `app/repositories/reservation_repository.py:213` — `.values(status=ReservationStatus.expired)` (el barrido `expire_overdue`).
Las demás apariciones de `confirmed`/`cancelled` en `app/` son lecturas o definiciones: `app/models/reservation.py:15`
(`_HOLDS_ITS_DATE`), `:34-35`, `:55`, `:74-75` (enums); `app/repositories/reservation_repository.py:67`
(`_holds_its_date`), `:112-113` (grupo cancelado), `:137` (filtro por estado), `:437-438` (cuentas).

**3. El `grep` de `ReservationStatus.pending` que pide la fila (BE-70, residual R4), sobre el código de hoy.**
- `grep -rn "ReservationStatus.pending" app --include=*.py | grep -v "app/repositories/reservation_repository.py"`
  da **una línea**: `app/services/reservation_service.py:162` (el alta). Justificada: es la escritura al crear. La fila
  la cita como `:133` (cierre de BE-70); hoy es `:162`, mismo código desplazado.
- Dentro del repositorio excluido, la única aparición es `app/repositories/reservation_repository.py:18`
  (`_PENDING = ReservationStatus.pending`), que alimenta `_holds_its_date` (l.55-69), `_window_ended` (l.72-83),
  `_in_status` (l.134), `expire_overdue` (l.212), `has_unpaid` (l.230) y `count_expired_unpaid` (l.272).

**4. Lectores y tests que cuentan con que ninguna reserva esté `confirmed`.**
- Lectores de `app/`: **ninguno depende de ello en su lógica.** Todos ya tratan `confirmed` como viva sin mirar
  `expires_at`: `_holds_its_date` (`reservation_repository.py:66-69`), `_window_ended` (l.83, excluye `confirmed`),
  `count_expired_unpaid` (l.272, solo `pending`/`expired`), `expire_overdue` (l.212, solo `pending`), cuentas (l.437).
  Lo que sí lo da por hecho son **dos docstrings**, que quedarán falsos cuando exista el pago:
  - `app/schemas/reservation.py:225-226` — `before payments exist none is confirmed by the application (decision B2).`
  - `app/services/reservation_service.py:340-341` — `Before payments exist none is paid: in practice it tells live unpaid ones from expired ones (decision B2).`
- Tests: **ninguno depende de que la app no produzca `confirmed`**: las reservas `confirmed`/`cancelled` se siembran
  con la fábrica `tests/conftest.py:382-389` (`status: ReservationStatus = ReservationStatus.pending`) y se afirman
  como tales en `tests/test_reservation_counts.py:64,120,134,146`, `tests/test_reservation_listing.py:134-135`,
  `tests/test_own_reservations.py:6,20-21,273`, `tests/test_reservation_availability.py:57`,
  `tests/test_reservation_repository.py:155,175,184,198`, `tests/test_package_availability.py:462-522`,
  `tests/test_reservation_service.py:44,415`, `tests/test_expire_reservations_command.py:35`,
  `tests/test_reservations_schema.py:35-36,113,185-187,295,339`, `tests/test_models_schema.py:141,159`.
  Solo una docstring de test lo menciona: `tests/test_reservation_counts.py:3` (`the one that needs no payment (decision B2)`).

**5. Piezas existentes que el ítem reutiliza o con las que choca.**
- `app/services/reservation_service.py:143` y `:146` — `PackageNotBookableError` (paquete inactivo / fecha no
  ofrecida) al crear; la nota de David pide la misma guarda al pagar. `app/services/availability_rules.py:83`
  (`offers_day`) y `:45` (`check_availability`) deciden si una fecha está en la franja.
- `app/services/reservation_service.py:196` (`reservations_left_outside`) y `app/api/routers/service.py:212-215` —
  hoy informan de reservas que una edición deja fuera de la franja; son el caso "pending cuya fecha salió de la franja".
- `app/models/reservation.py:97-111` — índices únicos parciales: `uq_reservation_active_service_date`
  (`status IN ('pending','confirmed')`) y `uq_reservation_one_pending_per_user` (`status = 'pending'`). Pasar a
  `confirmed` una reserva `expired` cuya fecha ya tomó otra viola el primero (caso del pago tardío, sin decidir).
- `app/repositories/unit_of_work.py` y `app/services/reservation_expiry.py:18` (`stage_expiries`) — transacción del
  servicio (ADR-0030) y barrido que el pago tendría que respetar (no confirmar una `pending` vencida, ADR-0028 p. 7).
- `app/api/dependencies.py:91` (`get_reservation_service`) — donde se inyectaría el puerto.

## Ficheros afectados (mapa completo)
Archivos que el ítem tocaría (nada existe hoy; lo nuevo va marcado):
- `app/models/<pago>.py` (nuevo) — tabla de intentos de pago (una fila por intento, decisión de David del 3 dic).
- `app/models/__init__.py` — exportar el modelo nuevo en `__all__` (`tests/test_models_registry.py`).
- `app/models/reservation.py` — relación con los pagos y docstring de transiciones, si el diseño lo pide.
- `alembic/versions/<nueva>.py` (nuevo) — tabla de pagos, con `down_revision = 'b81a3e6f0c52'`.
- `app/repositories/<pago>_repository.py` (nuevo) — `add`/`flush`, sin `commit` (ADR-0030).
- `app/repositories/reservation_repository.py` — escritura `pending → confirmed` (o vía servicio), lectura con bloqueo.
- `app/services/<pago>_service.py` (nuevo) y el puerto `PaymentGateway` + `FakeAdapter` (ubicación a decidir: hoy
  no hay carpeta de puertos; el contrato de capas de `pyproject.toml` solo conoce `api|cli`, `services`,
  `repositories`, `models`).
- `app/services/reservation_service.py:340-341` y `app/schemas/reservation.py:225-226` — docstrings "before payments
  exist" que dejan de ser ciertas.
- `app/schemas/<pago>.py` (nuevo) — DTO de inicio de pago y del evento del webhook.
- `app/api/routers/<pago>.py` (nuevo) + `app/main.py` (import l.7, `include_router` l.221-224) — ruta de iniciar pago (turista) y
  webhook (pública, firmada).
- `app/api/dependencies.py` — proveedor del puerto (`FakeAdapter` por configuración).
- `app/core/exceptions.py` + `app/main.py:137-153` (`_DOMAIN_ERROR_STATUS`) — excepciones nuevas de pago (409 si
  dependen del estado, 400 si de lo enviado; ADR-0029).
- `app/core/config.py:40-73` + `.env.example` + `conftest.py` (raíz, `TEST_ENVIRONMENT`) + `tests/test_config.py` —
  campos nuevos de pasarela, si los hay (ADR-0013).
- `app/models/audit.py:13-21` — solo si se decide una acción de auditoría propia (hoy el cambio de estado es `UPDATE`).
- `tests/test_route_guards.py:40-61` (`PROTECTED_ROUTES`, `TOURIST_ROUTES`, `_TOURIST_PAST_TOURIST_GUARD`) y
  `:95-125` (`PUBLIC_ROUTES`, `_ANONYMOUS_ON_PUBLIC_ROUTE`) — inventario de las rutas nuevas (ADR-0012).
- `tests/test_reservation_counts.py:3` — docstring de test que dice "needs no payment".
- `docs/adr/NNNN-…pagos.md` (nuevo) — el ADR de pagos que la fila exige (ADR-0002 l.104: "ADR de pagos, pendiente").

## Rincones no mencionados por la fuente
- Dos docstrings de `app/` y una de tests afirman que no hay pagos (`app/schemas/reservation.py:225-226`,
  `app/services/reservation_service.py:340-341`, `tests/test_reservation_counts.py:3`): quedarán falsas.
- El índice `uq_reservation_active_service_date` (`app/models/reservation.py:97-104`) hace que confirmar una reserva
  `expired` cuya fecha tomó otra sea un `IntegrityError`, no una decisión de negocio: el caso del pago tardío choca
  con la base, no solo con la regla.
- No hay ningún puerto/`Protocol` en el código ni carpeta para adaptadores; el único adaptador externo
  (`app/core/storage.py:33`) es una clase concreta en `app/core`, fuera de los contratos de capas de import-linter.
- La línea que la fila cita como `app/services/reservation_service.py:133` es hoy `:162` (mismo código).

## Patrones de detección (copiables)
```bash
# 1. Nada de pagos existe (hoy solo devuelve la "payment window" y fixtures de test_check_docs)
grep -rniE "payment|pago|wompi|gateway|webhook|pasarela|checkout|transaction_id|refund|reembolso" app alembic tests --include=*.py
ls app/models app/repositories app/services app/api/routers app/schemas
# 2. Escrituras de status (hoy: reservation_service.py:162 pending, reservation_repository.py:213 expired)
grep -rnE "status\s*=\s*ReservationStatus|\.values\(status=" app --include=*.py
# 3. El grep de la fila (hoy: una línea, app/services/reservation_service.py:162)
grep -rn "ReservationStatus.pending" app --include=*.py | grep -v "app/repositories/reservation_repository.py"
# 4. Textos que dan por hecho que no hay pagos
grep -rniE "before payments|needs no payment" app tests --include=*.py
# 5. Inventario de rutas y mapa de errores
grep -nE "ProtectedRoute\(|\(\"(GET|POST|PUT|PATCH|DELETE)\"," tests/test_route_guards.py
grep -n "HTTP_" app/main.py
# 6. Cabeza de Alembic (hoy b81a3e6f0c52)
grep -l "down_revision.*'b81a3e6f0c52'" alembic/versions/*.py
```

## Línea base (`scripts/check.py` con el Python del venv por ruta, AGENTS §6)
- Base develop: `ad3f764` (refrescado con `git fetch origin`; `git merge-base HEAD origin/develop` = `git rev-parse origin/develop`)
- Comando: `./venv/Scripts/python.exe scripts/check.py` (salida 0)

```
=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```
- pytest: `1263 passed, 60 warnings in 56.93s` (0 failed)
- Cobertura total: `99.15%` (`Required test coverage of 92.0% reached. Total coverage: 99.15%`)
- ruff format: `102 files already formatted` · ruff check: `All checks passed!` (0 errores)
- mypy: `Success: no issues found in 97 source files` (0 errores)
- import-linter: `Contracts: 4 kept, 0 broken.` (Capas KEPT; servicios sin HTTP KEPT; repositorios KEPT; modelos y schemas KEPT)
- La compuerta pasa antes de tocar nada.

## Conclusión para el planificador
El plan construye desde cero: tabla de intentos de pago con su migración (sobre `b81a3e6f0c52`), repositorio sin
`commit`, servicio que cierra con `UnitOfWork`, el puerto `PaymentGateway` y el `FakeAdapter` (sin precedente de
puerto en el repo: el ADR de pagos debe decir dónde viven y si entran en un contrato de import-linter), las rutas
de iniciar pago y webhook en el inventario de `tests/test_route_guards.py`, y las excepciones en
`_DOMAIN_ERROR_STATUS`. La transición `pending → confirmed` debe decidir con `_holds_its_date`, nunca con la columna,
y aplicar al pagar las guardas de paquete inactivo/papelera y fecha fuera de franja. No debe tocar el adaptador real
(BE-27), cancelaciones (BE-71, BE-72), métricas de ingresos (BE-75) ni la consulta completa (BE-77). Riesgos: el pago
tardío sobre una `expired` choca con `uq_reservation_active_service_date` si la fecha ya la tomó otra (decisión
pendiente del ADR); la idempotencia del webhook necesita una restricción única en base, no solo en Python (ADR-0002);
y hay que corregir las docstrings "before payments exist" en el mismo PR.

## Adenda — decisiones de David antes de planear (18 dic 2026, de las 10:36 a las 11:31; escrita el 18 dic; sesión Mentor)

Resuelve lo que la conclusión deja abierto. Donde la "Conclusión para el planificador" y esta adenda difieran, rige la
adenda. El planificador toma como dadas las líneas que dicen "Decidido"; donde dice "propón", espera alternativas
medidas y la elección la aprueba David en el plan; lo demás (fases, tests, commits) es suyo. Regla del verificador: no
reescribir, añadir. **Veredicto aceptado: confirmada. Línea base aceptada:** `ad3f764`, con la compuerta completa en
verde (1263 passed · 99,15 % · ruff 0 en 102 · mypy 0 en 97 · 4 kept).

**Tu prompt no lee `docs/backlog.md` ni las bitácoras.** Por eso la sección A transcribe lo que David ya había
decidido en la fila BE-16 y en las filas que la citan (`docs/backlog.md:71`, `:74`, `:75`, `:85`, `:129`, `:135` y
`:204`). La sección B son sus decisiones del 18 dic. El texto literal de cada mensaje suyo está en
`docs/bitacora/2026-12-18.md`.

Contraste de la sesión Mentor contra el código de `9267660` (solo lectura; no repitió la compuerta, el `grep` global
de pagos ni las listas de líneas de tests de las líneas 79 a 86): coinciden las catorce excepciones de
`_DOMAIN_ERROR_STATUS`, las dos docstrings de `app/`, los dos índices únicos parciales, las cuatro rutas de reservas
del inventario, las quince migraciones y su cabeza, los cuatro contratos de `pyproject.toml:112-137`,
`app/core/storage.py:33`, `app/api/dependencies.py:63` y `:91`, y las dos escrituras de `status`. **Una precisión:**
la tabla `_DOMAIN_ERROR_STATUS` empieza en `app/main.py:139`; las líneas 137 y 138 son su comentario.

**Calibre de este ítem, según el mapa de archivos de la verificación: grande,** por siete archivos nuevos y una
docena que se tocan, con dinero y cambios de estado. **Medición decidida por David: completa** (B9).

### A. Decidido antes de esta adenda (transcrito de las filas del backlog y de los ADR)

- **A1. Qué contiene** (fila BE-16; `docs/PLAN.md:96`): un puerto `PaymentGateway` de dos sentidos (iniciar un pago;
  interpretar un evento), un `FakeAdapter` que también notifica, una ruta de webhook idempotente (por id de
  transacción y estado) y las transiciones de estado de la reserva. Todo local y sin red: el camino "la confirmación
  llega después" se ejercita con el `FakeAdapter`.
- **A2. Qué no contiene:** el adaptador real de Wompi (fila BE-27, bloque `B-WOMPI`); ninguna cancelación (filas
  BE-71 y BE-72); devolver dinero por la pasarela (fila BE-71; ver B1); las métricas de ingresos (fila BE-75); la
  consulta completa de una reserva (fila BE-77); y el cliente (fila FE-13).
- **A3. La transición** (ADR-0002, "Máquina de estados"): `pending`, con el pago aprobado, pasa a `confirmed`.
- **A4. No se paga la reserva de un paquete desactivado** (David, 30 nov).
- **A5. No se paga una `pending` cuya fecha salió de la franja del paquete durante su plazo** (David, 30 nov, 19:29):
  se prefiere impedir que el turista pague por un servicio en una fecha que ya no se ofrece.
- **A6. Cada intento de pago queda guardado, con su hora y su resultado, también el que el banco rechaza** (David,
  3 dic, 11:22). Su caso: una turista intenta pagar a las 10:05 y el banco la rechaza; lo intenta a las 10:20 y se
  aprueba; después reclama que le debitaron dos veces. Quien abra la reserva tiene que ver los dos intentos.
- **A7. Lo que debe poder consultarse del pago** (David, 1 dic, 11:11): si la reserva se pagó, cuándo, con qué medio
  de pago y en qué momento de su plazo. Este ítem lo guarda; mostrarlo es de la fila BE-77.
- **A8. Esos datos nacen en la migración de este ítem** (David, 1 dic, 12:10): el esquema de reservas no los trae.
- **A9. La forma del dato** (David, 1 dic, 12:10): su inclinación es una tabla de pagos propia, no columnas en la
  reserva; **y exige que quien lo proponga consulte fuentes de autoridad fiables y al día, y diga qué conviene en este
  caso y por qué.** Dicho por la sesión Mentor, no por David: con A6, eso pide una fila por intento.
- **A10. El turista puede volver a pagar una `pending` mientras no haya vencido** (David, 30 nov; fila FE-13).
- **A11. Quien lee una reserva decide por la hora, no por la columna** (ADR-0028, punto 7; `_holds_its_date`, en
  `app/repositories/reservation_repository.py`): la tabla puede decir `pending` de una reserva que ya venció. La
  tarea programada y cada creación pueden marcarla `expired` en cualquier momento (ADR-0032; `stage_expiries`).
- **A12. Reglas vigentes para el código nuevo:** un repositorio nuevo no confirma y el servicio cierra su transacción
  con `UnitOfWork`, con su auditoría dentro (ADR-0030); un rechazo que depende del estado es 409 y uno que depende de
  lo enviado, 400 (ADR-0029, que rige las rutas nacidas desde BE-70); el router arma la respuesta y declara su schema
  (ADR-0024); toda ruta nueva entra en el inventario de `tests/test_route_guards.py` (ADR-0012); cada cambio de
  estado deja su fila de auditoría y lo que no cambia nada no deja fila (ADR-0021); donde una respuesta muestra de
  quién es una reserva, lleva la cédula y nunca el id (ADR-0028, punto 13); y una variable nueva es un campo de
  `Settings`, con su línea en `.env.example` y su valor en el `conftest.py` de la raíz (ADR-0013).
- **A13. El conmutador entre el `FakeAdapter` y Wompi es un campo de `Settings`** (secuencia del bloque,
  `docs/PLAN.md:96`). Lo transcribe la sesión del plan de trabajo; no es una frase de David de hoy.

### B. Decidido por David el 18 dic

- **B1. El pago que se aprueba o se avisa con la reserva ya vencida** (de las 10:59 a las 11:09). Su caso: la
  reserva vence a las 09:15; la turista pagó a las 09:14; el aviso de aprobado entra a las 09:44.
  - Si ninguna otra reserva viva tiene esa fecha de ese paquete, **la reserva vencida pasa a `confirmed`.**
  - Si otra ya la tiene, **el intento queda guardado como aprobado y marcado por devolver, la reserva sigue vencida
    y este ítem no devuelve nada.** Devolver por la pasarela se construye en la fila BE-71, como trabajo que se le
    añade.
  - **Límite que el ADR declara:** hasta que exista BE-71, nadie devuelve ese pago de forma automática.
- **B2. El paquete en la papelera** (de las 11:13 a las 11:24). **Iniciar el pago de su reserva se rechaza,** como
  con el paquete desactivado (A4): no se mueve dinero y la reserva vence sola. **Si el pago se hizo antes de que el
  paquete fuera a la papelera y su aviso de aprobado llega después, la reserva no se confirma:** el pago queda
  guardado y marcado por devolver, con la misma marca de B1. Su razón: por algo el gerente o un admin retiró ese
  paquete. Una reserva que ya estaba `confirmed` cuando el paquete va a la papelera no es de este ítem (fila BE-71).
- **B3. Regla única** (11:27, a propuesta de la sesión): lo de B2 vale igual para el paquete desactivado (A4) y para
  la fecha que salió de la franja (A5). **Si al llegar el aviso de aprobado la reserva ya no se podía pagar, no se
  confirma y el pago queda por devolver; la única excepción es la de B1,** la reserva vencida cuya fecha sigue libre.
- **B4. Iniciar un pago sobre una `pending` cuyo plazo terminó se rechaza,** aunque la columna diga `pending`
  (11:27; sale de A11).
- **B5. Un intento que la pasarela rechaza deja la reserva `pending`;** se puede intentar otra vez hasta que venza, y
  cada intento queda guardado (11:27; sale de A6 y A10).
- **B6. Solo paga el turista dueño de la reserva** (11:27): ni otro turista ni una cuenta administrativa.
- **B7. El ADR de pagos lo dicta el plan y queda aceptado al aprobarlo** (11:27), con el siguiente número libre (hoy,
  el 0034). Lo escribe una fase del plan.
- **B8. Un solo ítem, con un punto de corte declarado** (11:31): una carpeta, un plan, un PR y una ronda de David
  contra PostgreSQL. El plan dice después de qué fase puede salir el PR sin deshacer nada si algo se complica.
- **B9. Medición completa del plan** (11:31), avisada antes por la sesión Mentor y decidida por David sabiendo que el
  plan puede tardar más de una hora: es la de la sección D.

### C. Propón (alternativas medidas; la elección la aprueba David en el plan)

Nada de esta sección es decisión de David: donde la sesión Mentor lee o sugiere algo, es suyo.

- **C1. La tabla de los intentos de pago** (A6 a A9): su nombre, sus columnas y sus restricciones, con las fuentes
  que David exige en A9. Tiene que poder guardar, por intento: su hora, su resultado, el medio de pago, el
  identificador que da la pasarela, el monto y la marca "por devolver" de B1 a B3 (el nombre de la marca es tuyo). Di
  qué garantiza la base y qué el código (ADR-0002: las invariantes críticas viven también en la base), y qué pasa
  con sus filas si se borra la de su reserva (ADR-0026 usa `ON DELETE RESTRICT` en `reservations`).
- **C2. El puerto y el `FakeAdapter`:** dónde viven (el código no tiene ningún puerto ni carpeta de adaptadores, y
  los contratos de `pyproject.toml` solo conocen `api | cli`, `services`, `repositories` y `models`) y si entran en
  un contrato de import-linter; la forma del puerto y del evento que entiende; con qué regla aprueba o rechaza el
  `FakeAdapter` y cómo notifica sin red; y el campo de `Settings` que elige el adaptador (A13).
- **C3. Las rutas:** sus nombres (en español, como sus vecinas, con parámetros en inglés), sus guards (iniciar el
  pago, de turista; el webhook, pública), qué responde la de iniciar (lo que el cliente necesita para llevar al
  turista a pagar) y cómo se sabe que un evento viene de la pasarela y no de un tercero, también con el
  `FakeAdapter`. Di qué responde el webhook a un evento repetido, a uno de un pago que no existe y a uno con la firma
  mal: una pasarela reintenta lo que no recibe un 200 (dato de Wompi, en D).
- **C4. Idempotencia y concurrencia.** Un mismo evento que llega dos veces, una tras otra y a la vez, cuenta una
  sola. Un aviso de aprobado puede coincidir con la tarea programada o con una creación que vence esa misma reserva
  (A11), y con otro turista que toma la fecha: di qué bloquea, en qué orden, y cómo decide "libre" en B1 sin leer el
  texto de un error (la verificación midió que el índice `uq_reservation_active_service_date` rechaza el segundo
  caso; ADR-0028, punto 11, ya resuelve una colisión así). Lo que la suite sobre SQLite no ve, a los pasos de David.
- **C5. El paso de `expired` a `confirmed`** de B1 no está en la máquina de estados de ADR-0002, y ADR-0028, punto
  7, dice que una `pending` cuyo plazo terminó "no tiene ninguna fecha". Di qué frases de esos dos ADR deja
  inexactas la decisión, y si el ADR nuevo los supersede en parte o los complementa (ADR-0009, punto 3). Busca cada
  frase, no solo esas dos. Comprueba además qué cuentan de una reserva revivida la espera por reservas sin pagar
  (`count_expired_unpaid`) y las cuatro consultas de ADR-0031.
- **C6. Los casos que cruzan dos reglas,** con tu lectura de B1 a B3 para que David la confirme: el aviso de
  aprobado de una reserva vencida, con la fecha libre, cuyo paquete está retirado o cuya fecha salió de la franja
  (lectura de la sesión: por devolver, porque B3 manda y B1 es su única excepción); un segundo pago aprobado sobre
  una reserva ya `confirmed` (lectura de la sesión: por devolver); y un evento de aprobado cuyo monto no coincide
  con el `total_amount` de la reserva.
- **C7. Los códigos de cada rechazo de la ruta de iniciar el pago** (ADR-0029): la reserva de plazo vencido (B4), la
  de un paquete desactivado o en la papelera (A4, B2), la de una fecha fuera de la franja (A5), la que ya está
  pagada, la que no existe y la de otro turista (B6). Ningún rechazo nombra a otra persona ni deja ver qué reservas
  existen (ADR-0029, puntos 3 y 4).
- **C8. La auditoría** (ADR-0021): qué fila deja la confirmación de una reserva, la de una revivida y un pago que
  queda por devolver, y quién figura como autor de cada una (ADR-0028, punto 9, usa `system` para lo que no hace una
  persona). Un intento rechazado no cambia la reserva: di si deja fila o basta su fila en la tabla de C1.
- **C9. El plazo de la pasarela frente al de la reserva.** La fila daba por sin leer qué plazo da la pasarela para
  completar un pago. Dato en D: Wompi admite una hora de vencimiento por pago. Di si el puerto la lleva.
- **C10. El punto de corte de B8** y si el esquema va en una migración o en varias.
- **C11. Los pasos de David contra PostgreSQL,** una ronda, después de la última fase de código: al menos, dos
  eventos iguales a la vez; un aviso de aprobado que coincide con el barrido de vencimientos; el caso de B1 con la
  fecha tomada, que tiene que rechazar el índice; y las comparaciones de hora hechas en SQL.
- **C12. Lo que este ítem le pide al cliente,** para la fila FE-13.

### D. Avisos para planear y ejecutar

- **Medición completa (B9),** como en BE-17, BE-70 y BE-82: en copias `git archive` del `HEAD`, nunca sobre el
  árbol, con `./venv/Scripts/python.exe` por ruta; RED y GREEN de cada fase; la compuerta completa del estado final
  **y la del estado en el punto de corte** (B8); los mutantes de cada fase en su copia; cada alternativa de C,
  medida; los comandos de la Verificación final; y los Anexos, extraídos de `plan.md`, aplicados en orden con
  `git apply` sobre una copia limpia. Una corrida a la vez. Declara qué mediste y qué no.
- **La cobertura no baja de 99,15 % en ninguna fase y los tests no bajan** (regla de David del 15 dic). La tabla del
  estado final lado a lado con la línea base no se pide en este ítem: el plan añade tests y no borra ninguno; si
  borraras o reescribieras alguno, dilo arriba del resumen.
- **Lo que no puedes medir:** nada contra la base de David. **No leas `.env`.** El ítem toca `app/models/` y
  `alembic/`: la migración se mide en SQLite, y su SQL para PostgreSQL, generado sin base, como hacen los tests de
  las migraciones que ya existen. Lo que escribas de PostgreSQL sin haberlo medido, márcalo "de memoria": en los
  pasos de David, solo lo que vaya en negrita detiene.
- **Los pasos de David** van para `cmd`: un comando por bloque y cada `set` en el suyo, líneas cortas, lo esperado
  aparte, la ventana de cada bloque dicha en él, y de un bloque que no imprime nada se dice qué hace. Ninguna clave
  ni token en lo que se pega (el token se comprueba con `echo [%TOKEN:~0,3%]`, que da `[eyJ]`, y dura 30 minutos).
  El primero comprueba, con una lectura desde la app y otra desde el contenedor, que las dos ven la misma base antes
  de cambiar nada. Un paso que cambia el `.env` lo comprueba con `findstr` antes de seguir, y uvicorn se reinicia
  tras el commit de cada fase. En su Windows un PostgreSQL instalado escucha en el puerto 5433 y `docker-compose.yml`
  reserva el 8000; su contenedor es `ecotur_postgres`, en el 5432, y su base está en la revisión `b81a3e6f0c52`.
- **Las fuentes del ADR:** ninguna se cita de memoria; cada una, leída entera o marcada como extracto, con su fecha
  de lectura. Bajo "decidido por David" va solo lo suyo: lo que diga la sesión Mentor o lo que propongas tú se
  atribuye a quien lo dice.
- **Datos de Wompi que la sesión Mentor leyó el 18 dic, en extracto** (una herramienta de consulta que resume la
  página y sirve una copia guardada sin fecha): si los usas, léelos enteros.
  - "Widget & Checkout Web" (https://docs.wompi.co/en/docs/colombia/widget-checkout-web/): un parámetro opcional
    `expiration-time`, en ISO 8601 y UTC, que entra en la firma de integridad; una referencia usada en un pago no se
    puede volver a usar; el resultado final se avisa por un evento.
  - "Events" (https://docs.wompi.co/en/docs/colombia/eventos/): el evento `transaction.updated` llega con un estado
    final (`APPROVED`, `DECLINED`, `VOIDED` o `ERROR`); quien lo recibe responde 200, y si no, Wompi reintenta a los
    30 minutos, a las 3 horas y a las 24 horas; la firma es un SHA256 de los campos que nombra
    `signature.properties`, la marca de tiempo y un secreto de eventos, y viaja en el cuerpo y en la cabecera
    `X-Event-Checksum`; la lista de campos puede cambiar.
  - Este ítem no llama a Wompi (A2). Los datos sirven para que el puerto y la tabla no haya que rehacerlos en BE-27.
- **Las tres docstrings que afirman que no hay pagos** (`app/schemas/reservation.py:225-226`,
  `app/services/reservation_service.py:340-341` y `tests/test_reservation_counts.py:3`) se corrigen en este ítem.
- **Los commits:** el contrato que nace es aditivo (rutas nuevas); un commit lleva `!` solo si cambia una ruta, un
  código o un cuerpo que ya existe (ADR-0025).
- **La viñeta de AGENTS §3** de este ítem la propones como residual; David la lee entera y la commitea después de la
  última auditoría.

### Fuera de este ítem

El adaptador real de Wompi (fila BE-27); devolver dinero por la pasarela y qué ve un admin al cerrar un paquete
(fila BE-71); las cancelaciones del turista (fila BE-72) y la de quien borra su cuenta (fila BE-85); los términos y
condiciones (fila BE-74); las métricas de ingresos (fila BE-75); la consulta completa de una reserva (fila BE-77);
el cliente (fila FE-13); `echo`, `lifespan` y el cliente de Azure (fila A5); y los seis `commit()` de los
repositorios anteriores a BE-70 (fila A3).
