# ADR-0041 — La auditoría se filtra por autor, acción y días, y un admin no ve los cambios a cuentas administrativas

- **Estado:** aceptado (David, 26 dic 2026, al aprobar el plan de BE-94)
- **Propuesta:** Claude, `plan-redactor` (26 dic 2026), sobre las decisiones de David del 26 dic (la adenda de la
  verificación de BE-94)
- **Ubicación en el repo:**
  `docs/adr/0041-la-auditoria-se-filtra-y-un-admin-no-ve-los-cambios-a-cuentas-administrativas.md`
- **Origen:** backlog BE-94; HU-12, criterios 5 y 6 (`docs/ERS.md`). Relación: ADR-0012 (el guard decide el rol; la
  política, el dato), ADR-0021 (qué guarda cada fila), ADR-0025 (el commit que rompe un contrato), ADR-0028 (el autor
  `system`), ADR-0031 (los días de Colombia) y ADR-0039 (qué cuentas ve cada quien). No supera a ninguno.

## Contexto

`GET /auditoria/` filtraba solo por tipo de elemento y por su identificador, e ignoraba sin aviso cualquier otro
parámetro. La HU-12 pide filtrar también por usuario, acción y fechas, y que un admin vea solo "los cambios al portafolio
y a las cuentas de Turistas". Un admin veía todo, también los cambios a un superadmin: si debía verlos era una pregunta
abierta desde el 12 nov. Desde ADR-0039 tampoco encuentra esas cuentas en los listados. La fila guarda la cédula del
autor y la del afectado, y el rol de ninguno.

## Decisión

1. **Un superadmin ve todas las filas. Un admin ve toda fila que no sea de una cuenta, y de las de cuentas, solo las de
   quien hoy es turista,** esté o no en la papelera. Rige el elemento afectado, no el autor: un admin ve lo que un
   superadmin le cambió a un paquete o a un turista.
2. **La política dice de qué roles ve cambios cada quien** (`roles_visible_in_audit`), con la regla de los listados de
   cuentas, y el repositorio lo aplica en la misma consulta, antes de cortar la página. La cédula se busca en `users` solo
   para las filas de `User`: el id de un paquete puede coincidir con una cédula.
3. **Quien filtra por algo que no ve recibe 200 y una lista vacía.**
4. **Dentro de una fila visible no se oculta nada,** tampoco la cédula del superadmin que hizo el cambio.
5. **Los filtros son opcionales y se combinan:** `performed_by`, el valor exacto (una cédula o `system`); `action`;
   `entity_name`; `entity_id`; `date_from` y `date_to`, días de Colombia, los dos incluidos.
6. **`entity_name` es una lista cerrada, `AuditedEntity`:** `User`, `TouristService`, `Reservation` y `PaymentAttempt`. Otro
   valor, también vacío o en otra grafía, es 422. Un test la compara con los tipos que escribe el código.
7. **También son 422** una acción desconocida, un rango invertido, un texto con el carácter nulo o de más de 50 caracteres
   y un `offset` de más de 2**63 - 1. Un `entity_id` o un `performed_by` vacíos no filtran.
8. **El orden es `timestamp` descendente y, a igualdad, `id` descendente.** Las filas de una transacción comparten la hora,
   y sin desempate una página puede repetir u omitir una.

## Consecuencias

- **Rompe el contrato de `GET /auditoria/`** (el commit lleva `!`): un admin recibe menos filas, y un `entity_name` vacío o
  desconocido o un `entity_id` de más de 50 caracteres pasan de 200 a 422.
- **Un admin deja de ver los cambios a su propia cuenta** y a las de los demás admins.
- **Un admin ve también las reservas y los pagos,** que el criterio 6 no nombra. Va más allá de su letra, a propósito: ya
  lista las reservas de la plataforma.
- **Lo que un admin ve cambia con el rol de la cuenta.** Si un turista pasa a admin, sus filas dejan de verse, también las
  anteriores; si un admin pasa a turista, aparecen las de cuando era admin y la del cambio de rol.
- **Una fila de `User` cuya cédula no tiene cuenta la ve solo un superadmin.** Pueden existir de antes de ADR-0021, cuando
  un alta fallida dejaba su fila.
- **Un tipo nuevo de elemento lo ve un admin,** mientras nadie decida otra cosa: quien lo añada a la lista tiene que
  decidirlo.
- `action` no tiene índice, y no se añade ninguno.

## Alternativas consideradas

1. **Decidir por el autor.** No elegida: ocultaría a un admin lo que un superadmin le cambió a un paquete, y el criterio 6
   habla del elemento.
2. **El rol del momento del cambio.** No elegida: exige una migración y tocar lo que escribe filas, y las filas que ya
   existen no lo tendrían.
3. **Solo lo que nombra el ERS,** sin reservas ni pagos. No elegida: un admin consulta las reservas y perdería su historial.
4. **Ocultar la cédula del autor cuando es un superadmin.** No elegida: el criterio 2 pide que cada registro diga quién hizo
   el cambio.
5. **`entity_name` como texto libre.** No elegida: un error de tecleo respondía 200 y una lista vacía, igual que si no
   hubiera cambios.

## Evidencia

- `docs/deuda/BE-94/verificacion.md`: los parámetros ignorados, el 500 del `offset`, los 18 sitios que escriben y el efecto
  de cambiar un rol, medidos en SQLite.
- `docs/deuda/BE-94/ronda-postgres.md`: la consulta contra el PostgreSQL local de David.
