# Gaps — BE-110

## Auditoría Fase A — 2026-12-31
**Veredicto Fase A: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Comprobado en esta auditoría, sobre `aa3aa11` con el árbol limpio:

- **Compuerta:** código 0; 2083 passed (línea base, 2083: la fase no añade tests, como dice el plan); cobertura 99,57 % (igual); 4 contratos KEPT; ruff y
  mypy, 0 errores, también por separado en los dos `.py` de la fase.
- **Commit `d4586dc`:** asunto y cuerpo iguales a los del plan; toca solo los cuatro archivos de la fase.
- **Texto:** los puntos 2, 4 y 8 son, carácter a carácter, los de D4; los otros siete no cambian. La huella del texto servido, calculada aparte, es
  `2703e904…580d1c`, la del plan. Las tres líneas que había en `PUBLISHED_POLICIES` no se tocan.
- **README:** los dos llevan `borrador-4` en `accepted_privacy_policy_version`, y nada más cambia en ellos.
- **RED repetido** en una copia fuera del repositorio, con el texto nuevo y la versión vieja: 1 failed, 3 passed, y falla
  `test_the_current_text_is_the_one_its_version_published`. Con la versión nueva: 4 passed.
- **"Verificación final" del plan:** no toca todavía (la última fase es la J). De sus puntos, los de esta fase dan lo esperado: 6, sin salida; 7, 1 y 1, y sin
  salida en las huellas. El 8, sin salida.
- **`progress.json`:** hash real, `current_target` en `Fase_B`, `last_handoff` al día y `edit_rules` intacto.
- **Límite ya declarado, no es un hallazgo:** hasta la fase I, la política habla de enlaces, de un aviso y de un cambio de correo que el código todavía no
  hace. Es el orden que aprobó el plan (C14), y las diez fases van en el mismo PR.

## Auditoría Fase B — 2026-12-31
**Veredicto Fase B: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Comprobado en esta auditoría, sobre `44abdf0` con el árbol limpio:

- **Compuerta:** código 0; 2090 passed (línea base, 2083); cobertura 99,57 % (igual); 4 contratos KEPT; ruff y mypy, 0 errores, también por separado en los
  cinco archivos de la fase.
- **Commit `786d7d3`:** asunto, con su `!`, y cuerpo iguales a los del plan; toca solo los cinco archivos de la fase.
- **Cambios exactos:** `password_mark` es HMAC-SHA256 con la clave de la aplicación y un prefijo fijo. El login pone `pwd` con el hash que comparó, no con uno releído. El
  guard compara con `hmac.compare_digest` y la clave de los `settings` inyectados, y responde con la misma excepción que a un token corrupto. `make_token` la pone.
- **Tests del plan:** están todos y pasan (27 en `tests/test_token_failure_paths.py`). El del `scope` que falta lleva la marca. El de la clave inyectada no está en la
  lista del plan, pero prueba una frase de sus "Cambios exactos".
- **RED repetido** en una copia fuera del repositorio, con el guard de `6b44dea` y lo demás de la fase: 4 failed, 23 passed; los cuatro son los que miran el guard.
- **Dos mutaciones en esa copia:** con la clave de la caché en vez de la inyectada, 2 failed; con el hash en claro como marca, 3 failed. Los tests ven los dos errores.
- **Criterio de aceptación:** ningún otro archivo de tests cambia, y ninguna aserción que ya existía se quita ni se edita.
- **"Verificación final" del plan:** no toca todavía (la última fase es la J). De sus puntos, los de esta fase dan lo esperado: 3, dos líneas; 8, sin salida; 10, 1
  (falta el commit de H).
- **`progress.json`:** hash real, `current_target` en `Fase_C`, `last_handoff` al día y `edit_rules` intacto.
- **Límite ya declarado, no es un hallazgo:** los docstrings citan ADR-0048, que se escribe en la fase J, en el mismo PR.

## Auditoría Fase C — 2026-12-31
**Veredicto Fase C: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Comprobado en esta auditoría, sobre `e953f1d` con el árbol limpio:

- **Compuerta:** código 0; 2092 passed (línea base, 2083); cobertura 99,57 % (igual); 4 contratos KEPT; ruff y mypy, 0 errores, también por separado en los
  cuatro archivos de la fase.
- **Commit `1adc589`:** asunto y cuerpo iguales a los del plan; toca solo los cuatro archivos de la fase.
- **Cambios exactos:** la columna es `DateTime(timezone=True)` y admite vacío. La migración va detrás de `b72f1c9e4a60`, con `batch_alter_table`, no llena ninguna fila y
  `downgrade` quita solo esa columna. El SQL que emite para PostgreSQL, sin conexión: `ADD COLUMN password_reset_sent_at TIMESTAMP WITH TIME ZONE` y `DROP COLUMN password_reset_sent_at`.
- **Tests del plan:** están los dos de la migración y la línea de `EXPECTED`, y pasan.
- **RED repetido** en una copia fuera del repositorio, sin la migración y con el modelo de `0debb55`: 1 failed, 25 passed, 2 errors; los tres son los de la columna.
- **Cuatro mutaciones en esa copia,** y los tests ven las cuatro: `upgrade` copia `verification_sent_at` (1 failed), `downgrade` quita también esa columna (2 failed), la migración
  cuelga de `b98d4f1a7c63` (1 failed) y el modelo pierde la zona horaria (1 failed).
- **Criterio de aceptación:** una sola cabeza, `b110d7a3f258`; en `app/` el nombre sale solo en `app/models/user.py:97`: ningún DTO la lleva.
- **"Verificación final" del plan:** no toca todavía (la última fase es la J). De sus puntos, el 8 da lo esperado: sin salida.
- **`progress.json`:** hash real, `current_target` en `Fase_D`, `last_handoff` al día y `edit_rules` intacto.
- **Límites ya declarados, no son hallazgos:** la migración no se ha corrido contra PostgreSQL ni con `alembic check` (punto 1 de la ronda, después de la fase I); y los comentarios
  citan ADR-0048, que se escribe en la fase J, en el mismo PR.

## Auditoría Fase D — 2026-12-31
**Veredicto Fase D: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Comprobado en esta auditoría, sobre `5732151` con el árbol limpio:

- **Compuerta:** código 0; 2100 passed (línea base, 2083); cobertura 99,57 % (igual); 4 contratos KEPT; ruff y mypy, 0 errores, también por separado en los
  tres `.py` de la fase.
- **Commit `ee11a09`:** asunto y cuerpo iguales a los del plan; toca solo los cuatro archivos de la fase.
- **Cambios exactos:** los dos campos son `int`, como sus vecinas de verificación, con 15 y 60 por defecto. En `app/core/config.py` y en `.env.example`, el comentario de cada
  una avisa de su texto: "15 minutos" en el correo y "un minuto" en la respuesta. El `conftest.py` de la raíz lleva su valor de prueba (ADR-0013, punto 6).
- **Tests del plan:** están todos y pasan (84 en `tests/test_config.py`): se leen del entorno, `1m`, `1.5` y vacío se rechazan nombrando el campo, y `OPTIONAL_DEFAULTS` y el
  test de `.env.example` ganan las dos.
- **RED repetido** en una copia fuera del repositorio, con el `config.py` de `5658f49`: 10 failed, 74 passed; son los ocho casos nuevos y los dos tests ampliados.
- **Tres mutaciones en esa copia,** y los tests ven las tres: 30 minutos por defecto (1 failed), la espera como `float` (3 failed) y `.env.example` sin la espera (1 failed).
- **Criterio de aceptación:** en esa copia, sin `.env` y con solo las seis variables obligatorias, `app.main` se importa, su ciclo de arranque corre y la configuración da 15 y 60.
  No se abrió un puerto ni se conectó a una base.
- **"Verificación final" del plan:** no toca todavía (la última fase es la J). De sus puntos, el 8 da lo esperado: sin salida.
- **`progress.json`:** hash real, `current_target` en `Fase_E`, `last_handoff` al día y `edit_rules` intacto.
- **Límites ya declarados, no son hallazgos:** nadie usa todavía las dos variables, y los textos que citan los comentarios llegan en las fases E y G; aceptan cero y negativos, como
  sus vecinas, cuya forma pide el plan; y los comentarios citan ADR-0048, que se escribe en la fase J, en el mismo PR.

## Auditoría Fase E — 2026-12-31
**Veredicto Fase E: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Comprobado en esta auditoría, sobre `1bf4b7b` con el árbol limpio:

- **Compuerta:** código 0; 2114 passed (línea base, 2083); cobertura 99,58 % (línea base, 99,57 %); 4 contratos KEPT; ruff y mypy, 0 errores, también por separado en los
  cuatro archivos de la fase.
- **Commit `75a159f`:** asunto y cuerpo iguales a los del plan; toca solo los cuatro archivos de la fase.
- **Textos (la comparación que el plan deja a la auditoría):** con un guion propio, los asuntos y los textos de D1, D2 y D3 son los de la sección D de la adenda, con la frase de D3 que
  dicta E1, sin contar etiquetas ni saltos de línea. Lo único que añaden es lo que ya traía la plantilla: el encabezado y la línea de derechos del pie.
- **Correo de verificación:** el mensaje entero (asunto, destinatario y cuerpo, byte a byte) es igual al que arma el `email.py` de `0a6e6e5`.
- **Cambios exactos:** la plantilla está escrita una vez, con el botón y la línea del pie opcionales; D2 no lleva ningún enlace; D3 usa el enlace de verificación de siempre.
- **Tests del plan:** están todos y pasan (34 en los dos archivos). Ninguna aserción que ya existía se quita ni se edita. El doble del cliente SMTP es automático y con `autospec`.
- **RED repetido** en una copia fuera del repositorio: con el `email.py` de `0a6e6e5`, `test_email.py` no se importa; con tres funciones que no envían nada, 12 failed, 22 passed, y
  son los doce casos nuevos, uno por uno.
- **Ocho mutaciones en esa copia,** y los tests ven las ocho: D1 sin token, D1 con la ruta de verificación, el enlace sin su texto, un "None" en el pie, el error de SMTP tragado, texto
  plano, el doble sin `autouse` y el doble sin `autospec`.
- **"Verificación final" del plan:** no toca todavía (la última fase es la J). De sus puntos, el 2 da la línea de esta fase, en `app/core/email.py` (la otra nace en G), y el 8, sin salida.
- **`progress.json`:** hash real, `current_target` en `Fase_F`, `last_handoff` al día y `edit_rules` intacto.
- **Límites ya declarados, no son hallazgos:** nadie envía todavía los tres correos (fases G e I); ninguno se ha visto en un buzón de verdad (la ronda); y los docstrings citan ADR-0048,
  que se escribe en la fase J, en el mismo PR.

## Auditoría Fase F — 2026-12-31
**Veredicto Fase F: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Comprobado en esta auditoría, sobre `97f1647` con el árbol limpio:

- **Compuerta:** código 0; 2152 passed (línea base, 2083); cobertura 99,58 % (línea base, 99,57 %); 4 contratos KEPT; ruff y mypy, 0 errores, también por separado en los
  cinco archivos de la fase.
- **Commit `6f749c5`:** asunto y cuerpo iguales a los del plan (comparados con `diff`); toca solo los cinco archivos de la fase.
- **Cambios exactos:** el enlace lleva `sub`, `scope` propio, `pwd` y `exp`, y no se guarda. El `UPDATE` exige el mismo id, correo y hash y que la cuenta no esté borrada, y dice si cambió
  algo. Pedir escribe solo `password_reset_sent_at`, sin auditoría, y suelta la conexión. Usar sigue el orden del análisis: firma, plazo y `scope`; cuenta; marca; soltar; calcular en su
  hilo; `UPDATE`; auditoría y `commit()` juntos. La fila es la de C13. T3 es, carácter a carácter, el del plan, en una sola constante.
- **Tests del plan:** están todos y pasan (38 en `tests/test_password_reset_service.py`).
- **RED repetido** en una copia fuera del repositorio, con los dos métodos del servicio sin implementar: 36 failed, 2 passed; los dos que pasan prueban solo el token.
- **Catorce mutaciones en esa copia,** y los tests ven las catorce: el `UPDATE` sin el hash, sin el correo o sin mirar el borrado, y su resultado ignorado; pedir para borradas o solo para activas; usar
  sin `scope`, sin comparar la marca, sin soltar la conexión, calculando en el bucle, activando la cuenta, con un `commit()` entre las dos escrituras o sin el detalle de la
  auditoría; y el enlace con el `scope` de sesión.
- **Criterio de aceptación:** un token de sesión y uno de verificación no cambian una contraseña; el del enlace da 401 en `/usuarios/mi-perfil` y 400 en `/usuarios/verificar-email`.
- **"Verificación final" del plan:** no toca todavía (la última fase es la J). De sus puntos, los de esta fase dan lo esperado: 3, dos líneas; 4, una, en
  `app/repositories/user_repository.py`; 8, sin salida.
- **`progress.json`:** hash real, `current_target` en `Fase_G`, `last_handoff` al día y `edit_rules` intacto.
- **Límites ya declarados, no son hallazgos:** `InvalidPasswordResetTokenError` no está todavía en `_DOMAIN_ERROR_STATUS`: el plan la registra en la fase G, en el mismo PR, y hasta
  entonces ninguna ruta llama al servicio. **La auditoría de G tiene que comprobarlo,** igual que el `min_length=1` del token, sin el que un carácter que no pasa a UTF-8 sería un 500. Dos usos a
  la vez del mismo enlace no los ve la suite: los muestra el punto 3 de la ronda. Y los docstrings citan ADR-0048, que se escribe en la fase J, en el mismo PR.

## Auditoría Fase G — 2026-12-31
**Veredicto Fase G: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Comprobado en esta auditoría, sobre `d8875e6` con el árbol limpio:

- **Compuerta:** código 0; 2191 passed (línea base, 2083); cobertura 99,66 % (línea base, 99,57 %); 4 contratos KEPT; ruff y mypy, 0 errores, también por separado en los
  cinco archivos de la fase.
- **Commit `a354c65`:** asunto y cuerpo iguales a los del plan (comparados con `diff`); toca solo los cinco archivos de la fase.
- **Lo que dejó pendiente la auditoría de F:** `InvalidPasswordResetTokenError` está en `_DOMAIN_ERROR_STATUS`, con 400, y el token lleva `min_length=1`.
- **Cambios exactos:** las dos rutas son públicas, están en el inventario con 422 y arman su respuesta en el router, con `MessageResponse`. El enlace y el aviso salen en segundo plano; el aviso,
  solo después de que el servicio cambió la contraseña. El cuerpo nuevo no recorta espacios. T1 a T4 son, carácter a carácter, los del plan (comparados con un guion).
- **Tests del plan:** están todos y pasan (37 en `tests/test_password_reset.py`), con el caso de E1: con una cabecera de sesión válida, vencida o corrupta, la respuesta no cambia.
- **Criterio de aceptación:** ningún test del registro ni del alta por un superadmin se toca. `UserCreate` da lo mismo antes y después con 17 valores de contraseña y sin el campo, y el resto
  del OpenAPI, sin contar lo que nace en esta fase, sale idéntico al de `62f3f28`.
- **RED repetido** en una copia fuera del repositorio, con los tres archivos de `app/` de `62f3f28`: 3 failed, 108 passed, 37 errors. Los errores son de los dobles de los dos correos, que el router
  no importaba.
- **Diecisiete mutaciones en esa copia,** y los tests ven las diecisiete: la excepción sin registrar o como 401; el tope ausente, en caracteres, de 73 o de 71; el token sin largo mínimo; recortar
  espacios; cada una de las cuatro reglas de la contraseña relajada; sin aviso, o con el aviso antes de cambiar; otro texto cuando no sale enlace; el token en la respuesta; y la dirección del
  cliente con su `/` final.
- **Sondas aparte:** nueve tokens raros (con `ñ`, con el carácter nulo, de 200 000 caracteres, uno bueno alterado, entre otros) y cinco cuerpos que no son el esperado dan 400 o 422, nunca 401 ni 500.
- **"Verificación final" del plan:** no toca todavía (la última fase es la J). De sus puntos, los de esta fase dan lo esperado: 1, 1 y 1, con el inventario en verde; 2, dos líneas; 3, dos; 4,
  una; 8, sin salida.
- **`progress.json`:** hash real, `current_target` en `Fase_H`, `last_handoff` al día y `edit_rules` intacto.
- **Límites ya declarados, no son hallazgos:** `token` en el diccionario de campos, que pide el plan, cambia también el texto del 422 de `GET /usuarios/verificar-email` sin su parámetro ("enlace"
  donde decía "token"), y no su `raw_field`. Dos usos a la vez del mismo enlace y los correos de verdad son de la ronda. Los README nombran las rutas en la fase J, y los docstrings citan
  ADR-0048, que se escribe en ella, en el mismo PR.

## Auditoría Fase H — 2026-12-31
**Veredicto Fase H: PASS (0 bloqueantes, 1 opcionales).**

[OPCIONAL] — Fase H — El docstring de `UserService.update_user_account` enumera las reglas de la política sobre la propia cuenta (el rol, `is_active`) y no nombra la del correo — `app/services/user_service.py:517-523`.
Ese archivo no es de esta fase; la I lo toca, pero su plan no pide este cambio.

Comprobado en esta auditoría, sobre `4012724` con el árbol limpio:

- **Compuerta:** código 0; 2212 passed (línea base, 2083); cobertura 99,66 % (línea base, 99,57 %); 4 contratos KEPT; ruff y mypy, 0 errores, también por separado en los
  cuatro archivos de la fase.
- **Commit `b8d4542`:** asunto y cuerpo iguales a los del plan (comparados con un guion); toca solo los cuatro archivos de la fase.
- **Cambios exactos:** `assert_can_update` rechaza, sobre la propia cuenta y para quien no es superadmin, un `email` distinto del guardado, y su docstring dice que mira el valor. T5 y T6 son,
  carácter a carácter, los del plan. La excepción es `AuthorizationError`, ya registrada con 403.
- **Tests del plan:** están todos y pasan: los tres roles con el mismo correo, en mayúsculas y con otro; un admin sobre un turista; y un superadmin sobre un admin. Los dos tests que cambian de rol
  conservan sus aserciones.
- **Criterio de aceptación:** `test_patch_changing_only_the_case_keeps_the_email` y `test_be38_email_in_another_case_is_unchanged` pasan, y el commit no los toca.
- **RED repetido** en una copia fuera del repositorio, sin la regla: 8 failed, 165 passed; los ocho son los rechazos, cuatro de la política sola y cuatro por la ruta.
- **Ocho mutaciones en esa copia:** los tests ven siete (por clave en vez de por valor; solo turistas; solo admins; también el superadmin; también a terceros; las dos anteriores juntas; y comparar por
  identidad de objeto en vez de por cédula). La octava, T5 y T6 cruzados, no la ven, y es lo esperado: AGENTS §5 prohíbe afirmar sobre texto en español.
- **"Verificación final" del plan:** no toca todavía (la última fase es la J). De sus puntos, los de esta fase dan lo esperado: 5, dos líneas; 8, sin salida; 10, `2`.
- **`progress.json`:** hash real, `current_target` en `Fase_I`, `last_handoff` al día y `edit_rules` intacto.
- **Límites ya declarados, no son hallazgos:** los docstrings citan ADR-0048, y los README no dicen todavía este 403: los dos son de la fase J, en el mismo PR.

## Auditoría Fase I — 2026-12-31
**Veredicto Fase I: PASS (0 bloqueantes, 1 opcionales).**

[OPCIONAL] — Fase I — El enlace de verificación del correo viejo, abierto en el mismo instante en que el admin guarda el correo nuevo, deja la cuenta en un estado que la tabla no tiene — `app/services/user_service.py:570-605`
(el cambio) y `:270-292` (el enlace): ninguno bloquea la fila ni vuelve a mirarla al guardar. Solo le pasa a una cuenta con la marca vacía y un enlace vigente. El plan no nombra esta carrera; la decide David antes de la ronda. Medido
con una sonda en una copia, contra SQLite, intercalando las dos peticiones; contra PostgreSQL no se probó:
- **El enlace entra entre la lectura y el guardado del cambio** (la que declara el handoff), con la cuenta inactiva: queda con el correo nuevo, activa y verificada, sin que nadie comprobara ese correo.
- **El cambio entra entre la lectura y el guardado del enlace,** con la cuenta inactiva: el mismo resultado, y la respuesta del admin había dicho `is_active: false`.
- **Lo mismo, con una cuenta activa que nunca verificó:** queda inactiva y con la marca llena. El enlace nuevo ya no hace nada y el reenvío no le llega: solo la activa un administrador.
- **De las dos salidas que propone el handoff,** escribir siempre las dos columnas en `update_user_account` cierra solo el primer caso: en los otros dos, el enlace guarda después. Cerrarlos pide tocar también `verify_email_account`.
  Esto último sale de leer el código, no de probar un arreglo.

Comprobado en esta auditoría, sobre `33090c5` con el árbol limpio:

- **Compuerta:** código 0; 2254 passed (línea base, 2083); cobertura 99,66 % (línea base, 99,57 %); 4 contratos KEPT; ruff y mypy, 0 errores, también por separado en los
  cuatro archivos de la fase.
- **Commit `a828614`:** asunto y cuerpo iguales a los del plan (comparados con `diff`); toca solo los cuatro archivos de la fase.
- **Cambios exactos:** `_must_verify_new_email` dice, leída fila por fila, lo mismo que la tabla del plan, con el correo por valor, el rol con que queda y la papelera. Con enlace, escribe `verification_sent_at` y suelta la
  conexión después de guardar. La auditoría sale de lo que queda. D3 sale en segundo plano, y la respuesta tiene los mismos campos.
- **Tests del plan:** están todos y pasan (42 en `tests/test_tourist_email_change.py`), con el caso de E1 de los 59 y los 61 segundos.
- **Criterio de aceptación:** el commit no toca ningún test anterior, y la suite entera pasa.
- **RED repetido** en una copia fuera del repositorio: con el servicio y el router de `83e9c1d`, 42 errors, porque el router no importaba el correo que se dobla; con el router nuevo y el servicio sin la regla, 21 failed, 21 passed.
- **Diecisiete mutaciones en esa copia,** y los tests ven las diecisiete: cinco de cuándo aplica (sin el rol, con el rol de antes, sin la papelera, el correo por clave, siempre con la cuenta inactiva); cuatro de `is_active` y la marca;
  no vaciar la marca, no escribir la hora, no desactivar, auditar lo enviado y no soltar la conexión; el token de otra dirección; otro correo; y la dirección del cliente con su `/` final.
- **"Verificación final" del plan:** no toca todavía (la última fase es la J). De sus puntos: 8, sin salida; 9, `33`; 10, `2`.
- **`progress.json`:** hash real, `current_target` en `Fase_J`, `last_handoff` al día y `edit_rules` intacto.
- **Sigue abierto** el hallazgo opcional de la fase H (el docstring de `update_user_account`), que decide David: esta fase no lo tenía en su plan.
- **Límites ya declarados, no son hallazgos:** una cuenta activa sin verificar que la misma petición desactiva conserva la marca vacía, como dice la tabla, y puede pedir el reenvío `(backlog BE-63)`. Los docstrings citan
  ADR-0048, que se escribe en la fase J, en el mismo PR.
- **Parada de David:** ahora viene la ronda. J no empieza antes.

## Auditoría Fase J — 2026-12-31
**Veredicto Fase J: PASS (0 bloqueantes, 1 opcionales).**

[OPCIONAL] — Fase J — La línea de `PATCH /usuarios/{cedula}` de los dos README dice "una cuenta verificada que un administrador […] desactiva en la misma petición" no recibe enlace; tampoco lo recibe una activa sin verificar
— `README.md:282`, `README.es.md:279`, contra `app/services/user_service.py:640-643` (sonda sobre `_must_verify_new_email`: activa, sin verificar y con `is_active: false`, sin enlace). La tabla de la fase I y el punto 9 de ADR-0048
lo dicen bien: "activa", sin mirar la marca. El plan no pedía ese detalle en los README, y lo que sí pedía está y es correcto.

Comprobado en esta auditoría, sobre `aeea2dc` con el árbol limpio:

- **Compuerta:** código 0; 2254 passed (línea base, 2083); cobertura 99,66 % (línea base, 99,57 %); 4 contratos KEPT; ruff y mypy, 0 errores. La fase no toca ningún `.py`.
- **Commit `1a9da28`:** asunto y cuerpo iguales a los del plan (comparados con `diff`); toca solo los cinco archivos de la fase.
- **ADR-0048:** comparado con `diff` contra el bloque del plan, que ya lleva E1 y E2, cambia una sola línea: "Estado", con `31 dic 2026` donde decía `{fecha}`, el día en que David aprobó el plan.
- **ADR-0022 y ADR-0023:** cambia solo "Estado", con el texto del plan, partido en renglones como en los demás ADR superados.
- **README:** las dos rutas en la lista pública; en la privada, quién cambia el correo de quién y que el turista queda inactivo. Los dos dicen lo mismo, y ninguno nombra la página del cliente. Lo que dicen de las rutas (200 siempre,
  15 minutos, 60 segundos, 400 y 422) coincide con el código, de lectura.
- **Tests del plan:** ninguno; es documentación. `check_docs`, dentro de la compuerta, en verde.
- **Criterio de aceptación:** ningún `{fecha}` en `docs/adr/`.
- **La ronda, antes de J,** como pide el plan: `ronda.md` dice 121 de 121, con los puntos 3 y 4 en verde (`bc20c45`, anterior a `1a9da28`). Esta auditoría la leyó; no la repitió.
- **`progress.json`:** hash real, `current_target` en `null` (no quedan fases), `last_handoff` al día y `edit_rules` intacto.

"Verificación final" del plan, los doce puntos con lo esperado:

| | Esperado | Salió |
|---|---|---|
| 1 | 1 y 1; tests en verde | 1 y 1; `116 passed` |
| 2 | 2 líneas | `app/core/email.py:9` y `app/api/routers/user.py:261` |
| 3 | 2 líneas | `app/core/security.py:81` y `app/adapters/fake_payment_gateway.py:98` |
| 4 | 1 línea | `app/repositories/user_repository.py:117` |
| 5 | alguna línea | `app/services/user_access_policy.py:128` y `:129` |
| 6 | sin salida | sin salida |
| 7 | 1 y 1; sin salida | 1 y 1; sin salida |
| 8 | sin salida | sin salida |
| 9 | 33, sin el texto de `AGENTS.md` | 33 |
| 10 | 2 | 2 |
| 11 | 3 archivos; sin salida | 0022, 0023 y 0048; sin salida |
| 12 | código 0, 2083 tests o más, 99,57 % o más | código 0, 2254, 99,66 % |

- **Opcionales anteriores:** el de la fase I lo decidió David ("declararlo", E2): está en "Consecuencias" de ADR-0048 y en `(backlog BE-111)`. El de la fase H sigue abierto: el docstring de `update_user_account`
  (`app/services/user_service.py:538-541`) no nombra la regla del correo propio; lo decide David.
- **Límites ya declarados, no son hallazgos:** `docs/para-el-cliente.md:346` dice todavía "sin rutas todavía", y `docs/CONTEXT.md`, `docs/PLAN.md`, `docs/backlog.md` y el texto de `AGENTS.md` §3 siguen pendientes: son de la
  sesión Mentor, al cerrar (Residuales 5 y 6 del plan).
