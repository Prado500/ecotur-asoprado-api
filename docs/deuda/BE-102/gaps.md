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

## Auditoría Fase B — 2026-12-29
**Veredicto Fase B: PASS (0 bloqueantes, 1 opcionales).**

[OPCIONAL] — Fase B — Un residual de `handoff-B.md` no se cumple: dice, "leído en el código, no ejecutado", que un alta repetida con un sustituto
suelto en la clave (`"\ud800"`) pasaría de 400 a 500. Da 422 antes y después de la fase: `UserCreate.password` lleva `min_length`, y Pydantic
rechaza ese texto (`string_unicode`) antes de llegar al servicio. El hallazgo opcional de la A queda solo en el login, cuyo `password` no tiene
restricciones. Importa para lo que David decida sobre ADR-0045 antes de la C. — `docs/deuda/BE-102/handoff-B.md:72-74`;
`app/schemas/user.py:87` y `:169`; ejecutado por HTTP sobre copias de `4d28c33` y de `61f2780` (422 en las dos altas de cada una).

Qué se comprobó, sobre `6e3251c` con el árbol limpio:

- `progress.json`: `Fase_B` `completed` con `commit` `61f2780`, que `git show` confirma; `current_target` `Fase_C`; `last_handoff` presente;
  `edit_rules` y las otras dos fases, sin cambios. `plan.md` no cambia desde `836fd1e`, el de la aprobación.
- Archivos: solo los cuatro de la fase; el registro (`6e3251c`) toca solo `handoff-B.md` y `progress.json`.
- Mensaje del commit: título y cuerpo idénticos a los del plan, comparados con `diff`, más su `Co-Authored-By`.
- "Cambios exactos": los cuatro están en el diff, y los tres docstrings dicen el porqué del orden y citan ADR-0045.
- Tests: están todos los casos del plan (siete tests, diez casos) y pasan. Ninguna aserción anterior cambió. Sobre el código de la fase A caen
  los seis casos que no congelan, y ninguno más.
- Los tests detectan los errores que deben. En una copia fuera del repositorio, once cambios, uno a uno, y cada uno hace caer al menos un caso:
  quitar el hilo en cada alta; no soltar en el alta del superadmin, en el registro o en el reenvío; calcular después de consultar en cada alta;
  consultar, soltar y calcular en la del superadmin; calcular antes de comprobar las versiones; soltar antes de guardar en el reenvío; y
  soltar antes de auditar en el registro. El código sin cambios pasa los 131 de los tres archivos.
- La conexión vuelve de verdad al fondo: por HTTP, con SQLite en archivo y un fondo real, había 1 conexión tomada al calcular en las dos altas y
  al salir el correo del registro y del reenvío en `4d28c33`, y 0 en `61f2780`. Las cuentas y las filas de auditoría son las mismas.
- Clave de 73 bytes en un alta repetida: de 400 a 500 en las dos, como declaran el plan y el commit. En un registro nuevo, 500 antes y después.
- La misma alta enviada dos veces, 15 parejas por caso, en SQLite: siempre queda una cuenta y una fila. A la vez, 201 y 409 antes y después;
  separadas 50 o 150 ms, 201 y 400 siempre con la fase (antes, en el registro, 409 en 23 de 30). No predice los tiempos de PostgreSQL.
- Compuerta, corrida por el auditor (código 0): 1975 passed, 0 failed; cobertura 99.55 %; ruff y mypy sin errores, también sobre los cuatro
  archivos; 4 contratos KEPT. Línea base: 1954, 99.54 %, 0, 0 y 4.
- "Verificación final" del plan: no toca, no es la última fase. Los puntos 1 a 7 ya dan lo que piden: 3 salidas al hilo; 1 llamada directa; 4
  sitios que sueltan; 9 confirmaciones; 3 construcciones y el fondo sin configurar; sin salida en lo que no se toca ni en commits con `!`.
- **Pendiente, y no es de esta auditoría:** la ronda de David contra PostgreSQL, que el criterio de aceptación de la fase exige. Nada de lo
  anterior prueba qué pasa cuando el fondo se agota. La C no empieza sin ella y sin `ronda-postgres.md` en el repositorio.
