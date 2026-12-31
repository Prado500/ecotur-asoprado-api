# ADR-0048 — La contraseña se recupera con un enlace de un solo uso, y el correo de una cuenta lo cambia ASOPRADO

- **Estado:** aceptado (David, 31 dic 2026, al aprobar el plan de BE-110)
- **Propuesta:** Claude, `plan-redactor` (31 dic 2026), sobre las decisiones de David del 30 y del 31 dic (secciones A y B de la
  adenda de la verificación de BE-110) y las consecuencias que leyó de ellas la sesión Mentor
- **Ubicación en el repo:**
  `docs/adr/0048-la-contrasena-se-recupera-con-un-enlace-de-un-solo-uso-y-el-correo-lo-cambia-asoprado.md`
- **Supersede parcialmente:**
  1. ADR-0022, en el punto 1: "ningún acto de un administrador la llena ni la vacía". Cambiar el correo de un turista la vacía
     (punto 9). Sigue siendo cierto que solo el enlace la llena.
  2. ADR-0023, en el punto 3: quién escribe `verification_sent_at`. También ese cambio de correo.

  El resto de los dos sigue vigente.
- **Origen:** backlog BE-110 y BE-108; `docs/deuda/BE-110/verificacion.md`, con su adenda, y `docs/deuda/BE-110/plan.md`. Relación:
  ADR-0012 (rutas públicas y reglas de dato), ADR-0016 (correo en minúsculas), ADR-0017 y ADR-0019 (las cuentas administrativas),
  ADR-0021 (la auditoría), ADR-0024 (quién escribe los textos), ADR-0030 (la transacción), ADR-0040 (la política de datos) y ADR-0045
  (la contraseña se calcula en su hilo y sin conexión: aquí hay un sitio más que lo hace). Adelanta una parte de `(backlog BE-12)`.

## Contexto

Quien olvidaba su contraseña perdía su cuenta: ninguna ruta la cambiaba, registrarse de nuevo era 400, y ni un admin ni un superadmin
podían ponerle otra. El enlace de verificación no servía de modelo exacto: surte efecto una vez porque llena una marca en la cuenta, y una
contraseña no tiene ninguna.

Había dos huecos al lado. Cambiar la contraseña no habría cerrado las sesiones abiertas, porque el token de sesión no decía nada de ella. Y
un turista cambiaba su propio correo sin que nadie comprobara que el nuevo era suyo: con la recuperación, quien encontrara una sesión
abierta se quedaba con la cuenta. Además, un token que solo nombra el correo abre la cuenta de quien registre después ese correo.

## Decisión

1. **Pedir el enlace:** `POST /usuarios/recuperar-contrasena`, pública. Responde siempre lo mismo, exista o no la cuenta, sea cual sea su
   estado y haya pasado o no el intervalo.
2. **Lo recibe toda cuenta no borrada,** de turista, de admin o de superadmin, activa o no (David). Entre dos enlaces pasan 60 segundos;
   la hora va en `users.password_reset_sent_at`, sin auditoría.
3. **Usarlo:** `POST /usuarios/restablecer-contrasena`, pública, con el token y la contraseña en el cuerpo, nunca en la dirección. No abre una
   sesión. **Cambia la contraseña y nada más** (David): una cuenta inactiva sigue inactiva, y su marca de correo verificado no cambia.
4. **La marca de la contraseña.** Es un HMAC-SHA256 del hash guardado, con la clave de la aplicación. No deja ver el hash, y cambia con cada
   contraseña que se guarda, aunque sea la misma, porque la sal es nueva. La calcula solo `password_mark` (`app/core/security.py`).
5. **El enlace dura 15 minutos y sirve una vez** (David), sin guardarse: lleva su propio `scope` y la marca. Al usarlo la marca cambia, y con
   ella mueren ese enlace y cualquier otro pendiente. Uno pedido antes de que cambiara el correo de la cuenta no abre la de quien
   registre después el viejo.
6. **Cambiar la contraseña cierra todas las sesiones** (David): el token de sesión lleva la misma marca y el guard la compara. Un token sin
   ella es 401.
7. **El token se comprueba antes de calcular nada, y la cuenta otra vez al guardar.** Entre las dos cosas pasa un cuarto de segundo sin
   conexión: el `UPDATE` exige que el hash, el correo y la cuenta sean los que se leyeron. De dos usos a la vez, uno se rechaza. Usado,
   vencido y falso responden el mismo 400, con el mismo texto, y nunca 401: el cliente envía su token en toda petición, y ante un 401
   cierra la sesión y pierde la página del enlace.
8. **Un turista y un admin no cambian su propio correo** (David): 403, y no se guarda nada. El de un turista lo cambia ASOPRADO; el de un
   admin, un superadmin; y un superadmin, el suyo. La regla mira el valor: enviar el mismo correo pasa.
9. **Si un administrador cambia el correo de un turista, la cuenta queda inactiva hasta que verifique el nuevo** (David): se vacía la marca y
   sale el enlace de verificación de siempre, con otro texto. Solo si el correo cambia de valor, si la cuenta queda como turista y si no
   está en la papelera. A la que ya había desactivado un administrador le cambia el correo, conserva su marca y no recibe enlace. En la misma petición,
   `is_active: false` sobre una cuenta activa la desactiva sin enlace, y `is_active: true` no la activa: la activa el enlace.
10. **Auditoría.** Una contraseña cambiada es un `UPDATE` de la cuenta, con ella misma como autora y
    `{"password_changed": {"old": false, "new": true}}`: la forma de ADR-0021 para un hecho que no es una columna. Nunca lleva la
    contraseña, su hash ni el token. Un correo cambiado es el `UPDATE` de siempre, con `is_active` si cambió.
11. **Un aviso al correo de la cuenta cuando su contraseña cambió** (David).
12. **La contraseña nueva cumple las reglas del registro,** escritas una vez, y no pasa de 72 bytes: 422. Se guarda tal como se escribió.
13. **La política de datos pasa a `borrador-4`** (ADR-0040, punto 2), en sus puntos 2, 4 y 8, con un texto que autorizó David, antes de que
    ningún commit guarde o envíe algo nuevo.

## Consecuencias

- **El día del despliegue se cierran todas las sesiones,** una vez. Cambiar la clave de la aplicación las cierra también, como antes.
- **Quien entre al correo de una cuenta puede quedarse con ella,** también con la de un admin. Es así en toda recuperación por correo. El
  correo de una cuenta que creó un superadmin no lo comprobó nadie. Y el aviso llega al mismo buzón: puede borrarlo quien siga dentro.
- **El descuido de una sesión abierta sigue vivo para un superadmin,** que sí cambia su correo.
- **Mientras no verifique el correo nuevo, un turista no ve ni cancela sus reservas.** Para dejarlo fuera, un administrador borra la cuenta: el enlace
  la activa (ADR-0022, punto 4).
- **Si un administrador escribe mal el correo, el enlace llega a un desconocido,** que tendría que abrirlo y pedir además la recuperación. David
  lo aceptó, sin código.
- **Un administrador puede activar a mano la cuenta que espera su correo nuevo,** sin que el turista abra el enlace, como ya podía con quien
  nunca verificó (ADR-0022; `(backlog BE-63)`). Es la salida si el correo no llega.
- **El enlace de verificación del correo viejo, abierto en el mismo instante en que un administrador guarda el nuevo,** puede dejar la
  cuenta activa y verificada con un correo que nadie probó o, si estaba activa sin haber verificado nunca, inactiva y con la marca llena.
  Pide un enlace vigente y milésimas de segundo, y la arregla un administrador. David lo aceptó, sin código `(backlog BE-111)`.
- **El aviso puede caer en el correo no deseado.** En la ronda llegaron los tres a un Gmail, y este cayó ahí. Salen de una cuenta de Gmail, sin
  dominio propio. David lo aceptó.
- **A una cuenta desactivada el login le sigue diciendo que verifique,** también después de cambiar su contraseña `(backlog BE-56)`.
- **Dos peticiones a la vez pueden enviar dos enlaces,** como en ADR-0023: vale el primero que se use. Y pedir el enlace puede tardar algo
  más cuando la cuenta existe, como el reenvío.
- **La API no limita peticiones** `(backlog BE-100)`. Un token falso no gasta el hilo de contraseñas; uno verdadero, una vez.
- **Los textos dicen "15 minutos" y "un minuto":** cambiar sus variables pide cambiarlos.
- **El registro y el login no cambian con más de 72 bytes:** siguen en 500 hasta `(backlog BE-99)`.
- **Cierra todas las sesiones o ninguna.** Cerrar una sola, o todas sin cambiar la contraseña, sigue en `(backlog BE-12)`.
- **Rompe dos contratos** (ADR-0025): el token de sesión anterior deja de valer, y `PATCH /usuarios/{cedula}` responde 403 donde respondía 200. La
  migración no llena ninguna fila; bajarla pierde solo las horas de envío.

## Alternativas consideradas

1. **Recuperar solo para turistas,** o solo para cuentas activas. No elegidas por David: un admin que olvida su contraseña tampoco tenía salida.
2. **Que usar el enlace verifique también el correo.** No elegida por David: un admin desactivado, cuya marca siempre está vacía, se
   reactivaría solo.
3. **Dejar vencer las sesiones abiertas.** No elegida por David: quien entró sin permiso seguiría dentro.
4. **Un enlace de una hora.** No elegida por David.
5. **No avisar del cambio.** No elegida por David.
6. **Que solo el turista no cambie su correo, o que nadie lo cambie.** No elegidas por David: lo primero deja el hueco en un admin, y lo segundo
   deja a un superadmin sin nadie que se lo cambie.
7. **Dejar la cuenta como está cuando un administrador le cambia el correo.** Era la recomendación de la sesión Mentor. No elegida por David: daría
   por probado un correo que nadie probó. **Solo borrar la marca,** tampoco.
8. **Rechazar el correo propio por la clave enviada,** como `role`. No elegida por David: el formulario con que un administrador edita a un
   turista la envía siempre, según la sesión del cliente, y corregir un celular habría sido un rechazo.
9. **Guardar el token, o su huella, en una tabla.** No elegida: pide limpieza y no hace falta, porque la marca ya lo gasta.
10. **Una columna con la versión de la sesión** `(backlog BE-12)`. No elegida: hace lo mismo con una migración más y con algo que recordar en
    cada cambio de contraseña.
11. **Bloquear la fila antes de calcular.** No elegida: tendría una conexión tomada durante el cálculo, contra ADR-0045.
12. **Una fila de auditoría sin detalle** al cambiar la contraseña. No elegida por David: no diría qué cambió.
13. **El tope de 72 bytes también en el registro, o en ninguna ruta todavía.** No elegidas por David: lo primero pide además otra respuesta en
    el login, y lo segundo hace nacer la ruta con un 500 conocido `(backlog BE-99)`.
14. **Rechazar el correo y `is_active` en la misma petición.** No elegida por David: es un error más que tratar, y con lo decidido la cuenta queda
    inactiva en los dos casos.
15. **Llamar `cambiar-contrasena` a la ruta del enlace.** No elegida por David: ese nombre es el de cambiarla con la sesión abierta `(backlog BE-52)`.

## Evidencia

- `docs/deuda/BE-110/verificacion.md`: doce sondas sobre `e8e9614`, contra SQLite. La sesión vieja que sigue abierta, la que abre la cuenta de otra
  persona, y quién cambiaba el correo de quién.
- OWASP, Forgot Password Cheat Sheet (`https://cheatsheetseries.owasp.org/cheatsheets/Forgot_Password_Cheat_Sheet.html`): cerrar las
  sesiones; no iniciar una después del cambio; avisar por correo, sin la contraseña; un token de un solo uso y con plazo, sin dar una
  cifra; y un límite de envíos por cuenta. La leyó la sesión Mentor el 31 dic con una herramienta que la resume; quien redactó este ADR no la abrió.
- Dos cambios a la vez no los ve la suite, que usa una sola conexión: los mostró la ronda de David contra PostgreSQL, 121 comprobaciones sin
  fallos (`docs/deuda/BE-110/ronda.md`), con los tres correos en un buzón de verdad.
