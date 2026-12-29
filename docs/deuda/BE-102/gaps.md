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

## Auditoría Fase C — 2026-12-29
**Veredicto Fase C: PASS (0 bloqueantes, 1 opcionales).**

[OPCIONAL] — Fase C — La descripción de la fase B en `progress.json` todavía termina en "Lleva parada de David", que E1 pasó a la C. Quedó así al
rehacer el plan, no en esta fase, y `handoff-C.md` lo declara. No cambia qué toca ahora: `last_handoff` y el plan dicen que la parada es la de la C.
— `docs/deuda/BE-102/progress.json:13`; `plan.md:172` y `:497-498`.

Qué se comprobó, sobre `afe254f` con el árbol limpio:

- `progress.json`: `Fase_C` `completed` con `commit` `2d35f2c`, que `git show` confirma; `current_target` `Fase_D`; `last_handoff` presente;
  `edit_rules` y las otras tres fases, sin cambios. `plan.md` no cambia desde `d2e3b9a`, el de la aprobación.
- Archivos: solo los tres de la fase; el registro (`afe254f`) toca solo `handoff-C.md` y `progress.json`. De `app/core/`, solo el archivo nuevo.
- Mensaje del commit: título y cuerpo idénticos a los del plan, el cuerpo comparado con `diff`, más su `Co-Authored-By`.
- "Cambios exactos": los cinco están en el diff, con lo que el plan pide al comentario del número y a cada docstring. En `user_service.py` solo
  cambian los tres sitios, los dos `import` y los tres docstrings; el orden soltar, calcular y consultar es el mismo.
- Tests: están los dos casos nuevos y pasan. El diff de `tests/test_user_service.py` no borra ni cambia ninguna línea. Sobre el código de
  `d2e3b9a` caen los dos nuevos, y ninguno más.
- Los tests detectan los errores que deben. En una copia fuera del repositorio, siete cambios, uno a uno, y cada uno hace caer al menos un caso:
  dos hilos; tres hilos; el ejecutor por defecto; calcular dentro del bucle (caen los tres de A y B); y devolver a `asyncio.to_thread` cada uno
  de los tres sitios. El código sin cambios pasa los 133 de los tres archivos.
- Quien espera su turno no tiene conexión: por HTTP, con SQLite en archivo y un fondo real, con el hilo retenido y 25 peticiones a la vez (15
  logins, 5 registros y 5 altas por un superadmin) había 1 clave calculando, 24 en cola y 0 conexiones tomadas, y el catálogo respondía 200. Al
  soltarlo, las 25 dieron lo suyo: 200, 401 y 201.
- Las claves en cola al apagar, que el handoff declara sin ejecutar: con `uvicorn` 0.41.0 y 8 registros a la vez, al pedirle que pare terminan los 8, con
  8 cuentas y 8 filas `CREATE`. Con un tope de 1 s al apagado, 5 dieron 201 y 3 dieron 500: 5 cuentas y 5 filas, nada a medias, y se
  calcularon 6 claves de 8. Es lo que dice el docstring. En Windows y con el bucle de `asyncio`, no con el contenedor.
- Compuerta, corrida por el auditor (código 0): 1977 passed, 0 failed; cobertura 99.55 %; ruff y mypy sin errores, también sobre los tres
  archivos; 4 contratos KEPT. Línea base: 1954, 99.54 %, 0, 0 y 4.
- "Verificación final" del plan: no toca, no es la última fase. Los puntos 1 a 9 ya dan lo que piden, y el 11 da 8 archivos: el noveno es el ADR.
- **Pendiente, y no es de esta auditoría:** la ronda de David contra PostgreSQL, que el criterio de aceptación de la fase exige. Nada de lo
  anterior mide cuánto procesador le queda al bucle con un solo procesador, ni qué pasa cuando el fondo se agota. La D no empieza sin ella y sin
  `ronda-postgres.md` en el repositorio.

## Auditoría Fase D — 2026-12-29
**Veredicto Fase D: PASS (0 bloqueantes, 1 opcionales).**

[OPCIONAL] — Fase D — El residual 4 del plan no tiene fila en `docs/backlog.md`: las rutas de imágenes retienen su conexión mientras esperan a
Azure. El plan la pide nueva, sugerida `Sale → B-FUTURO`; hoy solo consta en la carpeta del ítem. No es de esta fase, que deja el backlog fuera de
alcance, y `handoff-D.md` lo declara: va en el cierre del ítem. — `docs/deuda/BE-102/plan.md:455-456`; `grep` de sus cuatro líneas de
`tourist_services_service.py` en `docs/`: ninguna en `docs/backlog.md` por este motivo.

Qué se comprobó, sobre `e6b345e` con el árbol limpio:

- `progress.json`: `Fase_D` `completed` con `commit` `a7cd273`, que `git show` confirma; `current_target` en `null`, por ser la última;
  `last_handoff` presente; `edit_rules` y las otras tres fases, sin cambios. `plan.md` no cambia desde `547199e`, el que trae E2.
- Precondición: `ronda-postgres.md` está en el repositorio desde `547199e`, antes de la fase; su segunda corrida da 37 de 37. Leída, no repetida.
- Archivos: solo el del ADR; el registro (`e6b345e`) toca solo `handoff-D.md` y `progress.json`. `app/`, `tests/` y `alembic/` no cambian desde
  `2d35f2c`, el código que auditó la C.
- Mensaje del commit: título y cuerpo idénticos a los del plan, comparados con `diff`, más su `Co-Authored-By`.
- El ADR: 113 líneas, iguales a las del bloque del plan salvo la de `{fecha}`, que lleva `29 dic 2026`. Las ocho líneas literales de E1 están con sus
  palabras exactas, y no queda la consecuencia que E1 mandó quitar. Los archivos que nombra por su ruta existen.
- El ADR contra el código y las medidas: el hilo, la constante, `release_connection` y el orden en los cuatro sitios son como dice. Sus cifras
  coinciden con las de la sección D de la adenda, E1 y la ronda. No se abrieron las tres páginas web que cita, ni se repitió ninguna medida.
- Compuerta, corrida por el auditor (código 0): 1977 passed, 0 failed; cobertura 99.55 %; ruff y mypy sin errores; 4 contratos KEPT. Línea base:
  1954, 99.54 %, 0, 0 y 4. La fase no toca ningún `.py` ni pide tests.
- `AGENTS.md` §3 cambia en `ee05d53`, un commit de David y no de la fase. Sus palabras son las del residual 1, salvo los saltos de línea.
- El opcional de la C (la descripción de la B en `progress.json`) quedó corregido en `547199e`. El de la A lo cerró E1, y el ADR lo declara.

"Verificación final" del plan, entera:

| Punto | Esperado | Resultado |
|---|---|---|
| 1. `to_thread` en `app/` | sin salida | sin salida |
| 2. Claves en el hilo reservado | 3, en `user_service.py` | 3: `:137`, `:310` y `:568` |
| 3. Un ejecutor y un número | 2, en `password_thread.py` | 2: `:20` y `:22` |
| 4. Llamadas directas a las funciones de clave | 1 | 1: `superadmin_bootstrap.py:59` |
| 5. Dónde se suelta la conexión | 4, en `user_service.py` | 4: `:177`, `:279`, `:309` y `:567` |
| 6. Confirmaciones en repositorios | 9 | 9 |
| 7. Construcciones de `UserService`; fondo configurado | 3; 0 | 3; 0 |
| 8. Lo que no se toca | sin salida | sin salida |
| 9. Commits que rompen el contrato | sin salida | sin salida |
| 10. El ADR; `{fecha}` sin poner | un archivo; 0 | un archivo; 0 |
| 11. Archivos del ítem | 9 | 9 |
| 12. Compuerta | 0; 1977 o más; 99,54 % o más; 4 KEPT | 0; 1977; 99,55 %; 4 KEPT |
