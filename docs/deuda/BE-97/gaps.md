# Gaps — BE-97

## Auditoría Fase A — 2026-12-25
**Veredicto Fase A: PASS (0 bloqueantes, 1 opcionales).**

[OPCIONAL] — Fase A — Los docstrings de las dos rutas se quedan cortos: dicen que un admin no recibe superadmins, y ahora tampoco
recibe a otros admins ni su propia cuenta. No son falsos. El archivo no es de esta fase, sino de la D, pero los "Cambios exactos"
de la D no piden corregirlos: si nadie lo decide, pueden quedar así — evidencia: `app/api/routers/user.py:280-281` y `:299-300`.

Qué se comprobó, sobre `6454344` con el árbol limpio:

- `progress.json`: `Fase_A` `completed` con `commit` `facee76`, que `git show` confirma; `current_target` `Fase_B`;
  `last_handoff` presente; `edit_rules` y las otras cuatro fases, sin cambios. `plan.md` y `verificacion.md` no cambian desde `e04c197`.
- Archivos: solo los cinco de la fase; el registro (`6454344`) toca solo `handoff-A.md` y `progress.json`.
- Mensaje del commit: título (con `!`) y cuerpo idénticos a los del plan (`diff` vacío), más su `Co-Authored-By`.
- Cambios exactos: `visible_roles` con la firma del plan, todos los roles para un superadmin y rango estrictamente menor para los
  demás (`app/services/user_access_policy.py:139-158`); los dos listados del servicio filtran con ella, en memoria, con sus
  docstrings corregidos. `can_see` no aparece en `app/`, `tests/`, `docs/` (fuera de `docs/deuda/`) ni en los README.
- Fuera de alcance respetado: ni `user_repository.py` ni las reglas `assert_can_*` cambian.
- Tests: están los tres casos unitarios, los tres de HTTP y el ajuste de `test_user_directory_survives_one_off_rule_record`. Los
  seis `be97`, ejecutados aparte: `6 passed`. Comparan listas de cédulas exactas, sin aserciones debilitadas.
- Criterio "los tests nuevos fallaron antes": no se cumple para `test_be97_superadmin_directory_lists_every_role`, y el handoff lo
  dice. No es un hallazgo: el plan pide ese test y fija algo que la fase no cambia, así que no podía fallar.
- AGENTS §3 y §5: sin excepciones, rutas ni variables nuevas; la regla vive en la política; ninguna aserción sobre texto en español.
- Compuerta re-ejecutada por el auditor (exit 0): 1600 passed (línea base 1600); cobertura 99.39% (igual a la línea base); ruff
  format 125 archivos; ruff check 0; mypy 0 en 120; import-linter 4 kept, 0 broken; docs coherente. Igual a lo que pegó el
  ejecutor. `ruff check` y `mypy` sobre los cinco archivos, sin errores.
- **No comprobado:** el RED (`6 failed, 161 passed`) lo afirma el handoff; no se repitió, porque este ítem no pide copias (E1). La
  "Verificación final" del plan corresponde a la fase E.
- Previsto en el plan, no es hallazgo: los docstrings citan ADR-0039, que se escribe en la E, y `README.md:341` y su par en
  español todavía nombran solo a los superadmins.

## Auditoría Fase B — 2026-12-25
**Veredicto Fase B: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. **Queda abierto un criterio de aceptación que no es de esta auditoría:** la ronda de David contra PostgreSQL
("Pasos de David" del plan), que va antes de la C.

Qué se comprobó, sobre `6cb1e0f` con el árbol limpio:

- `progress.json`: `Fase_B` `completed` con `commit` `cfd8d03`, que `git show` confirma; `current_target` `Fase_C`;
  `last_handoff` presente; `edit_rules` y las otras cuatro fases, sin cambios. `plan.md` y `verificacion.md` no cambian desde `e04c197`.
- Archivos: solo los cinco de la fase; el registro (`6cb1e0f`) toca solo `handoff-B.md` y `progress.json`.
- Mensaje del commit: título y cuerpo idénticos a los del plan (`diff`), más su `Co-Authored-By`.
- Modelo: `normalize_search_text` con la firma y los cuatro pasos del plan; `search_text` es `Mapped[str]` con `Text` (E1), sin
  índice ni valor por defecto; el evento la llena en `before_insert` y `before_update` con nombre, apellido y correo
  (`app/models/user.py:29-45`, `:94-114`). En `app/` solo la nombra ese archivo.
- Migración: cuelga de `b74c5e1d8a30`; columna vacía, relleno fila por fila sin filtrar las borradas, `NOT NULL`; copia propia de
  la regla, igual hoy a la del modelo; `downgrade` quita solo la columna; la primera línea del docstring es la del plan. Una sola
  cabeza (`tests/test_migration_chain.py`, en verde).
- Tests: están todos los que pide el plan, con los textos esperados como literales, y la fila `FrozenColumn("TEXT")`. El handoff
  declara un añadido (`test_be97_refused_update_leaves_the_search_text`), dentro de un archivo de la fase. Los de los cuatro
  archivos de test implicados, ejecutados aparte: `45 passed`.
- Criterio "ningún archivo de `app/services/` cambia": cumplido. Los tres sitios que crean cuentas usan `User(...)`, y ningún
  `insert` o `update` por SQL sobre `User` en `app/` ni en `scripts/` se salta el evento.
- La columna no sale en respuestas ni en auditoría: `UserResponse` no la declara, y ninguna escritura de auditoría de cuentas
  vuelca la entidad entera. Los tests lo afirman en la edición.
- AGENTS §3 y §5: sin excepciones, rutas ni variables nuevas; ninguna aserción sobre texto humano en español.
- Compuerta re-ejecutada por el auditor (exit 0): 1620 passed (línea base 1600); cobertura 99.40% (línea base 99.39%); ruff format
  127 archivos; ruff check 0; mypy 0 en 122; import-linter 4 kept, 0 broken; docs coherente. Igual a lo que pegó el ejecutor.
  `ruff check` y `mypy` sobre los cinco archivos, sin errores (la migración incluida, que la compuerta no revisa).
- **No comprobado:** la migración contra PostgreSQL (solo corrió en SQLite) y el RED, que lo afirma el handoff; no se repitió,
  porque este ítem no pide copias (E1). La "Verificación final" del plan corresponde a la fase E.
- Previsto en el plan, no es hallazgo: los docstrings citan ADR-0039, que se escribe en la E.
