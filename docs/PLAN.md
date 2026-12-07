# Ecotur-ASOPRADO — Plan de trabajo hasta la entrega

> **Versión 3.14 — 5 dic 2026.** Bitácora `2026-12-05` (§2b: BE-81 en `B-PAGOS`, junto a BE-80; §3: hora de cierre del viernes; fila y marca del sábado y nota de su cierre; la semana sigue sin fechar).
> Versiones anteriores: 3.13 — 4 dic 2026, bitácora `2026-12-04` (§2b: BE-19 hecha; BE-80 en `B-PAGOS`, primer ítem del bloque; §3: fila y marca del viernes y nota de su cierre; la semana sigue sin fechar; §6: medición tras BE-19); 3.12 — 3 dic 2026, bitácora `2026-12-03` (§3: hora de cierre del martes; fila y marca del jueves, nota de su apertura y de su cierre; la semana sigue sin fechar); 3.11 — 1 dic 2026, bitácora `2026-12-01` (§2b: BE-77 en `B-PAGOS`, último del bloque; BE-76, BE-78 y BE-79 en `B-FUTURO`; §3: fila y marca del martes y nota de su cierre; la semana sigue sin fechar); 3.10 — 30 nov 2026, bitácoras `2026-11-28` y `2026-11-30` (§2b: BE-65 hecha y `B-GHOST-ADMIN` cerrado; FE-20 en `B-FE-BASE`; BE-67 en `B-QA`; BE-68 en `B-FUTURO`; BE-69 en `B-RESERVAS`;
> §3: fila y marca del 28 nov, nota de su cierre, escrita el 30, y fila del 30 nov; la semana sigue sin fechar; §6: medición tras BE-65). En el cierre del 30 nov: §2b (`B-RESERVAS` en cuatro ítems con plan propio y su orden; BE-70 y BE-73 nuevas; BE-71, BE-72, BE-74 y BE-75 en `B-PAGOS`; FE-21 en `B-FE-BASE`) y §3 (fila y marca del lunes, nota del cierre); 3.9 — 27 nov 2026, bitácora `2026-11-27` (§2b: BE-64 hecha; falta BE-65; BE-66 en `B-FUTURO`; FE-19 en `B-FE-LISTA`;
> §3: fila y marca del viernes, nota de la apertura tras una semana sin trabajar y nota del cierre, la semana sigue sin fechar; §6: medición tras BE-64); 3.8 — 19 nov 2026, bitácoras `2026-11-18` y `2026-11-19` (§2b: BE-38 con BE-61 y BE-50 hechas; BE-64 y BE-65 nuevas en `B-GHOST-ADMIN`; FE-15, FE-16 y FE-17 en `B-FE-LISTA`; FE-18 en `B-FE-BASE`; BE-62 y BE-63 en `B-FUTURO`;
> §3: filas y marcas del miércoles y del jueves, notas de los dos cierres, la semana sigue sin fechar; §6: mediciones tras BE-38 y tras BE-50); 3.7 — 17 nov 2026, bitácora `2026-11-17` (§2b: BE-58 y BE-37 hechas; BE-38 con su alcance, BE-61 nueva como fila hija suya y BE-50 traída de `B-FUTURO` al bloque;
> BE-59 y BE-60 en `B-FUTURO`; §3: fila y marca del martes, nota del cierre, la semana sigue sin fechar; §6: mediciones tras BE-58 y tras BE-37); 3.6 — 16 nov 2026, bitácora `2026-11-16` (§2b: BE-35 y BE-36 hechas, `B-GHOST-ADMIN m1` cerrado, BE-58 nueva en el bloque y en curso; BE-55, BE-56 y BE-57 en
> `B-FUTURO`; §3: marca del domingo y del lunes, la semana sigue sin fechar y el re-plan pasa al domingo siguiente por decisión de David; §6: medición tras BE-36); 3.5 — 14 nov 2026, bitácora `2026-11-14` (§2b: BE-34 hecha, con BE-47 y BE-51; BE-53 y BE-54 en `B-FUTURO`; §3: marca del sábado, la semana del 16 queda sin fechar por
> decisión de David; §6: medición tras BE-34); 3.4 — 13 nov 2026, bitácora `2026-11-13` (§2b: BE-51 en `B-GHOST-ADMIN` y BE-52 en `B-FUTURO`; §3: marca del viernes, sábado y domingo re-fechados,
> puesta en `staging` y `B-RESERVAS` m1–m2 fuera de la semana, colchón global recalculado; §6: log del CI de PR #94 leído).
> 3.3 — 12 nov 2026, bitácora `2026-11-12` (§2b: `B-GUARD-TESTS` cerrado con BE-40 y BE-42; bloque nuevo `B-TESTS-2`, sin fechar, con BE-48 y BE-49;
> BE-50 en el orden de `B-FUTURO`; §3: marca del jueves, viernes y sábado re-fechados, domingo como comodín provisional, colchón global 2 m; §6: medición tras BE-42);
> 3.2 — 11 nov 2026, bitácora `2026-11-11` (§2b: `B-TESTS` cerrado con el CI duro y BE-46; `B-GUARD-TESTS m1` hecho; BE-47 en `B-GHOST-ADMIN`;
> §3: marca del miércoles, semana re-fechada, colchón global 3 m; §4 y §8: el trinquete de ADR-0005 deja de regir; §6: columna
> del CI duro y medición tras BE-39);
> 3.1 — 10 nov 2026, bitácora `2026-11-10` (§2b: A4 sale de `B-PAGOS` y entra en `B-TESTS`, hecho en rama junto con
> AF-16; BE-42 en `B-GUARD-TESTS`; §3: marca del martes y nota de fechado; §6: medición sobre `item/a4`, compuerta en verde sin
> `--soft`); 3.0 — 9 nov 2026, cambio de premisa, bitácora `2026-11-09` (la capacidad pasa a un solo régimen, Bogotá hasta
> nuevo aviso, 11 m/semana `(CONTEXT §2)`: §3 funde "Régimen Prado" y "Régimen final" en una sola tabla con presupuesto
> recalculado y la semana en curso fechada; §2b: `B-TESTS`, `B-GHOST-ADMIN` y `B-GUARD-TESTS` con la nota de fechado; §8: los
> riesgos de Prado pasan a condicionales y entra el riesgo del documento después del corte de código; al cierre del mismo día:
> §2b `B-TESTS` con AF-12 y AF-13; §3 marca del lunes, A4 deslizado un día y la semana re-fechada; §6 medición sobre
> `item/af-12`);
> 2.7 — 7 nov 2026, bitácora `2026-11-07` (§2b: `B-TESTS` con AF-07 y BE-32
> hechos, pendientes A4, medición y `--soft`; §3: marca del sábado y nota de estado, sin fechar la
> semana siguiente por decisión de David; §6: medición al cierre del 7 nov sobre `item/be-32`, con `tests/` dentro de mypy);
> 2.6 — 6 nov 2026, bitácora `2026-11-06` (§2b: `B-TESTS` con BE-33, A2, AF-02 y AF-07
> hechos y BE-32 pendiente; bloque nuevo `B-GUARD-TESTS` (BE-39, BE-40), por fechar; §3: marca del viernes, fila nueva del último día de
> Bogotá (sábado de trabajo) y nota del presupuesto; §6: medición al cierre del 6 nov, todo lo rojo con dueño). Versiones
> anteriores: 2.5 — 5 nov 2026, bitácora `2026-11-05` (§2b: `B-TESTS` recibe BE-33, los
> residuales de ruff y mypy de `app/` sin dueño; bloque nuevo `B-GHOST-ADMIN` con BE-34..BE-38, los cinco rincones de la
> verificación de BE-02, por fechar en §3; al cierre: §2b `B-TESTS` con BE-02 hecho y AF-07, `B-PAGOS` con A4 adelantado;
> §3: marca del jueves, `B-TESTS` deslizado y declarado, fila del viernes reescrita con la decisión de David; §6: medición
> al cierre del 5 nov). Versiones anteriores: 2.4 — 4 nov 2026, bitácora `2026-11-04` (§2b: celda de `B-TESTS` tras BE-15
> hecho y BE-07 desmentida: `m3`/`m4` recompuestos, `.env` sale a A4; §3: marca del miércoles, alargado en horas; §6:
> medición de `bloque/b-tests` al cierre, sin abrir columna). Versiones anteriores: 2.3 — 3 nov 2026, bitácora
> `2026-11-03` (§2b: `B-S1` hecho; `B-TESTS` pierde AF-03, AF-04 y AF-05, hechos el martes; §3: marca del martes,
> adelantado, y nota en el presupuesto; §6: medición al cierre del 3 nov); 2.2 — 2 nov 2026, bitácora `2026-11-02` (§2b: `B-FORMATO` y `B-CI` hechos,
> `B-HIGIENE` cerrado con dos ítems y el resto reasignado, `B-TESTS` retira `--soft` del CI y recibe AF-02/03/04, `B-FUTURO`
> recibe lo no hecho en orden de criticidad; §3: marca del lunes y filas de la reunión con María Paula; §6: columna del 2 nov y nota sobre la
> precisión; §8: riesgo del flag `--soft`). Versiones anteriores: 2.1 — 1 nov 2026, bitácora `2026-11-01` (§3: marca del
> domingo comodín; §2b: `B-CHECK-DOCS` hecho); 2.0 — 31 oct 2026, bitácoras `2026-10-30` (decisiones del replan: capacidad en
> tres regímenes, orden de bloques, `B-PAGOS` partido, usabilidad por criterio, corte de código nuevo) y `2026-10-31`
> (escritura; paso 0 copia ↔ dueño por sección; acordeón; domingos comodín; orden de sacrificio). Versiones anteriores:
> `2026-10-28` (v1.7), `2026-10-27` (v1.6), `2026-10-26` (v1.5), `2026-10-25` (v1.4). Versionado según ADR-0007.
>
> **Premisas** (el plan se construye sobre ellas y no las repite): fecha y forma de entrega, capacidad de trabajo en un
> solo régimen, reglas de los dos comodines (tarde del sábado, domingo) y roles del equipo `(CONTEXT §2)`; lo que la propuesta compromete
> `(CONTEXT §3)`; alcance por el criterio de §1-D3. Progreso diario: `docs/bitacora/`; estado del proyecto y próximo
> paso: `(CONTEXT §8)`; avance del plan: columna `Cierre` de §3.

---

## 1. Las tres decisiones sobre las que se construye el plan

- **D1 — Pruebas de usabilidad reales y remotas** `(CONTEXT §6)`. No se fabrica evidencia. Protocolo y criterio de
  fecha en §7.
- **D2 — Flujo agéntico simplificado: determinismo por herramientas, no por prosa** `(ADR-0001)`. Estado y diseño del
  flujo: `(CONTEXT §5)`; inventario: `.claude/`; guía de uso: `(README de sesiones)`.
- **D3 — Criterio de alcance del MVP.** Entra lo que la propuesta compromete `(CONTEXT §3)`, lo mínimo para que una
  reserva funcione de punta a punta (crear, pagar, ver que existe y en qué estado), y lo que el gerente pidió en el
  último sprint planning, si cabe antes del corte de código nuevo (fila-hito de §3). Lo demás es `B-FUTURO`, con
  justificación por ítem. Prioridad de la deuda: (a) indefendible ante jurado, (b) bloquea un feature del alcance,
  (c) barata. La decisión por ítem vive en `docs/backlog.md`; la agrupación en bloques y su secuencia, en §2b.

---

## 2. Reparto de trabajo

- **David:** código, calidad, pruebas, artefactos técnicos y capítulos de arquitectura, metodología y resultados
  `(CONTEXT §2)`. La bitácora diaria es evidencia de Scrum y del desarrollo asistido por IA; quién la redacta y quién
  responde por ella: `(README de sesiones)`.
- **María Paula:** documento, con el reparto acordado en `(CONTEXT §2)`. Su trabajo es `B-MP-DOC` (§2b), sin medias
  jornadas: su tiempo no se planifica aquí; las revisiones de David se pagan dentro de `B-TESIS`.

## 2b. Bloques de trabajo (composición y secuencia)

Un bloque agrupa ítems del backlog que se implementan y se mezclan juntos (normalmente un PR). Esta tabla no lleva
fechas: la fecha de cada media jornada vive solo en §3, y el detalle de cada ítem solo en `docs/backlog.md`. La
columna **Secuencia** numera las medias jornadas de 4 h (`m1`, `m2`, …) de cada bloque, en orden y sin fechas; §3 las
cita por número (`B-RESERVAS m3`) y nunca las repite. Deslizar es mover un número a otra fecha; la secuencia no se
toca. `[señal]` marca una media jornada que necesita red.

| Bloque | Ítems del backlog | Qué es | Secuencia (m = media jornada de 4 h) |
|---|---|---|---|
| `B-BE01` | BE-01, P1, A7 | Primera deuda por el flujo: `storage.py` sin HTTP, imports muertos de `security.py`, copia síncrona; contrato de capas 4 KEPT | Hecho (PR #61) |
| `B-CHECK-DOCS` | AF-01 | Reglas de ADR-0008 y su addendum en `scripts/check_docs.py`: días fuera de §3 (también dentro de PLAN), fecha de entrega en PLAN = CONTEXT §2, bloque citado existe en §2b, encabezado de versión (ADR-0007), fila de §3 cerrada sin marca, listado de citas por dueño (`--copias`), copia de hecho duro sin cita como hallazgo, columna Decisión con exactamente un bloque | m1 especificación a dos manos (David + Mentor, ~1 h) → Claude Code: verificar → planear → implementar → auditar → `/pr`. **Hecho** `(backlog AF-01)`; residuales en `(backlog AF-02)` |
| `B-FORMATO` | `ruff check --fix` (sin I001: `(backlog A4)`) + `ruff format` sobre todo el repo | Dos commits mecánicos en ese orden (lint-fix, luego format), sin cambios de lógica; `.git-blame-ignore-revs` los oculta en `blame` | **Hecho (PR #70)** |
| `B-CI` | `scripts/check.py` en `.azure-pipelines/ci-pipeline.yml`; `fail_under` y `precision` de cobertura | El CI ejecutó la compuerta con `--soft format,ruff,mypy` (tolerados en rojo) hasta que `B-TESTS` lo retiró; piso de cobertura con holgura, no trinquete `(ADR-0005)` | **Hecho (PR #71)** |
| `B-HIGIENE` | SEC1, A9 | Ítems XS/S de la auditoría por el flujo entero, en orden de severidad; el bloque tenía tope de 1 m y lo no hecho recibió decisión nueva el mismo día (todo en la celda de `B-FUTURO`, en orden de criticidad) | **Cerrado** (dos ítems en 1 m; la media jornada entera cupo dos ítems por el flujo, dato para dimensionar XS en Prado) |
| `B-S1` | S1, Alembic (`env.py` importa `app.models`) | Modelos a `Mapped[]`/`mapped_column` antes de crear `Reservation`; mypy cae a casi cero | **Hecho (PR #74; ADR-0010).** Fue una sola jornada corta: tres fases en un PR, mypy 44 → 10; el resto del día fue a AF-05 y AF-04, de `B-TESTS` |
| `B-TESTS` | BE-15 (= §9; huecos B2/B3/B4 dentro), BE-02, BE-33 (residuales de ruff y mypy de `app/` sin dueño; con A4 es la compuerta en verde), A2 (revisión), AF-02 (puntos 2 y 3), BE-32 (residuales de BE-15), AF-07 (comando literal en seis sitios; lo edita David), AF-12 (import-linter por su entry point, sin `.exe`: la compuerta debe correr bajo Smart App Control; hallado el 9 nov al ir a verificar A4), AF-13 (`run()` captura `OSError`: la compuerta nunca muere sin RESUMEN; fase B del mismo ítem), A4 (configuración centralizada en un `Settings` validado al arrancar, ADR-0013; viene de `B-PAGOS` por decisión de David: es el ítem que deja la compuerta en verde y permite retirar `--soft`), AF-16 (Context7 alcanzable desde `plan-redactor` y `fase-ejecutor`), BE-46 (dependencias fijadas en `constraints.txt`, ADR-0014; trabajo emergente del miércoles: el CI estricto instalaba un FastAPI distinto del de desarrollo). **Hechos:** el CI duro y BE-46 el miércoles (PR #89: `--soft` y el grupo de variables fuera del YAML, ADR-0005 superado; PR #92 `(backlog BE-46)`); A4 y AF-16 el martes en `item/a4` (nueve fases, nueve PASS, compuerta en verde sin `--soft`; PR #88 mezclado esa noche `(backlog A4)`); AF-12 y AF-13 el
lunes en `item/af-12` (dos fases, dos PASS, PR #87 mezclado esa noche `(backlog AF-12)`); BE-33 el viernes (PR #81, cuatro fases, ruff 53 → 9, mypy 10 → 5); A2 el viernes como decisión (ADR-0012, PR #82; su trabajo nació como BE-39/BE-40 en `B-GUARD-TESTS`); AF-02 el viernes (PR #83, puntos 2, 2b y 3); AF-07 el viernes en rama, mezclado esa noche (PR #84); **BE-32 el sábado** (PR #85; nueve fases, nueve PASS, `tests/` dentro de `mypy.files`; cifras en `(backlog BE-32)`); BE-02 el jueves (PR #80, confirmada por el flujo, una fase); BE-15 el miércoles (seis fases + D-bis, ADR-0011); BE-07 desmentida el miércoles, sin código; AF-03, AF-04 y AF-05 por adelantado el martes (días en §3). "La suite deja de depender de `.env`" lo saldó A4 en su fase B (`conftest.py` de la raíz) | Suite conforme a `AGENTS.md` §5 (lo que quede fuera, declarado en BE-32 con dueño); al cerrar, ADR-0005 caduca si la compuerta queda en verde y se **retira `--soft` del YAML del CI** (parte del entregable: CI duro) | m1–m2 BE-15 (hecho, con alargue en horas) · m3 `/deuda-verificar BE-02` antes de planear (misma fuente que BE-07), A2, BE-32 si cabe · m4 cierre; compuerta medida; `--soft` fuera; AF-02 (puntos 2 y 3) en PR propio (hecho). **Bloque cerrado el miércoles:** medición final en `develop`, `--soft` fuera y CI estricto probado en su propio PR (columna nueva en §6) |
| `B-RESERVAS` | **Cuatro ítems con verificación y plan propios:** BE-19 (el esquema: el renombrado a `party_size`, las columnas nuevas del paquete, las tablas de franjas y de reservas y su migración; partida el 30 nov), BE-70 (un turista crea una reserva: la otra mitad de BE-19; sin ninguna cancelación), BE-73 (un admin registra el modo y las franjas de disponibilidad de un paquete al crearlo y al editarlo), BE-17 (consultas de reservas). **Orden decidido por David el 30 nov: BE-19 → BE-73 → BE-70 → BE-17.** Las cancelaciones no son de este bloque: están en `B-PAGOS`. **Tres filas sin plan propio, que se hacen dentro de otra:** BE-13 y A3 (este, solo en el código nuevo), dentro de BE-70; BE-18 (la primera parte de las métricas: reservas por estado), dentro de BE-17. **Hechas:** BE-69 (el PostgreSQL local, en la misma versión mayor que el de Azure; PR #110 `(backlog BE-69)`, antes de m1) y BE-19 (PR #111 `(backlog BE-19)`: siete fases, ADR-0026 y un addendum a ADR-0002; el esquema, sin ninguna ruta). BE-70 y BE-73 nacieron el 30 nov y no tienen media jornada en la secuencia | Módulo de reservas según ADR-0002 | m1 modelos 2.0 (`Package` ampliado, `PackageAvailabilityWindow`, `Reservation` con `Index(unique=True, postgresql_where=…)`), enums de estado, tests RED · m2 migración `--autogenerate` **revisada** con tres comprobaciones: `max_capacity → party_size` como `alter_column` (no drop/add), `WHERE` del índice parcial presente, migración corrida contra el dump de staging; repositorio `add()`/`flush()` sin `commit()` (A3) · m3 crear: guardia BE-13 (409), expiración perezosa en la misma transacción, `DateAlreadyReserved` desde `IntegrityError` → 409 · m4 cancelar; listar las mías (BE-17, paginado); disponibilidad por rango · m5 admin (listar, filtrar por estado) y métricas (BE-18, un endpoint de agregados) · m6 auditoría, `/pr` |
| `B-PAGOS` | BE-16, ADR de pagos, A5, BE-12 (ADR; código si cabe), BE-74 (términos y condiciones: que el turista los vea y quede guardado que los aceptó; requisito previo de las dos siguientes), BE-71 (ASOPRADO cancela una reserva, pagada o sin pagar: un admin lo solicita y un superadmin lo aprueba; si estaba pagada, devuelve el 100 %), BE-72 (el turista cancela su reserva, pagada o sin pagar: si estaba pagada, devolución según la política de ASOPRADO) y BE-75 (la segunda parte de las métricas: ingresos y proporción de reservas pagadas); las cuatro, decisión de David del 30 nov y sin media jornada en la secuencia; y BE-77 (consulta completa de una reserva para un admin y prueba de su registro de punta a punta; último ítem del bloque, decisión de David del 1 dic, sin media jornada en la secuencia); y BE-80 (quitar el índice `ix_<tabla>_id` que repite el de la clave primaria en las seis tablas; primer ítem del bloque, decisión de David del 4 dic, sin media jornada en la secuencia) y BE-81 (quitar el valor por defecto de la columna `availability_mode`; junto a BE-80, decisión de David del 5 dic, sin media jornada en la secuencia) | Puerto `PaymentGateway` de dos sentidos (iniciar pago; interpretar evento), `FakeAdapter` que aprueba por regla y puede notificar, ruta de webhook idempotente y transiciones de estado de la reserva: todo local, sin red; reservas, frontend y tests funcionan contra él. A5 y BE-12 van aquí por ser configuración y trabajo local que cabe en las mismas mañanas, no por ser pagos (A4 estuvo aquí hasta pasar a `B-TESTS`) | m1 ADR de pagos (puerto de dos sentidos, `FakeAdapter`, transiciones, idempotencia por id de transacción + estado) → aprobación · m2 conmutador Fake/Wompi como un campo del `Settings` que ya existe `(ADR-0013)`; puerto + `FakeAdapter` + ruta de webhook + transiciones; flujo reserva → pago falso → evento falso → `confirmed`; tests con evento duplicado · m3 resto de m2; `echo`, `lifespan`, cliente Azure (A5); BE-12 (ADR; `session_version` si cabe) · m4 auditoría, `/pr`; PR `develop` → `staging`; **pre-aviso** al gerente con ventana para la usabilidad (§7) `[señal]` |
| `B-WOMPI` | BE-27 | Adaptador real: crea la transacción/checkout en el sandbox, verifica la firma del evento y lo mapea al evento del puerto. Sin lógica de negocio; necesita red y URL pública; deslizable sin bloquear nada | m1 adaptador (transacción, checkout, firma, mapeo) con fixtures de eventos · m2 prueba en sandbox con tarjetas de prueba y webhook real a `staging` `[señal]` · m3 cierre, PR aparte; si el criterio de §7 se cumple entero, confirmación de la ventana al gerente |
| `B-ORDEN` | BE-08 | `display_order` + endpoint + `ORDER BY` | m1 migración `display_order`, `PATCH /packages/{id}/display-order`, `ORDER BY display_order NULLS LAST, created_at` |
| `B-FE-BASE` | FE-01, FE-06, FE-12, FE-18 (punto de entrada en el cliente al reenvío del enlace de verificación; es lo primero que se hace cuando se toque el frontend; sin media jornada propia en la secuencia), FE-20 (el cliente web descarga sus fuentes de un servidor externo al arrancar y, si falla, los textos no se ven; va con la tipografía de FE-12, sin media jornada propia en la secuencia), FE-21 (el cliente pasa de `max_capacity` a `party_size` cuando BE-19 cambia el contrato; sin media jornada propia en la secuencia) | Interceptor 401, sistema de diseño (tokens, componentes base) | m1 lints de Flutter; tema con tokens (color, tipografía, espaciado, radios) · m2 componentes base (botón con hover, campos, tarjetas, estados vacío/error) · m3 interceptor 401 → login; tema aplicado a autenticación y catálogo |
| `B-FE-LISTA` | FE-03, FE-04 (layout), FE-05 (señal visual), FE-07, FE-08, FE-09, FE-11, FE-15 (que el historial de auditoría muestre `old` antes que `new`; sin media jornada propia en la secuencia), FE-16 (que la pantalla de verificación de correo no prometa acceso cuando el correo ya estaba verificado; sin media jornada propia en la secuencia), FE-17 (política de referente `no-referrer` en esa misma pantalla, que recibe el token en su URL; sin media jornada propia en la secuencia), FE-19 (que el aviso de cada acción del kanban muestre el `message` que envía la API; sin media jornada propia en la secuencia), refresco al volver + pull-to-refresh (mitigación de BE-14) | Aplicar el sistema de diseño a todo; skeletons; lista corta | m1 tokens en todas las pantallas; FE-03, FE-08, FE-09 · m2 skeletons en lista y detalle (FE-11); señal visual del kanban (FE-05); FE-07; refresco y pull-to-refresh |
| `B-FE-RESERVAS` | FE-13, BE-28, manifest PWA (nombre e iconos de Ecotur) | Reserva, checkout (Wompi o `FakeAdapter`), listado mínimo de mis reservas, métricas, orden en kanban; builds Android y web | m1 `reservation_service`; selector de fecha alimentado por disponibilidad · m2 flujo de reserva (crear; detalle que re-consulta el paquete y maneja 404/409 con mensaje claro) · m3 checkout contra `FakeAdapter` · m4 mis reservas (listado mínimo con estado) · m5 métricas admin (tabla mínima) · m6 orden en kanban (BE-28) · m7 manifest; builds Android y web · m8 PR a `staging`; prueba manual de punta a punta `[señal]` |
| `B-QA` | Caja negra, bug bash, D1 (usabilidad, criterio de §7), despliegue a `main`, BE-67 (que el repositorio impida mezclar en `main` lo que no pasó por `staging`; va antes de ese despliegue, sin media jornada propia en la secuencia) | Evidencia para el capítulo de evaluación | m1–m2 casos de caja negra por módulo (tabla) · m3 bug bash · m4 correcciones · m5 despliegue a `main`, capturas `[señal]` · m6 instrumentos de usabilidad (de María Paula si se acordó; si no, de David) · m7–m8 sesiones con testers turista `[señal]` · m9 sesión con el gerente `[señal]` · m10 transcripción, SUS, lista de correcciones · m11–m18 correcciones de usabilidad · m19 segunda pasada de caja negra · m20 OpenAPI revisado; cierre de PRs · m21 medición de §6; despliegue final a `main` `[señal]` · m22 corte de código nuevo (hito de §3) |
| `B-DOCS-TEC` | UML, MER, OpenAPI, manual técnico, README | Anexos técnicos | m1–m2 UML desde código (componentes, secuencia de reserva y pago, casos de uso) · m3 MER · m4 OpenAPI como anexo · m5–m6 manual técnico de despliegue · m7 README y revisión de anexos · m8 colchón del bloque |
| `B-TESIS` | Capítulos de arquitectura, metodología, resultados; integración con María Paula; entrega | El documento | m1–m3 arquitectura (desde los ADR) · m4–m6 metodología (Scrum + IA + flujo + lecciones; bitácoras como evidencia) · m7–m9 resultados (§6, caja negra, SUS, correcciones derivadas) · m10–m11 integración con María Paula · m12 `B-FUTURO` como capítulo · m13 conclusiones · m14 referencias · m15 primera lectura completa · m16–m17 correcciones · m18 formato, figuras, PDF · m19 segunda lectura · m20–m21 correcciones finales, checklist de entrega · m22 margen |
| `B-MP-DOC` | Especificación de requisitos ampliada con historias de usuario (OE1); wireframes y diagramas de UX/UI completados (OE2); avances de metodología; manuales y documentación compartidos (OE4) | Trabajo de María Paula según el reparto acordado `(CONTEXT §2)`; David entrega las historias de usuario, revisa wireframes, diagramas y la narrativa de Scrum. Sin medias jornadas: su tiempo no se planifica aquí; lo que David revisa se paga con las `m` de `B-TESIS` (m10–m11, integración) | — (hitos de revisión por fechar en §3 cuando haya fecha de entrega) |
| `B-GHOST-ADMIN` | BE-34 (bootstrap de superadmin), BE-35 (siempre queda un superadmin activo), BE-36 (recuperar y reactivar entre pares), BE-37 (`null` en opcionales → 422), BE-38 (auditoría de cambios reales, en usuarios y paquetes, con valor anterior y nuevo), BE-47 (un test exige que `TEST_ENVIRONMENT` cubra todos los campos de `Settings`; entra con BE-34, que añade campos, sin media jornada propia), BE-51 (el correo distingue mayúsculas: dos cuentas con el mismo correo; residual R2 del plan de BE-34, se salda como fase de ese ítem, sin media jornada propia), BE-58 (ningún admin se borra ni se desactiva a sí mismo; decisión de David del 16 nov al observar el cliente; sin media jornada propia en la secuencia), BE-61 (el alta de un paquete audita la URL temporal de sus imágenes; se salda como fase de BE-38, sin media jornada propia), BE-50 (el enlace de verificación reactiva una cuenta desactivada y no es de un solo uso; traída de `B-FUTURO` por David el 17 nov; ítem propio después de BE-38, sin media jornada en la secuencia), BE-64 (un turista cuyo enlace caducó no puede pedir otro; rincón 7 de la verificación de BE-50; entra por decisión de David del 19 nov, sin media jornada en la secuencia), BE-65 (siete rutas sin `response_model`; residual R3 del plan de BE-64; entra por decisión de David del 19 nov como último ítem del bloque, después de BE-64, sin media jornada en la secuencia) | Que ningún jurado pueda dejar la plataforma sin administrador: los cinco rincones que la verificación de BE-02 (5 nov) midió fuera de su alcance, todos casos de prueba de sustentación. Primero `/deuda-verificar` de cada uno por regla, aunque la verificación de BE-02 ya los midió | m1 BE-34 y BE-35 (las dos Altas: bootstrap y regla del último superadmin) · m2 BE-36, BE-37, BE-38 y cierre. Bloque creado el 5 nov; fechado en §3 el 9 nov con la razón de David: el día de la demostración ningún jurado puede degradarse ni dejar la plataforma sin superadmin. **Hecho de `m1`:** BE-34, con BE-47 y BE-51 dentro (PR #97 `(backlog BE-34)`: ocho fases), y BE-35 (PR #99 `(backlog BE-35)`: dos fases, ADR-0017). **`m1` cerrado.** **Hecho de `m2`:** BE-36 (PR #100 `(backlog BE-36)`: tres fases, ADR-0018) BE-58 (PR #101 `(backlog BE-58)`: dos fases, ADR-0019) y BE-37 (PR #102 `(backlog BE-37)`: tres fases, ADR-0020, con `ServiceUpdate` dentro) y BE-38 con BE-61 dentro (PR #103 `(backlog BE-38)`: siete fases, ADR-0021) y BE-50 (PR #104 `(backlog BE-50)`: tres fases, ADR-0022) y BE-64 (PR #105 `(backlog BE-64)`: cinco fases, ADR-0023) y BE-65 (PR #106 `(backlog BE-65)`: tres fases, ADR-0024). **`m2` cerrado. Bloque cerrado** |
| `B-GUARD-TESTS` | BE-39 (un test de rechazo por ruta protegida, en RED con los mutantes M1–M7), BE-40 (aplicar la frontera de ADR-0012: re-chequeo de auditoría, guard de superadmin, una forma de inyectar identidad, comentarios), BE-42 (`get_current_user` exige el `scope` de acceso: un token de verificación de correo no sirve de bearer; hallado por la auditoría de la fase D de A4) | Que la suite vigile la autorización: la verificación de A2 (6 nov) midió que ningún test depende del guard de rol (quitarlo deja la suite en verde). Tema nuevo, distinto de `B-GHOST-ADMIN` (reglas de dato). Primero `/deuda-verificar` de cada uno por regla, aunque la verificación de A2 ya los midió | m1 BE-39 (17 rutas, tests en RED, mutantes re-ejecutados) · m2 BE-40, BE-42 (los dos tocan `dependencies.py`, ya con la red de m1) y cierre. **m1 hecho** (PR #91 `(backlog BE-39)`: cinco fases, 45 casos en `tests/test_route_guards.py`); **m2 hecho:** BE-40 (PR #94 `(backlog BE-40)`: cinco fases, frontera de ADR-0012 aplicada) y BE-42 (PR #95 `(backlog BE-42)`: tres fases, solo un token de acceso abre una ruta protegida). **Bloque cerrado el jueves.** Bloque creado el 6 nov; fechado en §3 el 9 nov, justo después del CI duro y antes de `B-GHOST-ADMIN` |
| `B-TESTS-2` | BE-48 (ningún test fija `performed_by` en las seis mutaciones de paquetes), BE-49 (dobles de `tests/test_user_service.py` sin aserción de argumentos; residual de la fase E de BE-40) | Huecos de la suite hallados después de cerrar `B-TESTS`, que no son defecto del ítem que los encontró. Bloque creado el 12 nov por decisión de David: existe para que el hallazgo tenga fila y sitio, pero **no entra en la secuencia ni en el presupuesto de §3**; David lo considera trabajo futuro mientras no lo feche | — (sin medias jornadas; si David lo fecha, se estima ese día y la secuencia restante de §3 sube en lo que cueste) |
| `B-FUTURO` | Todo lo marcado "Sale" en el backlog. Lo que salió de `B-HIGIENE`, del más crítico al menos, para halar de vuelta en ese orden si se libera colchón: SEC2 · BE-26 · SEC3 · A6 · D5 · P2 (`detalle`→`detail`) · BE-25 · D2 · D3 · BE-24 · BE-23 · D4 · A8 · S5 · S2 · S6 · S7 · P3 · BE-09 · D6/S3. Lo demás: BE-10, BE-11 derivado, BE-52 (cambio de contraseña autenticado; posición por fijar), BE-53 (guardar el correo como se escribió, no solo en minúsculas; posición por fijar), BE-54 (longitud máxima del correo), BE-55 (dar de baja a un superadmin sin SQL directo; posición por fijar), BE-56 (mensaje de login de una cuenta inactiva; posición por fijar), BE-57 (edición de cuentas en la papelera; posición por fijar), BE-59 (un paquete puede quedarse sin imágenes; posición por fijar), BE-60 (el OpenAPI anuncia `null` en campos que lo rechazan; posición por fijar), BE-62 (separar "correo verificado" de "cuenta activa": el enlace deja de escribir `is_active`; posición por fijar), BE-63 (un administrador puede activar a un turista que nunca verificó su correo; posición por fijar), BE-66 (el mensaje del borrado de una cuenta repite su correo y su cédula; posición por fijar), BE-68 (el número de versión está escrito a mano en cuatro sitios; posición por fijar), BE-76 (guardar la dirección IP desde la que se crea o se paga una reserva y mostrarla a un admin; posición por fijar), BE-78 (notificaciones dentro de la aplicación; posición por fijar), BE-79 (la cuenta de la aplicación en la base, con los privilegios mínimos; posición por fijar), BE-14 tiempo real, BE-20, BE-21, BE-22, BE-29, FE-10 | Capítulo de trabajo futuro, con justificación por ítem | — |

---

## 3. Cronograma (acordeón)

La secuencia de cada bloque vive en §2b y no se toca. Aquí se fecha **solo la semana en curso**; la
siguiente se fecha al cierre del último día trabajado de la semana, contando las medias jornadas perdidas (PLAN sube
versión menor cada vez). Si una fila se desborda, se recorta alcance (§1-D3, orden en §8), nunca sueño ni el tiempo
del documento. La columna `Cierre` lleva la marca del día (`✔` hecho, `◐` parcial, `✘` ningún bloque de la fila) con
el número de la bitácora que lo cuenta; es una copia consciente de la bitácora `(ADR-0008)`.

**Presupuesto:** `m` disponibles `(CONTEXT §2)` − secuencia restante = colchón, recalculado en cada
fechado. Ni la tarde del sábado ni el domingo entran en "disponibles": la tarde del sábado es comodín que adelanta o
repaga y se decide ese mismo sábado; el domingo solo repaga déficit y se decide al cierre `(CONTEXT §2)`. Disparador:
**colchón negativo** → primero los comodines disponibles; si no alcanzan, el orden de sacrificio de §8 ese mismo día.
Regla de red (vigente solo si David se muda, `(CONTEXT §2)`): commits locales siempre; push, PR y despliegues en la
siguiente media jornada con señal (sin push no hay CI; hasta entonces la compuerta local es la única).

**Hitos fijos (no se re-fechan):**

- **Vie 18 dic, 18:00 — corte de código nuevo.** Después solo correcciones de usabilidad, bugs de caja negra y lo que
  un bloque ya abierto necesite para cerrar su PR. Se mueve solo hacia antes: si la reserva de punta a punta y la
  usabilidad ya están, las horas sobrantes van al documento; nunca hacia después. Lo que no esté → `B-FUTURO` (§1-D3).
  Inclinación de David (9 nov, por formalizar al fechar la semana del 7 dic; riesgo en §8): declarar el corte el día
  que `B-QA m21` cierre, tomando el 18 dic como tope y no como fecha, para que el documento reciba las `m` sobrantes.
- **Lun 11 ene — entrega en línea** `(CONTEXT §2)`. El domingo anterior es margen, no día planificado.
- **Reunión con María Paula**: hecha; `B-MP-DOC` definido en §2b y reparto en `(CONTEXT §2)`. Próxima reunión y entrega de las historias de usuario de David a ella: por fechar (se añaden aquí cuando tengan fecha).

### Días cerrados bajo el plan v1.x (historia; el detalle está en cada bitácora)

| Día | Bloques planeados | Cierre |
|---|---|---|
| Vie 23 oct | Aprobación del plan, backlog, CONTEXT/PLAN; tooling y línea base | ✔ 23 |
| Sáb 24 | Flujo agéntico v1; `B-BE01` | ◐ 24 |
| Dom 25 | (media jornada) PR docs+tooling, ADR-0004, `/deuda-verificar BE-01` | ◐ 25 |
| Lun 26 | `B-BE01`, `B-FORMATO`, `B-CI`, `B-HIGIENE` | ✘ 26 |
| Mar 27 | `B-BE01`; `B-FORMATO`, `B-CI`, `B-S1` | ◐ 27 |
| Mié 28 | `B-S1`, `B-TESTS`, `B-RESERVAS` (esquema) | ✘ 28 |
| Jue 29 | `B-RESERVAS`, `B-PAGOS` | ✘ 29 |
| Vie 30 | `B-PAGOS`, `B-ORDEN` | ✘ 30 |
| Sáb 31 | PLAN 2.0; `B-CHECK-DOCS` | ◐ 31 |

### Semana del 2 al 7 nov, bajo el plan de tres regímenes (cerrada; historia)

**Presupuesto:** disponibles **10 m** (lun a vie: el sábado 31 ya está cerrado en la tabla de arriba, el sábado
siguiente es la mudanza `(CONTEXT §2)`; los sábados sí cuentan en Prado y en el régimen final; domingos fuera).
Secuencia: 9 (`B-FORMATO`+`B-CI` 1 · `B-HIGIENE` 1 ·
`B-S1` 2 · `B-TESTS` 4 · cierre 1) + **1 m de colchón**. Primera aplicación de las reglas, el 31 oct: la secuencia
era 11 (`B-CHECK-DOCS` 1, `B-HIGIENE` 2) contra 10 → colchón −1; el domingo entra como comodín y repaga
`B-CHECK-DOCS`; `B-HIGIENE` baja de 2 m a 1 m y esa media jornada queda como colchón de la semana. El recorte se hace
al principio y se deshace al final si sobró, nunca al revés: si el viernes el colchón no se gastó, vuelve a
`B-HIGIENE`; si se gastó, lo no hecho de `B-HIGIENE` recibe decisión nueva en el backlog ese día. Estado al cierre del
martes 3: `B-S1` cerró en poco más de un módulo y el resto del día hizo AF-05 y AF-04 de `B-TESTS` por adelantado, en
un día normal con colchón positivo (no comodín); el colchón del viernes sigue intacto y `B-TESTS` arranca el miércoles
con tres ítems menos. **Estado al cierre del viernes 6:** el colchón se gastó en `B-TESTS` como se decidió; aun así BE-32, A4, la medición y `--soft` no cupieron (BE-33 ocupó la mañana entera: cuatro fases por el flujo, 4 h). El sábado 7 pasa a ser día de trabajo en Bogotá (+2 m, fuera del presupuesto original de 10 m; David no viaja ese día) y es el último de este régimen: lo que no cierre el sábado recibe decisión nueva al fechar Prado. **Estado al cierre del sábado 7:** BE-32 hecha (PR #85, mezclado al cierre); A4, la medición y `--soft` no empezaron (nueve fases de BE-32, 11:24–17:11). David no viaja a Prado hasta nuevo aviso y declaró su capacidad para las semanas que vienen `(bitácora 2026-11-07)`; **la semana siguiente se fecha en la apertura del lunes, no en este cierre** (decisión de David, 17:37), y ese día se actualizan CONTEXT §2 y las tablas de régimen de esta sección.

| Día | Mañana | Tarde | Cierre |
|---|---|---|---|
| Dom 1 nov | **Comodín (fuera del presupuesto):** `B-CHECK-DOCS m1`: especificación a dos manos, implementación por Claude Code, `/pr` | — | ✔ 1 |
| Lun 2 | `B-FORMATO`+`B-CI` m1 (dos PR propios). A primera hora: mensaje a María Paula para fijar la reunión | `B-HIGIENE m1` (tope: 1 m; lo que no quepa → decisión nueva en backlog hoy). **Hito: reunión con María Paula, 17:00–18:00, dentro de esta media jornada**; si ella no puede, mar 3 a la misma hora (come una hora de `B-S1 m2`); sus filas se escriben al cierre de ese día (PLAN 2.1) | ◐ 2 |
| Mar 3 | `B-S1 m1` (tres fases, PR #74 mezclado 15:15) | `B-S1 m2` no hizo falta: AF-05 (PR #75) y AF-04 (PR abierto con el cierre), adelantados de `B-TESTS` | ✔ 3 |
| Mié 4 | `B-TESTS m1`: BE-07 desmentida por el flujo (sin código); BE-15 verificado, planeado y fases A–C | `B-TESTS m2`: BE-15 fases D, E, D-bis y F, PR abierto con el cierre. Arranque real 08:30; pausa 16:00–17:28 (documento); el día se alargó en horas por decisión de David, sin gastar colchón | ✔ 4 |
| Jue 5 | `B-TESTS m3` **no existió** (mañana: lectura, aclaraciones y PR #78 de cierre de BE-15; mediodía y tarde: mercado hasta las 16:30) | `B-TESTS m4` parcial: BE-02 verificado, planeado, una fase, auditado y mezclado (PR #80); BE-33..BE-38 y `B-GHOST-ADMIN` en el backlog; AF-07 nueva. **`B-TESTS` deslizado y declarado:** BE-33, A2, AF-02 (2 y 3), BE-32, AF-07, compuerta y `--soft` pasan al viernes | ◐ 5 |
| Vie 6 | **Colchón gastado en `B-TESTS` (decisión de David, 5 nov 18:48):** BE-33, A2, AF-02 puntos 2 y 3, BE-32, **todos completos**; AF-07 si no se hizo el jueves | A4 (adelantado de `B-PAGOS`) y cierre; si sobra tiempo, halar de `B-FUTURO` en el orden en que salió de `B-HIGIENE`. Compuerta medida en `develop`; `--soft` fuera si verde (→ ADR-0005 superado). **Si no se alcanza a mezclar, sábado 7** (David no viaja a Prado ese día; replan por hacer en el cierre del viernes, no el jueves). El cierre de Bogotá (CORS en las tres Web Apps, prueba del frontend, PR `develop` → `staging` `[señal]`, dump para `B-RESERVAS m2`, mudanza, fechar Prado) queda sujeto a ese replan | ◐ 6 |
| Sáb 7 | **Día de trabajo en Bogotá (David no viaja; decisión 5 nov 18:48, confirmada el 6 a las 17:26): cerrar la semana.** Merge del PR de `item/af-07` (AF-07 + contrato del auditor + cierre del 6). `B-TESTS`: BE-32 **completo** (`/deuda-verificar` → adenda con la lista acumulada en su fila → planear → fases; `tests/` entra en `mypy.files`, opción b; los 4 opcionales `str`/`None` de A4 como conjunto declarado) | A4 (adelantado de `B-PAGOS`): primero los dos tests de firma (precondición, fila A4), `/deuda-verificar` y `/deuda-planear`, fases hasta donde alcance; al cerrar, `unfixable I001` fuera e I001 aplicado; compuerta medida en `develop`; `--soft` fuera si verde (→ ADR-0005 superado). El cierre de Bogotá (CORS en las tres Web Apps, prueba del frontend, PR `develop` → `staging` `[señal]`, dump para `B-RESERVAS m2`) solo si sobra; si no, primera media jornada con señal de Prado. Fechar la semana de Prado y `B-GHOST-ADMIN`/`B-GUARD-TESTS` en el cierre del sábado; la fecha de la mudanza, por confirmar `(CONTEXT §2)`. Domingo 8: descanso | ◐ 7 |

### Régimen Bogotá hasta nuevo aviso `(CONTEXT §2)`: desde la semana del 9 nov hasta el final del plan

Sustituye a las secciones "Régimen Prado" (19 m, colchón 1) y "Régimen final" (62 m, colchón 1) de PLAN 2.x: la capacidad
es una sola `(CONTEXT §2)` y el régimen de Prado no arranca. Fechado el 9 nov, en la apertura, por decisión del 7 nov.

**Presupuesto (calculado el 9 nov):** disponibles **91 m** hasta el sábado 9 ene: 6 semanas completas de 11 m (9–14 nov,
16–21, 23–28, 30 nov–5 dic, 7–12 dic, 14–19 dic) = 66; semana del 21 al 26 dic = 7 (24 y 25 fuera); semana del 28 dic al
2 ene = 7 (31 y 1 fuera); semana del 4 al 9 ene = 11. Festivos colombianos sin descontar (candidatos: lun 16 nov, mar 8 dic;
−2 m cada uno si no se trabajan; David lo declara al fechar cada semana). **Secuencia restante: 87 m** = planificación del
9 nov 0,5 · `B-TESTS` 3 (AF-12 0,5 + A4 2 + CI duro 0,5) · `B-GUARD-TESTS` 2 · `B-GHOST-ADMIN` 2 · puesta en `staging` 0,5
(configuración, sin flujo: `CORS_ORIGINS` en las tres Web Apps, PR a `staging`, cliente Flutter contra `staging`, dump)
· `B-RESERVAS` 6 · `B-PAGOS` 4 · `B-ORDEN` 1 · `B-FE-BASE` 3 · `B-FE-LISTA` 2 · `B-FE-RESERVAS` 8 · `B-WOMPI` 3 · `B-QA` 22 ·
`B-DOCS-TEC` 8 · `B-TESIS` 22. **Colchón 4 m** al fechar; **3,5 m al cierre del lunes 9** (AF-12 costó 1 m; −0,5 si los dos festivos no se trabajan), más las tardes de sábado que
existan y el domingo de margen anterior al día final `(CONTEXT §2)`. **Orden decidido por David al fechar esta semana:** `B-TESTS` (A4, CI duro) → `B-GUARD-TESTS`
→ `B-GHOST-ADMIN` → puesta en `staging` → `B-RESERVAS` → `B-PAGOS` → `B-ORDEN` → `B-FE-BASE` → `B-FE-LISTA` →
`B-FE-RESERVAS` → `B-WOMPI` → `B-QA` → `B-DOCS-TEC` → `B-TESIS`. **Reparto del colchón alrededor del corte (18 dic):** hasta
el corte, 66 disponibles contra 57 de secuencia (+9); después, 25 disponibles contra 30 de `B-DOCS-TEC` + `B-TESIS`
(−5). El total cierra, el tramo del documento no: el riesgo y sus dos salidas están en §8 y se deciden al fechar la
semana del 7 dic. `B-PAGOS m4` (PR a `staging` y pre-aviso al gerente) ya no exige señal: la red es la de Bogotá.

**Estimaciones de A4 y del CI duro (dato detrás de las cifras):** A4 toca 15 `os.getenv` en 6 archivos de `app/`
`(backlog A4)`, ~4 fases con lógica (tests de firma; `Settings` con `security`/`database`; `email`/`storage`/`routers/user`/
`main`; I001 y `unfixable` fuera, los dos `jwt.encode` de `tests/` a `make_token`) a ~55 min por fase medidos en BE-33, más
verificar (~15 min), planear (~25 min) y PR → 2 m. CI duro: medir sobre `develop`, un commit al YAML, la línea de estado de
ADR-0005 y la columna de §6 → 0,5 m.

| Día | Mañana | Tarde | Cierre |
|---|---|---|---|
| Lun 9 nov | Planificación de la semana (½ m: 15 pendientes decididos, CONTEXT 4.0, PLAN 3.0, PR #86 mezclado en `bb03f46`). **Trabajo emergente:** al ir a verificar A4, Smart App Control bloqueó `lint-imports.exe` y la compuerta murió sin RESUMEN → AF-12 por el flujo en `item/af-12` (verificación confirmada, adenda con AF-13 como fase B). Bloqueo del cliente Flutter resuelto en local (`--web-port 3000`; era la lista blanca de SEC1) | AF-12 (`6ee6923`) y AF-13 (`5cbdec1`), dos auditorías PASS, commit de documentos de David (`3e47d99`), `/pr` a las 18:05; la tarde entera (1 m, no ½): verificar 15 min, planear 25, dos fases ~27 min cada una más auditorías y aclaraciones. **A4 no empezó**: pasa al martes | ◐ 9 |
| Mar 10 | Arranque a las 09:51. **A4** en `item/a4`: verificación confirmada y adenda de 13 puntos (inventario de variables de las tres Web Apps incluido). **Trabajo emergente:** AF-16 (los agentes no alcanzaban Context7 por su lista cerrada de herramientas), arreglado antes de planear. Plan de nueve fases aprobado con E0, ADR-0013; fase A (tests de firma) | Fases B–I, nueve auditorías PASS, E1; **compuerta en verde sin `--soft`** (§6); prueba de humo en local con el `.env` real; `/pr`; CI del PR en verde y PR #88 mezclado a las 20:29. **CI duro no empezó** (era "si alcanza"): miércoles por la mañana, como prevé la fila siguiente | ◐ 10 |
| Mié 11 | Arranque a las 09:00. **CI duro hecho:** compuerta medida en `develop` (`c957941`), `--soft` y el grupo de variables fuera del YAML, ADR-0005 superado, PR #89 mezclado en `4956346` con el CI estricto en verde (§6). `B-GUARD-TESTS m1`: BE-39 verificada con adenda, plan de tres fases y E0 (fase D); fase A | Fases B–E de BE-39 (E2 añadió la fase E), cinco auditorías PASS, **622 tests · 96,47 %**; PR #90 mezcló por error un solo commit y PR #91 llevó el ítem (`a0578ae`). **Trabajo emergente:** el CI de #91 cayó porque instalaba un FastAPI más nuevo que el del venv → todas las dependencias fijadas en `constraints.txt` (PR #92, ADR-0014, BE-46). Jornada hasta las 19:30. **`B-GUARD-TESTS m2` no empezó**: pasa al jueves | ◐ 11 |
| Jue 12 | Arranque a las 09:10. `B-GUARD-TESTS m2`, primera mitad: **BE-40** en `item/be-40`: verificación confirmada y adenda de cinco puntos; plan de cuatro fases aprobado con E0 (dos correcciones de dictado halladas por el Mentor); fases A–D con cuatro PASS; la fase E nació del opcional de la auditoría de D (E1, E2) y cerró un mutante que sobrevivía a toda la suite; PR #94 mezclado en `deb0b1e` a las 13:35, con la mañana alargada 35 min | **BE-42** en `item/be-42`: verificación confirmada y adenda de cinco puntos; plan de tres fases con E0; tres PASS sin opcionales; PR #95 mezclado en `86b0617` a las 17:54. **`B-GUARD-TESTS` cerrado**; 638 tests · 96,82 % (§6). Filas nuevas BE-48 y BE-49 (bloque `B-TESTS-2`, sin fechar) y BE-50. Cierre documental y AGENTS en `docs/agents-test-factories`. **`B-GHOST-ADMIN m1` no empezó**: pasa al viernes | ◐ 12 |
| Vie 13 | **Mañana perdida:** la sesión Mentor no pudo conectarse al repositorio (error 503) hasta las 15:14; David trabajó fuera del plan (informe de práctica empresarial). Leído el log del CI de PR #94 (§6) | Arranque a las 15:14, jornada declarada hasta las 21:00. `B-GHOST-ADMIN m1`, sin cerrar: **BE-34** en `item/be-34`: verificación confirmada (BE-47 medida) y adenda de ocho puntos; plan de cinco fases aprobado con E0; E1 convierte un residual del plan en fila nueva, BE-51, dentro del mismo ítem; el planificador aplicó las dos enmiendas (siete fases, A–G; siete decisiones pendientes, E2). **Ninguna fase ejecutada.** BE-35 y `B-GHOST-ADMIN m2` no empezaron | ◐ 13 |
| Sáb 14 | Arranque a las 08:30. `B-GHOST-ADMIN m1`, sin cerrar: revisión del Mentor de las fases E, F y G de BE-34; E2 cambia el mecanismo de BE-51 (correo en minúsculas y restricción `CHECK` en la base); el planificador reescribe F y G y E3 las aprueba a las 10:54; fases A–E, cinco PASS (675 tests) | Comodín `(CONTEXT §2)`, **confirmado por David a las 08:47** y usado: fases F y G (691 tests · 97,63 %), fase H (el opcional de la auditoría de E; E4 y E5), ocho PASS; la migración ejecutada en un PostgreSQL local; línea de AGENTS §3; `/pr` con la descripción revisada a las 18:50. **PR #97 mezclado en `e6aabff` a las 18:56**; el CD de `develop` aplicó la migración. BE-35 no empezó. **La semana del 16 no se fecha** (decisión de David; nota abajo) | ◐ 14 |
| Dom 15 | Comodín de recuperación `(CONTEXT §2)`, **provisional**: David no lo confirmó ni lo anuló al cierre del sábado ("mañana o el lunes seguimos"). **No se usó:** David no trabajó ese día (cansancio; declarado por él el lunes al abrir) | — | ✘ 16 |
| Lun 16 | Festivo trabajado como día normal (decisión de David al abrir). Arranque a las 09:43. `B-GHOST-ADMIN m1`, cerrado: **BE-35** verificada, con la regla cambiada por David en la adenda (ningún superadmin se borra ni se desactiva a sí mismo; sin conteo), plan de dos fases con E0, dos PASS, **PR #99 mezclado en `09f529b` a las 12:06**. `B-GHOST-ADMIN m2`: **BE-36** verificada y planeada (un superadmin reactiva a otro, y nada más) | Fases A y B de BE-36; David levanta el cliente contra su backend local y de ahí salen una corrección a una nota de BE-35, un caso para FE-01 y la regla de **BE-58** (ningún admin se da de baja a sí mismo); fase C de BE-36 (opcional de auditoría); **PR #100 mezclado en `6b168e1` a las 17:43**. Jornada extendida por decisión de David ("hasta donde tenga que ir"): BE-58 verificada, planeada con E0 y fase A (ADR-0019) con PASS; **la fase B no se ejecutó**. BE-37 y BE-38 no empezaron | ◐ 16 |
| Mar 17 | Arranque a las 10:00; jornada declarada para hoy 10:00–14:00 y 15:00–19:00. `B-GHOST-ADMIN m2`: fase B de **BE-58** (`72fd34b`), PASS sin hallazgos; **PR #101 mezclado en `c3b5069` a las 11:02**. **BE-37** en `item/be-37`: verificación confirmada y más ancha que la fila (el molde está también en `ServiceUpdate`), adenda de siete puntos; plan de tres fases entregado a las 13:19 | David salió y retomó a las 15:15. Plan de BE-37 aprobado con E0 a las 15:16 (ADR-0020 y addendum de ADR-0018); fases A, B y C, tres PASS sin hallazgos; viñeta de AGENTS §3 después de la última auditoría; **PR #102 mezclado en `290a942` a las 16:38**. Filas nuevas BE-59 y BE-60 (`B-FUTURO`). **BE-38** en `item/be-38`: verificada, ampliada tres veces por David (formato antes/después; dos rincones de la auditoría, re-verificados; BE-61 como fila hija) y decidida en dos adendas; **sin planear**. BE-50 traída de `B-FUTURO` al bloque. Jornada hasta el cierre declarado en la bitácora | ◐ 17 |
| Mié 18 | Arranque a las 09:45; jornada tentativa 09:45–14:00 y 15:00–19:00. `B-GHOST-ADMIN m2`: **BE-38**: el plan escrito la noche del martes (seis fases, descrito y sin medir) no se aprobó; vuelve al planificador por mensaje directo para completarse (dictado literal y mediciones, orden de las imágenes, grafía del precio). Plan de siete fases, medido en copia, **aprobado con E0 a las 11:02** (precio con dos decimales al entrar). `alembic check` de David antes de la fase D (11:10): sin operaciones. Fases A (`9d89f8e`), B (`dc7195d`) y C (`2ef12e7`): tres PASS; un opcional en C (fila BE-50 desactualizada, con nota) | Fase D (`53ea731`), PASS con un opcional de proceso: **E1**, los mutantes en copias; `alembic check` después de D (17:28): sin operaciones. Fase E (`1d9752e`), PASS con un opcional: **E2**, el test del tercer decimal cubre también el alta. Fase F (`284b3af`, BE-61 y E2), PASS con un opcional sin acción. **Seis de siete fases; 797 tests · 98,69 % en la rama `item/be-38`** (medido por el auditor; `develop` sigue en `290a942`). Falta la fase G (ADR-0021), la viñeta de AGENTS §3, la comprobación en el cliente Flutter y el PR. Cierre a las 19:20, declarado el 19 nov | ◐ 18 |
| Jue 19 | Arranque a las 09:00; jornada declarada 09:00–13:00 y 14:00–18:00 o 18:30. El cierre del 18 no se escribió ese día: va en la bitácora `2026-11-19`. `B-GHOST-ADMIN m2`: **BE-38**: fase G (`e3cdc4b`, ADR-0021), PASS con un opcional de cifra; viñeta de AGENTS §3; comprobación en el cliente Flutter (el panel de auditoría no se rompe; fila nueva FE-15); **PR #103 mezclado en `c478e38` a las 09:50**; BE-38 y BE-61 a `Hecho`. Sesión Mentor nueva desde las 10:04. **BE-50** en `item/be-50`: verificación confirmada y adenda de trece puntos (una marca de correo verificado que solo llena el enlace); plan de tres fases, medido por la sesión Mentor porque llegó sin medir, aprobado con E0 a las 12:17; E1 a las 12:40 por el bloqueo de Windows sobre import-linter `(backlog AF-17)`; fase A (`e530980`, ADR-0022), PASS | Fase B (`cba3ddd`, columna y migración), PASS, con los pasos de `alembic` de David antes y después; fase C (`86b30f2`, la regla del enlace), PASS; comprobación en el cliente Flutter (fila nueva FE-16); **PR #104 mezclado en `b6a80ba` a las 16:17**, con el CI estricto en verde; BE-50 a `Hecho`. Filas nuevas del día: BE-62, BE-63, BE-64, AF-17, AF-18, FE-15 y FE-16. **BE-64** entra al bloque como su último ítem y se empieza en `item/be-64`: verificada (confirmada), sin adenda. A las 16:59, relevo de sesión Mentor; la jornada sigue. Tercera sesión Mentor desde las 17:04: adenda de BE-64 de diez puntos (17:44); filas nuevas FE-18 y BE-65; plan de cinco fases, medido por el planificador, avisado a las 18:28; E0 a las 19:10 devuelve la fase E para que la ruta nazca con schema de salida; fase E re-medida y **plan aprobado con E1 a las 19:37**. Ninguna fase de BE-64 ejecutada. La jornada pasó de la hora declarada (18:00 o 18:30); cierre a las 20:30, declarado por David | ◐ 19 |
| Vie 27 | Primer día trabajado desde el jueves 19 (nota de la apertura, abajo). Arranque a las 09:35; jornada declarada 09:00–13:00 y 14:00–18:00. Sesión Mentor nueva. Severidad de BE-65 confirmada por David. `B-GHOST-ADMIN m2`: **BE-64**, con el plan aprobado y ninguna fase ejecutada al abrir: aprobación en Claude Code; fases A (`0a07a47`, ADR-0023), B (`f22ce02`, columna y migración), C (`a218a65`, variable), D (`62c5c74`, la regla) y E (`2b6db40`, la ruta), **cinco PASS sin hallazgos**, la última auditoría a las 11:56; `alembic` de David antes y después de la fase B; **E2**, addendum a ADR-0013, a las 10:51. De 12:44 a 13:07, los nueve pasos de David contra su PostgreSQL local con un buzón real: todos como espera el plan | Viñeta de AGENTS §3 (13:18). Descripción del PR escrita por la sesión Mentor desde el repo; **PR #105 mezclado en `0911898` a las 16:56**, con el CI estricto y el CD de `develop` en verde (capturas de David); BE-64 a `Hecho`. **BE-65** en `item/be-65`: verificación confirmada (17:17) y adenda de diez puntos (17:48), que amplía el ítem: el servicio deja de armar la respuesta (ADR-0024); filas nuevas BE-66 y FE-19. `/deuda-planear BE-65` pedido a las 18:01; plan de tres fases entregado, avisado a las 19:16, sin revisar ni aprobar. `B-GHOST-ADMIN` no cerró. La jornada pasó de la hora declarada (18:00); cierre a las 19:14, declarado por David | ◐ 27 |
| Sáb 28 | Arranque a las 08:30; jornada declarada 08:30–12:30 y 14:00–18:00. Sesión Mentor nueva. `B-GHOST-ADMIN m2`: **BE-65**, con el plan de tres fases entregado y sin aprobar al abrir: revisión del plan por la sesión Mentor, medida en Linux y sin correcciones; **plan aprobado con E0 a las 09:13**; fases A (`4f64dc4`, ADR-0024), B (`14dfe06`, rutas de paquetes) y C (`4dd274e`, rutas de usuario), **tres PASS sin hallazgos**, la última auditoría a las 09:59; viñeta de AGENTS §3 (10:07); las siete acciones en el cliente, por David (10:18); fila nueva FE-20; **PR #106** abierto, con el CI estricto en verde (captura de David, 10:38), **mezclado en `f907fc0` a las 10:45**. **`B-GHOST-ADMIN` cerrado.** Versión `0.3.0` y README (PR #107, `b87bf75`, 11:23). **Puesta en `staging`:** PR #108 (`150d68f`, 11:52), tres migraciones aplicadas por el CD, primer superadmin por comando, login y registro con correo real desde el cliente desplegado; quedan el dump y dos comprobaciones. Filas nuevas BE-67 y FE-20 | Comodín `(CONTEXT §2)`, **confirmado por David a las 08:48** y usado: **ADR-0025** (versionado) aprobado a las 15:02 y `develop` a `0.4.0.dev0` (PR #109, `650cdd6`, 15:14; el entorno de `develop` lo muestra a las 15:18); lo que quedaba de la puesta en `staging`: procedimiento del dump con Docker, `grep` de `role` en el cliente Flutter (nota de BE-02 cerrada), restricción de ADR-0016 vista en la base y `CORS_ORIGINS` en las Web Apps de `develop` y `main`; **BE-69** abierta (PostgreSQL local a la 16). Filas nuevas BE-68 y BE-69. Cierre a las 16:27, declarado por David el 30; sin ritual de cierre ese día, por fuerza mayor | ✔ 28 |
| Lun 30 | Arranque a las 11:52; jornada excepcional, declarada por David: continua y con interrupciones, solo por hoy. **BE-69:** base local restaurada hoy en PostgreSQL 16 (36 usuarios y 6 paquetes, los mismos; `alembic` en `a64d0c2e7f15`, sin operaciones), severidad Media por decisión de David; rama `build/postgres-16`, **PR #110**. Cierre documental del 28 nov. **Relevo de sesión Mentor a las 12:36**, pedido por David antes de `B-RESERVAS`; la jornada sigue | PR #110 mezclado en `aa60d86` a las 12:59. Sesión Mentor nueva desde las 13:00. `B-RESERVAS m1`, sin cerrar: **BE-19** en `item/be-19`: verificación confirmada (13:13) y adenda de diez decisiones, commiteada a las 18:28, que parte el ítem y le deja solo el esquema; **ningún plan**. El bloque queda en cuatro ítems con plan propio y nacen siete filas (§2b). Cierre a las 19:50, declarado por David | ◐ 30 |
| Mar 1 dic | Arranque a las 10:00; jornada declarada 10:00–13:30 y 14:00–18:00. Sesión Mentor nueva. `B-RESERVAS m1`, sin cerrar: **BE-19**, con la adenda leída entera por David y sin cambios (10:43). Los casos límite que quedaban, decididos uno por uno hasta las 12:10: recorte de franjas, tiempo de espera, aviso y registro de las cancelaciones, y dónde nacen las columnas del pago y de la cancelación; tres filas nuevas (§2b). `/deuda-planear BE-19`, después del commit de las 12:15 | Plan de siete fases entregado (el archivo lleva las 13:21) y avisado por David a las 14:39; contraste de la sesión Mentor medido en Linux, sin correcciones de dictado. **Aprobado a las 15:12 con E0** (ADR-0026 aparte del addendum de ADR-0002, por decisión de David), commiteado a las 16:27; addendum de ADR-0009 y E1, commiteados a las 18:12; una fila nueva más (§2b). **Ninguna fase ejecutada.** Ritual de cierre pedido a las 18:12. Cierre a las 18:12, declarado por David el jueves 3 | ◐ 1 |
| Jue 3 | Arranque a las 11:00; jornada declarada por David: continua y con interrupciones, hasta las 18:30 como máximo. Sesión Mentor nueva. `B-RESERVAS m1`: **BE-19**, con el plan aprobado con E0 y E1 y ninguna fase ejecutada al abrir: aprobación también en Claude Code; paso M0 de David contra su PostgreSQL local (11:55); fases A (`1478ef8`, ADR-0026 y el addendum de ADR-0002), B (`2e9eb0f`, la columna pasa a `party_size`) y C (`f0eeb44`, el cambio de contrato de `/servicios`), **tres PASS**; M1 de David (12:40) | Fases D (`2ce1e2b`), E (`7af048a`), F (`63badab`) y G (`4b6caba`, 14:48), **cuatro PASS**; M2 (14:17) y M3 (17:09) de David, que coinciden con el plan. **BE-19 ejecutada entera: siete fases y siete auditorías en PASS, sin PR.** M4 (la migración contra un volcado de `staging`) no se pudo correr: un contenedor nuevo de Docker no resolvía nombres; pasa al día siguiente, antes del PR. Ritual de cierre desde las 17:46; cierre a las 18:12, declarado por David | ◐ 3 |
| Vie 4 | Arranque a las 10:00; jornada declarada por David: continua, con pausa para almorzar de 14:00 a 15:00 y tope a las 18:00. Sesión Mentor nueva. `B-RESERVAS m2`: **BE-19**, ejecutada entera y sin PR al abrir: `plan.md` sin fe de erratas por el comando 13 (David, 10:25); el residual R4 recibe fila (§2b); paso M4 de David, la migración contra un volcado de `staging` del día: volcado y restauración hechos, y `alembic current` rechazado por contraseña (11:53) | Sin mensajes de David entre las 11:53 y las 14:52. Medido a las 14:54: un PostgreSQL instalado en su Windows escucha en el puerto 5433; con la copia en el 5434, **M4 completo a las 15:10** (tres migraciones, ningún paquete en `always`, `alembic check` sin operaciones). Viñeta de AGENTS §3 (`b4b543d`). Texto de `/pr` contrastado y corregido por la sesión Mentor; **PR #111 mezclado en `a14a0ec` a las 15:37**, con el CI estricto y el CD de `develop` en verde (capturas de David); BE-19 a `Hecho`. Documentos dueños, escritos después de mezclar: **PR #112 mezclado en `b481654` a las 15:56**. **BE-73** en `item/be-73`: verificación confirmada (16:27) y adenda de once puntos, decidida por David y cerrada a las 18:01; **sin planear**. Cierre a las 18:30, declarado por David el sábado 5; el cierre quedó escrito y commiteado a las 18:03, sin esa hora, por falta de señal | ◐ 4 |
| Sáb 5 | Jornada declarada por David: de 11:00 a 12:00 y de 16:00 a 19:30. La misma sesión Mentor. `B-RESERVAS`: **BE-73** (sin media jornada en la secuencia de §2b), con un plan de seis fases entregado por el planificador y sin aprobar al abrir (primer mensaje, 11:46): contraste de la sesión Mentor, medido en Linux, sin correcciones de dictado; tres hallazgos para decisión de David | Comodín `(CONTEXT §2)`, usado: de las 17:20 a las 19:04 David decide las diez propuestas del plan, dos contra la opción medida (el modo y las franjas, también en los listados; toda edición exige un paquete válido), y añade un paso manual contra PostgreSQL; fila nueva BE-81 (§2b). El plan vuelve al planificador por mensaje directo; **sin aprobar y sin ninguna fase ejecutada**. Cierre a las 19:30, declarado por David | ◐ 5 |
| Lun 7 | Arranque a las 10:00; jornada declarada por David: de 10:00 a 14:00 y de 15:00 a 19:00. Sesión Mentor nueva (primer mensaje, 10:28). `B-RESERVAS`: **BE-73** (sin media jornada en la secuencia de §2b), con el plan medido y sin aprobar al abrir. Hallado al abrir: el encargo a `plan-redactor` del sábado no se lanzó y su texto no estaba en ningún archivo; las decisiones de David sobre las propuestas del plan no estaban en la carpeta del ítem. Escrita la Adenda 2 de su verificación (11:07), con las diez decisiones, tres precisiones de David de hoy y seis correcciones a la adenda anterior |  |  |

**Re-fechado al cierre del lunes 9:** AF-12 + AF-13 costaron 1 m, no ½ (el flujo completo de dos fases con sus auditorías y
las aclaraciones de David), y A4 no empezó. Secuencia restante de la semana 9 m (A4 2 · CI duro 0,5 · `B-GUARD-TESTS` 2 ·
`B-GHOST-ADMIN` 2 · `staging` 0,5 · `B-RESERVAS` m1–m2 2) contra 9 m disponibles (mar–vie 8 + sáb 1) → **colchón 0**;
`B-RESERVAS m3` sale de la semana (era el sábado por la mañana) y solo vuelve con el comodín de la tarde del sábado.
`B-RESERVAS m3`–`m6` caen en la semana del 16, que se fecha el sábado 14 al cierre. Secuencia total del plan sin cambio (87 m);
el colchón global baja de 4 a 3,5 m.

**Fechado al cierre del martes 10:** sin cambios. A4 costó las 2 m estimadas (el arranque tardío se repuso por la tarde) e
incluyó AF-16. Secuencia restante de la semana 7 m (CI duro 0,5 · `B-GUARD-TESTS` 2 · `B-GHOST-ADMIN` 2 · `staging` 0,5 ·
`B-RESERVAS` m1–m2 2) contra 7 m disponibles (mié–vie 6 + sáb 1): colchón 0; colchón global 3,5 m. Dato para estimar: las
nueve fases de A4 costaron ~15–20 min cada una con su auditoría, también las que tocan `app/`, frente a los ~55 min de BE-33
con que se estimó; la diferencia la explica un plan que dicta el código y mide con sonda `(bitácora 2026-11-10)`.

**Re-fechado al cierre del miércoles 11:** el día hizo el CI duro (0,5 m) y `B-GUARD-TESTS m1` (1 m), y `m2` no empezó. BE-39
costó más que su media jornada: dos fases nacieron de enmiendas (D y E), el PR #90 hubo que repetirlo como #91 y fijar las
dependencias (BE-46) fue trabajo emergente fuera de la secuencia. Secuencia restante de la semana 5,5 m (`B-GUARD-TESTS m2` 1 ·
`B-GHOST-ADMIN` 2 · `staging` 0,5 · `B-RESERVAS` m1–m2 2) contra 5 m disponibles (jue–vie 4 + sáb 1): **colchón −0,5 m**.
Decisión de David: `B-RESERVAS m2` no sale de la semana; va a la tarde del sábado como comodín `(CONTEXT §2)`, que confirma el
viernes o ese mismo sábado; si no hay tarde, pasa a la semana del 16. Colchón global: 3,5 → **3 m**. Riesgo señalado por el
Mentor: `B-GUARD-TESTS m2` son dos ítems (BE-40 y BE-42), cada uno con verificación, plan y fases, en una mañana; si no cierran,
`B-GHOST-ADMIN m1` se desliza y se re-fecha el jueves.

**Re-fechado al cierre del jueves 12:** el día hizo `B-GUARD-TESTS m2` entero (BE-40 y BE-42) y costó las 2 m del día, no la
media jornada de la secuencia: es el riesgo que el Mentor señaló el miércoles (dos ítems, cada uno con verificación, plan y
fases). `B-GHOST-ADMIN m1` no empezó. Secuencia restante de la semana 4,5 m (`B-GHOST-ADMIN` 2 · `staging` 0,5 · `B-RESERVAS`
m1–m2 2) contra 3 m disponibles (vie 2 + sáb 1): **colchón −1,5 m**. **Decisión de David:** lo que el jueves no alcanzó va
provisionalmente al domingo, y se hala hacia atrás si en los días siguientes las fases salen en menos tiempo y se abre
espacio. Para no romper el orden de la secuencia (m1 antes que m2 en cada bloque), todo se corre media jornada y al domingo
va la última de la semana: `B-GHOST-ADMIN` completo el viernes; puesta en `staging` el sábado por la mañana; `B-RESERVAS m1`
en el comodín de la tarde del sábado; `B-RESERVAS m2` en el comodín del domingo, provisional. El domingo se declara el
jueves y no al cierre del último día trabajado, como pide `(CONTEXT §2)`: por eso es provisional y David lo confirma o lo
anula al cierre del sábado, cuando también se fecha la semana del 16. Con los dos comodines la semana cierra con +0,5 m;
sin el domingo, `B-RESERVAS m2` cae en la semana del 16. Secuencia total del plan sin cambio (`B-TESTS-2` no tiene medias
jornadas); colchón global 3 → **2 m**, que cada comodín usado repone en lo que cubra. Dato para estimar: las fases corrieron
a ~12 min cada una con su auditoría (BE-40: cuatro en 50 min; BE-42: tres en 40 min); el día se fue en lo que las rodea: de
la verificación escrita a la primera fase pasaron 2 h 25 min en BE-40 y 1 h 50 min en BE-42 (adenda, plan, revisión y
aprobación) `(bitácora 2026-11-12)`.

**Re-fechado al cierre del viernes 13 (escrito por el Mentor; David lo confirma o lo corrige al abrir el sábado):** la mañana se
perdió entera (la sesión Mentor sin conexión al repositorio) y la tarde, alargada hasta las 21:00, dejó BE-34 verificada y
planeada en siete fases, con BE-47 y BE-51 dentro, sin ninguna fase ejecutada: `B-GHOST-ADMIN m1` no cerró. Secuencia restante
de la semana 4,5 m (`B-GHOST-ADMIN` 2 · `staging` 0,5 · `B-RESERVAS` m1–m2 2) contra 1 m disponible (sáb): **colchón −3,5 m**;
con los dos comodines, −1,5 m. El bloque en curso va primero: `B-GHOST-ADMIN` ocupa la mañana del sábado, su tarde (comodín) y
el domingo (comodín provisional); **la puesta en `staging` y `B-RESERVAS` m1–m2 salen de la semana** y se fechan el sábado, con
la semana del 16. Secuencia total del plan sin cambio; colchón global 2 → **0 m** (el viernes gastó sus 2 m sin cerrar ninguna
de la secuencia), que cada comodín usado repone en lo que cubra. **Riesgo señalado por el Mentor, con el dato medido:**
`B-GHOST-ADMIN` está en la secuencia con 2 m para cinco ítems, y un ítem de punta a punta costó 3 h 03 min (BE-42) y 4 h 24 min
(BE-40); BE-34 lleva 2 h 32 min de la verificación escrita al plan enmendado, sin ejecutar. Quedan la ejecución de BE-34 (siete
fases a ~12 min, más revisión, aprobación y PR) y cuatro ítems, cada uno con su verificación, su plan y sus fases: a ese ritmo el
bloque pide entre 3 y 3,5 m más, no 2. Si el sábado lo confirma, la secuencia de §2b se corrige ese día y el colchón global baja
en lo que suba. El festivo del lunes 16 lo declara David al fechar la semana `(CONTEXT §2)` `(bitácora 2026-11-13)`.


**Cierre del sábado 14 (decisión de David: no se re-planifica y la semana del 16 queda sin fechar):** el día hizo BE-34 entera (ocho fases, con
BE-47 y BE-51 dentro; PR #97 mezclado a las 18:56) y no cerró `B-GHOST-ADMIN m1`: BE-35 no empezó. El sábado gastó su mañana (1 m) y el comodín de
la tarde. Secuencia restante de la semana, la misma del viernes: 4,5 m (`B-GHOST-ADMIN` 2 · `staging` 0,5 · `B-RESERVAS` m1–m2 2), con 0 m disponibles
salvo el domingo provisional. **David no confirma ni corrige el re-fechado del viernes:** sigue "con el trabajo exacto que ya estaba planificado hasta
finales de la semana entrante"; si se abre espacio, se adelanta hasta igualar el plan; si no, se re-planifica. Razón que da David: ha adelantado mañanas
del documento que pueden asignarse a lo desbordado. **Lo que el Mentor deja dicho:** esas mañanas no están medidas en este plan (cuántas son y de qué
bloque salen), así que el colchón global sigue en 0 m sobre el papel hasta que David las declare; y `(CONTEXT §2)` pide fechar la semana siguiente al
cierre del último día trabajado: no fecharla es una excepción declarada, que se resuelve en la apertura del próximo día de trabajo, junto con el festivo
de esa semana. El encuentro de David con el gerente queda fuera del calendario por decisión suya. Dato para dimensionar: BE-34, con dos filas hijas y un
cambio de mecanismo a media mañana, fue de la verificación al PR mezclado en dos tardes y una mañana; quedan cuatro ítems en el bloque `(bitácora 2026-11-14)`.

**Apertura del lunes 16 (decisión de David: la semana sigue sin fechar):** el comodín del domingo no se usó y el festivo del lunes se trabaja
como día normal. David no declara las mañanas del documento que ha adelantado ("no quiero gastar tiempo calculando") y **aplaza el re-plan al
domingo siguiente**: hasta entonces se avanza por el orden ya decidido (`B-GHOST-ADMIN` → puesta en `staging` → `B-RESERVAS`) y cada día recibe
su fila al abrir. La excepción a `(CONTEXT §2)` declarada en el cierre del sábado sigue abierta; el colchón global sigue en 0 m sobre el papel.

**Cierre del lunes 16 (sin re-fechar, por decisión de David):** el día gastó sus 2 m y una jornada extendida, y dejó hechas BE-35 y BE-36 y en curso
BE-58, que no estaba en el bloque al abrir: nació de observar el cliente. `B-GHOST-ADMIN` tenía 2 m en la secuencia `(PLAN §2b)`; desde el viernes ha
consumido cuatro medias jornadas, un comodín de sábado y dos alargues, y le quedan la fase B de BE-58, BE-37 y BE-38. La puesta en `staging` y `B-RESERVAS` m1–m2
siguen sin fechar. El colchón global sigue en 0 m sobre el papel y las mañanas del documento que David dice haber adelantado siguen sin declarar; todo
ello se resuelve en el re-plan del domingo. Dato para dimensionar: BE-35 fue de la verificación al merge en unas dos horas, y BE-36, con una fase
nacida de un opcional, en cinco horas y media de reloj con una pausa de dos; cada fase se implementó en menos de 10 min, medido del commit
anterior al commit de la fase `(bitácora 2026-11-16)`.

**Cierre del martes 17 (sin re-fechar, por decisión de David del 16 nov):** el día gastó sus 2 m y dejó hechas BE-58 (su fase B) y BE-37 entera, y BE-38 verificada dos veces y decidida, sin
plan. `B-GHOST-ADMIN` tenía 2 m en la secuencia `(PLAN §2b)`; desde el viernes 13 ha consumido seis medias jornadas, un comodín de sábado y dos alargues. Le quedan BE-38, que por tres
ampliaciones de David pasó de una regla a seis (con BE-61 dentro), y BE-50, traída de `B-FUTURO`. La puesta en `staging` y `B-RESERVAS` m1–m2 siguen sin fechar; el colchón global sigue en
0 m sobre el papel y las mañanas del documento que David dice haber adelantado siguen sin declarar: todo ello es del re-plan del domingo. Dato para dimensionar: BE-37, con dos DTO, fue
de la verificación al merge en 5 h 23 min de reloj (con una salida de David dentro) y sus tres fases con auditoría en 47 min; lo que alarga un ítem sigue siendo lo que rodea a las
fases, y en BE-38 además el alcance, que se decidió en cuatro pasos `(bitácora 2026-11-17)`.

**Cierre del miércoles 18 y estado del jueves 19 a las 16:59 (sin re-fechar, por decisión de David del 16 nov; el cierre del 18 se escribió el 19; la jornada del 19 seguía abierta y su cierre añade lo que falte):** los dos días llevaban gastadas cuatro medias jornadas, salvo el final de la tarde del jueves, y dejaron hechas BE-38 con BE-61 (siete fases, PR #103) y BE-50 (tres fases, PR #104), y BE-64 verificada.
`B-GHOST-ADMIN` tenía 2 m en la secuencia `(PLAN §2b)`; desde el viernes 13 ha consumido diez medias jornadas, un comodín de sábado y dos alargues. Le queda BE-64, que David trajo al bloque el 19 nov y que puede cerrarse solo con el backend. La puesta en `staging` y `B-RESERVAS` m1–m2
siguen sin fechar; el colchón global sigue en 0 m sobre el papel y las mañanas del documento que David dice haber adelantado siguen sin declarar: todo ello es del re-plan del domingo. Dato para dimensionar: BE-50, con una columna nueva y su migración, fue de la verificación avisada (10:22) al
merge (16:17) en 5 h 55 min de reloj, con una pausa de David dentro (sin mensajes entre las 12:54 y las 15:12); la fase A con su auditoría costó 10 min y la C 19 min; lo demás fueron la adenda (tres mecanismos comparados), la medición del plan por la sesión Mentor y un bloqueo de Windows sobre la compuerta `(bitácora 2026-11-19)`.

**Cierre del jueves 19 (sin re-fechar, por decisión de David del 16 nov):** el día gastó sus dos medias jornadas y un alargue de dos horas sobre la jornada declarada (cierre a las 20:30). Además de lo anotado arriba, dejó BE-64 decidida (adenda de diez puntos) y con un plan de cinco fases aprobado y sin ejecutar, y dos filas nacidas de ese ítem: FE-18, la parte del cliente, y BE-65, las siete rutas sin `response_model`, que David trajo al bloque.
`B-GHOST-ADMIN` pasa a tener dos ítems pendientes en vez de uno y lleva doce medias jornadas sobre las 2 de su secuencia `(PLAN §2b)`. La puesta en `staging` y `B-RESERVAS` m1–m2 siguen sin fechar y el colchón global sigue en 0 m sobre el papel: es del re-plan del domingo. Dato para dimensionar: de la adenda cerrada (17:44) al plan aprobado (19:37) pasó 1 h 53 min, con una vuelta al planificador por una decisión de David sobre el plan; el contraste de la sesión Mentor no midió nada porque el plan llegó medido `(bitácora 2026-11-19)`.

**Apertura del viernes 27 (sin re-fechar, por decisión de David):** del viernes 20 al jueves 26 no se trabajó: David viajó a Prado (Tolima), donde está de estancia, no de mudanza, mientras hace las sesiones de usabilidad y recoge documentación del trabajo de grado. Esos días no tienen fila ni bitácora. Hay señal y sigue vigente el régimen de `(CONTEXT §2)`; David lo cambia el día en que la señal falte.
Quedaron sin usar las 11 medias jornadas de esos días (viernes 20, sábado 21 y lunes 23 a jueves 26). El re-plan previsto para el domingo siguiente al 16 nov no se hizo; David no re-planifica ni fecha la semana al retomar: sigue el orden ya decidido (`B-GHOST-ADMIN` → puesta en `staging` → `B-RESERVAS`) y cada día recibe su fila al abrir. Decisión de David del mismo día: el recorte de alcance es 0 y depende del trabajo diario; lo decide él `(bitácora 2026-11-27)`.

**Cierre del viernes 27 (sin re-fechar, por decisión de David):** el día gastó sus dos medias jornadas y un alargue de 1 h 14 min sobre la jornada declarada (cierre a las 19:14), y dejó hecha BE-64 entera (cinco fases, PR #105) y BE-65 verificada y decidida, con un plan de tres fases entregado y sin revisar. `B-GHOST-ADMIN` tenía 2 m en la secuencia `(PLAN §2b)` y lleva catorce medias jornadas; le queda BE-65, que su adenda amplió (además de declarar `response_model` en siete rutas, seis funciones de servicio dejan de armar la respuesta).
La puesta en `staging` y `B-RESERVAS` m1–m2 siguen sin fechar y el colchón global sigue en 0 m sobre el papel; David no re-planifica. Dato para dimensionar: de la aprobación de BE-64 en Claude Code (10:02) a su quinta auditoría (11:56), 1 h 54 min; al merge (16:56), con las pruebas de David contra PostgreSQL, la descripción del PR y un tramo sin mensajes de David entre las 13:15 y las 16:34, 6 h 54 min de reloj `(bitácora 2026-11-27)`.

**Cierre del sábado 28, escrito el lunes 30 (sin re-fechar, por decisión de David):** el día gastó su media jornada y el comodín de la tarde. Dejó **cerrado `B-GHOST-ADMIN`** (BE-65: tres fases, PR #106) y **hecha la puesta en `staging`** (versión `0.3.0`, PR #107 y PR #108), los dos primeros puntos del orden decidido, más un ADR que no estaba en ninguna secuencia (ADR-0025, versionado) y cuatro filas nuevas (FE-20, BE-67, BE-68, BE-69).
`B-GHOST-ADMIN` tenía 2 m en la secuencia `(PLAN §2b)` y consumió quince medias jornadas y dos comodines de sábado. La puesta en `staging`, 0,5 m en la secuencia, ocupó con el versionado de las 10:48 a las 16:27, con la pausa del mediodía. `B-RESERVAS` m1–m2 siguen sin fechar y el colchón global sigue en 0 m sobre el papel; David no re-planifica. Dato para dimensionar: BE-65, de la aprobación (09:14) a la tercera auditoría (09:59), 45 min; al merge (10:45), 1 h 31 min `(bitácora 2026-11-28)`. El día no tuvo ritual de cierre, por fuerza mayor: se escribió el 30 `(bitácora 2026-11-30)`.

**Cierre del lunes 30 (sin re-fechar, por decisión de David):** el día gastó sus dos medias jornadas en BE-69 y el cierre del sábado, por la mañana, y en verificar y decidir BE-19, por la tarde, sin llegar a planear.
`B-RESERVAS` tenía 6 m en la secuencia `(PLAN §2b)` pensadas para un ítem y hoy son cuatro ítems con plan propio; `B-PAGOS`, con 4 m, recibió cuatro ítems más. Ninguna de las dos secuencias se tocó y ya no describen su bloque. El colchón global sigue en 0 m sobre el papel y David no re-planifica; cálculo de la sesión Mentor al abrir, con las cifras de este documento y sin validar por David: 79 m de secuencia restante contra 57 m disponibles. Dato para dimensionar: de la verificación de BE-19 (13:13) a su adenda commiteada (18:28) pasaron 5 h 15 min sin una línea de plan; el tiempo se fue en reglas de negocio que no estaban escritas en ningún archivo `(bitácora 2026-11-30)`.

**Cierre del martes 1 (sin re-fechar, por decisión de David):** el día gastó sus dos medias jornadas y dejó BE-19 con un plan de siete fases aprobado y ninguna fase ejecutada: la mañana se fue en decidir los casos límite de reservas y pagos que quedaban, y la tarde en revisar, enmendar y aprobar el plan.
`B-RESERVAS m1` sigue sin cerrar: lleva tres medias jornadas (la tarde del lunes y las dos del martes) y ninguna línea de código. Cálculo de la sesión Mentor al abrir el martes, con las cifras de este documento y sin validar por David: 79 m de secuencia restante contra 56 m disponibles hasta el sábado 9 ene, y de ellos 49 m de bloques de código contra 31 m hasta el corte; al cierre quedan 54 m disponibles y la secuencia no bajó. David no re-planifica. Dato para dimensionar: del commit previo a `/deuda-planear` (12:15) al plan escrito (13:21), 1 h 6 min; del aviso de David (14:39) a la aprobación (15:12), 33 min, y a E0 commiteada (16:27), 1 h 48 min `(bitácora 2026-12-01)`.

**Apertura del jueves 3 (sin re-fechar, por decisión de David):** el miércoles 2 no se trabajó, por razones de fuerza mayor (declarado por David el jueves 3); no tiene fila ni bitácora, y quedaron sin usar sus dos medias jornadas. Con las cifras de la nota anterior, restadas por la sesión Mentor y sin validar por David: 52 m disponibles hasta el sábado 9 ene contra 79 m de secuencia, y 27 m hasta el corte contra 49 m de bloques de código. David no re-planifica `(bitácora 2026-12-03)`.

**Cierre del jueves 3 (sin re-fechar, por decisión de David):** el día dejó BE-19 ejecutada entera en su rama: siete fases con sus siete auditorías en PASS y los pasos M0 a M3 de David contra PostgreSQL, sin M4 y sin PR. Es lo que `m1` y `m2` de la secuencia de `B-RESERVAS` `(PLAN §2b)` describían, salvo el repositorio, que pasó a `(backlog BE-70)`; el bloque lleva cinco medias jornadas (la tarde del lunes, las dos del martes y las dos del jueves) y le quedan tres ítems con plan propio.
Con las cifras de la nota de apertura, restadas por la sesión Mentor y sin validar por David: al cierre quedan 50 m disponibles hasta el sábado 9 ene contra 79 m de secuencia, que no se tocó, y 25 m hasta el corte contra 49 m de bloques de código. David no re-planifica. Dato para dimensionar: con el plan medido y aprobado, del commit de la primera fase (11:51) al de la séptima (14:48) pasaron 2 h 57 min de reloj, con M0, M1 y M2 de David y las siete auditorías dentro; el día anterior de trabajo se había ido entero en aprobar ese plan `(bitácora 2026-12-03)`.

**Cierre del viernes 4 (sin re-fechar, por decisión de David):** el día dejó **BE-19 mezclada en `develop`** (PR #111; sus documentos dueños, en el PR #112), con el paso M4 corrido sobre una copia de `staging` del día, y BE-73 verificada, con una adenda de once puntos cerrada y sin plan. `B-RESERVAS` tenía 6 m en la secuencia `(PLAN §2b)` y lleva siete medias jornadas (la tarde del lunes y las dos del martes, del jueves y del viernes); le quedan tres ítems con plan propio.
Con las cifras de la nota anterior, restadas por la sesión Mentor y sin validar por David: al cierre quedan 48 m disponibles hasta el sábado 9 ene contra 79 m de secuencia, que no se tocó, y 23 m hasta el corte contra 49 m de bloques de código. David no re-planifica. Dato para dimensionar: M4, once órdenes en el plan, fue de la sonda de red (10:31) a la limpieza (15:14), con tres horas sin mensajes de David dentro, por un puerto que en su máquina ya usaba otro PostgreSQL; del texto de `/pr` (15:25) al merge (15:37), 12 min; de la verificación de BE-73 avisada (16:27) a sus seis decisiones (17:03), 36 min `(bitácora 2026-12-04)`.

**Cierre del sábado 5 (sin re-fechar, por decisión de David):** de la media jornada de la mañana se usó una hora (de 11:00 a 12:00) y se usó el comodín de la tarde (de 16:00 a 19:30); el día dejó el plan de BE-73 medido, contrastado por la sesión Mentor y con sus diez propuestas decididas, de vuelta al planificador por dos opciones que David cambió; sin aprobar y sin ninguna fase ejecutada. `B-RESERVAS` tenía 6 m en la secuencia `(PLAN §2b)` y lleva ocho medias jornadas y un comodín de sábado; le quedan tres ítems con plan propio, el primero sin aprobar.
Con las cifras de la nota anterior, restadas por la sesión Mentor y sin validar por David: al cierre quedan 47 m disponibles hasta el sábado 9 ene contra 79 m de secuencia, que no se tocó, y 22 m hasta el corte contra 49 m de bloques de código. David no re-planifica ni fecha la semana siguiente (confirmado por él al cierre), y declara que el martes 8, festivo, se trabaja. Dato para dimensionar: el contraste de la sesión Mentor fue de las 11:46 a las 11:51, porque el plan llegó medido; las diez propuestas se decidieron entre las 17:20 y las 19:04, en cinco mensajes, cada una con su caso `(bitácora 2026-12-05)`.

---

## 4. Definition of Done técnico

Aplica a cada PR: la compuerta `python scripts/check.py` pasa completa, también en el CI, que ya no tolera nada, y la
cobertura no baja `(AGENTS §6)`; el trinquete contra la línea base dejó de regir al quedar la compuerta en verde
`(ADR-0005)`; decisiones no triviales → ADR
`(AGENTS §7)`. Sesiones concurrentes con JWT sin estado son por diseño, no un bug; las opciones y el ADR previsto
están en `(backlog BE-12)`.

## 5. Flujo agéntico

Diagnóstico, decisión y lo que se conservó del flujo v0: `(ADR-0001)`; estado y diseño de compatibilidad:
`(CONTEXT §5)`; inventario: `.claude/`; guía de uso y rituales: `(README de sesiones)`. Las dos semanas de análisis
previas van al capítulo de metodología como lecciones aprendidas, con las observaciones archivadas como evidencia.

---

## 6. Línea base → resultado (métricas para el capítulo de resultados)

Medido con `python scripts/check.py` (Python 3.14) sobre `develop`. Columnas: línea base, estado tras el primer
ciclo del flujo (`B-BE01`), y la medición al corte de código nuevo (hito de §3), que se rellena ese día.

| Métrica | 24 oct, `e4fd14d` | 27 oct, `c8853af` (PR #61) | 2 nov, `7c6d606` (PR #71) | 11 nov, `c957941` (CI duro, PR #89) | Al corte de código |
|---|---|---|---|---|---|
| Archivos sin formatear (`ruff format --check`) | 34 de 90 | no medido | 0 | 0 de 60 | |
| Errores `ruff check` | 531 (E501 137 · D212 110 · B008 41* · UP045 33 · I001 29 · D205 28 · W292 21 · UP006 21 · F401 16 · B904 7 · resto < 12 c/u) | 362 | 98 | **0** | |
| Errores `mypy` | 44 en 12 archivos (29 en los dos servicios grandes; causa dominante: modelos tipados como `Column[...]` → S1, y `SECRET_KEY: str \| None` → A4) | 44 (mismo conjunto de líneas) | 44 | **0** en 55 archivos | |
| Contratos `import-linter` | **3 KEPT · 1 BROKEN.** Roto: "los servicios no conocen el transporte HTTP", por dependencia transitiva `services → core/storage → fastapi` y `services → core/security → fastapi/starlette` (BE-01 y P1). Antes de evaluar hubo que crear `app/api/__init__.py` | **4 KEPT · 0 BROKEN** | 4 KEPT | 4 KEPT | |
| Tests | 116 passed · 0 failed · 1 warning (S5) | 145 passed | 317 passed | 579 passed | |
| Cobertura (`pytest-cov`, ramas incluidas) | **89 %** (908 sentencias, 88 sin cubrir). Puntos ciegos: `core/storage.py` 28 %, `core/email.py` 69 %, `main.py` 77 %, `service_repository.py` 77 % | **93 %** (`core/storage.py` 100 %) | **92.68 %** | **96.29 %** | |
| Casos de caja negra pasados / totales | — | — | — | — | |
| SUS promedio (turista / admin) | — | — | — | — | |

Medición intermedia del 1 nov (`f6f73a9`, PR #69, AF-01): ruff 362; mypy 44 con `scripts/check_docs.py` ya dentro de
`mypy.files`; import-linter 4 KEPT; cobertura 93 % (solo `app`); **293 tests** (145 de `app` + 148 del script de docs).
No abre columna: el trinquete de ADR-0005 compara contra el 27 oct y el código de `app` no cambió.

Columna del 2 nov: medida por `/deuda-verificar SEC1` sobre `develop` tras `B-FORMATO` y `B-CI` `(docs/deuda/SEC1/)`.
**Precisión:** hasta el 1 nov la herramienta imprimía la cobertura sin decimales; desde `B-CI` (`precision = 2`) imprime dos,
y esa cifra es la que se registra. Las columnas anteriores no se recalculan (mediciones fechadas con el método de su día).
El 92.68 % frente al 93 % del 27 oct no es una bajada: `ruff --fix` borró imports muertos (sentencias ejecutadas y
cubiertas), así que numerador y denominador bajaron; por eso `fail_under` es un piso (92) y no un trinquete. Al cierre
del 2 nov, `bloque/b-higiene` sin mezclar (`99593c1`): 360 tests · 94.77 % · ruff 82 · mypy 44 · 4 KEPT `(docs/deuda/A9/)`.
**Al cierre del 3 nov, `develop` = `e39825f` (PR #74 S1 + PR #75 AF-05):** 376 tests · 94.81 % · ruff 60 · mypy 10 en 5
archivos (ninguno en `app/models`; 34 de los 44 eran los modelos tipados como `Column[...]`, S1) · `Contracts: 4 kept, 0
broken.` **Desde `e39825f` la compuerta local no puede imprimir un contrato no medido** (AF-05): los "4 KEPT" de las
columnas anteriores medidos en local con el venv sin activar entre el 2 y el 3 nov no fueron medidos por la compuerta;
el del 27 oct (venv activo) y los del CI sí. El esquema no cambió con S1: `alembic check` idéntico antes y después
`(docs/bitacora/2026-11-03.md)`. No abre columna: el trinquete sigue comparando contra la última columna hasta `B-TESTS`.
**Al cierre del 4 nov, `bloque/b-tests` sin mezclar (`2a1ee41`, BE-15 completo):** 396 tests · 94.81 % · ruff 54 (en
`tests/` 1) · mypy 10 · `Contracts: 4 kept, 0 broken.` Cada fase medida por el auditor con la cifra exacta de la tabla
del plan `(docs/deuda/BE-15/gaps.md)`. Tampoco abre columna: la columna de `B-TESTS` se escribe al cerrar el bloque
con la compuerta en `develop`.
**Al cierre del 5 nov, `develop` = `c83150c` (PR #80, BE-02):** 416 tests · 94.82 % · ruff 53 (en `tests/` 1) · mypy 10 ·
`Contracts: 4 kept, 0 broken.` Medido por David con el venv por ruta sobre `50d489e` antes de mezclar. No abre columna:
`B-TESTS` sigue abierto (deslizado al viernes, §3).
**Al cierre del 6 nov, `develop` = `2872a11` (PR #83, AF-02; antes PR #81 BE-33 y PR #82 A2):** **547 tests · 96,11 % ·
ruff 9 (8 I001 de A4 en `app/` + 1 en `tests/test_user_service.py:3`, BE-32) · mypy 5 (`str | None`, A4) · `Contracts: 4 kept, 0
broken.`** Medido por el auditor de la fase B de AF-02 sobre `23af07b` (misma base de código que el merge). BE-33 bajó ruff 53 → 9
y mypy 10 → 5 y subió la cobertura 94,82 → 96,11 % (las ramas de token de `dependencies.py` y todo `email.py` pasan a tener
tests). **Todo lo rojo tiene dueño: A4 y BE-32.** No abre columna: `B-TESTS` sigue abierto (BE-32 y la medición final, sábado §3).
**Al cierre del 7 nov, `develop` = `08c3a3d` (PR #85, BE-32; medido sobre `a7991a4`, mismo código que el merge):** **548 tests · 96,11 % (`TOTAL 943 23 138 19`, idéntico) · ruff 8 (los 8 I001 de `app/`, A4) · mypy 9 (5 de `app/` + `tests/test_user_service.py:105,203,280,298`, todos `str | None` de A4) · `Contracts: 4 kept, 0 broken.`** Medido por el auditor de la fase I. **Desde BE-32 mypy mide `tests/`** (`pyproject.toml` `files` con `"tests"`, 53 fuentes frente a 35): la cifra de mypy no es comparable con las anteriores sin esa aclaración; la suite propia pasó de 7 errores a 0 y el 9 es íntegramente el conjunto de A4. 547 → 548: tres copias HTTP fuera, cuatro tests nuevos. No abre columna: `B-TESTS` sigue abierto (A4, medición en `develop`, `--soft`).

**Al cierre del 9 nov, `develop` = `f6a4201` (PR #87, AF-12 y AF-13; medido sobre `5cbdec1`, mismo código que el merge):** **549 tests · 96,11 % (`TOTAL 943 23 138 19`,
idéntico) · ruff 8 · mypy 9 (conjunto de A4) · `Contracts: 4 kept, 0 broken.`** Medido por el auditor de la fase B con la
compuerta completa **imprimiendo RESUMEN**: desde AF-12 import-linter corre por su entry point (sin `lint-imports.exe`) y desde
AF-13 un paso que no arranca sale `FALLA (<tipo>)` en vez de abortar la compuerta. 548 → 546 (siete tests de AF-05
sustituidos por cinco) → 549 (tres de AF-13). La línea base del día se midió paso a paso porque la compuerta abortaba en
la máquina de David (`docs/deuda/AF-12/verificacion.md`). No abre columna: `B-TESTS` sigue abierto (A4, CI duro).

**Al cierre del 10 nov, `develop` = `2dfb564` (PR #88, A4 y AF-16; medido sobre `c122cb1`, mismo código que el merge):** **579 tests · 96,29 % (`TOTAL 968 22 138 19`) ·
ruff 0 (`All checks passed!`) · mypy 0 (`Success: no issues found in 55 source files`) · `Contracts: 4 kept, 0 broken.` ·
`Compuerta superada.`, exit 0, sin `--soft`.** Medido por el auditor de la fase I. **Es la primera compuerta en verde completa
desde la línea base del 24 oct.** 549 → 579: 3 tests de firma JWT, 23 de configuración (`tests/test_config.py`) y 4 de los
consumidores (uno por fase D, E, F y G). La suite pasa sin `.env` ni variables del CI (copia exportada, `579 passed`). 0
`os.getenv` y 0 `load_dotenv` en `app/` y `alembic/`. El CI del PR (Linux, Python 3.14.10) dio las mismas cifras con los seis pasos en verde y `Compuerta superada.` sin tolerar
nada, ya sin bloque `env:`. No abre columna: la abre el CI duro al medir `develop`.

**Columna del 11 nov (CI duro, cierre de `B-TESTS`):** medida por David sobre `develop` = `c957941` con el venv por ruta, sin
`--soft`: `Compuerta superada.`, exit 0; 60 archivos con formato; `All checks passed!`; `Success: no issues found in 55 source
files`; `Contracts: 4 kept, 0 broken.`; `579 passed`; `TOTAL 968 22 138 19 96.29%`. El CI de PR #89 (Linux, Python 3.14.10) dio
las mismas cifras ejecutando `python scripts/check.py` sin `--soft` y sin grupo de variables: desde `4956346` un paso en rojo
bloquea el PR, y ADR-0005 queda superado. Frente a la línea base del 24 oct: ruff 531 → 0, mypy 44 → 0, contratos 3 → 4,
tests 116 → 579, cobertura 89 % → 96,29 %.
**Al cierre del 11 nov, `develop` = `a0578ae` (PR #91, BE-39; antes PR #92, BE-46):** **622 tests · 96,47 % · ruff 0 · mypy 0 (56
archivos) · `Contracts: 4 kept, 0 broken.` · `Compuerta superada.`** Medido por el auditor de la fase E de BE-39 sobre `fee04bc`
(mismos `app/` y `tests/` que el merge; `develop` añade `constraints.txt`, sin código); el CI de PR #91, ya con las
dependencias fijadas, dio `622 passed` y 96,47 % (revisado por David). 579 → 622: 45 casos de
`tests/test_route_guards.py` menos los 2 de `tests/test_audit.py` que sustituyen. La cobertura sube porque tres casos de 422
ejercitan el handler de validación de `app/main.py`; por lo mismo la compuerta muestra 8 warnings en vez de 5, todos la
constante deprecada de S5. **Desde PR #92 el CI y la imagen instalan con `-c constraints.txt`** (ADR-0014): el CI de ese PR
instaló 76 distribuciones, ninguna con versión distinta de la del venv de desarrollo.
**Al cierre del 12 nov, `develop` = `86b0617` (PR #95, BE-42; antes PR #94, BE-40):** **638 tests · 96,82 % · ruff 0 · mypy 0 (56
archivos) · `Contracts: 4 kept, 0 broken.` · `Compuerta superada.`** Medido por el auditor de la fase C de BE-42 sobre `8c38f47`
(mismos `app/` y `tests/` que el merge). 622 → 618 con BE-40: salen los 8 tests de las dos reglas de solo rol retiradas de la
política y entran 4 netos (delegación y filtros de auditoría, caso "admin → 403" de la ruta de superadmin). 618 → 638 con
BE-42: 17 casos de token de verificación como bearer, 2 en `tests/test_token_failure_paths.py` y 1 del `scope` impuesto.
El check de CI de PR #94 salió en verde en GitHub sobre `a17ab55` (build #20261112.3); su log, con las cifras exactas, no se
pudo abrir ese día (Azure DevOps sin responder). El de PR #95 también salió en verde (visto por David en GitHub).
**13 nov, sin cambio de código (`develop` = `4f10660`, solo documentos sobre `86b0617`):** leído el log de Azure DevOps del CI de
PR #94 (captura de David): `618 passed, 8 warnings`, `TOTAL 961 19 136 16 96.81%`, Linux, Python 3.14.10, seis pasos en verde,
`Compuerta superada.`: los mismos tests y la misma cobertura que la compuerta final de BE-40 en local. El aviso del build
(`0 errors / 1 warnings`) sigue sin leerse. La línea base de BE-34 (`docs/deuda/BE-34/verificacion.md`) repite la medición del 12 nov.

**14 nov, tras BE-34 (PR #97, `develop` = `e6aabff`; medida en la rama por el auditor de la fase H, sin cambio de código después):** 691 tests · 97,63 % (1034 sentencias) ·
ruff 0 (68 archivos) · mypy 0 (63 archivos) · 4 kept, medida por el auditor de la fase H de BE-34. De 638 a 691: 1 de BE-47, 11 de la clase de
credenciales, 17 del conteo y el núcleo del bootstrap, 8 del comando, 17 de BE-51 y un caso borrado (`mixed_case_domain`); la fase H no cambia la cuenta.
Treinta mutantes muertos y uno vivo declarado (MHT2). La migración `b51f3c9e2a64` se ejecutó en un PostgreSQL 15 local: se detuvo con una fila en
mayúsculas y se aplicó sin ella; tras el merge, el CD de `develop` la aplicó en su base de Azure (log del paso de migraciones, captura de David). El log del CI de
PR #97 no se leyó `(bitácora 2026-11-14)`.

**16 nov, tras BE-35 y BE-36 (PR #99 y PR #100, `develop` = `6b168e1`; medida por `/deuda-verificar BE-58` sobre ese commit):** 726 tests · 97,65 %
(1039 sentencias) · ruff 0 (68 archivos) · mypy 0 (63 archivos) · 4 kept. De 691 a 726: 16 de BE-35 (17 casos nuevos y uno sustituido), 18 de la fase
B de BE-36 y 1 de su fase C. Mutantes: en BE-35, ocho muertos y uno vivo declarado (M6, que es BE-37); en BE-36, seis muertos y uno equivalente
declarado (N3). El CI de los dos PR pasó en verde (palabra de David; los logs no se leyeron). En la rama `item/be-58`, sin mezclar, solo ha entrado
documentación (ADR-0019): la cifra no cambia; la meta de su fase B, medida por el planificador en una copia, es 731 tests `(bitácora 2026-11-16)`.

**17 nov, tras BE-58 (PR #101, `develop` = `c3b5069`; medida en la rama por el auditor de la fase B sobre `04b75fa`, mismos `app/` y `tests/` que el merge):** 731 tests · 97,65 %
(1039 sentencias) · ruff 0 (68 archivos) · mypy 0 (63 archivos) · 4 kept. De 726 a 731: cinco casos HTTP de BE-58; los dos unitarios de BE-35 que se invierten no cambian la
cuenta. Mutantes: 13 muertos y 4 vivos declarados (ASD, ASU y M5, equivalentes; M6, que es BE-37), medidos por el ejecutor; el auditor reprodujo el RED y no los repitió uno a
uno. El CI del PR (Linux, Python 3.14.10; log de Azure DevOps, captura de David) dio las mismas cifras, `731 passed` y 97,65 %, con los seis pasos en verde `(bitácora 2026-11-17)`.

**17 nov, tras BE-37 (PR #102, `develop` = `290a942`; medida en la rama por el auditor de la fase C sobre `d368a5d`, mismos `app/` y `tests/` que el merge):** 757 tests · 98,49 %
(1046 sentencias) · ruff 0 (70 archivos) · mypy 0 (65 archivos) · 4 kept. De 731 a 757: 15 casos de `UserUpdate` y 11 de `ServiceUpdate`; el test del correo que se invierte no cambia la
cuenta. La cobertura sube de 97,65 % porque salen dos ramas muertas de los schemas y los tests nuevos ejercitan el handler del 422. Mutantes: 15 muertos y 2 vivos declarados
(`MA-after`, equivalente; M6, ya inalcanzable por HTTP), repetidos por los auditores. Los avisos de la suite pasan de 8 a 25 `(backlog S5)`. El CI del PR (Linux, Python 3.14.10; ejecución
#20261117.2 de Azure DevOps, captura de David) dio las mismas cifras, `757 passed, 25 warnings` y 98,49 %, con los seis pasos en verde `(bitácora 2026-11-17)`.

**4 dic, tras BE-19 (PR #111, `develop` = `a14a0ec`; medida por el CI del PR en Linux, CPython 3.14.10, captura de David):** 912 tests · 98,78 % (1154 sentencias) · 30 avisos · los seis pasos de la compuerta en verde, `Compuerta superada.`; ruff 0 (79 archivos) y mypy 0 (74 archivos) según el auditor de la fase G sobre `4b6caba`; 4 kept. De 866 a 912: 4 casos en la fase B, 3 en C, 4 en E, 16 en F y 19 en G. Mutantes: muertos salvo MC2, vivo y declarado (un texto en español), repetidos por los auditores en copias `(docs/deuda/BE-19/)`. `(bitácora 2026-12-04)`.

**28 nov, tras BE-65 (PR #106; medida por el CI del PR en Linux, CPython 3.14.10, ejecución #20261128.1 de Azure DevOps, captura de David):** 866 tests · 98,74 % (1114 sentencias) · 29 avisos · los seis pasos de la compuerta en verde, `Compuerta superada.`; ruff 0 (75 archivos) y mypy 0 (70 archivos) según el auditor de la fase C sobre `e0df33c`; 4 kept. De 845 a 866: 11 casos en la fase B y 10 en C. Mutantes: 24, 20 muertos y 4 vivos declarados (dos de texto, dos equivalentes), medidos en copias `(docs/deuda/BE-65/)`. La sesión Mentor midió las mismas cifras en una copia de `12c91ea` en Linux `(bitácora 2026-11-28)`.

**27 nov, tras BE-64 (PR #105, `develop` = `0911898`; medida por el CI del PR en Linux, CPython 3.14.10, captura de David):** 845 tests · 98,73 % (1098 sentencias) · 29 avisos · los seis pasos de la compuerta en verde, `Compuerta superada.`; ruff 0 (75 archivos) y mypy 0 (70 archivos) según el auditor de la fase E sobre `05dc105`; 4 kept. De 806 a 845: 2 casos en la fase B, 2 en C, 15 en D y 20 en E. Mutantes: 33, todos muertos, medidos en copias `(docs/deuda/BE-64/)`. Lo que la suite no mide, la comparación de la hora del último envío en PostgreSQL, lo probó David a mano `(bitácora 2026-11-27)`.

**19 nov, tras BE-50 (PR #104, `develop` = `b6a80ba`; medida por el CI del PR en Linux, CPython 3.14.10, captura de David):** 806 tests · 98,70 % (1071 sentencias) · los seis pasos de la compuerta en verde, `Compuerta superada.`; ruff 0 (72 archivos) y mypy 0 (67 archivos) según el auditor de la fase C sobre `86b30f2`; 4 kept. De 797 a 806: 2 casos en la fase B y 7 en C. Mutantes: diez, todos muertos, medidos en copias `(docs/deuda/BE-50/)`.

**19 nov, tras BE-38 (PR #103, `develop` = `c478e38`; medida en la rama por el auditor de la fase G sobre `04a5a71`, mismos `app/` y `tests/` que el merge):** 797 tests · 98,69 %
(1066 sentencias) · ruff 0 (71 archivos) · mypy 0 (66 archivos) · 4 kept. De 757 a 797: 2 casos en la fase A, 10 en B, 4 en C, 16 en D, 7 en E y 1 en F. Mutantes: todos
muertos salvo M2, vivo declarado desde la fase E (equivalente en lo alcanzable con el precio a dos decimales; aceptado en E0), repetidos por los auditores en copias. Avisos de la suite: 25, sin cambio.
El CI del PR no lo vio la sesión Mentor `(bitácora 2026-11-19)`.

\* B008 son los 41 `Depends(...)` en argumentos por defecto: patrón oficial de FastAPI; se configuró como
excepción y desaparece al migrar a `Annotated` (D6/S3). Evidencia por fase del 27 oct: `(ADR-0006)`.

---

## 7. Protocolo real de pruebas de usabilidad

- **Cuándo (criterio, no fecha), en dos pasos:** **pre-aviso** al gerente cuando el backend de reservas y pagos esté
  en `staging` contra `FakeAdapter` (`B-PAGOS m4`), proponiendo una **ventana de una semana**, no un día (reprogramar
  una fecha concreta cuesta credibilidad); **confirmación** del día dentro de la ventana cuando el flujo de reserva
  funcione de punta a punta en `staging` desde el cliente, con Wompi en sandbox si `B-WOMPI` está mezclado o con
  `FakeAdapter` si no (declarándolo como limitación en resultados: se mide todo el flujo menos la pantalla de Wompi).
  Tope: **15 de diciembre**, para que las correcciones y el capítulo de resultados quepan. Alerta: con la secuencia de
  §3 el flujo completo en el cliente (`B-FE-RESERVAS m8`, 31,5 m de secuencia desde el 9 nov) cae a unas dos semanas y
  media del tope; un deslizamiento de una
  semana deja la usabilidad en el tope sin días de corrección (mitigación en §8). La sesión es real: el gerente es un miembro real de ASOPRADO
  y el usuario administrador real.
- **Participantes:** gerente (usuario administrador, videollamada con pantalla compartida) + 4–5 personas con perfil
  turista (muestra por conveniencia, **declarada como tal** en el documento). Remoto es un método reconocido.
- **Tareas por rol:** turista: registrarse, explorar un paquete, reservar, pagar (sandbox o falso), verificar su
  reserva en "mis reservas". Admin: iniciar sesión, crear/editar un paquete, ver reservas, ver métricas.
- **Instrumentos:** consentimiento informado (1 página), guion de tareas, tiempo y errores por tarea, cuestionario
  **SUS** (10 preguntas, estándar), 3 preguntas abiertas.
- **Evidencia:** capturas, tabla de resultados, SUS por participante, hallazgos → correcciones en `B-QA` → se documenta
  "qué se corrigió a partir de las pruebas".

---

## 8. Riesgos y mitigación

| Riesgo | Mitigación |
|---|---|
| **Déficit en cualquier régimen: remedios en orden** | Primero el comodín del domingo, si está disponible, decidido al cierre del último día trabajado `(CONTEXT §2)`. Solo si no alcanza o no hay domingo, recorte en este orden; cada escalón es una decisión por ítem escrita en el backlog el día que se toma, y **sale, no se traslada**: (1) `B-WOMPI`: `BE-27 → B-FUTURO`; la usabilidad se declara con `FakeAdapter` (§7). (2) Lo de `B-HIGIENE` aparcado en `B-QA` → `B-FUTURO`. (3) Pulido que nadie prometió y nadie mide: skeletons (FE-11), señal del kanban (FE-05), refresco y pull-to-refresh, `B-ORDEN` y BE-28; en Prado, antes de eso, `B-FE-BASE` al mínimo (tokens, 401, componentes básicos). (4) Correcciones de `B-QA` que no afecten al SUS ni a la caja negra. (5) Historial completo del turista (filtros, pasadas/próximas, detalle extendido) → `B-FUTURO`; el listado mínimo de mis reservas se queda: §1-D3 y la tarea de usabilidad de §7 lo requieren. **No se recortan:** métricas de admin en su versión mínima (`CONTEXT §3` las compromete; piso: BE-18), listado mínimo de mis reservas, `B-TESIS`, `B-DOCS-TEC`, la sesión de usabilidad. La lista existe para que la decisión no se tome cansado ni en Prado |
| **El documento no cabe después del corte de código** (medido el 9 nov al fechar con la capacidad nueva): tras el 18 dic quedan 25 m de calendario (24, 25, 31 dic y 1 ene fuera) para 30 m de `B-DOCS-TEC` + `B-TESIS`, mientras que antes del corte sobran 9 m. El total del plan cierra; el tramo del documento no | Dos salidas, ambas dentro de las reglas del hito (§3: "se mueve solo hacia antes"): (a) `B-DOCS-TEC m1`–`m4` (UML, MER, OpenAPI: se generan desde código que ya existe) empiezan antes del corte, en las esperas de `B-QA` (ventana del pre-aviso, sesiones con testers); (b) el corte se declara el día que `B-QA m21` cierre y el 18 dic queda como tope. Inclinación de David (9 nov): (b), y además (a) si hace falta. Lo que **no** se hace: abrir el corte a features nuevos después de declararlo; la puerta para lo que pida gerencia es antes del corte, por §1-D3, y después solo las correcciones que el hito ya admite. Se formaliza al fechar la semana del 7 dic |
| Mudanza a Prado (hoy no prevista, `(CONTEXT §2)`): señal de internet caída hasta dos días sin aviso, cortes de luz de horas | Si ocurre: acordeón de §3 (secuencia fija, fechas por semana) y regla de red (push, PR y despliegues en medias jornadas con señal); si en la primera semana allí se pierden más de dos `m`, mitigación de entorno (trabajar desde un sitio con señal estable); si aun así el colchón queda negativo, orden de sacrificio de la primera fila |
| Sin push no hay CI (solo con la mudanza) | La compuerta local `(AGENTS §6)` es la única hasta la siguiente media jornada con señal; ningún PR se abre sin haberla pasado localmente |
| La usabilidad llega al tope de §7 sin días de corrección (pago, listado y despliegue desde el cliente caen a dos semanas y media del tope, §7) | Pre-aviso en dos pasos (§7) desacopla la semana de aviso del frontend; si al PR a `staging` de `B-PAGOS` el backend no está, `B-FE-BASE` se reduce al mínimo para defender la ventana; historial completo y pulido ceden antes que la usabilidad |
| Reprogramar la usabilidad cuesta credibilidad | Al gerente se le propone una ventana de una semana, no un día; se confirma el día dentro de la ventana cuando el criterio de §7 se cumple entero |
| `WompiAdapter` consume más de lo previsto o no hay red | `FakeAdapter` deja el flujo completo y testeable por el mismo camino (webhook incluido); `B-WOMPI` es solo adaptador, PR aparte, primero en el orden de sacrificio |
| Frontend se desborda (área débil) | Sistema de diseño primero, belleza después; métricas admin en su versión mínima; pulido y historial completo ceden antes |
| El documento se queda sin tiempo | Corte de código nuevo fijo (hito de §3), movible solo hacia antes; tres semanas reservadas; `B-TESIS` y `B-DOCS-TEC` fuera del orden de sacrificio; sueño no negociable |
| María Paula no responde o no tiene avances | Reunión esta semana (hito de §3); el plan solo asume su aporte en formato, manual de usuario y plantillas; si no aparece, el manual se recorta a lo mínimo |
| Usabilidad tarde o sin gerente | Aviso con ventana; tope en §7; si el gerente no puede, se hace con los testers turista y se declara la ausencia del perfil admin |
| Tiempo en meta-trabajo del flujo y de los documentos (del 26 al 31 oct) | El flujo y los documentos solo cambian si un bloque se bloquea por su culpa; `B-CHECK-DOCS` tiene alcance fijo; el fechado semanal son cinco minutos |
| Perfeccionismo en deuda | Regla a-b-c de §1-D3; lo demás es deuda conocida documentada |
| Línea base desactualizada entre ítems | Un solo ítem en curso; hash de la verificación comparado por el ejecutor. Con la compuerta en verde y el CI estricto, una línea base vieja ya no puede esconder deuda nueva: el criterio es absoluto `(ADR-0005)` |
| El CI toleraba ruff y mypy en rojo (`--soft`, `B-CI`): un PR que añadiera deuda nueva pasaba en verde | **Riesgo cerrado al cerrar `B-TESTS`:** `--soft` salió del YAML y el CI ejecuta la compuerta estricta (§6); el trinquete del auditor `(ADR-0005)` dejó de hacer falta. Riesgo que lo sustituye, también cerrado: el CI instalaba versiones distintas de las de desarrollo `(ADR-0014)` |
