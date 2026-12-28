# Ronda de BE-75 contra PostgreSQL — 28 dic 2026

**Qué es.** La `Parada de David` del plan (`plan.md`, "Lo que tiene que mostrar la ronda", después de la auditoría de la fase B y
antes de la C): `GET /reservas/por-paquete` contra el PostgreSQL local de David. La suite corre en SQLite: no ve si PostgreSQL
acepta agrupar por la clave primaria del paquete, ni cómo entrega una suma, ni las horas con zona. Esto es lo que dejó abierto.

**Quién hizo qué.** El guion lo escribió la sesión Mentor (`build/be75/ronda.py`, fuera de git). David lo corrió una vez, a las
17:34, con `venv\Scripts\python.exe build\be75\ronda.py`, sobre el commit `a320dea`. La sesión leyó la salida del archivo que el
guion deja.

**Cómo comprueba.** Llama a la ruta dentro del mismo proceso, con un token que firma la aplicación para una cuenta de admin que ya
existe, sin período y con hasta siete períodos sacados de los datos (aquí corrieron seis), y compara cada respuesta con lo que él calcula aparte, con su propia
copia de cada regla (el estado real, el día de Colombia, la suma de las confirmadas y la tasa, con enteros), sobre las filas leídas
con SQL plano. La compara además con `GET /reservas/por-estado` y con `GET /servicios/`. No imprime nombres de personas, correos,
cédulas ni tokens.

**Solo lee.** Abre cada conexión en solo lectura, y PostgreSQL rechazaría una escritura. Al final comprueba que las cinco tablas
tienen las mismas filas y los mismos estados que al empezar.

**Resultado.** 75 comprobaciones, y todas pasan, sobre 16 paquetes y 27 reservas (6 confirmadas y 21 vencidas; valor de las
confirmadas, 271 200,00):

1. **Las filas suman lo que responde `por-estado`,** sin período y en los seis períodos, y hay una fila por cada paquete de la
   tabla, por `id`.
2. **El valor de cada paquete** es la suma de `total_amount` de sus confirmadas, calculada aparte, con dos decimales también en cero.
3. **Un paquete sin reservas sale en ceros y con la tasa `null`:** 12 de los 16; y en un período sin ninguna reserva, los 16.
4. **Un paquete inactivo y tres en la papelera salen con todas sus reservas,** y `active_packages` (7) es el número de paquetes de
   `GET /servicios/`.
5. **Los extremos del período,** en días de Colombia: `created_from` solo, `created_to` solo, un solo día, del primer día al último
   (lo mismo que sin período) y el mes entero.
6. **La tasa de cada fila y la del total,** contra la cuenta hecha aparte.
7. **Lo que la suite no ve:** la respuesta sale de una sola sentencia sobre paquetes y reservas, que PostgreSQL acepta agrupada
   por la clave primaria; ninguna sentencia lee los pagos; y el valor en cero llega como `"0.00"`.
8. **Lo que se rechaza:** un período invertido y una fecha que no lo es, 422; sin token, 401; un turista, 403.

**Lo que esta ronda no probó, porque los datos de David no lo tienen,** y el guion lo dice: ninguna reserva `pending` con el plazo
vencido (el punto 5 del plan: que cuenta como `expired`); ninguna reserva creada entre las 19:00 y la medianoche de Colombia, que
es donde el día de Colombia y el de UTC difieren; todas las reservas son de un mismo mes, del 12 al 22 de diciembre, así que el
corte entre dos meses no se vio; y ninguna reserva `pending` viva ni `cancelled`. Esos casos los cubren la suite, en SQLite, y la
prueba del guion de abajo, en PostgreSQL.

**La prueba del guion, antes de dárselo a David.** En el contenedor de la sesión Mentor, sobre una copia de `a320dea` (`git
archive`), con CPython 3.14.6, las versiones de `constraints.txt`, un PostgreSQL 16.16 con `alembic upgrade head` y filas
inventadas: 7 paquetes (activos, uno inactivo y dos en la papelera, con y sin reservas) y 51 reservas, con una `pending` viva, tres
vencidas, dos a cada lado de la medianoche de Bogotá, una a un precio distinto del de hoy y un paquete con 1 confirmada de 32, para
la mitad exacta del redondeo. Con el código como está: 85 comprobaciones, todas pasan. Con 17 defectos puestos a propósito, uno a
la vez, el guion vio los 17: el período en el `WHERE`; una unión interna; `pending` y `expired` leídos de la columna; la suma sin
filtrar las confirmadas; el cero sin decimales; la mitad exacta al par; la tasa con dos decimales; la tasa en cero sin iniciadas;
los inactivos contados como activos; el orden al revés; un total mal sumado, de cuentas y de valor; el último día del período
fuera; el día en UTC y no en Colombia; el valor con el precio de hoy; y las `pending` vivas contadas como confirmadas. **Lo que esa
prueba no tuvo:** un defecto que una las reservas con los pagos (lo cubre la comprobación de que ninguna sentencia los lee).

**Una diferencia entre las dos máquinas:** en el contenedor, `GET /servicios/` respondía 500 hasta darle una cadena de conexión de
Azure con forma válida, inventada, porque esa ruta construye el cliente de almacenamiento. En la máquina de David respondió 200.

## Salida literal, en la máquina de David

```text
Ronda de BE-75 contra PostgreSQL - 2026-12-28 17:34:03
Python 3.14.3 | commit a320dea
PostgreSQL 16.14 | migracion b98d4f1a7c63 | solo lectura on
Paquetes: 16 | reservas: 27 | confirmed: 6 | expired: 21 | filas de pago: 17
Activos: 7 | inactivos: 3 (1 con reservas) | en la papelera: 6 (3 con reservas) | sin reservas: 12
Reservas pending con el plazo vencido (cuentan como expired): 0
Reservas creadas entre las 19:00 y la medianoche de Colombia (otro dia en UTC): 0

Parte 1, sin periodo (el panel de paquetes): sin periodo
  PASA  responde 200: HTTP 200
  PASA  las claves de la respuesta son las del plan
  PASA  una fila por cada paquete de la tabla, por id: 16 filas
  PASA  el nombre, el precio, las personas, el estado y la papelera de cada fila son los de la tabla
  PASA  las cuatro cuentas, las iniciadas, el valor y la tasa de cada paquete, contra la cuenta hecha aparte
  PASA  los totales de la plataforma y su tasa, contra la cuenta hecha aparte: 27 iniciadas, 6 confirmadas, valor 271200.00
  PASA  los totales son la suma de las filas de la misma respuesta
  PASA  los totales son lo que responde GET /reservas/por-estado para el mismo periodo: HTTP 200
  PASA  active_packages son los paquetes activos de la tabla: 7

Parte 2, lo que la suite no ve
  PASA  la respuesta sale de una sola sentencia sobre paquetes y reservas: 1
  PASA  ninguna sentencia lee los pagos
  PASA  active_packages es el numero de paquetes de GET /servicios/: HTTP 200
  PASA  un paquete sin reservas sale en ceros, con el valor 0.00 y la tasa vacia: 12 paquete(s)
  PASA  un paquete inactivo sale con todas sus reservas: 1 paquete(s)
  PASA  un paquete en la papelera sale con todas sus reservas: 3 paquete(s)
  SIN DATOS: no hay ninguna pending con el plazo vencido; ese caso no se vio

Parte 3, solo created_from: {'created_from': '2026-12-16'}
  PASA  responde 200: HTTP 200
  PASA  las claves de la respuesta son las del plan
  PASA  una fila por cada paquete de la tabla, por id: 16 filas
  PASA  el nombre, el precio, las personas, el estado y la papelera de cada fila son los de la tabla
  PASA  las cuatro cuentas, las iniciadas, el valor y la tasa de cada paquete, contra la cuenta hecha aparte
  PASA  los totales de la plataforma y su tasa, contra la cuenta hecha aparte: 17 iniciadas, 6 confirmadas, valor 271200.00
  PASA  los totales son la suma de las filas de la misma respuesta
  PASA  los totales son lo que responde GET /reservas/por-estado para el mismo periodo: HTTP 200
  PASA  active_packages son los paquetes activos de la tabla: 7

Parte 4, solo created_to: {'created_to': '2026-12-16'}
  PASA  responde 200: HTTP 200
  PASA  las claves de la respuesta son las del plan
  PASA  una fila por cada paquete de la tabla, por id: 16 filas
  PASA  el nombre, el precio, las personas, el estado y la papelera de cada fila son los de la tabla
  PASA  las cuatro cuentas, las iniciadas, el valor y la tasa de cada paquete, contra la cuenta hecha aparte
  PASA  los totales de la plataforma y su tasa, contra la cuenta hecha aparte: 14 iniciadas, 0 confirmadas, valor 0.00
  PASA  los totales son la suma de las filas de la misma respuesta
  PASA  los totales son lo que responde GET /reservas/por-estado para el mismo periodo: HTTP 200
  PASA  active_packages son los paquetes activos de la tabla: 7

Parte 5, un solo dia: {'created_from': '2026-12-16', 'created_to': '2026-12-16'}
  PASA  responde 200: HTTP 200
  PASA  las claves de la respuesta son las del plan
  PASA  una fila por cada paquete de la tabla, por id: 16 filas
  PASA  el nombre, el precio, las personas, el estado y la papelera de cada fila son los de la tabla
  PASA  las cuatro cuentas, las iniciadas, el valor y la tasa de cada paquete, contra la cuenta hecha aparte
  PASA  los totales de la plataforma y su tasa, contra la cuenta hecha aparte: 4 iniciadas, 0 confirmadas, valor 0.00
  PASA  los totales son la suma de las filas de la misma respuesta
  PASA  los totales son lo que responde GET /reservas/por-estado para el mismo periodo: HTTP 200
  PASA  active_packages son los paquetes activos de la tabla: 7

Parte 6, del primer dia al ultimo (debe dar lo mismo que sin periodo): {'created_from': '2026-12-12', 'created_to': '2026-12-22'}
  PASA  responde 200: HTTP 200
  PASA  las claves de la respuesta son las del plan
  PASA  una fila por cada paquete de la tabla, por id: 16 filas
  PASA  el nombre, el precio, las personas, el estado y la papelera de cada fila son los de la tabla
  PASA  las cuatro cuentas, las iniciadas, el valor y la tasa de cada paquete, contra la cuenta hecha aparte
  PASA  los totales de la plataforma y su tasa, contra la cuenta hecha aparte: 27 iniciadas, 6 confirmadas, valor 271200.00
  PASA  los totales son la suma de las filas de la misma respuesta
  PASA  los totales son lo que responde GET /reservas/por-estado para el mismo periodo: HTTP 200
  PASA  active_packages son los paquetes activos de la tabla: 7

Parte 7, un mes, con su primer y su ultimo dia: {'created_from': '2026-12-01', 'created_to': '2026-12-31'}
  PASA  responde 200: HTTP 200
  PASA  las claves de la respuesta son las del plan
  PASA  una fila por cada paquete de la tabla, por id: 16 filas
  PASA  el nombre, el precio, las personas, el estado y la papelera de cada fila son los de la tabla
  PASA  las cuatro cuentas, las iniciadas, el valor y la tasa de cada paquete, contra la cuenta hecha aparte
  PASA  los totales de la plataforma y su tasa, contra la cuenta hecha aparte: 27 iniciadas, 6 confirmadas, valor 271200.00
  PASA  los totales son la suma de las filas de la misma respuesta
  PASA  los totales son lo que responde GET /reservas/por-estado para el mismo periodo: HTTP 200
  PASA  active_packages son los paquetes activos de la tabla: 7

Parte 8: SIN DATOS: todas las reservas son del mismo mes; el corte entre dos meses no se vio

Parte 9, un periodo sin ninguna reserva: {'created_from': '2028-01-26', 'created_to': '2028-02-25'}
  PASA  responde 200: HTTP 200
  PASA  las claves de la respuesta son las del plan
  PASA  una fila por cada paquete de la tabla, por id: 16 filas
  PASA  el nombre, el precio, las personas, el estado y la papelera de cada fila son los de la tabla
  PASA  las cuatro cuentas, las iniciadas, el valor y la tasa de cada paquete, contra la cuenta hecha aparte
  PASA  los totales de la plataforma y su tasa, contra la cuenta hecha aparte: 0 iniciadas, 0 confirmadas, valor 0.00
  PASA  los totales son la suma de las filas de la misma respuesta
  PASA  los totales son lo que responde GET /reservas/por-estado para el mismo periodo: HTTP 200
  PASA  active_packages son los paquetes activos de la tabla: 7
  PASA  en un periodo sin reservas siguen saliendo todos los paquetes, en ceros y con la tasa vacia

Parte 10, lo que se rechaza
  PASA  un periodo invertido: 422: HTTP 422
  PASA  una fecha que no lo es: 422: HTTP 422
  PASA  sin token: 401: HTTP 401
  PASA  un turista: 403: HTTP 403
  PASA  las cinco tablas tienen al final las mismas filas y los mismos estados que al empezar

RESULTADO: 75 comprobaciones, TODAS PASAN
Salida guardada en build/be75/salida.txt
```
