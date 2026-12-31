# Ronda de BE-110 — 31 dic 2026: recuperar la contraseña, y quién cambia el correo, contra PostgreSQL y en un buzón de verdad

**Qué es.** La parada del plan después de la fase I ("Lo que tiene que mostrar la ronda"): lo que la suite no ve. La suite corre en SQLite, con una sola conexión, y ningún test envía un correo.

**Quién hizo qué.** Los dos guiones los escribió la sesión Mentor cuando las nueve fases ya estaban auditadas. David corrió la ronda una vez, a las 14:53, con `venv\Scripts\python.exe build\be110\ronda.py`, sobre `d1c84cc`, y los correos a las 15:01, con `build\be110\correos.py`. La sesión leyó la
salida de la ronda del archivo que el guion deja, y los correos, en tres capturas de David. Los guiones quedan fuera de git (`build/be110/`; huella de `ronda.py`, `26e69b4450c7`).

**Cómo comprueba.**
1. **No escribe en la base de David.** La copia dentro del mismo PostgreSQL, trabaja en la copia y la borra. Al terminar compara la base original con la foto del comienzo.
2. **La migración,** sobre la copia de sus datos: sube, baja y vuelve a subir, con `alembic`.
3. **Las rutas,** llamadas dentro del proceso, con cuentas inventadas que entran con su contraseña por el login. Los correos se recogen antes de salir, y el enlace se lee de ahí. Lo guardado se lee aparte, con SQL.
4. **Lo que ocurre a la vez:** otra conexión retiene la cuenta hasta que las dos peticiones están en fila en PostgreSQL, y la suelta. Así se fija cuál entra primero. Después repite cada caso 10 veces sin retener nada; en el de la contraseña y el correo, separándolas de 0 a 0,45 s, porque calcular la
   contraseña tarda.

No imprime secretos, ni nombres, correos o cédulas de la base de David.

**Cómo se probó el guion antes,** en el contenedor de la sesión, con CPython 3.14.6, contra un PostgreSQL 16.16 con 12 cuentas inventadas y el código de `d1c84cc`: sin tocar el código, 121 comprobaciones, todas pasan, también desde una base sin la migración de BE-72; con la base ya migrada son 116. Con una
conexión abierta, se detiene sin tocar nada. Con veinticinco defectos puestos a propósito, uno a la vez y con 3 repeticiones sueltas en lugar de 10, los ve todos y borra siempre la copia:

| Defecto | Lo primero que dijo el guion |
|---|---|
| El `UPDATE` no exige el mismo hash | dos a la vez con el mismo enlace: 200 y 200 |
| El `UPDATE` no exige el mismo correo | con el correo ya cambiado, el enlace del viejo cambia la contraseña |
| No mira si el `UPDATE` cambió algo | dos a la vez: 200 y 200 |
| El enlace no compara la marca | el mismo enlace sirve dos veces |
| La sesión no compara la marca | la sesión vieja sigue en 200 |
| Cambiar la contraseña activa la cuenta | la inactiva queda activa |
| Solo turistas, o solo cuentas activas, piden el enlace (dos defectos) | no sale el correo |
| No espera entre dos enlaces | el segundo sale enseguida |
| La respuesta dice que no hay cuenta | no es la misma |
| La auditoría lleva los hashes | la fila no es la esperada |
| Un enlace que no sirve es 401 | 401 donde iba 400 |
| Sin el tope de 72 bytes | dos 500 donde iban 422 |
| La migración llena la columna | 12 cuentas donde iban 0 |
| Bajar la migración quita otra columna | un error al leer la copia |
| Cambiar el correo no vacía la marca | la cuenta no queda esperando |
| Al que desactivó un admin le llega el enlace | sale un correo que no iba |
| `is_active: false` no frena el enlace | sale un correo que no iba |
| `is_active: true` lo deja activo | activo donde iba inactivo |
| El correo se mira por clave y no por valor | el formulario del admin desactiva la cuenta |
| Un admin cambia su propio correo | 200 donde iba 403 |
| No escribe la hora del enlace al correo nuevo | el reenvío llega enseguida |
| También desactiva a un admin | inactivo donde iba activo |
| El enlace dura una hora | 60 minutos |
| El aviso no sale | cero correos |

**Resultado: 121 de 121,** sobre 41 cuentas y PostgreSQL 16.14. En las diez parejas sueltas de contraseña y correo, entró primero el correo 4 veces y la contraseña 6, siempre con uno de los dos finales previstos. Ningún interbloqueo.

**Los tres correos de verdad,** en un Gmail de David, en el navegador: llegaron los tres, con su asunto, y David dice que se leen bien. "Recupere su contraseña" y "Confirme su correo", a la bandeja principal. **"Su contraseña cambió", a spam;** Gmail dice que se parece a mensajes que antes se marcaron así. La sesión
propuso probar otros textos, y David lo dejó como está (15:07): "algunos llegan a span y ya, es un mvp". ADR-0048 lo declara.

**Un caso que el plan no nombraba** (hallazgo opcional de la auditoría de la fase I): el enlace de verificación del correo viejo, abierto en el mismo instante en que un admin guarda el nuevo. La sesión lo reprodujo contra su PostgreSQL, en los dos órdenes: una cuenta inactiva sin verificar queda activa y verificada con el
correo nuevo; una activa que nunca verificó queda inactiva y con la marca llena. Lanzadas a la vez, 135 de 200. **David: "declararlo"** (15:05): `(backlog BE-111)`.

**Lo que no muestra.**
- Cuántas peticiones aguantan las rutas: no hay límite `(backlog BE-100)`.
- La migración sobre la base de David: subió en la copia. En la suya se corre aparte, con `alembic upgrade head`.
- Los correos en la aplicación del celular, ni en otro buzón que no sea ese Gmail.
- La página del cliente que abre el enlace: no existe todavía.

## Salida literal

```text
Ronda de BE-110 - 2026-12-31 14:53:39 | commit d1c84cc | Python 3.14.3

1. La migracion, sobre una copia de tu base
  PostgreSQL 16.14 | tu base esta en b72f1c9e4a60 | cuentas: 41
  PASA  alembic upgrade b110d7a3f258: codigo 0
  PASA  la copia queda en b110d7a3f258
  PASA  la columna, puesta
  PASA  las cuentas que ya existian no cambian
  PASA  la columna llega vacia en todas
  PASA  alembic downgrade b72f1c9e4a60: codigo 0
  PASA  la copia queda en b72f1c9e4a60
  PASA  la columna, quitada
  PASA  las cuentas que ya existian no cambian
  PASA  alembic upgrade b110d7a3f258: codigo 0
  PASA  la copia queda en b110d7a3f258
  PASA  la columna, puesta
  PASA  las cuentas que ya existian no cambian
  PASA  la columna llega vacia en todas
  PASA  alembic check: el modelo y la base dicen lo mismo: codigo 0

2. El recorrido
  PASA  pedir el enlace para un correo sin cuenta: 200, y no sale nada
  - Laura, turista
  PASA  pedirlo responde letra por letra lo mismo que sin cuenta
  PASA  sale un solo correo, al suyo, con un enlace a la pagina del cliente: 1
  PASA  pedirlo otra vez enseguida: la misma respuesta, y no sale nada
  PASA  pone la contrasena nueva: 200
  PASA  sale el aviso, sin enlace y sin la contrasena
  PASA  la respuesta no abre sesion ni repite el token o la contrasena
  PASA  cambia la contrasena y nada mas
  PASA  la vieja no entra; la nueva, si
  PASA  la sesion que tenia abierta queda cerrada
  PASA  y la nueva sirve
  PASA  auditoria: una fila, suya, que dice que cambio y nada mas
  PASA  el mismo enlace otra vez: 400, y sin aviso
  - Marta, admin
  PASA  pedirlo responde letra por letra lo mismo que sin cuenta
  PASA  sale un solo correo, al suyo, con un enlace a la pagina del cliente: 1
  PASA  pedirlo otra vez enseguida: la misma respuesta, y no sale nada
  PASA  pone la contrasena nueva: 200
  PASA  sale el aviso, sin enlace y sin la contrasena
  PASA  la respuesta no abre sesion ni repite el token o la contrasena
  PASA  cambia la contrasena y nada mas
  PASA  la vieja no entra; la nueva, si
  PASA  la sesion que tenia abierta queda cerrada
  PASA  y la nueva sirve
  PASA  auditoria: una fila, suya, que dice que cambio y nada mas
  PASA  el mismo enlace otra vez: 400, y sin aviso
  - Sofia, superadmin
  PASA  pedirlo responde letra por letra lo mismo que sin cuenta
  PASA  sale un solo correo, al suyo, con un enlace a la pagina del cliente: 1
  PASA  pedirlo otra vez enseguida: la misma respuesta, y no sale nada
  PASA  pone la contrasena nueva: 200
  PASA  sale el aviso, sin enlace y sin la contrasena
  PASA  la respuesta no abre sesion ni repite el token o la contrasena
  PASA  cambia la contrasena y nada mas
  PASA  la vieja no entra; la nueva, si
  PASA  la sesion que tenia abierta queda cerrada
  PASA  y la nueva sirve
  PASA  auditoria: una fila, suya, que dice que cambio y nada mas
  PASA  el mismo enlace otra vez: 400, y sin aviso
  - Pedro, una cuenta inactiva y sin verificar
  PASA  pedirlo responde letra por letra lo mismo que sin cuenta
  PASA  sale un solo correo, al suyo, con un enlace a la pagina del cliente: 1
  PASA  pedirlo otra vez enseguida: la misma respuesta, y no sale nada
  PASA  pone la contrasena nueva: 200
  PASA  sale el aviso, sin enlace y sin la contrasena
  PASA  la respuesta no abre sesion ni repite el token o la contrasena
  PASA  cambia la contrasena y nada mas
  PASA  la vieja no entra; la nueva, tampoco: sigue inactiva (403)
  PASA  auditoria: una fila, suya, que dice que cambio y nada mas
  PASA  el mismo enlace otra vez: 400, y sin aviso
  - Los enlaces que no sirven
  PASA  el enlace dura 15 minutos: 15.0
  PASA  no lleva la contrasena guardada
  PASA  vencido, falso, de sesion, de verificacion y un texto cualquiera: 400, nunca 401
  PASA  y los cinco responden lo mismo
  PASA  el del enlace no abre una sesion
  PASA  ni verifica un correo
  PASA  corta, sin mayuscula, sin minuscula, sin numero, de 73 bytes y de 40 enes: 422
  PASA  despues de todo eso, la contrasena es la de antes
  PASA  y el enlace sigue sirviendo: con 72 bytes justos, 200, y entra
  PASA  una cuenta en la papelera: no sale enlace, y el que tenia ya no sirve

3. Dos cambios de contrasena a la vez
  - Con el mismo enlace
  PASA  en fila: el primero 200 y el segundo 400
  PASA  entra solo la contrasena del que respondio 200, con una fila de auditoria y un aviso
  PASA  10 veces sin retener nada: siempre uno y solo uno
  - Con dos enlaces distintos de la misma cuenta
  PASA  en fila: el primero 200 y el segundo 400
  PASA  entra solo la contrasena del que respondio 200, con una fila de auditoria y un aviso
  PASA  10 veces sin retener nada: siempre uno y solo uno
  PASA  ningun interbloqueo (40P01) en PostgreSQL

4. Un cambio de contrasena a la vez que un admin cambia el correo de esa cuenta
  PASA  en fila, primero la contrasena: 200 y 200, y despues cambia el correo
  PASA  en fila, primero el correo: el enlace del correo viejo es 400, y la contrasena no cambia
  PASA  10 veces sin retener nada: siempre uno de esos dos finales: primero el correo: 4, primero la contrasena: 6
  PASA  ningun interbloqueo (40P01) en PostgreSQL

5. Quien cambia el correo de una cuenta
  - Las cinco filas de la tabla: un admin le cambia el correo a un turista
  PASA  activa: queda inactiva, con enlace al correo nuevo
  PASA    auditoria: una fila, del admin, con lo que de verdad cambio
  PASA    y su sesion queda cerrada
  PASA    abre el enlace: activa, verificada, y entra con el correo nuevo
  PASA  activa, con is_active true: queda inactiva, con enlace al correo nuevo
  PASA    auditoria: una fila, del admin, con lo que de verdad cambio
  PASA    y su sesion queda cerrada
  PASA    abre el enlace: activa, verificada, y entra con el correo nuevo
  PASA  activa, con is_active false: queda inactiva, sin enlace al correo nuevo
  PASA    auditoria: una fila, del admin, con lo que de verdad cambio
  PASA    y su sesion queda cerrada
  PASA    y si pide otro enlace de verificacion, no le llega
  PASA  inactiva y sin verificar: queda inactiva, con enlace al correo nuevo
  PASA    auditoria: una fila, del admin, con lo que de verdad cambio
  PASA    abre el enlace: activa, verificada, y entra con el correo nuevo
  PASA  inactiva, la desactivo un admin: queda inactiva, sin enlace al correo nuevo
  PASA    auditoria: una fila, del admin, con lo que de verdad cambio
  PASA    y si pide otro enlace de verificacion, no le llega
  PASA  inactiva, la desactivo un admin, con is_active true: queda inactiva, con enlace al correo nuevo
  PASA    auditoria: una fila, del admin, con lo que de verdad cambio
  PASA    abre el enlace: activa, verificada, y entra con el correo nuevo
  - Lo que no la deja esperando
  PASA  el formulario del admin, con el mismo correo: sigue activa, sin enlace, y su sesion vive
  PASA  un correo que ya es de otra cuenta: 409, no cambia nada y no sale nada
  PASA  el de un admin, cambiado por un superadmin: sigue activo
  - Pedir otro enlace para el correo nuevo
  PASA  enseguida y a los 59 segundos no le llega; a los 61, si
  - El propio
  PASA  tourist: con el mismo correo, en mayusculas, 200 y guarda lo demas
  PASA  tourist: con otro correo, 403, y no se guarda nada
  PASA  admin: con el mismo correo, en mayusculas, 200 y guarda lo demas
  PASA  admin: con otro correo, 403, y no se guarda nada
  PASA  superadmin: con el mismo correo, en mayusculas, 200 y guarda lo demas
  PASA  superadmin: con otro correo, 200
  - Otra persona registra el correo viejo
  PASA  la sesion de la primera no abre la cuenta de la segunda
  PASA  ni su enlace le cambia la contrasena

6. Una sesion emitida antes de este codigo
  PASA  sin la marca, 401
  PASA  y entrar de nuevo la arregla

  PASA  ninguna fila de auditoria lleva una contrasena, su hash ni un token

Al terminar
  PASA  la copia quedo borrada
  PASA  tu base quedo como estaba: la misma migracion, las mismas cuentas y las mismas filas

Comprobaciones: 121 | fallan: 0
```
