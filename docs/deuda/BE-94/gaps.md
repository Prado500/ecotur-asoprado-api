# Gaps — BE-94

## Auditoría Fase A — 2026-12-26
**Veredicto Fase A: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos.

Qué se comprobó, sobre `609ea93` con el árbol limpio:

- `progress.json`: `Fase_A` `completed` con `commit` `348c3cc`, que `git show` confirma; `current_target` `Fase_B`; `last_handoff`
  presente; `edit_rules` y las otras tres fases, sin cambios. `plan.md` no cambia desde `115a4eb`.
- Archivos: solo los cinco de la fase; el registro (`609ea93`) toca solo `handoff-A.md` y `progress.json`.
- Mensaje del commit: título y cuerpo idénticos a los del plan (`diff`), más su `Co-Authored-By`.
- Cambios exactos: `roles_visible_in_audit` (`app/services/user_access_policy.py:160`), `None` para un superadmin y `visible_roles` para
  los demás, con el docstring que dice que solo limita las filas de cuentas; `AuditedEntity` junto a `AuditAction` y con su forma
  (`app/models/audit.py:24`), con los cuatro tipos; el comentario de `entity_name` remite a ella (`:48`); las cuatro etiquetas de
  `field_dict`, letra por letra las del plan (`app/main.py:76-79`).
- Fuera de alcance respetado: nada en `app/` usa todavía la regla ni la lista; ni la ruta, ni el servicio, ni el repositorio cambian.
- Tests: la regla para los tres roles y la lista contra los literales de `app/`; los cuatro casos pasan. En el diff, ninguna aserción
  existente cambia. El recorrido por `ast` cubre los 18 sitios que escriben (7 `User`, 5 `TouristService`, 3 `Reservation`,
  3 `PaymentAttempt`), y `AuditLog(` solo se construye en `audit_service.py`.
- RED, repetido en copias de `115a4eb` fuera del repositorio: `ImportError` al recoger `tests/test_audit.py`; los tres casos de la
  política, en rojo. El test de la lista cae por su aserción en los dos sentidos: con la lista sin `PaymentAttempt` y con un quinto
  tipo escrito en `reservation_service.py`.
- AGENTS §3, §4 y §5: la regla de dato vive en la política; ninguna excepción nueva; código en inglés con docstrings Google; ninguna
  aserción sobre texto en español.
- Compuerta re-ejecutada por el auditor (exit 0): 1737 passed (línea base 1733); cobertura 99.49% (línea base 99.49%); ruff format
  133 archivos; ruff check 0; mypy 0 en 128; import-linter 4 kept, 0 broken; docs coherente. Igual a lo que pegó el ejecutor.
  `ruff check` y `mypy` sobre los cinco archivos, sin errores.
- Previsto en el plan, no es hallazgo: los docstrings citan ADR-0041, que se escribe en la D. Las etiquetas no tienen test propio: el
  plan no lo pide.
- Dato para quien tome D2, no es hallazgo: `AuditedEntity` lleva su `# noqa: UP042`, como pide "con su forma"; en `app/` son 10, y la
  fila D2 del backlog cuenta 6 (ya eran 9 antes de esta fase).
- La "Verificación final" del plan corresponde a la fase D; no se corrió.
