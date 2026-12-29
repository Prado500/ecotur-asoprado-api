# ADR-0044 — Una vista es cada apertura de un paquete, la avisa el cliente y se cuenta por día

- **Estado:** aceptado (David, 29 dic 2026, al aprobar el plan de BE-96)
- **Propuesta:** Claude, `plan-redactor` (29 dic 2026), sobre las decisiones de David del 29 dic (la adenda de la
  verificación de BE-96)
- **Ubicación en el repo:** `docs/adr/0044-una-vista-es-cada-apertura-de-un-paquete-y-se-cuenta-por-dia.md`
- **Origen:** backlog BE-96; HU-08, criterio 2 (`docs/ERS.md`). Relación: ADR-0012 (inventario de rutas), ADR-0021 (qué se
  audita), ADR-0026 (borrar un paquete nunca borra sus reservas), ADR-0027 (hoy en Colombia), ADR-0029 (409 o 404), ADR-0030
  (el servicio cierra su transacción), ADR-0031 (las consultas de reservas no escriben), ADR-0040 (la política de datos) y
  ADR-0043 (las métricas por paquete).
- **No supera ningún punto de otro ADR.** A ADR-0043 le añade dos campos en la respuesta de su punto 6; sus cuentas, su valor,
  su tasa y su única sentencia siguen igual. ADR-0031, punto 1, se cumple: `por-paquete` y el calendario siguen sin escribir,
  y la vista se registra en una ruta aparte.

## Contexto

La HU-08 pide "calcular y mostrar clics/visualizaciones por paquete". El backend no guardaba ninguna, y tampoco se enteraba:
el catálogo entrega todos los paquetes en una petición, y no hay una ruta que lea uno solo. Contar en el calendario tampoco
servía: no escribe (ADR-0031) y el cliente lo pide por meses, varias veces para un mismo paquete.

"Vista" puede significar dos cosas: cuántas veces se abrió algo o cuántas personas lo abrieron. Etsy y Google Analytics
muestran las dos por separado, y en ambos la vista es por apertura. Contar personas pide reconocer a quien vuelve, con un
identificador que sería un dato personal nuevo.

## Decisión

1. **Una vista es una apertura.** Cada vez que alguien abre un paquete suma una; si lo abre tres veces, son tres. No se
   identifica a nadie.
2. **Se guarda una cuenta por paquete y por día de Colombia,** en `service_daily_views`: el paquete, el día y cuántas. El día
   lo pone el servidor, el de hoy en Colombia cuando llega el aviso. No se guarda la cuenta de usuario, la dirección IP ni el
   dispositivo, así que la política de datos no cambia.
3. **La registra el cliente con un aviso aparte:** `POST /servicios/{service_id}/vistas`, pública y sin cuerpo. Responde 204 y
   no dice la cuenta.
4. **Las vistas de un admin no cuentan, y eso lo cumple el cliente:** no avisa cuando la sesión es de un admin o de un
   superadmin. El backend cuenta todo aviso que llega e ignora el token, si trae uno.
5. **Solo cuenta un paquete activo.** Uno inactivo responde 409, porque depende de su estado; uno en la papelera, 404, como un
   id que no existe. Ninguno de los dos suma.
6. **La suma la hace la base, en una sola orden** (`INSERT … ON CONFLICT … DO UPDATE`). Dos avisos simultáneos no pierden
   ninguno, tampoco los dos primeros del día.
7. **La cuenta sale en `GET /reservas/por-paquete`,** solo para un admin o un superadmin: `views` en cada paquete, cero si no
   tiene, y `total_views`, la suma de las filas. Van fuera de las cifras de reservas: una vista no es una reserva iniciada
   ni entra en la tasa.
8. **El período de la petición corta las dos cosas:** las reservas por su día de creación y las vistas por el suyo, con los dos
   extremos incluidos. Sin período, todas. Salen de la misma sentencia que las reservas, sumadas aparte: unirlas las
   multiplicaría.
9. **Un paquete inactivo o en la papelera conserva sus vistas.** La clave foránea es `ON DELETE RESTRICT`, como la de las
   reservas: borrar un paquete por SQL no se lleva sus números.
10. **Una vista no deja fila de auditoría:** no es un cambio a un elemento.
11. **No hay límite de peticiones.** La cuenta se puede inflar, y se declara.

## Consecuencias

- **No dice cuántas personas miraron.** Los visitantes distintos, el segundo número que muestran esas plataformas, quedan como
  trabajo futuro.
- **Cualquiera puede inflar la cuenta** llamando a la ruta muchas veces. Sirve para comparar paquetes, no como prueba de nada.
  La tabla no crece por eso: tiene una fila por paquete y día, como mucho.
- **El histórico empieza cojo:** las vistas cuentan desde el despliegue, y las reservas, desde siempre. Un paquete puede tener
  reservas y ninguna vista, y sin período los dos números no son comparables. Nada se cuenta hacia atrás.
- **Depende del cliente.** Si no avisa, no se cuenta nada; si avisa de más, por ejemplo cada vez que redibuja la pantalla,
  cuenta de más. El backend no puede distinguirlo.
- **Un admin sin sesión iniciada cuenta como público.**
- **La orden que suma es propia de PostgreSQL.** La suite la corre en SQLite, que la entiende, pero con una sola conexión: que no
  pierda vistas con avisos simultáneos lo prueba la ronda contra PostgreSQL.
- **Aditivo:** una ruta nueva y dos campos nuevos. El catálogo público no muestra vistas, y `por-estado` no cambia.

## Alternativas consideradas

1. **"Por persona": contar visitantes distintos.** No elegida por David: pide un identificador por dispositivo, un dato personal
   nuevo.
2. **"Las dos": aperturas y visitantes,** como las plataformas grandes. No elegida por David, por lo mismo.
3. **"Total de siempre": un solo número por paquete.** No elegida por David: no obedece al período, y su detalle por mes no se
   puede reconstruir después.
4. **Una fila por cada vista.** No elegida: con una ruta anónima, la tabla crecería sin tope.
5. **"Detalle que cuenta": una ruta `GET /servicios/{id}` que sume al servir el paquete.** No elegida por David: es una lectura que
   escribe, y un navegador o un buscador la repite sin que nadie mire.
6. **"Cuentan todas", también las de un admin.** No elegida por David: revisar el portafolio subiría la cuenta.
7. **"El backend descarta" las de un admin.** No elegida por David: pide una ruta pública que lea el token solo si viene, que no
   existe, y no evita que alguien sin sesión infle la cuenta.
8. **"Con freno": un límite de peticiones.** No elegida por David: sería el primero de la API, por dirección IP y detrás del proxy
   de Azure.
9. **Sumar con un `UPDATE` y, si no hay fila, un `INSERT` con reintento.** Medida, y tampoco pierde vistas. No elegida: son más
   órdenes y un camino que solo corre cuando dos avisos chocan.

## Evidencia

- `docs/deuda/BE-96/verificacion.md`: la multiplicación al unir vistas y reservas, en SQLite; y, en su adenda, 4000 avisos
  simultáneos contra PostgreSQL 16 con cuatro formas de sumar. Sumar en Python perdió casi todas; la forma elegida, ninguna.
- `docs/deuda/BE-96/ronda-postgres.md`: la migración, los avisos simultáneos y las vistas por período contra el PostgreSQL local
  de David.
- Qué es una vista en Etsy (`https://help.etsy.com/hc/articles/115015774268`) y en Google Analytics 4
  (`https://support.google.com/analytics/answer/12253918`), leído en los resultados de la búsqueda y no en las páginas enteras.
