# ADR-0032 — Una tarea programada vence las reservas sin pagar cada 10 minutos

- **Estado:** aceptado (David, 16 dic 2026, al aprobar el plan de BE-82)
- **Propuesta:** Claude, `plan-redactor` (15 dic 2026), sobre las decisiones de David en la fila BE-82 del backlog (11
  a 14 dic) y en las dos adendas de la verificación (15 dic: B1 a B8 y las dos condiciones de las 17:28), y las
  propuestas P1 a P6 del plan
- **Ubicación en el repo:** `docs/adr/0032-una-tarea-programada-vence-las-reservas-sin-pagar.md`
- **Supersede parcialmente:** ADR-0002, en "no hay scheduler" (su "Máquina de estados"); y ADR-0028, en la primera
  frase de su punto 8 ("no hay tarea programada") y en su alternativa 4, que aquí se elige. El resto de los dos sigue
  vigente: en particular, la definición de reserva viva (ADR-0028, punto 7) y el barrido que hace cada creación en su
  transacción (el resto del punto 8).
- **Origen:** backlog BE-82; `docs/deuda/BE-82/verificacion.md` (adenda y Adenda 2); `docs/deuda/BE-82/plan.md`.
  Relación: ADR-0009 (punto 3: invertir una frase es un ADR nuevo), ADR-0013 (`DatabaseSettings`), ADR-0015 (el otro
  comando de `app/cli/`), ADR-0021 (qué registra un `UPDATE`), ADR-0030 (quién confirma), ADR-0031 (punto 1, que ya
  nombra esta tarea).

## Contexto

Una reserva `pending` cuyo plazo terminó está vencida para toda la aplicación, que decide por la hora (ADR-0028, punto
7). Pero la columna sigue diciendo `pending`, y su fila de auditoría no existe, hasta que alguien crea otra reserva y
esa creación se confirma (punto 8). El caso de David es el de la reclamación: un admin abre la reserva un día sin
movimiento y la tabla no cuenta lo que pasó. ADR-0028 no eligió una tarea programada porque ningún entorno tenía dónde
programarla. El 15 dic David comprobó en su suscripción que Azure Container Apps Jobs puede correr la imagen que el CD
ya publica contra la base de `develop`.

## Decisión

1. **Una tarea programada ejecuta el barrido sin que nadie haga una petición:** marca `expired` todas las `pending` de
   la plataforma cuyo plazo terminó y deja, por cada una, la fila `UPDATE` de autor `system` de ADR-0028 (punto 9).
   Reservas y filas se guardan juntas o no se guardan.
2. **Corre en un Azure Container Apps Job de tipo Schedule** (B1): un contenedor propio con la imagen del CD, que
   arranca, ejecuta el comando y termina. No pasa por la Web App ni depende de que esté despierta.
3. **Cada 10 minutos** (B2): `*/10 * * * *`, en UTC. Es configuración del job en Azure: ni código ni un campo de
   `Settings`. Cada ejecución tiene 300 segundos como máximo y ningún reintento (P6): como 300 segundos son menos que
   el intervalo, dos corridas no se pisan, y la corrida siguiente es el reintento.
4. **Un job por entorno: primero `develop`; `staging` y `main`, cuando cada uno reciba la migración del esquema de
   reservas** (B3). Lo crea un operador a mano, como corre el comando del primer superadmin (ADR-0015, punto 2); no es
   un paso del CD. En local no se programa: quien lo necesite corre el comando.
5. **Un solo barrido, compartido** (P1): `stage_expiries` (`app/services/reservation_expiry.py`) vence y prepara las
   filas de auditoría, y **no confirma**. Confirma quien lo llama: `create_reservation`, con la reserva (ADR-0030), y
   `expire_overdue_reservations`, que es lo que ejecuta la tarea, en una transacción propia.
6. **El job recibe solo `DATABASE_URL`** (condición de David): el comando lee `DatabaseSettings`, como las
   migraciones, y nunca `Settings`, que exige los secretos de JWT, correo y almacenamiento.
7. **El comando vive en `app/cli/expire_reservations.py`** (B8). `app/cli/` acoge desde ahora dos clases de comando:
   el que un operador corre a mano (ADR-0015) y el que dispara un planificador. Su nombre de consola,
   `expire-reservations`, se declara en `[project.scripts]` de `pyproject.toml` (P2), porque la CLI de Azure rechaza un
   argumento que empieza por guion; `python -m app.cli.expire_reservations` ejecuta lo mismo.
8. **Qué dice y cómo termina** (P3): una línea con cuántas reservas venció, sin ningún dato personal ni secreto, y
   código 0, también cuando no había ninguna. Ante cualquier fallo, el error completo en la salida de errores, código 1
   y nada escrito. El motor es propio y sin `echo`.
9. **Vigilancia mínima** (B5): una corrida que falla queda `Failed` en el historial del job. El README dice cómo mirarlo
   y trae la consulta de las `pending` vencidas, que da 0 poco después de cada corrida. Sin alertas ni registros
   guardados.

## Consecuencias

- Un vencimiento queda escrito unos 10 minutos después de ocurrir, como mucho, más lo que tarde en arrancar el
  contenedor, y ya no depende de que alguien reserve. Entre dos corridas la tabla puede seguir diciendo `pending`: todo
  lector, también el pago cuando exista, decide por la hora. La hora real del vencimiento sigue siendo `expires_at`.
- Si la tarea deja de correr, el sistema se comporta como antes de este ADR: es un retraso, no un dato falso.
- **Límite declarado:** con los registros del entorno en `none`, una corrida fallida no deja salida. Para ver el error
  se corre el mismo comando a mano.
- La tarea y una creación pueden coincidir. En PostgreSQL, la que llega segunda debe esperar el bloqueo de la fila y
  volver a comprobar la condición, así que ninguna reserva recibe dos filas de `system`. La suite sobre SQLite solo
  prueba las dos una tras otra, en los dos órdenes; a la vez, lo prueba David contra PostgreSQL antes del PR (BE-31).
- La programación vive en Azure y no en el repositorio: ningún PR la revisa. El README guarda los comandos que la crean.
- Ningún índice nuevo (P5): medido en SQLite con 100 000 reservas, el barrido se sirve del índice parcial
  `uq_reservation_one_pending_per_user`, que solo contiene las `pending`, y tarda unos 2 ms.

## Alternativas consideradas

1. **Un bucle dentro de la aplicación web (`lifespan`) o un WebJob.** No elegida: el plan gratuito de App Service no
   tiene Always On y la aplicación se descarga cuando nadie la usa, que es justo el caso que se quiere cubrir. (Razón de
   la sesión Mentor, sin medir.)
2. **Un pipeline programado de Azure DevOps.** No elegida por David: con un solo trabajo a la vez, el CI de un PR
   esperaría a que termine cada corrida.
3. **`pg_cron`.** No elegida: obligaría a reescribir el barrido y su auditoría en SQL, fuera de `expire_overdue` y de lo
   que la suite ve. (Razón de la sesión Mentor, sin medir.)
4. **Cada minuto.** No cabe en la franja gratuita de Container Apps; cada 10 minutos, con tres entornos, gasta cerca del
   43 %. (Calculado por la sesión Mentor con los 24 segundos por corrida de la prueba y la franja que da la
   documentación, leída en extracto.)
5. **El barrido como método de `ReservationService`** (P1). Medida: el comando tiene que construir `Settings`, y sin
   los secretos de la web sale con código 1. Con una clase de ajustes más pequeña funciona, pero cambia la configuración
   y el constructor del servicio para que el comando arme piezas que no usa.
6. **Que confirme lo compartido.** Descartada por David: en la creación, el barrido va en la transacción de la reserva
   (ADR-0030, alternativa 4).
7. **Crear el job con `python -m`, por el portal o con `--yaml`** (P2). No elegida: nadie ha creado un job así.
8. **Dar al job la ruta del archivo (`python app/cli/expire_reservations.py`)** (P2). Medida: funciona, sin guiones y sin
   tocar `pyproject.toml`. No elegida: depende del directorio de trabajo de la imagen y pone `app/cli/` a la cabeza de la
   ruta de importación, donde un módulo futuro taparía a otro con su nombre.

## Evidencia

- **Probado por David el 15 dic 2026 en su suscripción** (Azure para estudiantes; bitácora de ese día): un entorno de
  Container Apps creado sin nombrar el modo es "express" y no admite jobs (`ExpressEnvironmentResourceNotSupported`);
  con `--environment-mode WorkloadProfiles` (marcado Preview en la CLI) sí. Un job de **disparo manual** con la imagen
  `develop` y `DATABASE_URL` como secreto terminó `alembic current` con éxito contra la base de `develop`, en 24
  segundos.
- **No probado al escribir este ADR:** un job de tipo `Schedule`. Sus banderas salen de la documentación de Azure, leída
  en extracto; lo prueba el paso de Azure del plan, después del merge. Tampoco, si los segundos que se facturan son los
  de la ejecución ni si las bases de `staging` y `main` dejan entrar al job.
- Medido en copias del repositorio (plan de BE-82, "Qué medí y qué no"): la suite con los casos de este ADR, los
  mutantes de cada regla y las alternativas de P1, P2 y P5.
- Pasos de David contra PostgreSQL 16, en la bitácora del día en que los corre.

---

## Addendum — 16 dic 2026 (David; bitácora `2026-12-16`)

**Esto es un addendum (ADR-0009), no parte del texto original del ADR.** Lo decidió David el 16 dic 2026, al revisar
el opcional de la auditoría de la fase A de BE-82 (`docs/deuda/BE-82/gaps.md`; enmienda E2 de su plan). Empieza en la
línea horizontal de arriba y termina en la línea que dice "Fin del addendum". Nada de lo que hay por encima de esa
línea horizontal cambia con él.

Corrige una omisión de la línea "Supersede parcialmente" (ADR-0009, punto 2). No cambia la decisión: que la tarea
marca y audita los vencimientos ya lo dicen los puntos 1 y 5. Si esa línea y este addendum difieren, rige el addendum.

Con la tarea de este ADR dejan de ser exactas, además de la primera frase del punto 8 de ADR-0028 y de su alternativa
4, tres frases de sus puntos 8 y 9. Desde este ADR se leen así:

1. **Punto 8, "Entre el vencimiento y la siguiente creación la tabla dice `pending`":** entre el vencimiento y la
   siguiente creación o la siguiente corrida de la tarea, la que ocurra antes.
2. **Punto 8, "El vencimiento solo queda escrito cuando la creación que lo hizo se confirma":** vale para el
   vencimiento que hace una creación. El que hace la tarea queda escrito cuando la tarea confirma su transacción
   (punto 5).
3. **Punto 9, "La fila se escribe cuando una creación la descubre, que puede ser horas después":** la escribe quien
   descubre el vencimiento, una creación o la tarea; con la tarea corriendo, unos 10 minutos después, como dice la
   primera de las Consecuencias. La hora real del vencimiento sigue siendo `expires_at`.

Lo demás de esos dos puntos sigue vigente: cada creación barre en su transacción, un rechazo deshace los vencimientos
de esa creación, y el autor de un vencimiento es `system`.

*Fin del addendum del 16 dic 2026.*
