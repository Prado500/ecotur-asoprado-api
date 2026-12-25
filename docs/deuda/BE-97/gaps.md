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
