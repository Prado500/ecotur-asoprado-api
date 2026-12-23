# Verificación — BE-74: términos y condiciones, que el turista los vea y quede guardado que los aceptó

**Veredicto:** confirmada
**Fuente del ítem:** docs/backlog.md (fila BE-74, `:132`). No remite a un tag del informe de auditoría: no aplica.
**Fecha:** 2026-12-23

## Qué describe el ítem
No existe nada de los términos y condiciones: ni pantalla que los muestre ni campo o tabla que guarde la aceptación. El
registro guarda solo `data_consent`, la autorización de datos personales de la Ley 1581, que es otra cosa. Es requisito
previo de BE-71 y BE-72 (las cancelaciones con devolución). Decidido por David: se aceptan al crear la cuenta, antes de
pagar (30 nov, 16:17); las cuentas que ya existen se dejan como están (30 nov, 19:29); el texto lo define ASOPRADO.

## Evidencia en el código
Lo que no existe (búsqueda en `app/`, `tests/` y `alembic/`, patrones abajo):
- Ninguna columna: `users` tiene 14 (`app/models/user.py:40-61`) y la única de consentimiento es `data_consent`.
- Ninguna tabla: los metadatos tienen siete (`audit_logs`, `payment_attempts`, `reservations`,
  `service_availability_windows`, `service_images`, `tourist_services`, `users`).
- Ninguna de las 17 migraciones los nombra, y ninguna ruta de `/openapi.json` sirve un texto o una versión de términos.
- Ningún commit de `app/`, `tests/` o `alembic/` los tuvo antes (`git log --all -G`, con cuatro nombres probables).

Lo que hay, y con qué se confunde:
- `app/models/user.py:50` — `data_consent: Mapped[bool] = mapped_column(default=False)`: un booleano, sin fecha ni versión.
- `app/schemas/user.py:94` — `data_consent: bool = Field(..., description="Aceptación de la Ley 1581 de protección de datos")`.
- `app/schemas/user.py:117-127` — `check_consent`: `false` es 422 ("Debe aceptar la política de tratamiento de datos…").
- `app/main.py:52` — `"data_consent": "aceptación de términos"`: el handler de 422 llama "términos" al consentimiento de
  datos. Es la única aparición de "términos" en el código, y nombra otra cosa.
- `app/services/user_service.py:99-110` — `register_tourist` arma la cuenta; `:107` copia `data_consent`; nada de términos.
- `app/services/user_service.py:116-121` — la fila `CREATE` del registro va sin `changes`: la auditoría no dice qué aceptó
  el turista, tampoco `data_consent`.
- `app/schemas/user.py:27-28`, `:85` — `UserCreate` no prohíbe campos de más: un cliente que hoy envíe
  `terms_accepted: false` pasa la validación y el dato se descarta sin aviso (comprobado construyendo el DTO).

## Ficheros afectados (mapa completo)
Código, seguros (el registro y dónde se guarda):
- `app/models/user.py:50-61` — si la aceptación es una columna de `users`; si es una tabla, modelo nuevo exportado en
  `app/models/__init__.py`.
- `alembic/versions/` — migración nueva; cuelga de `b91e4a7c2d68`, la cabeza actual.
- `app/schemas/user.py:85-127` — `UserCreate`, el cuerpo de `POST /usuarios/registro`.
- `app/services/user_service.py:74-126` — `register_tourist`.
- `app/main.py:45-68` — `field_dict`: el nombre del campo nuevo en el 422, y la etiqueta de `:52`.

Código, según lo que se decida:
- `app/schemas/user.py:130-132` — `UserCreateByAdmin` **hereda** de `UserCreate`: un campo obligatorio nuevo le llega.
- `app/services/user_service.py:482-492` — `create_administrative_account`.
- `app/cli/bootstrap_superadmin.py:83-92` — construye `UserCreateByAdmin` campo a campo: con un obligatorio heredado,
  `main` devuelve 1 y el primer superadmin no se puede crear (`:93-95`).
- `app/services/superadmin_bootstrap.py:53-63` — tercera construcción de `User` en `app/`.
- `app/api/routers/user.py:67-102` — el handler del registro no cambia si el dato viaja en el DTO; una ruta que sirva el
  texto o la versión vigente sería nueva, y pública (`tests/test_route_guards.py:100`, `:119`).
- `app/schemas/user.py:149-166` — `UserResponse` no muestra `data_consent`; solo cambia si alguien tiene que ver la aceptación.
- `app/core/config.py`, `.env.example`, `conftest.py` de la raíz — solo si la versión vigente es configuración (ADR-0013).

Tests:
- `tests/test_models_schema.py:72-87` — esquema congelado de `users`: falla con cualquier columna nueva hasta añadirla.
- Cuerpos de registro que darían 422 con un campo obligatorio: `tests/test_auth.py:19-27`, `tests/test_email_case.py:42-49`,
  `tests/test_user_response.py:32-40`, `tests/test_user_service.py:40-51`, `tests/test_verification_resend.py:145-153`.
- `tests/test_unit_of_work.py:77-87` — afirma la lista exacta de errores de `UserCreate` (`[("cedula",)]`): cambiaría.
- Solo si el campo llega a `UserCreateByAdmin`: `tests/test_auth.py:618-628`, `tests/test_user_service.py:54-67`,
  `tests/test_user_access_policy.py:1070-1079`, `tests/test_superadmin_bootstrap.py:25-37`, `tests/test_email_case.py:157`
  y `:171-173`, `tests/test_config.py:508-522` (lista exacta de errores) y `tests/test_bootstrap_superadmin_command.py`.
- `tests/conftest.py:239-259` (`make_user`), `tests/test_migration_payment_attempts.py:83` y
  `tests/test_migration_payment_reference.py:85` — construyen `User` sin el dato: fallan si la columna es NOT NULL sin
  valor por defecto en el modelo.
- Precedente de test de migración sobre `users`: `tests/test_migration_verification_sent_at.py`.

Documentos: `README.md:246-258` y `README.es.md:243-255` — el cuerpo de ejemplo del registro.

## Rincones no mencionados por la fuente
1. **Hay cuentas de turista que no pasan por el registro.** `POST /usuarios/admin` acepta `role: "tourist"` con
   `is_active: true` (`app/schemas/user.py:130-132`; comprobado construyendo el DTO), y un superadmin puede pasar un admin a
   turista con `PATCH /usuarios/{cedula}` (`app/services/user_access_policy.py:97-103`). El guard de reservar mira solo el
   rol (`app/api/dependencies.py:291`): esas cuentas reservan y pagan sin que nadie haya aceptado nada. Con
   `data_consent` ya pasa algo parecido: lo envía el superadmin en nombre de otro.
2. **Las cuentas que ya existen siguen reservando y pagando.** Ni `create_reservation`
   (`app/services/reservation_service.py:96-194`) ni `start_payment` (`app/services/payment_service.py:115-181`) miran
   consentimiento alguno. BE-71 y BE-72 encontrarán cuentas sin aceptación; David decidió dejarlas, son de prueba.
3. **`data_consent` se escribe y nadie lo lee:** ningún servicio, consulta ni DTO de salida lo usa. Tampoco tiene fecha
   propia; la más cercana es `created_at`, que admite nulo (`app/models/user.py:52-54`).
4. **Ningún test rechaza un registro sin consentimiento.** `app/schemas/user.py:126` sale sin cubrir en la línea base y
   no hay ningún `data_consent` falso en los cuerpos de `tests/`. Copiar ese patrón copia el hueco.
5. **Registro y auditoría son dos `commit()`** (`app/repositories/user_repository.py:76-80`; `log_transaction`; backlog
   A3). Una columna de `users` se guarda en el mismo INSERT que la cuenta; una tabla aparte escrita después de
   `create_user` podría faltar con la cuenta ya creada.

## Patrones de detección (copiables)
Desde la raíz, en Git Bash. Entre paréntesis, lo que dan hoy.
```bash
# 1. Rastro de términos en el código (1 línea: app/main.py:52, que nombra a data_consent)
grep -rniE "terms_|_terms|tos_|t.{1,3}rminos|privacy|policy_version" app alembic/versions tests --include=*.py
# 2. Todo lo que toca data_consent (24 líneas; 8 en app/)
grep -rn "data_consent" app alembic/versions tests --include=*.py
# 3. Construcciones de User (6: 3 en app/, 3 en tests/)
grep -rnE "\bUser\($" app tests --include=*.py
# 4. Tests con un cuerpo de alta que un campo obligatorio rompería (9 archivos)
grep -rlE '"data_consent": True|data_consent=True' tests --include=*.py
# 5. Tests que rechazan el consentimiento en falso (0 líneas)
grep -rnE 'data_consent(": |=)False' tests --include=*.py
# 6. Llamadas de los tests al registro (11 líneas; 2 son del inventario de rutas)
grep -rn '"/usuarios/registro"' tests --include=*.py
```
En el patrón 1, `t.{1,3}rminos` y no `t[eé]rminos`: en este Git Bash la clase con tilde no encuentra la línea.

## Línea base (`scripts/check.py` con el Python del venv por ruta, AGENTS §6)
- Base develop: `1609492` (refrescada con `git fetch origin`; `git merge-base HEAD origin/develop` coincide). La rama
  `item/be-74` lleva encima un commit que solo toca `docs/`.
- Comando: `./venv/Scripts/python.exe scripts/check.py` → código de salida 0. La compuerta pasa antes de tocar nada.

```text
=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```
- pytest: `1548 passed, 61 warnings in 62.70s (0:01:02)`; 0 failed.
- Cobertura total: 99.29% (`TOTAL 1957 10 300 6 99.29%`). `app\schemas\user.py`: 94.12%, faltan 112 y 126.
- ruff: `121 files already formatted`; `All checks passed!`.
- mypy: `Success: no issues found in 116 source files`.
- import-linter: `Contracts: 4 kept, 0 broken.` (las cuatro, KEPT).

## Sin comprobar
- El cliente: está en otro repositorio y no se leyó. Que no exista la pantalla ni la casilla lo dice el backlog.
- PostgreSQL y los datos de cada entorno: cuántas cuentas hay y cuáles aceptaron `data_consent`.
- Los dos caminos del rincón 1 se leyeron en el código y en el DTO; no se ejecutaron por HTTP.
- Si la ley pide guardar fecha, versión o texto de lo aceptado: es la comprobación legal de ASOPRADO.

## Conclusión para el planificador
El plan debe hacer que `POST /usuarios/registro` exija la aceptación de los términos y la guarde aparte de
`data_consent`, con migración, tests de rechazo (falso, ausente, `null`) y los dos README. Antes, David decide: qué se
guarda (sí/no, fecha, versión) mientras el texto de ASOPRADO no existe; si el backend sirve el texto o la versión, o solo
el cliente; y qué pasa con las cuentas de turista que crea un superadmin (rincón 1).
No debe tocar: el significado de `data_consent`, las cuentas que ya existen (la migración no inventa aceptaciones), ni
las reservas, los pagos y las cancelaciones, que son de BE-71 y BE-72. La etiqueta de `app/main.py:52` sí es de aquí:
con dos aceptaciones en el mismo formulario, "aceptación de términos" señalaría la equivocada.
Riesgos: (1) un campo obligatorio rompe el contrato del registro: el cliente desplegado recibiría 422 hasta que lo
envíe, así que el commit lleva `!` (ADR-0025) y se coordina con la sesión del cliente; (2) `UserCreateByAdmin` hereda de
`UserCreate`: puesto ahí sin más, el campo llega a `POST /usuarios/admin` y rompe el comando `bootstrap_superadmin`;
(3) una columna NOT NULL necesita un valor para las filas que ya existen, y ese valor no puede decir que aceptaron.

## Adenda — decisiones de David antes de planear (23 dic 2026, de las 09:08 a las 09:25; escrita el 23 dic; sesión Mentor)

Resuelve lo que la conclusión deja abierto. Donde la "Conclusión para el planificador" y esta adenda difieran, rige la
adenda. El planificador toma como dadas las líneas que dicen "Decidido"; donde dice "propón", espera una propuesta
razonada, con tu recomendación y sin alternativas medidas, y la elección la aprueba David en el plan; lo demás (fases,
tests, commits) es suyo. Regla del verificador: no reescribir, añadir. **Veredicto aceptado: confirmada. Línea base
aceptada:** `1609492`, más el commit `728b839` de la rama, que solo toca `docs/`, con la compuerta completa en verde
(1548 passed · 99,29 % · ruff 0 en 121 · mypy 0 en 116 · 4 kept).

**Tu prompt no lee `docs/backlog.md` ni las bitácoras.** Por eso la sección A transcribe lo que David ya había
decidido en la fila BE-74 y en las filas que la citan (`docs/backlog.md:129`, `:130`, `:132` y `:143`). La sección B
son sus decisiones del 23 dic. El texto literal de cada mensaje suyo está en `docs/bitacora/2026-12-23.md`.

Contraste de la sesión Mentor contra el código de `728b839` (solo lectura; no repitió la compuerta, los seis `grep`
ni las líneas que la verificación cita de `tests/`, salvo las dichas): coinciden `app/main.py:45-68` y `:52`;
`app/schemas/user.py:27-28`, `:85-94`, `:117-127` y `:130-132`; `app/models/user.py:40-61`;
`app/cli/bootstrap_superadmin.py:83-95`; `app/api/dependencies.py:291`; `app/services/user_service.py:99-121`;
`app/api/routers/user.py:67-102`; y `tests/test_route_guards.py:98-113` (`PUBLIC_ROUTES`). **Un matiz:**
`app/services/user_access_policy.py:97-103` muestra que solo un superadmin cambia roles, no que pueda pasar un admin
a turista; la verificación declara que ese camino no se ejecutó, y B3 no depende de él.

**Calibre de este ítem, según el mapa de archivos de la verificación: mediano,** por una migración, una ruta pública
nueva con su DTO, el texto de los términos, el cuerpo del registro y nueve archivos de tests cuyos cuerpos de alta
cambian; sin dinero y sin concurrencia. Su riesgo es de contrato: el registro deja de aceptar lo que hoy envía el
cliente. **Medición: ligera,** la de por defecto (regla de David del 17 dic); la sesión Mentor se lo dijo antes de
sus decisiones y él no pidió otra. Si al planear crees que el ítem, o una fase, merece medición completa, dilo arriba
del resumen, con la razón; no la hagas por tu cuenta.

### A. Decidido antes de esta adenda (transcrito de las filas del backlog)

- **A1. Qué contiene** (fila BE-74; David, 30 nov, 17:59): que el turista vea los términos y condiciones y quede
  guardado que los aceptó. Es requisito previo de BE-71 y de BE-72: las reglas de cancelación y de devolución valen
  porque el turista las aceptó.
- **A2. Cuándo se aceptan** (David, 30 nov, 16:17): al crear la cuenta, antes de pagar.
- **A3. No es `data_consent`,** que es la autorización de datos personales de la Ley 1581. Su significado y su
  validación no cambian.
- **A4. El texto de los términos lo define ASOPRADO,** con su comprobación legal. Hoy no existe.
- **A5. Las cuentas que ya existen se dejan como están** (David, 30 nov, 19:29): son de prueba; si algo lo bloquea,
  se decide entonces.
- **A6. Las reglas que David ya decidió y que los términos tendrán que decir** (filas BE-72, BE-71 y BE-85; la
  comprobación legal queda a cargo de ASOPRADO, y el artículo 47 de la Ley 1480 de 2011, el retracto, lo tiene que
  revisar un abogado o la SIC):
  - el turista cancela su reserva sin pagar: sin dinero y sin penalización;
  - el turista cancela su reserva pagada: se le devuelve el 80 % si cancela hasta 36 horas antes, contadas hacia
    atrás desde las 23:59 del día anterior al de la reserva (para una reserva del 3 de un mes, el límite cae el 1 a
    las 11:59), y nada si cancela después; el 80 % vuelve por la pasarela;
  - ASOPRADO cancela una reserva pagada: devuelve el 100 % por la pasarela y avisa al turista por correo; un admin
    lo solicita y un superadmin lo aprueba;
  - borrar la cuenta con una reserva pagada se trata como una cancelación del turista.
  **Ninguna de esas cancelaciones existe todavía en la aplicación:** son BE-72, BE-71 y BE-85.
- **A7. El cliente** (fila BE-74; David, 23 dic, 08:26): la pantalla que muestra los términos y la casilla del
  registro no existen. Las lleva otra sesión Mentor, en el repositorio del cliente, que este ítem no toca; este ítem
  dice qué le pide (C11).

### B. Decidido por David el 23 dic (09:25)

- **B1. Se guarda fecha y versión:** de cada aceptación, cuándo se aceptó y qué versión del texto. Su mensaje: "se
  guarda fecha y version". La razón, dicha por la sesión Mentor y aceptada por él: el ítem existe para poder probar
  qué aceptó cada turista, también después de que el texto cambie; y quien se registre ahora acepta un borrador, que
  tiene que distinguirse del texto que dé ASOPRADO.
- **B2. El backend sirve la versión y el texto:** una ruta pública devuelve el texto vigente y su versión; el cliente
  lo muestra y, al registrar, envía la versión que mostró. Su mensaje: "el backend sirve version y texto". La razón,
  igual: el cliente es web y Android, y una aplicación sin actualizar mostraría un texto viejo mientras el backend
  guarda la versión nueva; servido por el backend, los dos leen lo mismo y cambiar el texto es un despliegue.
- **B3. Las cuentas de turista que no pasan por el registro: se deja declarado** (rincón 1). `POST /usuarios/admin`,
  el cambio de rol y el comando `bootstrap_superadmin` no cambian: esas cuentas quedan sin aceptación, y qué se hace
  con ellas lo deciden BE-71 y BE-72. **Consecuencia para este plan:** la aceptación no llega a `UserCreateByAdmin`
  ni a `create_administrative_account`, y el bloque "Solo si el campo llega a `UserCreateByAdmin`" del mapa de tests
  no se toca, salvo para comprobar que sigue en verde.
- **B4. Obligatorio desde este ítem:** un registro sin la aceptación se rechaza. Rompe el contrato de
  `POST /usuarios/registro`: su commit lleva `!` (ADR-0025). **Aceptado por David:** desde que este código llegue a
  `develop`, el cliente desplegado ahí no registra cuentas hasta que envíe el campo. `staging` y `main` no son de
  este ítem.

### C. Propón (propuesta razonada, sin alternativas medidas; la elección la aprueba David en el plan)

Nada de esta sección es decisión de David: donde la sesión Mentor lee o sugiere algo, es suyo.

- **C1. Dónde se guarda** (B1): dos columnas en `users` o una tabla aparte, y sus nombres. Lectura de la sesión
  Mentor: dos columnas en `users`, por el rincón 5 (se guardan en el mismo `INSERT` que la cuenta) y con el
  precedente de `email_verified_at` (una fecha vacía significa "no ocurrió"). **Tres consecuencias que la sesión lee
  de A5, B1 y B3, para que David las confirme en el plan:** las filas que ya existen y las que no pasan por el
  registro quedan vacías, porque la migración no inventa aceptaciones; la fecha la pone el servidor y no el cliente;
  y una fila no tiene la fecha sin la versión ni la versión sin la fecha (di si lo garantiza la base, con un `CHECK`:
  AGENTS §3, última viñeta). La migración cuelga de `b91e4a7c2d68` y no toca ninguna fila; hay un test que congela
  las columnas de `users` y un precedente de test de migración sobre esa tabla (mapa de la verificación).
- **C2. Dónde viven el texto y la versión vigente** (B2): en qué archivo del repositorio, cómo se nombra una versión
  (tiene que caber en su columna) y qué impide que el texto cambie sin que cambie la versión, o al revés. Lectura de
  la sesión Mentor: no es configuración de entorno, porque los tres entornos tienen que servir lo mismo; propón, y si
  eliges un campo de `Settings`, di por qué (ADR-0013).
- **C3. El borrador.** El texto de ASOPRADO no existe (A4) y la ruta tiene que servir algo. Propón un borrador en
  español, que se lea como borrador en su versión y en su primer párrafo, que diga solo lo de A6 y no añada ninguna
  regla ni ninguna frase legal que nadie decidió. Di cómo nombra unas cancelaciones que la aplicación todavía no hace
  (A6), sin prometer lo que no existe. **Es texto que lee el usuario final:** va literal en un Anexo, y David lo lee
  entero antes de aprobar. Cambiarlo por el de ASOPRADO, con su versión nueva, es un residual.
- **C4. La ruta pública** (B2): su dirección, con las de las rutas existentes, que van en español; su DTO de salida;
  su sitio en `PUBLIC_ROUTES` y en `_ANONYMOUS_ON_PUBLIC_ROUTE` (ADR-0012, punto 4); y quién arma la respuesta
  (ADR-0024).
- **C5. El cuerpo del registro** (B2, B4): qué campo o campos lleva (solo la versión que el cliente mostró, o una
  casilla y la versión) y sus nombres. Ausente, `null` o falso: 422. **Una versión que no es la vigente se rechaza**
  (lectura de la sesión Mentor de B2: si se guardara, la fila diría que aceptó un texto que ya no es el que la
  aplicación sirve); propón su código con ADR-0029 y su excepción de dominio, registrada en `_DOMAIN_ERROR_STATUS`.
  Ningún caso acaba en 500. Di cómo evitas que el campo llegue a `UserCreateByAdmin`, que hereda de `UserCreate`
  (B3), y qué haces con que `UserCreate` descarte sin aviso los campos de más (evidencia de la verificación).
- **C6. La etiqueta de `app/main.py:52`,** que hoy llama "aceptación de términos" a `data_consent`, y la del campo
  nuevo: con las dos aceptaciones en el mismo formulario, el 422 tiene que señalar la correcta.
- **C7. Quién ve la aceptación.** Si `UserResponse` la muestra o no. Lectura de la sesión Mentor: no; nadie la
  necesita en una respuesta hasta la consulta de un admin, que es otro ítem (ver "Fuera de este ítem").
- **C8. La auditoría.** La fila `CREATE` del registro va hoy sin `changes` (evidencia de la verificación). Di si
  este ítem la cambia o si las dos columnas son el registro de la aceptación, con ADR-0021.
- **C9. El ADR.** Lectura de la sesión Mentor: ADR nuevo, el 0037, porque el ítem rompe un contrato, añade una ruta
  pública y decide dónde viven los términos. Lo escribe una fase, y David lo acepta al aprobar el plan.
- **C10. Los tests.** El registro: sin el campo, con `null`, en falso si lleva casilla, con una versión que no es la
  vigente y con la vigente, que guarda la fecha y la versión. La ruta pública. `POST /usuarios/admin` y
  `bootstrap_superadmin`, que siguen en verde sin el campo (B3). La migración, con filas ya existentes. Y los nueve
  archivos con un cuerpo de alta: di si pasan a un cuerpo común en `tests/conftest.py` (AGENTS §5) o se editan uno a
  uno, y cómo los repartes en fases de cinco archivos como mucho. **Rincón 4** (ningún test rechaza `data_consent`
  en falso, y `app/schemas/user.py:126` sale sin cubrir): propón si su test entra aquí, por ser el mismo DTO, o va
  al backlog.
- **C11. Lo que este ítem le pide al cliente** (A7): un bloque corto y completo, que David pueda pasar tal cual a la
  otra sesión: la ruta nueva y lo que responde; el cuerpo del registro, antes y después; y cada código de rechazo
  con su causa.
- **C12. Los README y `AGENTS.md`.** Los dos README: el cuerpo de ejemplo del registro y la ruta nueva.
  `AGENTS.md` §3 lo propones como residual: David lo lee y lo commitea después de la última auditoría.
- **C13. Los pasos de David contra su PostgreSQL local,** en una ronda corta: la migración sobre su base, que tiene
  cuentas; un registro con la versión vigente, uno sin el campo y uno con otra versión; y la fila guardada. En la
  sintaxis de `cmd`, con el resultado esperado al lado de cada comando.

### D. Avisos para planear y ejecutar

- **Medición ligera:** sin mutantes, sin alternativas medidas y sin la tabla del estado final contra la línea base.
  Sí: los Anexos, extraídos de `plan.md`, aplicados en orden con `git apply` sobre una copia `git archive` del
  `HEAD`, nunca sobre el árbol; y la compuerta completa del estado final en esa copia, una sola vez, con
  `./venv/Scripts/python.exe` por ruta. Declara qué mediste y qué no.
- **La cobertura no baja de 99,29 % y los tests no bajan** (regla de David del 15 dic). Si quitas o reescribes un
  caso, dilo arriba del resumen. `tests/test_unit_of_work.py:77-87` afirma la lista exacta de errores de
  `UserCreate`: cambiará, y el plan dice cómo.
- **El contrato se rompe una sola vez** (B4): el commit que vuelve obligatorio el campo lleva `!`, y el plan dice
  cuál es. El texto del PR dice qué deja de funcionar en `develop` y hasta cuándo.
- **La hora de la aceptación** se guarda como las demás de `users`: `DateTime(timezone=True)`.
- `.env` no se lee (AGENTS §2).

### Fuera de este ítem

- Qué se hace con una cuenta de turista sin aceptación (las que ya existen y las de B3) cuando cancele o se le
  cancele: BE-71 y BE-72. Residual: una nota en esas dos filas.
- **Volver a pedir la aceptación cuando cambie la versión.** Nadie lo ha decidido. Con B1, cada cuenta dice qué
  versión aceptó; qué pasa con quien aceptó una versión anterior es un residual, con fila propia si David la quiere.
- Mostrar la aceptación a un admin o a un superadmin: la consulta completa de una reserva, BE-77.
- El texto definitivo de ASOPRADO y su comprobación legal.
- El cliente (A7), `data_consent` (A3), las reservas, los pagos y las cancelaciones.

## Segunda adenda — decisiones de David sobre las propuestas del plan (23 dic 2026, 10:04 y 10:09; escrita el 23 dic; sesión Mentor)

David decidió sobre las propuestas C1 a C13 del plan entregado a las 09:53 (siete fases, 22 archivos; base `7a251ef`),
que la sesión Mentor leyó y le llevó. **Esta adenda rige sobre la primera y sobre ese plan donde difieran.** El plan
se rehace con ella: **cambia solo lo que esta adenda nombra;** lo demás (las fases, su orden, sus archivos, sus
commits, los Anexos que no toca) se queda como está. El texto literal de sus mensajes está en
`docs/bitacora/2026-12-23.md`.

Contraste de la sesión Mentor sobre el plan de las 09:53 (de lectura: el cuerpo del plan, el ADR-0037 del Anexo A y
el código de `app/` de las fases C y F, enteros): los siete Anexos, extraídos y aplicados en orden con `git apply`
sobre una copia `git archive` de `7a251ef`, entran sin error, y tocan 22 archivos distintos. No repitió la compuerta
ni leyó línea por línea los parches de `tests/` ni la migración.

### E. Aprobado como lo propone el plan

- **E1. C1, dos columnas en `users`,** con sus tres consecuencias, confirmadas por David (10:04: "de acuerdo"): las
  cuentas que ya existen y las que no pasan por el registro quedan vacías; la fecha la pone el servidor; y la base
  impide, con el `CHECK`, la una sin la otra. Lo que añade sobre la fecha, en F2.
- **E2. C2, el texto y la versión en `app/core/terms.py`** (10:04: "va el archivo para el mvp"). Dicho por la sesión
  y aceptado por él: cambiar el texto es un commit y un despliegue, y ASOPRADO no lo edita por su cuenta; una tabla
  editable sería otro ítem.
- **E3. C5, un solo campo, `accepted_terms_version`** (10:04: "un campo"); la casilla existe en la pantalla del
  cliente y no viaja. **Y 409 para la versión que no es la vigente** (10:04: "409").
- **E4. C4, C6, C7, C9, C10, C12 y C13,** como las propone el plan: la sesión se las listó una a una con "va con la
  recomendación del plan, salvo que digas otra cosa", y David no dijo otra cosa de ninguna. C3, C8 y C11 cambian: F.

### F. Lo que cambia

- **F1. El texto de los términos (C3).** David (10:04): "quita lo de BORRADOR, eso en la demo no debe aparecer, junto
  ocn lo del tramite interno"; y (10:09): "solo reglas, al cliente no le interesa leer si la app hoy puede o no hacer
  algo". Salen el primer párrafo, el segundo y la última frase de la regla 3. **El texto, literal: cuatro párrafos,
  con una línea en blanco entre ellos, y nada antes ni después:**

  ```text
  1. Si usted cancela una reserva que no ha pagado, no hay dinero que devolver ni penalización.

  2. Si usted cancela una reserva que ya pagó, se le devuelve el 80 % de lo que pagó si cancela hasta 36 horas antes, y nada si cancela después. Las 36 horas se cuentan hacia atrás desde las 23:59 del día anterior al de la reserva. Por ejemplo: para una reserva del día 3 de un mes, el límite es el día 1 a las 11:59. El 80 % se devuelve por la pasarela de pagos.

  3. Si ASOPRADO cancela una reserva que usted ya pagó, se le devuelve el 100 % de lo que pagó, por la pasarela de pagos, y se le avisa por correo electrónico.

  4. Si usted borra su cuenta y tiene una reserva pagada, se trata como una cancelación suya: se aplica la regla 2.
  ```

  David lo leyó así, entero, antes de decidir (10:09). **Consecuencias, dichas por la sesión Mentor y aceptadas por
  él:**
  - **La versión se sigue llamando `borrador-1`.** El texto ya no dice que es provisional: lo dicen el nombre de su
    versión, que va en la API y en la base y no en la pantalla, el ADR y el docstring del módulo. Así la base distingue
    a quien aceptó este texto de quien acepte el de ASOPRADO.
  - **Hasta que existan BE-72, BE-71 y BE-85, el texto describe cancelaciones que la aplicación todavía no hace.**
    Aceptado por David; pasa solo en `develop`. El ADR lo declara en "Consecuencias".
  - La huella de `tests/test_terms.py` es otra. El riesgo 4 del "Análisis del redactor" y la parte (b) del residual R3
    desaparecen: ya no hay un párrafo que una cancelación desplegada vuelva falso.
- **F2. La fecha, en hora de Bogotá (C1).** David (10:04): "la fecha y hora que sean utc -5 que es la hora de
  bogota"; y (10:09), sobre la opción que la sesión le nombró: "se guarda el instante y s euestra en bogota va".
  **El código del plan no cambia:** `terms_accepted_at` se escribe como hasta ahora, con el mismo `now` que
  `verification_sent_at`; una columna con zona guarda un instante. **Lo que se añade:** una regla en el ADR-0037: toda
  respuesta o consulta que muestre `terms_accepted_at` la muestra en hora de Colombia (UTC−5; `COLOMBIA_TZ`,
  `app/services/availability_rules.py:15`). En este ítem ninguna respuesta la muestra (C7); la primera será la de
  BE-77, que recibe una nota (residual). Y el paso 7 de David la consulta con `AT TIME ZONE 'America/Bogota'`, con su
  esperado en hora de Bogotá.
- **F3. La auditoría del registro (C8).** David (10:04): "nada de fila en el backlog, que ponga que se guardo
  \"terminos confirmados\" y ya"; y (10:09), sobre la lectura de la sesión: "exacto, asi tal cual". **La fila `CREATE`
  del registro de un turista pasa a decir que la cuenta aceptó los términos y qué versión, y no se le añade nada más:**
  no se completa con los demás campos del alta, y no hay fila nueva en el backlog. Lleva la versión aceptada en
  `changes` (`log_transaction` ya admite ese argumento), en la forma que usan las demás filas `CREATE` del
  repositorio: di cuál usaste. El punto 8 del ADR-0037 y su alternativa correspondiente cambian con ello. Las filas
  `CREATE` de las cuentas que crea un superadmin no cambian. `tests/test_user_service.py:128`, que hoy afirma esa fila
  sin `changes`, cambia: dilo arriba del resumen, con los demás tests que cambian. Si cabe, va en la fase F, que ya
  toca `app/services/user_service.py` y `tests/test_user_service.py`.
- **F4. El test de la huella y AGENTS §5.** `tests/test_terms.py` afirma sobre un texto en español, que AGENTS §5
  prohíbe, y lo hace a propósito: su fin es que el texto no cambie sin su versión. David (10:04): "adenda en el adr
  ya: si el plan no para, s epuede quedar \"en el aire\"". **Una frase lo dice en el punto 3 del ADR-0037 y otra en el
  docstring de ese test:** es una excepción deliberada a esa regla, y la única. El texto propuesto para `AGENTS.md`
  (R1) la nombra también.
- **F5. El bloque para el cliente (C11),** rehecho con el texto de F1, y con dos líneas más: la versión no se muestra
  al turista, solo `text`; y la casilla está en la pantalla (David, 10:04: "el rontend si mostrara la casilla").

### G. Avisos para rehacer el plan

- **La misma medición ligera:** los Anexos, extraídos del `plan.md` nuevo, aplicados en orden sobre una copia
  `git archive` del `HEAD`; y la compuerta completa del estado final, una vez. La huella nueva, calculada, no
  tecleada.
- **Arriba del resumen, una lista corta de lo que cambió respecto al plan de las 09:53,** con el Anexo y el archivo
  de cada cambio. La sesión Mentor contrasta el plan nuevo contra el anterior, que queda commiteado.
- Los pasos de David cambian donde citan el texto (el esperado del paso 5) y en el paso 7 (F2); añade, antes de
  arrancar `uvicorn`, la comprobación de que el puerto está libre (`netstat`).
- La cobertura no baja de 99,29 % y los tests no bajan.
