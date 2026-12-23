# GAPS — BE-74

## Auditoría Fase A — 2026-12-23
**Veredicto Fase A: PASS (0 bloqueantes, 1 opcionales).**

- [OPCIONAL] — Fase A — La rama lleva `83b1865` (`fix(claude)`, `.claude/settings.json`, 3 líneas), que no es de BE-74 ni de
  esta fase: es anterior a su commit y ninguna fase del plan nombra ese archivo. Irá en el PR del ítem, y los números 12 y 13
  de la "Verificación final" no lo muestran, porque no miran `.claude/`. Nada que corregir en la fase; el texto del PR debería
  nombrarlo — evidencia: `git diff --name-only 1609492 HEAD` y `git show --stat 83b1865`.

Evidencia de cada comprobación:

- Árbol: `git status --short` vacío antes de escribir este archivo; HEAD `e9c6fca` (registro) sobre `e56ddfb` (fase A), cuyo
  padre es `83b1865`. `plan.md` y `verificacion.md` no cambiaron desde la aprobación (`610343c`).
- `progress.json`: `Fase_A` `completed` con `commit` `e56ddfb`, que `git show --stat` confirma (1 archivo, 99+);
  `current_target` `Fase_B`; `last_handoff` presente; `edit_rules` y las otras seis fases, sin cambios. `handoff-A.md` existe.
- Contenido: el Anexo A, extraído de `plan.md` y aplicado con `git apply` sobre una copia de `83b1865` fuera del repositorio,
  da el blob `4dc9684`; con `<fecha>` por `23 dic 2026` (E1), da `37a1375`, el mismo de `e56ddfb`. No hay otra edición.
- Archivos: solo el de la fase; el registro toca solo `handoff-A.md` y `progress.json`.
- RED/GREEN: en `83b1865` no hay ningún `docs/adr/0037-*`; ahora existe, y `grep -c "<fecha>"` da 0. La fase no pide tests.
- Mensaje del commit: idéntico al del plan, con su `Co-Authored-By`. Sin `!`, como dice el plan.
- El ADR, contra el código y los ADR que cita: `COLOMBIA_TZ` está en `app/services/availability_rules.py:15`; la fila
  `{"role": …}`, en `app/services/user_service.py:501`; la etiqueta "aceptación de términos", en `app/main.py:52`; el 409 de
  `IntegrityError`, en `app/main.py:118`; `UserCreateByAdmin` hereda de `UserCreate` (`app/schemas/user.py:130`);
  `GET /auditoria/` es de administradores (`app/api/routers/audit.py:7`); ADR-0021, punto 6, y ADR-0029, punto 1, dicen lo
  que se les atribuye. Los nombres que fija (columnas, `CHECK`, 40 caracteres, migración, versión, ruta, excepción,
  `TouristRegistration`, `changes`) son los de los Anexos B, C, E y F. Esas piezas no existen todavía: las traen B a F.
- AGENTS §3 y §5: no aplican, la fase no toca ningún `.py`. `ruff` y `mypy` por archivo, igual.
- Compuerta re-ejecutada por el auditor (exit 0, mypy sin bloqueo, al primer intento): 1548 passed; cobertura 99.29%
  (`1957 10 300 6`); ruff format 121 archivos; ruff check 0; mypy 0 en 116; import-linter 4 kept, 0 broken; docs coherente.
  Todo igual a la línea base de `verificacion.md` y a lo que pegó el ejecutor.
- "Verificación final" del plan: no aplica, A no es la última fase.

## Auditoría Fase B — 2026-12-23
**Veredicto Fase B: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. El opcional de la fase A (`83b1865`, para el texto del PR) sigue igual.

Evidencia de cada comprobación:

- Árbol: `git status --short` vacío antes de escribir esta sección; HEAD `4234884` (registro) sobre `59b8526` (fase B), cuyo
  padre es `fdb6944`. `plan.md` y `verificacion.md` no cambiaron desde la aprobación (`610343c`).
- `progress.json`: `Fase_B` `completed` con `commit` `59b8526`, que `git show --stat` confirma (5 archivos, 195+ y 3-);
  `current_target` `Fase_C`; `last_handoff` presente; `edit_rules` y las otras seis fases, sin cambios. `handoff-B.md` existe.
- Contenido: el Anexo B, extraído de `plan.md` y aplicado a un índice temporal sobre `fdb6944`, da el mismo contenido que
  `59b8526`: `git diff --cached` entre los dos, vacío. No hay otra edición.
- Archivos: solo los cinco de la fase; el registro toca solo `handoff-B.md` y `progress.json`.
- Mensaje del commit: idéntico al del plan (`diff` vacío), con su `Co-Authored-By`. Sin `!`, como dice el plan.
- RED/GREEN, repetidos en copias `git archive` fuera del repositorio: con los tests de la fase sobre el código de `fdb6944`,
  `2 failed, 40 passed, 4 errors`; en `59b8526`, `46 passed`. El plan dice 39 en el RED porque no cuenta el único test de
  `tests/test_migration_chain.py`, que aquí también corrió.
- Los tests detectan lo que prometen (tres mutantes, en la copia): un `CHECK` que siempre se cumple en la migración,
  `2 failed`; una migración que rellena las filas, `3 failed`; el `CHECK` del modelo cambiado, `1 failed`.
- La migración: `alembic heads` da `b74c5e1d8a30 (head)`, y cuelga de `b91e4a7c2d68`. En SQLite, sobre el esquema de los
  modelos: `downgrade -1`, `upgrade head` y `check` (`No new upgrade operations detected`). El SQL para PostgreSQL (`--sql`)
  son dos `ADD COLUMN` sin `NOT NULL` y el `ADD CONSTRAINT`, sin ningún `UPDATE` de `users`; la bajada, el inverso.
- La invariante vive en la base (ADR-0002, ADR-0037): el `CHECK` está en la migración y en el modelo, con la misma condición.
- Fuera de alcance, respetado: en `app/`, las dos columnas solo aparecen en `app/models/user.py`; nadie las escribe (fase F).
- AGENTS §3 y §5: modelo en estilo 2.0 (nulabilidad por `Mapped[… | None]`, tipo SQL explícito); cuentas de `make_user`; sin
  mocks ni aserciones sobre texto en español. No hay excepciones, rutas ni variables de entorno nuevas.
- Por archivo (modelo y tres de `tests/`): `ruff check`, `ruff format --check` y `mypy`, sin errores. Nombrada por su ruta, la
  migración da 5 avisos de `ruff`; `alembic/versions` está en `extend-exclude`, y las 17 anteriores dan 5 o más cada una.
- Compuerta re-ejecutada por el auditor (exit 0, mypy sin bloqueo, al primer intento): 1552 passed (línea base 1548, +4);
  cobertura 99.29% (`1959 10 300 6`; línea base 99.29%); ruff format 122 archivos; ruff check 0; mypy 0 en 117;
  import-linter 4 kept, 0 broken; docs coherente. Igual a lo que pegó el ejecutor.
- **No comprobado:** la migración contra un PostgreSQL real; es el paso 3 de la ronda de David, tras la auditoría de la fase F.
- "Verificación final" del plan: no aplica, B no es la última fase.

## Auditoría Fase C — 2026-12-23
**Veredicto Fase C: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. El opcional de la fase A (`83b1865`, para el texto del PR) sigue igual.

Evidencia de cada comprobación:

- Árbol: `git status --short` vacío antes de escribir esta sección; HEAD `2c7a52a` (registro) sobre `8d87a29` (fase C), cuyo
  padre es `16cb8c5`. `plan.md` y `verificacion.md` no cambiaron desde la aprobación (`610343c`).
- `progress.json`: `Fase_C` `completed` con `commit` `8d87a29`, que `git show --stat` confirma (5 archivos, 130+ y 1-);
  `current_target` `Fase_D`; `last_handoff` presente; `edit_rules` y las otras seis fases, sin cambios. `handoff-C.md` existe.
- Contenido: el Anexo C, extraído de `plan.md` y aplicado a un índice temporal sobre `16cb8c5`, da el mismo contenido que
  `8d87a29`: `git diff --cached` entre los dos, vacío. No hay otra edición.
- Archivos: solo los cinco de la fase; el registro toca solo `handoff-C.md` y `progress.json`.
- Mensaje del commit: idéntico al del plan, con su `Co-Authored-By`. Sin `!`, como dice el plan.
- El texto: `CURRENT_TERMS.text`, comparado con el bloque de C3 extraído de `plan.md`, es igual carácter por carácter;
  versión `borrador-1`; SHA-256 `0b0044bf…74eb79`, la de `tests/test_terms.py` y la que nombra E1.
- RED/GREEN, repetidos en copias `git archive` fuera del repositorio: con los tests de la fase sobre el código de `16cb8c5`,
  `tests/test_terms.py` no se importa (`1 error`) y `tests/test_route_guards.py` da `2 failed, 86 passed`; en `8d87a29`, los
  dos juntos, `92 passed`. El plan solo nombra el error de importación; los dos fallos del inventario son la ruta que falta.
- Los tests detectan lo que prometen (cuatro mutantes, en la copia): el texto cambiado sin la versión, `1 failed`; la versión
  cambiada sin su huella, `1 failed`; la versión nueva con la huella del mismo texto, `1 failed`; la ruta movida al router
  que exige sesión, `2 failed`.
- ADR-0037, puntos 3 y 4, y C4: la ruta está en `public_router`, junto al registro; devuelve la constante bajo
  `response_model=TermsResponse`, sin servicio en medio; el test exige exactamente las dos claves.
- Fuera de alcance, respetado: el registro no cambia y nada en `app/` escribe `accepted_terms_version` (fase F).
- AGENTS §3 y §5: DTO de salida sin validadores ni herencia de uno de entrada; ruta en `PUBLIC_ROUTES` y en
  `_ANONYMOUS_ON_PUBLIC_ROUTE` (200); docstrings en inglés; sin mocks ni usuarios a mano. La huella afirma sobre un texto en
  español: es la excepción que declara ADR-0037, punto 3. No hay excepciones de dominio ni variables de entorno nuevas.
- Por archivo, sobre los cinco: `ruff check`, `ruff format --check` y `mypy`, sin errores.
- Compuerta re-ejecutada por el auditor (exit 0, mypy sin bloqueo, al primer intento y sin `--soft`): 1557 passed (línea
  base 1548; fase B 1552, +5); cobertura 99.29% (`1969 10 300 6`; línea base 99.29%); ruff format 125 archivos; ruff check 0;
  mypy 0 en 120; import-linter 4 kept, 0 broken; docs coherente. Igual a lo que pegó el ejecutor.
- **No comprobado:** la ruta contra un servidor real; es el paso 5 de la ronda de David, tras la auditoría de la fase F.
- "Verificación final" del plan: no aplica, C no es la última fase.

## Auditoría Fase D — 2026-12-23
**Veredicto Fase D: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. El opcional de la fase A (`83b1865`, para el texto del PR) sigue igual.

Evidencia de cada comprobación:

- Árbol: `git status --short` vacío antes de escribir esta sección; HEAD `6ddd15b` (registro) sobre `8ad53c6` (fase D), cuyo
  padre es `22532ed`. `plan.md` y `verificacion.md` no cambiaron desde la aprobación (`610343c`).
- `progress.json`: `Fase_D` `completed` con `commit` `8ad53c6`, que `git show --stat` confirma (4 archivos, 8+);
  `current_target` `Fase_E`; `last_handoff` presente; `edit_rules` y las otras seis fases, sin cambios. `handoff-D.md` existe.
- Contenido: el Anexo D, extraído de `plan.md`, es idéntico a `git diff 22532ed 8ad53c6` (`diff` vacío). No hay otra edición.
- Archivos: solo los cuatro de la fase, ninguno de `app/` ni de `alembic/`; el registro toca solo `handoff-D.md` y
  `progress.json`.
- Mensaje del commit: idéntico al del plan (`diff` vacío), con su `Co-Authored-By`. Sin `!`, como dice el plan.
- RED: no hay, como dice el plan. Los cuatro archivos juntos dan `85 passed` con la fase y también sin ella (copia de
  `22532ed`): la aplicación todavía descarta el campo.
- La preparación hace falta y alcanza (copias `git archive` fuera del repositorio): con lo que E y F cambian en `app/` y los
  cuatro archivos sin la fase D, `8 failed, 77 passed`; con la fase D, los Anexos E y F entran sin error y los cuatro
  archivos, `tests/test_unit_of_work.py` y `tests/test_user_service.py` dan `133 passed`, la cifra del plan para F.
- C10, respetado: una línea en cada uno de los cuatro cuerpos, sin cuerpo común en `tests/conftest.py` y sin casos nuevos.
  La versión sale de `CURRENT_TERMS`, no de un literal: cambiarla no rompe estos cuerpos.
- AGENTS §3 y §5: sin mocks, usuarios, aserciones, excepciones, rutas ni variables de entorno nuevas.
- Por archivo, sobre los cuatro: `ruff check`, `ruff format --check` y `mypy`, sin errores.
- Compuerta re-ejecutada por el auditor (exit 0, mypy sin bloqueo, al primer intento y sin `--soft`): 1557 passed (línea
  base 1548; fase C 1557, los que pide el plan); cobertura 99.29% (`1969 10 300 6`; línea base 99.29%); ruff format 125
  archivos; ruff check 0; mypy 0 en 120; import-linter 4 kept, 0 broken; docs coherente. Igual a lo que pegó el ejecutor.
- "Verificación final" del plan: no aplica, D no es la última fase.

## Auditoría Fase E — 2026-12-23
**Veredicto Fase E: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. El opcional de la fase A (`83b1865`, para el texto del PR) sigue igual.

Evidencia de cada comprobación:

- Árbol: `git status --short` vacío antes de escribir esta sección; HEAD `9725f2f` (registro) sobre `25e989a` (fase E), cuyo
  padre es `a14d6b1`. `plan.md` y `verificacion.md` no cambiaron desde la aprobación (`610343c`).
- `progress.json`: `Fase_E` `completed` con `commit` `25e989a`, que `git show --stat` confirma (3 archivos, 26+ y 1-);
  `current_target` `Fase_F`; `last_handoff` presente; `edit_rules` y las otras seis fases, sin cambios. `handoff-E.md` existe.
- Contenido: el Anexo E, extraído de `plan.md`, es idéntico a `git diff a14d6b1 25e989a` (`diff` vacío). No hay otra edición.
- Archivos: solo los tres de la fase; el registro toca solo `handoff-E.md` y `progress.json`.
- Mensaje del commit: idéntico al del plan (`diff` vacío), con su `Co-Authored-By`. Sin `!`, como dice el plan.
- RED/GREEN, repetidos en copias `git archive` fuera del repositorio: con el test de la fase sobre el código de `a14d6b1`,
  `ImportError` de `TermsVersionNotCurrentError` (`1 error`); en `25e989a`, con `tests/test_main.py`, `37 passed`. Son los del
  plan.
- El test detecta lo que promete (un mutante, en la copia): sin la línea de `_DOMAIN_ERROR_STATUS`, `1 failed, 36 passed`.
- C5 y ADR-0037, punto 6: la excepción es subclase de `DomainError` y está registrada con 409 en el mismo commit que la crea.
- C6: el handler del 422, ejecutado en la copia con los dos campos ausentes, dice "tratamiento de datos personales" y
  "términos y condiciones"; `raw_field` sigue siendo el nombre del campo. El número 2 de la "Verificación final" da 0 (era 1).
- Fuera de alcance, respetado: nadie lanza la excepción (`TermsVersionNotCurrentError` solo aparece en su clase y en
  `app/main.py`). El Anexo F entra sin error sobre este estado (`git apply --check`).
- AGENTS §3, §4 y §5: excepción con docstring en inglés y sin nada de HTTP en su código; caso nuevo en la tabla que ya existía,
  que afirma código y cuerpo; sin mocks, usuarios ni aserciones sobre texto en español. No hay rutas ni variables nuevas.
- Por archivo, sobre los tres: `ruff check`, `ruff format --check` y `mypy`, sin errores.
- Compuerta re-ejecutada por el auditor (exit 0, mypy sin bloqueo, al primer intento y sin `--soft`): 1558 passed (línea
  base 1548; fase D 1557, +1); cobertura 99.30% (`1972 10 300 6`; línea base 99.29%); ruff format 125 archivos; ruff check
  0; mypy 0 en 120; import-linter 4 kept, 0 broken; docs coherente. Igual a lo que pegó el ejecutor.
- "Verificación final" del plan: no aplica, E no es la última fase.

## Auditoría Fase F — 2026-12-23
**Veredicto Fase F: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. El opcional de la fase A (`83b1865`, para el texto del PR) sigue igual.

Evidencia de cada comprobación:

- Árbol: `git status --short` vacío antes de escribir esta sección; HEAD `d221585` (registro) sobre `6b4b001` (fase F), cuyo
  padre es `7662ee6`. `plan.md` y `verificacion.md` no cambiaron desde la aprobación (`610343c`).
- `progress.json`: `Fase_F` `completed` con `commit` `6b4b001`, que `git show --stat` confirma (5 archivos, 169+ y 10-);
  `current_target` `Fase_G`; `last_handoff` presente; `edit_rules` y las otras seis fases, sin cambios. `handoff-F.md` existe.
- Contenido: el Anexo F, extraído de `plan.md`, es idéntico a `git diff 7662ee6 6b4b001` (`diff` vacío). No hay otra edición.
- Archivos: solo los cinco de la fase; el registro toca solo `handoff-F.md` y `progress.json`.
- Mensaje del commit: idéntico al del plan (`diff` vacío), con su `!`, su `BREAKING CHANGE` y su `Co-Authored-By`.
- RED/GREEN, repetidos en copias `git archive` fuera del repositorio: con los dos tests de la fase sobre el código de
  `7662ee6`, `6 failed, 41 passed` en `tests/test_auth.py` e `ImportError` de `TouristRegistration` en
  `tests/test_user_service.py`; en `6b4b001`, con los otros archivos de registro y `tests/test_unit_of_work.py`,
  `133 passed`. Son los del plan. Los cinco archivos que pide sin tocar y en verde: `194 passed`, y ninguno está en el diff.
- Los tests detectan lo que prometen (ocho mutantes, en la copia, sobre `tests/test_auth.py` y `tests/test_user_service.py`;
  todos caen): sin comprobar la versión, 2 fallos; comprobarla después de leer la base, 1; sin guardar fecha ni versión, 2;
  con otra fecha, 1; sin `changes` en la fila `CREATE`, 1; sin `min_length`, 1; sin la regla de `data_consent`, 1; con el campo
  en `UserCreate`, 7.
- C5 y ADR-0037, puntos 5 y 6: un solo campo, en `TouristRegistration(UserCreate)`; `UserCreate` y `UserCreateByAdmin`, sin
  cambios; ausente, `null`, `false`, vacío o solo espacios, 422; otra versión, 409, antes de leer la base y sin cuenta, fila
  de auditoría ni correo. `TermsVersionNotCurrentError` está en `_DOMAIN_ERROR_STATUS` (`app/main.py:160`, fase E).
- C7 y ADR-0037, punto 8: `UserResponse` no cambia, y un test afirma que el 201 no lleva ninguno de los dos campos.
- C8: la fila `CREATE` del registro lleva `{"accepted_terms_version": …}` y nada más; `create_administrative_account` y
  `bootstrap_superadmin`, sin cambios. Fecha y versión van en el mismo `INSERT` que la cuenta, con la hora de
  `verification_sent_at` (C1, b).
- "Verificación final" del plan: no aplica entera, F no es la última fase. Los números que ya se pueden medir dan lo
  esperado: 1 → 79; 2 → 0; 3 → 9; 4 → 6; 5 → 0; 6 → 2; 7 → 6; 8 → 4; 13 → vacío; 14 → solo `6b4b001`. El 12 da 20: faltan los
  dos README, que son de G.
- AGENTS §3, §4 y §5: el servicio lanza una excepción de dominio y no importa nada de HTTP; el router solo cambia el tipo del
  cuerpo; código y docstrings en inglés; los tests usan las fábricas y los mocks que ya existían y afirman código, claves del
  JSON, estado de la base y llamadas, sin afirmar sobre texto en español. No hay rutas ni variables de entorno nuevas.
- Por archivo, sobre los cinco: `ruff check`, `ruff format --check` y `mypy`, sin errores.
- Compuerta re-ejecutada por el auditor (exit 0, mypy sin bloqueo, al primer intento y sin `--soft`): 1570 passed (línea
  base 1548; fase E 1558; los que pide el plan); cobertura 99.39% (`1978 9 302 5`; línea base 99.29%), con
  `app/schemas/user.py` en 97.14% (era 94.12%); ruff format 125 archivos; ruff check 0; mypy 0 en 120; import-linter 4 kept,
  0 broken; docs coherente. Igual a lo que pegó el ejecutor.
- Nada de esto se ha ejecutado contra PostgreSQL: es la ronda de David, que el plan pone después de esta auditoría y antes
  de G.

## Auditoría Fase G — 2026-12-23
**Veredicto Fase G: PASS (0 bloqueantes, 2 opcionales).**

- [OPCIONAL] — Fase G — El cuerpo de ejemplo de los dos README lleva la versión `"borrador-1"` escrita. Hoy da 201; cuando
  llegue el texto definitivo dará 409, y ningún test ni comando lo avisará. R2 nombra el texto, la versión y la huella, no los
  README. Es lo que dicta el Anexo G; destino: que la fila que nazca de R2 incluya los dos README — evidencia:
  `README.md:258`, `README.es.md:255`; `plan.md`, R2.
- [OPCIONAL] — Fase G — `README.es.md` dice, tras los dos rechazos, "En ningún caso se crea la cuenta", que suelto se lee como
  "nunca se crea"; el inglés ("No account is created in either case") no tiene esa lectura. Es el texto literal del Anexo G.
  Bastaría "En ninguno de los dos casos" — evidencia: `README.es.md:235`, `README.md:238`.

El opcional de la fase A (`83b1865`) queda atendido por E2 (`a4a48dc`): el "Texto para el PR" lo nombra y el comando 15 lo
muestra. Falta que ese párrafo llegue al PR.

Evidencia de cada comprobación:

- Árbol: `git status --short` vacío antes de escribir esta sección; HEAD `c542bec` (registro) sobre `56704d1` (fase G), cuyo
  padre es `a4a48dc`. Desde la aprobación (`610343c`), `plan.md` solo gana las 30 líneas de E2, sin quitar ninguna;
  `verificacion.md` no cambia.
- Precondición: la ronda de David está en `docs/bitacora/2026-12-23.md:436-477`, en `a4a48dc`, anterior a la fase: siete pasos
  como los espera el plan, sin detenerse. Es el registro de la sesión Mentor; el auditor no la repitió.
- `progress.json`: `Fase_G` `completed` con `commit` `56704d1`, que `git show --stat` confirma (2 archivos, 8+ y 4-);
  `current_target` `null`, porque no queda fase; `last_handoff` presente; `edit_rules` y las otras seis fases, sin cambios.
  `handoff-G.md` existe.
- Contenido: el Anexo G, extraído de `plan.md`, es idéntico a `git diff a4a48dc 56704d1` (`diff` vacío). C12, completo: la
  ruta, la regla del campo y el campo en el cuerpo de ejemplo, en los dos.
- Archivos: solo los dos de la fase; el registro toca solo `handoff-G.md` y `progress.json`. `AGENTS.md`, sin tocar (R1).
- Mensaje del commit: idéntico al del plan, con su `Co-Authored-By`. Sin `!`, como dice el plan.
- RED/GREEN: `grep -c "accepted_terms_version"` da 0 y 0 en `a4a48dc`, y 2 y 2 en `56704d1`. La fase no pide tests.
- Lo que dicen los README, contra la aplicación (copia `git archive` de `56704d1` fuera del repositorio, con un test temporal
  que extrae el cuerpo de ejemplo de cada uno): tal cual, 201 y una cuenta; sin el campo, 422 y ninguna; con `borrador-0`, 409
  y ninguna; `GET /usuarios/terminos`, 200 con `version` y `text`. `6 passed`.
- AGENTS §3 y §5: no aplican, la fase no toca ningún `.py`. `ruff` y `mypy` por archivo, igual.
- Compuerta re-ejecutada por el auditor (exit 0, mypy sin bloqueo, al primer intento y sin `--soft`): 1570 passed (línea
  base 1548; los que pide el plan); cobertura 99.39% (`1978 9 302 5`; línea base 99.29%); ruff format 125 archivos; ruff check
  0; mypy 0 en 120; import-linter 4 kept, 0 broken; docs coherente. Igual a lo que pegó el ejecutor.
- **"Verificación final" del plan, con el 15 de E2, ejecutada entera sobre `c542bec`:** 1 → 79; 2 → 0; 3 → 9; 4 → 6; 5 → 0;
  6 → 2; 7 → 6; 8 → 4; 9 → 2 y 2; 10 → `b74c5e1d8a30 (head)`; 11 → 0; 12 → 22; 13 → vacío; 14 →
  `feat(auth)!: require the accepted terms version to register`; 15 → `.claude/settings.json`. Todos, los esperados. En
  `app/schemas/user.py` solo falta la línea 112: la 126 está cubierta, como pide el plan.
- Fuera de `docs/deuda/` y `docs/bitacora/`, los únicos `.md` que describen el cuerpo del registro son los dos README y
  ADR-0037: ninguno queda con el cuerpo viejo.
- **No comprobado:** nada contra PostgreSQL por el auditor, ni el cliente, ni el envío real del correo.
