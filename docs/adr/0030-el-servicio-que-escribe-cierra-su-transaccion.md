# ADR-0030 — El servicio que escribe cierra su transacción: unidad de trabajo para el código nuevo

- **Estado:** aceptado (David, 11 dic 2026, al aprobar el plan de BE-70)
- **Propuesta:** Claude, `plan-redactor` (11 dic 2026), sobre la decisión B1 de David en la adenda de la verificación
  de BE-70 (11 dic, 10:02) y la propuesta P2 del plan
- **Ubicación en el repo:** `docs/adr/0030-el-servicio-que-escribe-cierra-su-transaccion.md`
- **Origen:** backlog A3 (dentro de BE-70, sin plan propio) y BE-70; `docs/deuda/BE-70/verificacion.md` (A3, rincones
  5 y 6; adenda: A8, B1 y C2); `docs/deuda/BE-70/plan.md` (P2). Relación: ADR-0003, ADR-0011 (la suite sustituye
  `get_db`), ADR-0021 (un alta se audita después de guardar), ADR-0028 (las tres escrituras de una reserva). AGENTS §3
  ("Repositorios [...] nunca `commit()`; el código nuevo nace así").

## Contexto

Los repositorios confirman: hay seis `commit()` en `app/repositories/`, uno de ellos el de cada fila de auditoría
(`AuditRepository.create_audit_log`). Crear algo y auditarlo son dos transacciones, y si la segunda falla la primera
queda; en dos caminos la auditoría se escribe antes de guardar y su `commit()` confirma también la edición pendiente.
Crear una reserva escribe tres cosas que tienen que quedar juntas o no quedar: los vencimientos, la reserva y su fila
`CREATE` (ADR-0028, punto 11). David decidió que los seis `commit()` existentes se quedan, porque quitarlos cambia
cuándo se confirma una edición en dos caminos con 992 tests encima y el corte de código nuevo el 18 dic, y que solo
el código nuevo nace sin `commit()` (B1).

## Decisión

1. **Un repositorio nacido desde BE-70 añade y vuelca (`add`, `flush`) y nunca confirma.**
2. **El servicio que escribe cierra su transacción con una `UnitOfWork`** (`app/repositories/unit_of_work.py`), que
   envuelve la sesión de la petición: `commit()` al final del camino feliz, y `rollback()` cuando tiene que seguir
   usando la sesión después de un error (por ejemplo, para preguntar qué índice rechazó una fila). Si sale por una
   excepción sin confirmar, `get_db` cierra la sesión y lo no confirmado se descarta.
3. **Su auditoría se confirma con lo demás:** `AuditService.stage_transaction` añade la fila por
   `AuditRepository.add_audit_log`, sin `commit()`.
4. **Una sesión por petición:** la dependencia que construye el servicio da la misma sesión a sus repositorios y a su
   `UnitOfWork` (`get_reservation_service`).
5. **Lo que existe se queda** (B1): los seis `commit()` de los repositorios y `AuditService.log_transaction`, que
   confirma solo. La fila A3 del backlog sigue abierta para ellos.

## Consecuencias

- Si la fila de auditoría no se puede escribir, la reserva y los vencimientos tampoco quedan: lo prueban dos tests
  (con la tabla `audit_logs` borrada, la reserva sola y con un vencimiento).
- La frontera vive en el servicio, que la suite ejecuta; `get_db` no cambia, y la suite lo sustituye (ADR-0011).
- Dos estilos conviven hasta que A3 migre los repositorios existentes: quien escriba código nuevo usa este; quien
  toque uno viejo, el suyo.
- Una sesión que se deshace expira todas las filas cargadas, y una sesión asíncrona no puede recargarlas sin que se
  lo pidan: el servicio lee antes del `rollback()` los valores que va a necesitar.
- El servicio importa `IntegrityError` de SQLAlchemy para traducir la colisión (los contratos de capas lo permiten:
  solo prohíben FastAPI y Starlette).

## Alternativas consideradas

1. **Confirmar en `get_db`, después del `yield`.** Medida: con el alcance por defecto (`"request"`), el código
   posterior al `yield` corre después de enviar la respuesta, y el cliente recibe 201 aunque la confirmación falle.
   La documentación de FastAPI lo dice: "Normally the exit code of dependencies with yield is executed after the
   response is sent to the client". Además, la suite no ejecuta `get_db` (ADR-0011).
2. **`get_db` con `Depends(scope="function")`.** Medida: el cliente recibe 500 si la confirmación falla. No elegida:
   confirmaría en toda petición que usa la sesión, también en las rutas que hoy confirman por su cuenta, y la suite
   seguiría sin ejecutarlo.
3. **Confirmar en el router.** No elegida: el router solo orquesta (AGENTS §3).
4. **Dos transacciones: los vencimientos primero, la reserva y su fila después.** Medida: un vencimiento queda aunque
   la reserva falle; rompe "van juntas" (A8).
5. **Quitar ya los seis `commit()` existentes.** No elegida por David (B1).

## Evidencia

- Medido en copias del repositorio (plan de BE-70): las alternativas 1, 2 y 4, y los mutantes de la `UnitOfWork`.
- FastAPI, "Dependencies with yield", sección "Early exit and scope"
  (https://fastapi.tiangolo.com/tutorial/dependencies/dependencies-with-yield/), leída entera el 11 dic 2026.
- SQLAlchemy 2.0, "Session Basics", "When do I construct a Session, when do I commit it, and when do I close it?"
  (https://docs.sqlalchemy.org/en/20/orm/session_basics.html), leída entera el 11 dic 2026: "Keep the lifecycle of the
  session (and usually the transaction) separate and external", y en una aplicación web "call the Session.commit()
  method at the end of web requests that do POST, PUT, or DELETE".
