# Verificación — BE-97: el listado de usuarios no busca por nombre o correo ni filtra por rol

**Veredicto:** confirmada
**Fuente del ítem:** docs/backlog.md (fila BE-97, `:155`); criterio 1 de la HU-11 (`docs/ERS.md:276-277`). No remite a un tag
del informe de auditoría: no aplica.
**Fecha:** 2026-12-25

## Qué describe el ítem
El ERS pide listar los usuarios "con búsqueda por nombre o correo y filtro por rol". `GET /usuarios/` no recibe ningún
parámetro y devuelve siempre la lista completa. David decidió el 24 dic que la búsqueda y el filtro van en el backend.
Queda para la adenda si el listado pagina.

## Evidencia en el código
- `app/api/routers/user.py:274-277` — `listar_usuarios(usuario_actual: AdminDep, user_service=...)`: ningún parámetro de consulta.
- `app/services/user_service.py:311` — `get_all_registered_users(self, current_user)`: no recibe filtros. En `:326` pide todas
  las cuentas y en `:329` oculta los superadmins a un admin **en memoria**, con `can_see`.
- `app/repositories/user_repository.py:104-116` — `get_all_users(include_deleted)`: solo filtra `deleted_at`, ordena por
  `id` descendente, sin `limit`.
- Grep global de búsqueda de texto (`ilike`, `like`, `contains`, `icontains`, `unaccent`, `func.lower`) en `app/`, `tests/` y
  `alembic/`: **ninguna** en una consulta. El filtro no existe en otro sitio; sería la primera búsqueda parcial del backend.
- Lo demás del criterio ya se cumple: `UserResponse` (`app/schemas/user.py:178-186`) lleva nombre, correo, rol e `is_active`.

Comprobado por HTTP con un test desechable fuera del repositorio (SQLite y fixtures de la suite), con 5 cuentas no borradas:
- `?search=ana`, `?q=ana`, `?role=tourist`, `?role=superadmin`, `?role=nope`, `?limit=1` y `?limit=-5` → **200 las siete, con la
  misma lista completa** (4 cuentas para un admin, 5 para un superadmin). El cliente no recibe ningún aviso de que su filtro
  se ignoró.

## Ficheros afectados (mapa completo)
Código, seguros:
- `app/api/routers/user.py:274-290` — recibir los parámetros y pasarlos.
- `app/services/user_service.py:311-331` — recibirlos y combinarlos con la visibilidad por rol.
- `app/repositories/user_repository.py:104-116` — la condición de búsqueda y la de rol.
- `app/schemas/user.py` — el DTO de parámetros (forma de la consulta en el DTO, 422, como `ReservationFilters`,
  `app/schemas/reservation.py:151-180`).
- `app/main.py:46-71` — `field_dict` no tiene `role` ni ningún nombre de búsqueda: el 422 los mostraría en crudo.

Código, según se decida:
- `app/services/user_access_policy.py:139-151` — `can_see` compara un par de roles; para llevar la visibilidad al SQL hace falta
  que la política diga qué roles ve quien consulta.
- `app/schemas/reservation.py:92-103` — `PageQuery` (`limit` 20, de 1 a 100; `offset`) es reutilizable, pero vive en el módulo de reservas.
- `app/api/routers/user.py:293-309`, `app/services/user_service.py:394-420` — la papelera, si también busca y filtra.

Comparten la función, sin ser parte del ítem:
- `get_deleted_users` (`app/services/user_service.py:410`) llama a la misma `get_all_users`, con `include_deleted=True`. Son sus dos
  únicos llamadores.

Tests que ejercitan los dos listados (leídos; ninguno envía parámetros ni fija el orden de varias cuentas):
- `tests/test_auth.py:606-616` y `:619-633`; `tests/test_user_response.py:90-108` y `:111-124`; `tests/test_route_guards.py:41-42`.
- Con parámetros opcionales y sin paginar no debería caer ninguno (no medido: no hay implementación). Las rutas no cambian, así que
  `test_route_guards.py` no se toca.
- Ningún test llama directamente a `get_all_users`, `get_all_registered_users` ni `get_deleted_users`.

Documentos: ningún README nombra `GET /usuarios/`. No queda ninguna frase falsa; sería una línea nueva en cada uno.

No necesita cambio: `alembic/` y `app/models/user.py`. Las columnas existen; no hace falta migración.

## Rincones no mencionados por la fuente
1. **La visibilidad se aplica en Python, después de la consulta** (`user_service.py:329`). Sin paginar, funciona igual con filtros.
   Si se pagina en SQL y se deja ahí, un admin recibiría páginas incompletas: hay que llevarla a la consulta.
2. **Un admin que filtra por `superadmin`** no tiene comportamiento definido. Con la regla actual saldría una lista vacía.
3. **Un admin ve a los demás admins** (`can_see` solo oculta superadmins; lo fija `tests/test_auth.py:616`). La HU-11 habla de
   consultar "las cuentas de los usuarios sobre los que mi rol tiene privilegios" (`docs/ERS.md:270-272`), que para un admin son solo
   turistas (`:280-282`). Es una lectura posible del ERS, no un fallo probado; ni la fila ni el contraste del 24 dic la mencionan.
4. **Tildes.** Los nombres se guardan con ellas (`app/schemas/user.py:47`). Medido en SQLite: buscar `perez` no encuentra
   "Pérez", ni `pérez` encuentra "Perez". `ILIKE` tampoco quita tildes en PostgreSQL; `unaccent` es una extensión, y
   ADR-0016 (`:70`) ya descartó `citext` por exigir una en las tres bases.
5. **La suite no ve lo mismo que PostgreSQL.** Medido: en SQLite, `ilike` solo iguala mayúsculas ASCII (`ángela` no encuentra "Ángela",
   `PÉREZ` no encuentra "Pérez"). En PostgreSQL depende de la configuración regional de la base: no comprobado. La suite corre solo
   en SQLite `(backlog BE-31)`.
6. **Nombre completo.** `first_name` y `last_name` son dos columnas. Medido: comparar cada una por separado con `ana perez` no
   encuentra a "Ana Perez"; comparar la concatenación, sí.
7. **Comodines.** `_` y `%` son comodines de `LIKE`, y `_` es normal en un correo. Medido: `ana_p` sin escapar encuentra también
   `anaxp@…`; `icontains(..., autoescape=True)` lo resuelve y compila a `ILIKE ... ESCAPE` en PostgreSQL.
8. **`UserRole` está definido dos veces** (`app/schemas/user.py:10`, `app/models/user.py:11`; `(backlog D2)`). Medido en un modelo mínimo:
   filtrar la columna con el enum equivalente del schema funciona en ejecución. Mypy puede pedir el del modelo, que es el que
   usa `can_see`; `app/schemas/reservation.py:9` ya importa enums del modelo.
9. **`get_deleted_users` trae todas las cuentas y separa las borradas en memoria** (`user_service.py:410-413`): es `(backlog A8)`, fuera.
10. **Paginación, lo que hay escrito:** la HU-11 no la pide; "los listados deben paginarse en el Backend" (`docs/ERS.md:261`) es
    de la HU-10 (paquetes y reservas). Auditoría y reservas ya paginan con 20 por defecto y máximo 100.

## Patrones de detección (copiables)
```bash
# La deuda: la firma sin parámetros de consulta (hoy, solo usuario_actual y user_service)
grep -n -A3 "async def listar_usuarios(" app/api/routers/user.py
# Búsqueda parcial en una consulta (vacío hoy; al cerrar, solo en user_repository.py)
grep -rnE "ilike\(|icontains\(|\.like\(|\.contains\(" app --include=*.py
# Todos los que leen el listado, incluida la papelera
grep -rnE "get_all_users|get_all_registered_users|get_deleted_users" app tests --include=*.py
# La visibilidad por rol y dónde se aplica
grep -rn "can_see" app tests --include=*.py
# Tests de los dos listados
grep -rnE "\"/usuarios/(admin/eliminados)?[\"?]" tests --include=*.py
# Etiquetas en español del 422 (vacío hoy)
grep -nE '"(role|search|q)":' app/main.py
```

## Línea base (`scripts/check.py` con el Python del venv por ruta, AGENTS §6)
- Base develop: `767b47b` (`git fetch origin` sin error; `git merge-base HEAD origin/develop` es ese mismo commit)
- Comando: `./venv/Scripts/python.exe scripts/check.py` (salida redirigida a un archivo) → código de salida 0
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
- pytest: `1600 passed, 75 warnings in 74.44s (0:01:14)` (0 failed)
- Cobertura: `Required test coverage of 92.0% reached. Total coverage: 99.39%`
- ruff format: `125 files already formatted` · ruff check: `All checks passed!`
- mypy: `Success: no issues found in 120 source files`
- import-linter: `Contracts: 4 kept, 0 broken.` (los cuatro KEPT)
- Corrida antes de escribir este archivo, con el árbol limpio.

## Conclusión para el planificador
- **Resolver:** dos parámetros opcionales y combinables en `GET /usuarios/`: una búsqueda parcial, sin distinguir mayúsculas, por
  nombre o correo, y un rol. Van en un DTO de parámetros (un rol desconocido, 422), se resuelven en SQL en el repositorio, con
  los comodines escapados, y respetan la visibilidad por rol, que sigue siendo de la política (ADR-0012). Sin parámetros, la
  respuesta no cambia. Sin migración ni ruta nueva.
- **Decide David antes del plan:** (1) si pagina: con un `limit` por defecto, quien hoy lee la lista completa recibiría solo
  la primera página, un cambio de contrato; (2) si buscar sin tilde debe encontrar el nombre con tilde: `ILIKE` no basta;
  (3) si un admin debe seguir viendo a otros admins (rincón 3); (4) si la papelera recibe los mismos filtros (el ERS no lo pide).
- **Fijar en el plan:** nombre completo en una sola búsqueda (rincón 6), qué hace una búsqueda vacía o de solo espacios, y
  qué recibe un admin que filtra por `superadmin`.
- **No tocar:** `UserResponse`, los guards, las reglas de modificar, borrar y recuperar, A8 ni D2. `get_all_users` la comparte
  la papelera: sus resultados no pueden cambiar.
- **Riesgos:** mayúsculas con tilde se comportan distinto en SQLite y PostgreSQL, así que un test verde no lo prueba; si pagina, la
  visibilidad tiene que bajar al SQL en la misma fase. Es un ítem chico; con paginación o tildes crece.

---

## Adenda — decisiones de David y calibre del plan (25 dic 2026; escrita por la sesión Mentor a las 09:43)

Rige sobre la "Conclusión para el planificador" de arriba donde digan cosas distintas: **este ítem sí trae migración,
sí pagina y sí toca la papelera.** Lo anterior no se toca.

### A. Decidido antes de este ítem (se transcribe; no se propone)
1. La búsqueda y el filtro por rol van en el backend, y no en el cliente sobre la lista completa (David, 24 dic, 08:51;
   fila BE-97, `docs/backlog.md:155`).
2. El rol de quien entra lo decide el guard; qué cuentas ve, la política (ADR-0012). El repositorio no conoce la regla:
   recibe de la política los roles que quien consulta puede ver.

### B. Decidido por David el 25 dic (08:39, 08:49 y 09:41)
1. **El listado pagina.** Literal: "paginacion va, porque es lo coherente con la auditoria". `limit` y `offset`, 20 por
   defecto y de 1 a 100, los límites de `PageQuery` (`app/schemas/reservation.py:92-103`). La respuesta sigue siendo una
   lista de `UserResponse`, sin total. **Es un cambio de contrato:** quien hoy recibe la lista completa recibirá 20. El
   commit que lo introduce lleva `!` (AGENTS §9).
2. **La búsqueda es por fragmento y no distingue mayúsculas ni acentos.** Literal: "si busca a JOse, José o o jos, la
   buqueda le traiga las posibles coincidencias". Que la lista se estreche letra a letra es del cliente, que vuelve a
   pedir; el backend responde cada petición por separado.
3. **Con una columna de búsqueda, sin ninguna extensión de PostgreSQL.** Literal: "Columna de búsqueda va". Ni
   `unaccent`, ni `citext`, ni `pg_trgm`. La regla, en D.
4. **Todo en este ítem.** Literal: "Todo en BE-97 va".
5. **Un admin ve solo cuentas de turista.** Literal: "un admin no ve a los demas admins en el listado". Hoy ve turistas
   y admins (`tests/test_auth.py:606-616`). Un superadmin sigue viendo los tres roles.
6. **La papelera recibe lo mismo.** Literal: "si la papelera recibe el la misma busqueda filtro y paginas".
   `GET /usuarios/admin/eliminados` gana `search`, `role`, `limit` y `offset`, con las mismas reglas.
7. **Quien filtra por un rol que no ve recibe 200 y una lista vacía,** no un error (confirmado a las 08:49).
8. **La "ñ" se busca como "n":** `nunez` y `nuñez` encuentran a "Núñez" (confirmado a las 08:49).

### C. Consecuencias que la sesión Mentor lee de lo anterior (David las confirma al aprobar el plan)
1. De B5: **la cuenta del propio admin tampoco sale en su listado** (hoy sale: el conjunto esperado de
   `tests/test_auth.py:616` la incluye). Su perfil sigue en `GET /usuarios/mi-perfil`.
2. De B5 y B6: **la misma visibilidad rige en la papelera** (hoy las dos rutas usan `can_see`:
   `app/services/user_service.py:329` y `:417`): un admin ve solo turistas borrados.
3. De B1 y B6: **la visibilidad y el "está borrada" pasan a la consulta en las dos rutas.** Si se quedan en Python, las
   páginas salen incompletas. Con eso se salda `(backlog A8)` dentro de este ítem, sin plan propio (AGENTS §8); su fila
   la pone al día la sesión Mentor.
4. La columna de búsqueda no sale en ningún DTO ni en ninguna fila de auditoría, y las cuentas borradas la conservan:
   la papelera busca en ella.
5. Los parámetros se llaman `search` y `role`, además de `limit` y `offset`; van en un DTO de parámetros (un rol
   desconocido o una página fuera de rango, 422) y sus etiquetas en español entran en `field_dict`
   (`app/main.py:46-71`): "búsqueda" y "rol".
6. El orden no cambia en ninguna de las dos rutas: `id` descendente.

### D. La regla de la columna de búsqueda, por casos
Medida por la sesión Mentor en CPython 3.13, fuera del repositorio: `casefold`, descomposición `NFD`, quitar los
caracteres de categoría `Mn`, y dejar un solo espacio entre palabras. Los nombres son de quien planea; los casos, no.
- **Qué guarda:** el nombre, el apellido y el correo de la cuenta, en ese orden y separados por un espacio, pasados
  por la regla. La cuenta de "José", "Núñez Pérez", `jose.nunez@correo.com` guarda
  `jose nunez perez jose.nunez@correo.com`.
- **Cuándo coincide:** cuando lo buscado, pasado por la misma regla, es un fragmento de lo guardado.

  | Se busca | Encuentra a esa cuenta |
  |---|---|
  | `jos`, `JOse`, `José` | sí |
  | `nunez`, `nuñez`, `NÚÑEZ` | sí |
  | `jose nunez`, `  jose   nunez ` | sí (nombre completo; los espacios de sobra no cuentan) |
  | `ose.nu` | sí (fragmento del correo) |
  | `arep` | no |
  | vacío o solo espacios | no se busca: equivale a no enviar `search` |

- **Los comodines se buscan como letras:** `ana_p` encuentra `ana_p@correo.com` y no `anaxp@correo.com`; `%` no
  encuentra todo (rincón 7 de arriba).
- **La comparación es `LIKE` sobre dos textos ya normalizados, no `ILIKE`:** así SQLite y PostgreSQL responden lo
  mismo también con "Á" y "É" (rincón 5 de arriba).
- **La columna se calcula en un solo sitio, en el modelo.** Hoy tres sitios crean cuentas
  (`app/services/user_service.py:112` y `:498`, `app/services/superadmin_bootstrap.py:53`) y uno las edita
  (`:379-380`): ninguno debe nombrarla. El mecanismo lo propone el plan.
- **Migración:** añade la columna, rellena todas las cuentas, también las borradas, con la misma regla, y la deja
  obligatoria. Caben 352 caracteres (100, 100 y 150 de las tres columnas, más dos espacios), y el patrón de los nombres
  (`app/schemas/user.py:47`) no admite ninguna letra que la regla alargue. Sin índice.
- **Límite que se acepta:** un fragmento puede coincidir a caballo entre dos campos (`perez jose` encuentra esa cuenta,
  por el apellido y el comienzo del correo). No se cubren los errores de tecleo (`joes`).

### E. Calibre: medio (reglas de David del 17 y del 24 dic, `docs/sesiones/mentor.md` 2.4; avisado y aceptado a las 08:49)
Una migración con relleno, un cambio de contrato en dos rutas, un cambio de visibilidad y la primera búsqueda de texto
del backend. Sin dinero y sin concurrencia. Para el planificador:
- **Las fases justas,** de 5 archivos como mucho; se esperan cuatro o cinco (la columna con su migración; la política y
  las consultas; el listado; la papelera; los documentos). Sin parches dictados ni Anexos, sin mediciones en copia, sin
  mutantes y sin lista de propuestas: lo que David deba decidir va en una línea del "Resumen para aprobación".
- **`Parada de David: sí` en la fase de la migración,** y solo en ella: David corre la migración contra su PostgreSQL
  local, con cuentas ya guardadas, y mira la columna. Los pasos van escritos en el plan, para `cmd` de Windows, y
  empiezan con `echo %OS%`.
- **Tests RED primero,** por caso: los de la tabla de D, por HTTP; los comodines; `search` y `role` juntos; un rol
  desconocido, `limit` 0 y 101 y `offset` negativo, 422; sin parámetros, las 20 cuentas más nuevas; `limit` y
  `offset` recorren la lista sin repetir ni saltar; **la página de un admin sale completa** aunque entre los turistas
  haya admins y superadmins más nuevos (es el test que prueba que la visibilidad está en la consulta); un admin no ve
  admins, ni superadmins, ni su propia cuenta, y con `role=admin` o `role=superadmin` recibe 200 y lista vacía; un
  superadmin ve los tres roles; el listado nunca trae una cuenta borrada y la papelera solo trae borradas, con los
  mismos casos de búsqueda, rol, página y visibilidad; la columna queda bien en el registro, en el alta de un admin, en
  el comando del primer superadmin y en una edición que cambia el nombre o el correo, y la edición que no los cambia la
  deja igual; y el test de la migración, como los `tests/test_migration_*.py`.
- **La cobertura no baja** de la línea base (99,39 %).
- **Documentos:** un **ADR nuevo** (el siguiente número libre), con su texto **literal** en el plan para que David lo lea
  antes de aprobar: cómo se busca una cuenta (la columna y por qué no una extensión; el precedente es ADR-0016, que
  descartó `citext`), que los dos listados paginan, y que un admin ve solo turistas. Di en una línea si algún ADR
  aceptado afirma lo contrario de B5 y necesita addendum. Y la línea nueva de `README.md` y `README.es.md`.
- **Una sección corta "Lo que este ítem le pide al cliente":** los cuatro parámetros de las dos rutas; que sin `limit`
  llegan 20 cuentas y cómo pedir más; que un admin ya no recibe admins ni su propia cuenta; el 422; y que la búsqueda
  se pide de nuevo al escribir, tras una pausa corta. David la pasa a la sesión del cliente.
- **Residuales:** sin índice (con muchas cuentas la consulta lee la tabla entera); quien escriba por SQL, fuera del
  modelo, deja la columna sin poner al día; y el fragmento a caballo entre dos campos.

### Fuera de este ítem
Errores de tecleo y orden por parecido; un índice de trigramas; el total de cuentas en la respuesta; filtrar por estado;
lo que un admin ve en la auditoría (`(backlog BE-94)`); `(backlog D2)`; `(backlog BE-31)`.
