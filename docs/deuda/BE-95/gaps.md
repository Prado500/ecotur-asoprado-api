# Gaps — BE-95

## Auditoría Fase A — 2026-12-28
**Veredicto Fase A: PASS (0 bloqueantes, 1 opcionales).**

[OPCIONAL] — Fase A — dos docstrings siguen nombrando solo cuatro grupos ("upcoming, past, cancelled or expired") y `all` ya es un valor válido — `app/schemas/reservation.py:110` y `app/services/reservation_service.py:270`. No estaban entre los archivos de la fase; los dos son de la fase B, que cambia esa clase y ese método, aunque su texto no nombra estos docstrings.

Qué se comprobó, sobre `913166b` con el árbol limpio:

- `progress.json`: `Fase_A` `completed` con `commit` `121374c`, que `git show` confirma; `current_target` `Fase_B`; `last_handoff` presente
  y ya sin "Plan sin aprobar"; `edit_rules` y las otras seis fases, sin cambios. `plan.md` no cambia desde `2553be3`, el de la aprobación.
- Archivos: solo los cuatro de la fase; el registro (`913166b`) toca solo `handoff-A.md` y `progress.json`.
- Mensaje del commit: título y cuerpo idénticos a los del plan (`diff`), más su `Co-Authored-By`.
- Cambios exactos, los cuatro en el diff: `all`, el último de `ReservationGroup`, y los docstrings del modelo y de `_in_group`; `true()` para
  `all`, con `_group_order` sin tocar; `ReservationSort` (`newest`, `service_day`) después de `ReservationStatusFilter`, sin ningún uso en
  `app/` ni en `tests/`; y las etiquetas "reserva" y "orden" en `field_dict`.
- Tests: existen y pasan los tres nuevos y el de contrato. El caso "sin `group` responde `upcoming`" es
  `test_without_a_group_the_upcoming_ones_answer`, que ya existía y no cambió. Los casos de los otros cuatro grupos tampoco cambiaron.
- RED, reproducido por el auditor en una copia fuera del repo (los tests de `121374c` con el `app/` de `2553be3`): `4 failed, 23 passed`;
  caen los tres nuevos (422 en lugar de 200) y el de contrato (falta `all`).
- El handoff dice que ninguna ruta usa todavía los campos de las dos etiquetas. No es exacto para `reservation_id`: es el parámetro de
  `POST /reservas/{reservation_id}/pagos` (`app/api/routers/reservation.py:68`). Medido con `/reservas/una/pagos`, antes y después: 422 y
  `raw_field` `reservation_id` en los dos; en `message`, `'reservation_id'` pasa a `'reserva'`. Es lo que el plan pide, y no es un hallazgo.
- `ruff check`, `ruff format --check` y `mypy` sobre los cuatro archivos: sin errores.
- Compuerta re-ejecutada por el auditor (exit 0): 1783 passed (línea base 1780); cobertura 99.50% (línea base 99.50%); ruff format
  133 archivos; ruff check 0; mypy 0 en 128; import-linter 4 kept, 0 broken; docs coherente. Igual a lo que pegó el ejecutor.
- La "Verificación final" del plan corresponde a la fase G y no se corrió completa.
