# Gaps — BE-102

## Auditoría Fase A — 2026-12-29
**Veredicto Fase A: PASS (0 bloqueantes, 1 opcionales).**

[OPCIONAL] — Fase A — Hay una segunda clave, además de la de más de 72 bytes, con la que cambia la respuesta del login: la que lleva un
carácter que no se puede pasar a UTF-8 (un sustituto suelto, `"\ud800abcdefgh1"` en el JSON). Con un correo que no existe pasa de 401 a 500; con
uno que existe ya daba 500. Lo causa el cálculo sin cuenta, que el plan pide, y como en la de 72 bytes, deja de delatar la cuenta. Ni el plan
(corrección 1), ni el cuerpo del commit, ni el texto de ADR-0045 la nombran. — `app/core/security.py:39` (`plain_password.encode("utf-8")`);
ejecutado por HTTP sobre copias de `36d2c45` (500 y 401) y de `4d28c33` (500 y 500). Es de la familia de `(backlog BE-99)`. Si ADR-0045 debe
decirlo, lo decide David antes de la fase C, que lleva el texto literal.

Qué se comprobó, sobre `31f4758` con el árbol limpio:

- `progress.json`: `Fase_A` `completed` con `commit` `4d28c33`, que `git show` confirma; `current_target` `Fase_B`; `last_handoff` presente;
  `edit_rules` y las otras dos fases, sin cambios. `plan.md` no cambia desde `836fd1e`, el de la aprobación.
- Archivos: solo los cinco de la fase; el registro (`31f4758`) toca solo `handoff-A.md` y `progress.json`. `app/core/security.py` no cambia.
- Mensaje del commit: título y cuerpo idénticos a los del plan, comparados con `diff`, más su `Co-Authored-By`.
- "Cambios exactos": los cuatro están en el diff, con lo que el plan pide a cada docstring y comentario.
- Tests: están todos los casos del plan (ocho tests, once casos) y pasan. Ninguna aserción anterior cambió.
- Los tests detectan los errores que deben. En una copia fuera del repositorio, con los dos archivos de tests de la fase: con el login de antes
  caen 5 casos; sin el hilo, 1; sin soltar la conexión, 2; sin exigir la cuenta, 1; con `rollback()` en vez de `commit()`, 2; y con otro costo
  en `ABSENT_ACCOUNT_HASH`, 1. El código sin cambios pasa los 66.
- La conexión vuelve de verdad al fondo: por HTTP, con SQLite en archivo y un fondo real, había 1 conexión tomada al comparar en `36d2c45` y 0
  en `4d28c33`, con cuenta y sin ella. No prueba qué pasa cuando el fondo se agota: eso es de la ronda.
- Claves de 72 y 73 bytes: 401 y 500, con cuenta y sin ella, como dice el commit.
- Compuerta, corrida por el auditor (código 0): 1965 passed, 0 failed; cobertura 99.55 %; ruff y mypy sin errores, también sobre los cinco
  archivos; 4 contratos KEPT. Línea base: 1954, 99.54 %, 0, 0 y 4.
- "Verificación final" del plan: no toca, no es la última fase. Sus conteos van como deben tras la A: 1 salida al hilo, 1 sitio que suelta la
  conexión, 3 llamadas directas a las funciones de clave (dos son de la fase B), 9 confirmaciones y 3 construcciones de `UserService`.
