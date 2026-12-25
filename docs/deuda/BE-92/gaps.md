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

## Auditoría Fase C — 2026-12-24
**Veredicto Fase C: PASS (0 bloqueantes, 1 opcionales).**

[OPCIONAL] — Fase C — un docstring de test quedó falso: dice "the lead time of 1 day every package has", y desde la fase A un admin
la puede cambiar. No afecta a lo que el test comprueba. El ejecutor lo declaró y no lo tocó, porque el plan pide que ningún test de
`check_reservation_day` cambie — evidencia: `tests/test_availability_rules.py:175` (línea anterior a este ítem, `74d355f`).

Qué se comprobó, sobre `f15d5a2` con el árbol limpio:

- `progress.json`: `Fase_C` `completed` con `commit` `e11748e`, que `git show --stat` confirma; `current_target` `Fase_D`;
  `last_handoff` presente; `edit_rules` y las otras tres fases, sin cambios. `plan.md` y `verificacion.md` no cambian desde `31d1571`.
- Archivos: solo los cuatro de la fase; el registro (`f15d5a2`) toca solo `handoff-C.md` y `progress.json`.
- Mensaje del commit: título y cuerpo idénticos a los del plan (`diff` del cuerpo, vacío), más su `Co-Authored-By`. Sin `!`.
- Cambios exactos: `check_lead_time` con la firma y el mensaje del plan, sobre `bookable_span` y `open_days`, sin días ocupados
  (`app/services/availability_rules.py:178-204`); el alta la llama si el campo está en `model_fields_set`, antes de las imágenes
  (`app/services/tourist_services_service.py:91-94`); la edición, si el valor no es `None` y difiere del guardado, con el modo y las
  franjas resultantes y antes de cualquier cambio (`:349-351`); un solo `today` en cada una; los docstrings pedidos.
- Tests: están todos los casos del plan, 14 en 6 funciones, y pasan (`-k lead_time` en los dos archivos: `33 passed`, con los de la
  fase A). Los rechazos por HTTP afirman 409, nada guardado, ninguna fila y ninguna llamada al CDN. Ninguna aserción existente
  cambia: de los tests solo se reemplazan un `import` y el docstring de un módulo.
- AGENTS §3 y §5: el servicio lanza una excepción de dominio ya registrada (409); ninguna aserción sobre texto en español; `storage`
  va con autospec.
- Compuerta re-ejecutada por el auditor (exit 0): 1600 passed (línea base 1570); cobertura 99.39% (igual a la línea base); ruff
  format 125 archivos; ruff check 0; mypy 0 en 120; import-linter 4 kept, 0 broken; docs coherente. Igual a lo que pegó el
  ejecutor. `ruff check` y `mypy` sobre los cuatro archivos, sin errores.
- **No comprobado:** el RED (`ImportError`; `4 failed, 75 passed`) lo afirma el handoff; no se repitió, porque este ítem no pide
  copias (E1). La "Verificación final" del plan corresponde a la fase D.

## Auditoría Fase D — 2026-12-24
**Veredicto Fase D: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos nuevos. Sigue abierto el opcional de la fase C (`tests/test_availability_rules.py:175`), que esta fase no podía tocar.
Qué se comprobó, sobre `2489d59` con el árbol limpio:

- `progress.json`: `Fase_D` `completed` con `commit` `0cb840a`, que `git show --stat` confirma; `current_target` `null`, por ser la
  última; `last_handoff` presente; `edit_rules` y las otras tres fases, sin cambios. `plan.md` y `verificacion.md` no cambian desde
  `31d1571`.
- Archivos: solo los cuatro de la fase; el registro (`2489d59`) toca solo `handoff-D.md` y `progress.json`.
- Mensaje del commit: título y cuerpo idénticos a los del plan (comparados con un script), más su `Co-Authored-By`. Sin `!`.
- Cambios exactos: ADR-0038 es idéntico al Texto 1, y lo añadido a ADR-0029, al Texto 2, con `<fecha>` como `24 dic 2026` (E1); por
  encima del addendum, ADR-0029 no cambia. Los dos README llevan el campo en el cuerpo de ejemplo (`README.md:284`,
  `README.es.md:281`), la frase nueva con "sets it" y "lo fija" (E1) y `min_lead_days` en el párrafo de `POST /reservas/`.
- Tests: el plan no pide ninguno en esta fase.
- Compuerta re-ejecutada por el auditor (exit 0): 1600 passed (línea base 1570); cobertura 99.39% (igual a la línea base); ruff
  format 125 archivos; ruff check 0; mypy 0 en 120; import-linter 4 kept, 0 broken; docs coherente. Igual a lo que pegó el
  ejecutor. La fase no toca ningún `.py`.
- "Verificación final" del plan, ejecutada por el auditor, con los diez valores esperados: (1) 4; (2) sin salida; (3) sin salida;
  (4) 1; (5) 1 en cada README; (6) 3 líneas, `availability_rules.py:178` y `tourist_services_service.py:92` y `:351`; (7) el
  archivo, 1, sin salida y `18 0`; (8) sin salida; (9) exit 0 y 99.39%; (10) 1.
- La deuda en el resto del repo (`grep` de `min_lead_days`, "lead time" y "antelación" en los `.py`, `.md` y `.toml`, fuera de
  `docs/deuda/`): en el código, los tests y los README, la única frase que quedó falsa es la del opcional de la fase C.
  `docs/CONTEXT.md:497` y la fila BE-92 de `docs/backlog.md` (`:150`) todavía dicen que la antelación no se puede configurar: no es
  un hallazgo, porque el plan los deja a la sesión Mentor, al cerrar ("Regla de alcance").
