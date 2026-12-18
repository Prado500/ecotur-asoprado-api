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
