# ADR-0035 — El adaptador de Wompi arma la página de pago sin llamar a nadie, y lee el aviso antes de poder darlo por bueno

- **Estado:** aceptado (David, 21 dic 2026, al aprobar el plan de BE-27). **Superado parcialmente por ADR-0036**
  (22 dic 2026): la idempotencia de ADR-0034 que este ADR daba por vigente es la de ADR-0036, y su punto 7 alcanza también
  a un intento que ya tiene resultado, cuyo aviso verdadero sigue contando. **Y por ADR-0046** (30 dic 2026): la
  dirección de pago puede llevar `redirect-url`, y el turista puede volver al cliente. El resto sigue vigente.
- **Propuesta:** Claude, `plan-redactor` (21 dic 2026), sobre las decisiones de David del 21 dic (B1 a B7 de la adenda de
  la verificación de BE-27), las propuestas P1 a P11 del plan y su enmienda E1 (21 dic, 09:37), donde David decidió
  sobre ellas y fijó la lista exacta del punto 5
- **Ubicación en el repo:**
  `docs/adr/0035-el-adaptador-de-wompi-arma-la-pagina-de-pago-y-lee-el-aviso-antes-de-darlo-por-bueno.md`
- **Supersede parcialmente:** ADR-0034, en cuatro frases que con Wompi no se cumplen:
  1. punto 1, `interpret_event(headers, body) -> PaymentEvent`: ahora puede devolver también `None` (punto 6);
  2. punto 2, `Settings.payment_gateway` "hoy solo admite `fake`": admite además `wompi`, como ese punto anunciaba;
  3. punto 7, "porque la firma lo cubre", dicho del cuerpo: la de Wompi cubre algunos de sus valores (puntos 4 y 5);
  4. punto 7, "el adaptador la comprueba antes de leer nada": con Wompi hay que interpretar el cuerpo para poder
     comprobarla (punto 4).

  Lo demás de ADR-0034 sigue vigente, también para Wompi: los códigos del webhook, la idempotencia, un intento abierto
  por reserva y lo que hace un pago aprobado. Donde dice "`(backlog BE-27)`", léase este ADR; lo que dejaba por
  comprobar en el entorno de pruebas de Wompi está en el punto 8.
- **Origen:** backlog BE-27; `docs/deuda/BE-27/verificacion.md` (y su adenda del 21 dic); `docs/deuda/BE-27/plan.md`.
  Relación: ADR-0009 (una regla que el ADR anterior no trataba va en un ADR nuevo, no en un addendum), ADR-0013 (la
  configuración).

## Contexto

ADR-0034 dejó hechos el puerto de pagos, un adaptador falso y las dos rutas, y el adaptador real para BE-27. El falso
firma el cuerpo entero, así que comprueba la firma sin leer nada. Wompi no: su firma se calcula con valores que van
dentro del cuerpo, y es el propio cuerpo el que dice cuáles. Wompi manda además avisos que no son de un pago. Y pide
tres llaves que un entorno con el adaptador falso no tiene.

## Decisión

1. **`WompiPaymentGateway` (`app/adapters/wompi_payment_gateway.py`) no llama a nadie.** Usa el Web Checkout de Wompi:
   la página de pago es una dirección que se arma en la aplicación, y el resultado llega por el webhook. El puerto sigue
   siendo síncrono, y la aplicación no tiene la llave privada de Wompi ni un cliente HTTP.
2. **La dirección de pago** lleva `public-key`, `currency` (`COP`), `amount-in-cents`, `reference`, `expiration-time` y
   `signature:integrity`: el SHA-256 de la referencia, el monto, la moneda, la hora límite y el secreto de integridad.
   La hora límite es la del plazo de la reserva, en UTC, con milésimas truncadas y `Z`; sin zona, como la devuelve
   SQLite, se lee como UTC. La misma petición da siempre la misma dirección, porque un intento abierto se devuelve
   pidiéndola otra vez (ADR-0034, punto 6). No lleva `redirect-url`: el cliente todavía no tiene una pantalla que
   reciba al turista, y Wompi pide no usar la redirección para dar por bueno un pago.
3. **Las llaves son tres campos de `Settings`,** vacíos por defecto: `WOMPI_PUBLIC_KEY`, `WOMPI_INTEGRITY_SECRET` y
   `WOMPI_EVENTS_SECRET`. Con `PAYMENT_GATEWAY=wompi` la aplicación no arranca si falta una, si una está en el lugar de
   otra o si no son las tres del mismo ambiente, según sus prefijos; el error nombra las variables y nunca sus valores.
   Con `fake` no se miran: un entorno que no cambia de pasarela arranca sin ellas. `PAYMENT_EVENTS_SECRET` sigue siendo
   obligatoria en todos y solo firma los avisos del adaptador falso.
4. **El aviso se interpreta antes de poder autenticarlo,** y nada de lo que trae se usa ni se devuelve hasta que la firma
   coincide. La firma es el SHA-256 de los valores que nombra `signature.properties`, en su orden, el `timestamp` y el
   secreto de eventos. La lista se lee de cada aviso, como pide Wompi. Se compara con `signature.checksum`, sin
   distinguir mayúsculas y en tiempo constante; la cabecera `X-Event-Checksum`, que Wompi da por equivalente, no se lee.
   Todo cuerpo que no se deje interpretar es `InvalidPaymentEventError` (400) y nunca un 500. La lista admite 20
   campos como mucho, para que un cuerpo sin autenticar no pueda pedir un trabajo sin límite.
5. **La firma de un aviso de pago cubre exactamente lo que lo decide** (David, 21 dic: E1 del plan): el id de la
   transacción, su estado y su monto, cada uno una vez y ningún otro campo, en el orden que traiga cada aviso. Un
   `transaction.updated` con cualquier otra lista es 400. La lista de campos firmados no va firmada, y los valores se
   firman uno tras otro, sin separador. Si se admitiera una lista sin uno de los tres, quien tuviera un aviso de un pago
   rechazado podría apuntarla a copias de los valores firmados y escribir `APPROVED` en el estado de verdad. Si se
   admitiera una con más, quien tuviera uno aprobado podría pasar el final del id a un campo añadido y nombrarlo detrás
   del id: la cadena firmada sería la misma, y el id, otro.
6. **Un aviso firmado que no es de un pago responde 200 y no cambia nada** (David, 21 dic: B4). El puerto lo dice
   devolviendo `None`, y el servicio no hace nada con él. Hoy son `nequi_token.updated` y
   `bancolombia_transfer_token.updated`, y la lista puede crecer. En cambio, un `transaction.updated` firmado que la
   aplicación no sabe leer (un estado que no es uno de los cinco, otra moneda, un campo que falta) es 400: trata de
   dinero, y un 200 lo perdería en silencio. `environment` no se comprueba: cada ambiente firma con su propio secreto.
7. **Límite aceptado por David (21 dic: B3): la firma no cubre la referencia,** por la que la aplicación busca el
   intento. Con la lista exacta del punto 5, quien tuviera un aviso real y firmado todavía podría, sin romper la firma:
   - cambiar la referencia, el medio de pago o la moneda, que no van firmados;
   - mover cifras entre el monto y el `timestamp`, que en el orden del ejemplo de Wompi se firman seguidos: nada acota
     el `timestamp`;
   - **recortar el id, si reordena la lista,** porque el orden tampoco va firmado. De un aviso con el id
     `1234-1610641025-49201`, `APPROVED`, su monto y su `timestamp`, la lista id, monto, estado lee el id
     `1234-1610641025-4`, el monto `9201` y, como `timestamp`, las cifras del monto verdadero seguidas de las del
     `timestamp` verdadero: la cadena firmada es la misma. Con la lista monto, id, estado, el id se recorta por delante.

   El estado no lo puede cambiar: el id, el monto y el `timestamp` no llevan letras de las que sacarlo.

   **Qué lo acota, y qué no.** El aviso viaja por HTTPS de Wompi a la aplicación. Una transacción se guarda una sola vez
   (ADR-0034, punto 4): eso detiene un aviso ya contado que conserve su id, **no uno con el id recortado.** Y un pago
   solo confirma la reserva si su monto es el del intento (ADR-0034, punto 8). Con el id recortado, el monto son las
   cifras que el id pierde: cinco como mucho en los ids de ejemplo de Wompi, menos de 1000 pesos, y la aplicación no
   admite un paquete de menos de 40 000. Con ids de esa forma no confirma nada. Sí cierra el intento de la otra
   referencia, con una transacción que no existe: `approved` y por devolver si el aviso era de un pago aprobado, o con su
   mismo resultado si no lo era; y el aviso verdadero de ese intento ya no cuenta (ADR-0034, punto 7). Contrastar el
   aviso preguntándole a Wompi por la transacción es `(backlog BE-89)`.
8. **Leído en la documentación de Wompi y sin probar al escribir este ADR.** Lo comprueba David en el ambiente de
   pruebas, con el resultado en la bitácora del día: que Wompi acepta la firma de la página y que un aviso real pasa la
   comprobación; qué pasa con un pago que se intenta después de `expiration-time`; qué hace la página con una
   referencia ya usada, también si su transacción se rechazó o sigue `PENDING`; y que una referencia devuelta no se
   cobra dos veces.

## Consecuencias

- **Ningún contrato cambia** (ADR-0025): ni las rutas, ni sus cuerpos, ni sus códigos. El adaptador falso responde como
  antes, también con 400 a un aviso firmado de otro tipo, que él nunca manda.
- **Recibir este código no pide configuración nueva.** Usar Wompi en un entorno es poner cuatro variables y, en el panel
  de Wompi, la URL de eventos.
- **Si Wompi firmara un cuarto campo, o dejara de firmar uno de los tres del punto 5,** todos sus avisos de pago serían
  400: ningún pago se confirmaría hasta cambiar el adaptador. Su página avisa de que la lista puede variar en cada
  aviso; David lo acepta (E1). Se vería en el "Debugger" de su panel. Lo mismo si cambiara los prefijos de las llaves,
  al arrancar.
- **Wompi guarda una sola URL de eventos por ambiente,** y la aplicación tiene tres entornos: el de pruebas avisa a uno
  solo a la vez.
- Al terminar de pagar, el turista se queda en la página de Wompi hasta que el cliente tenga adónde recibirlo (FE-13).

## Alternativas consideradas

Ninguna se midió: el plan de BE-27 fue de medición ligera (David, 21 dic: B5).

1. **Crear la transacción por la API de Wompi.** No elegida: pide la llave privada, un cliente HTTP y un puerto
   asíncrono, y el Web Checkout da lo mismo sin ellos.
2. **Consultar a Wompi la transacción de cada aviso.** No elegida para este ítem por David (B3): es `(backlog BE-89)`.
3. **Usar `PAYMENT_EVENTS_SECRET` también para Wompi.** No elegida: al cambiar de pasarela, olvidar el valor viejo dejaría
   arrancar la aplicación y rechazar todos los avisos.
4. **Aceptar cualquier `signature.properties`, o cualquiera que contenga los tres campos.** No elegidas: son los dos
   casos del punto 5. La segunda es la que traía el plan; David la cambió por la lista exacta (E1).
5. **Una excepción nueva, o un tipo de evento nuevo, para el aviso que no es de un pago.** No elegidas: no es un error, y
   el servicio no necesita saber nada más de él.
6. **Un addendum a ADR-0034.** No elegida: un addendum no cambia un punto ni trae reglas nuevas (ADR-0009, punto 3 y su
   addendum del 1 dic, punto 6).

## Evidencia

- Wompi, documentación de Colombia en español, leída entera el 21 dic 2026 por la sesión Mentor de BE-27: "Eventos"
  (https://docs.wompi.co/docs/colombia/eventos/), "Widget & Checkout Web"
  (https://docs.wompi.co/docs/colombia/widget-checkout-web/) y "Ambientes y llaves"
  (https://docs.wompi.co/docs/colombia/ambientes-y-llaves/). El verificador de BE-27 declara haber leído ese
  mismo día enteras las tres ("Eventos", en inglés; de la versión en español, un extracto). Quien redactó este ADR no
  tuvo acceso a la red: trabajó sobre la transcripción de la adenda y no abrió las páginas.
- Los cortes del punto 7 se enumeraron con el adaptador el 21 dic 2026, sobre un aviso firmado con un secreto inventado;
  lo que deja cada uno en la base se leyó en el código, sin ejecutarlo. Los ids de ejemplo de Wompi (ese y otros cuatro)
  salen del texto de sus páginas que guardó el verificador: el de "Eventos" en español, leído entero al enmendar el
  plan; en los demás solo se buscaron los ids.
- El ejemplo de firma de integridad que publica "Widget & Checkout Web" (`37c84077…3bf5`) se reproduce con la función del
  adaptador. El de "Eventos" no se reproduce: el SHA-256 de la cadena que publica no es el que publica (verificación de
  BE-27, rincón 6). La primera comprobación de esa firma contra Wompi es la de David.
- La suite: `tests/test_wompi_payment_gateway.py`, `tests/test_wompi_routes.py` y `tests/test_config.py`.
