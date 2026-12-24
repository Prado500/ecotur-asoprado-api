# Gaps — BE-92

## Auditoría Fase A — 2026-12-24
**Veredicto Fase A: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Qué se comprobó, sobre `eb48ec5` con el árbol limpio:

- `progress.json`: `Fase_A` `completed` con `commit` `3823311`, que `git show --stat` confirma; `current_target` `Fase_B`;
  `last_handoff` presente; `edit_rules` y las otras tres fases, sin cambios. `plan.md` y `verificacion.md` no cambian desde `31d1571`.
- Archivos: solo los cuatro de la fase; el registro (`eb48ec5`) toca solo `handoff-A.md` y `progress.json`.
- Mensaje del commit: título y cuerpo idénticos a los del plan (`diff` vacío), más su `Co-Authored-By`. Sin `!`.
- Cambios exactos: los cinco puntos están en el diff (`app/schemas/service.py:20-22`, `:146-151`, `:178`, `:199`, `:266`;
  `app/main.py:60`). Las clases de salida, sin validadores (A9).
- Tests: están los nueve puntos del plan y los tres ajustes de claves, sin aserciones debilitadas. Los casos nuevos, ejecutados
  aparte: `15 passed`. El paquete con 400 se siembra con el ORM, sin pasar por los DTO: prueba lo mismo que el SQL del plan.
- AGENTS §3 y §5: sin excepciones, rutas ni variables nuevas; ninguna aserción sobre texto en español; `storage` va con autospec.
- Compuerta re-ejecutada por el auditor (exit 0): 1585 passed (línea base 1570); cobertura 99.39% (igual a la línea base); ruff
  format 125 archivos; ruff check 0; mypy 0 en 120; import-linter 4 kept, 0 broken; docs coherente. Igual a lo que pegó el
  ejecutor. `ruff check` y `mypy` sobre los cuatro archivos, sin errores.
- **No comprobado:** el RED (`25 failed`) lo afirma el handoff; no se repitió, porque este ítem no pide copias (E1). La
  "Verificación final" del plan corresponde a la fase D.

## Auditoría Fase B — 2026-12-24
**Veredicto Fase B: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Qué se comprobó, sobre `79f7edc` con el árbol limpio:

- `progress.json`: `Fase_B` `completed` con `commit` `73c64b1`, que `git show --stat` confirma; `current_target` `Fase_C`;
  `last_handoff` presente; `edit_rules` y las otras tres fases, sin cambios. `plan.md` y `verificacion.md` no cambian desde `31d1571`.
- Archivos: solo los tres de la fase; el registro (`79f7edc`) toca solo `handoff-B.md` y `progress.json`.
- Mensaje del commit: título y cuerpo idénticos a los del plan (`diff` vacío), más su `Co-Authored-By`. Sin `!`.
- Cambios exactos: `NoBookableDayLeftError(DomainError)`, con la forma de sus vecinas y un docstring con los tres puntos
  del plan (`app/core/exceptions.py:234-252`); registrada como 409 en el grupo de ADR-0029 (`app/main.py:163`).
- Fuera de alcance respetado: nadie la lanza en `app/`, y ninguna otra excepción cambia de código.
- Test: el caso `(NoBookableDayLeftError("no day left"), 409)` está en `test_known_domain_errors_map_to_documented_status`
  (`tests/test_domain_error_handler.py:59`); el archivo, ejecutado aparte: `21 passed`.
- AGENTS §3 y §5: excepción registrada en el mismo commit que la crea; ninguna aserción sobre texto en español.
- Compuerta re-ejecutada por el auditor (exit 0): 1586 passed (línea base 1570); cobertura 99.39% (igual a la línea base); ruff
  format 125 archivos; ruff check 0; mypy 0 en 120; import-linter 4 kept, 0 broken; docs coherente. Igual a lo que pegó el
  ejecutor. `ruff check` y `mypy` sobre los tres archivos, sin errores.
- **No comprobado:** el RED en dos pasos (`ImportError`; `500 == 409`) lo afirma el handoff; no se repitió, porque este ítem
  no pide copias (E1). La "Verificación final" del plan corresponde a la fase D.
