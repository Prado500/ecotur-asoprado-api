# Ficha de estudio — Versionado: qué significa el `!` de un commit, qué número sube y cuándo

> Misma regla que las demás fichas: español llano, hechos con cita, se escribe con la evidencia en la mano. Escrita el
> 28 nov 2026 (sesión Mentor), a petición de David, al pasar de `0.2.0` a `0.3.0`. No es de un ítem del backlog: es de
> un tema. **Fuentes leídas ese día, en resumen de una consulta y no la página entera:** Semantic Versioning 2.0.0
> (`https://semver.org/`) y Conventional Commits 1.0.0 (`https://www.conventionalcommits.org/en/v1.0.0/`). Lo que la
> ficha dice de ellas es paráfrasis, con el número del punto.

## El número: tres cifras, tres significados

Dato: `pyproject.toml:7`, `version = "0.3.0"`. Se lee `MAYOR.MENOR.PARCHE` (SemVer, punto 2).

| Cifra | Sube cuando… | Punto de SemVer |
|---|---|---|
| PARCHE (la tercera) | solo se corrigen errores, sin cambiar lo que el cliente ya usa | 6 |
| MENOR (la del medio) | se añade algo nuevo que no rompe a quien ya usaba la API; el parche vuelve a 0 | 7 |
| MAYOR (la primera) | se cambia algo de forma incompatible: quien usaba la API tiene que cambiar su código | 8 |

"La API" es lo que el proyecto declara como público (punto 1). Aquí: las rutas HTTP con sus códigos y cuerpos (lo
que publica `/openapi.json`) y el comando `python -m app.cli.bootstrap_superadmin`.

## El caso especial: mientras la primera cifra sea 0

SemVer, punto 4: la serie `0.y.z` es de desarrollo inicial; todo puede cambiar y la API no se considera estable. Su
FAQ dice cómo llevarla: empezar en `0.1.0` y subir la cifra del medio en cada publicación. Y dice cuándo toca
`1.0.0`: cuando el software ya se usa en producción o hay usuarios que dependen de una API estable.

Aplicado aquí: ningún entorno tiene usuarios reales (ADR-0023, palabra de David), así que el proyecto sigue en `0.y.z`
y un cambio incompatible no lo lleva a `1.0.0`: sube la cifra del medio.

## Qué significa el `!`

Dato: commit `717fc73` (12 nov), asunto `fix(auth)!: accept only access tokens as bearer`.

1. Antes de ese commit, un token de verificación de correo, puesto como `Bearer`, abría una ruta protegida.
2. Después, recibe 401.
3. Un cliente que (por error o a propósito) hiciera eso deja de funcionar: el contrato cambió de forma incompatible.
4. El `!`, pegado antes de los dos puntos, es la marca de eso: "este commit rompe algo que antes funcionaba"
   (Conventional Commits, punto 13). Puede ir en un commit de cualquier tipo: `fix!`, `feat!`, `refactor!`.

La otra forma de decir lo mismo es un pie `BREAKING CHANGE: <explicación>` al final del mensaje (puntos 11 y 12); con
el `!`, el pie es opcional.

Los cuatro commits con `!` entre `0.2.0` y `0.3.0` (`git log origin/staging..develop`):

| Commit | Asunto | Qué rompió |
|---|---|---|
| `349a329` | `feat(auth)!: guard POST /usuarios/admin with a superadmin dependency` | un admin con cuerpo inválido pasa de 422 a 403 |
| `717fc73` | `fix(auth)!: accept only access tokens as bearer` | un token de verificación ya no sirve de `Bearer` |
| `dc7195d` | `fix(audit)!: audit only changed user fields, as old and new values` | cambia la forma de `changes` en `GET /auditoria/` |
| `53ea731` | `fix(audit)!: audit only changed package fields, as old and new values` | lo mismo, para paquetes |

**Lo que esta lista no tiene:** otros cambios de contrato del mismo periodo cuyo commit no lleva `!` (por ejemplo, el
`null` que pasó de 409 a 422, ADR-0020, o la baja propia de un admin, de 200 a 403, ADR-0019). La marca depende de que
quien escribe el commit se acuerde: la lista de `!` es un piso, no el inventario completo. El inventario de esta
publicación se hizo leyendo los ADR, y está en el README.

## Por qué existe la convención

Conventional Commits da cinco razones (sección "Why Use Conventional Commits"). Las dos que importan aquí:

- **Decidir el número siguiente leyendo los asuntos**, sin releer cada diff: `fix` corresponde a PARCHE, `feat` a
  MENOR y cualquier commit con `!` o `BREAKING CHANGE` a MAYOR, sea del tipo que sea.
- **Avisar a quien consume la API** de qué clase de cambio trae cada commit.

Las otras tres: generar el registro de cambios, disparar procesos de publicación y dar un historial ordenado a quien
llega al proyecto.

## Cuándo sube el número: la pregunta de David

Pregunta (28 nov, 10:59): ¿no debería subir en cuanto se hace el cambio de contrato? ¿Tiene sentido que `develop`
diga `0.2.0` después de muchos cambios que pedían número nuevo?

Lo que dice SemVer, y lo que no:

- **Dice** (punto 3): una versión **publicada** no cambia de contenido; cualquier modificación sale como versión nueva.
- **No dice** en qué momento se cambia el número en el código: ni "en cada commit" ni "al publicar". Todos sus puntos
  hablan de publicaciones (*releases*).
- **Ofrece** una forma de nombrar lo que aún no es definitivo (punto 9): una prerrelease, un sufijo tras un guion
  (`0.4.0-dev`), que ordena **por debajo** de `0.4.0` y avisa de que es inestable.

Con eso hay dos maneras correctas de llevarlo, y una incorrecta:

| Manera | Qué muestra `develop` entre dos publicaciones | Coste |
|---|---|---|
| (a) El número se cambia **al publicar** | el número de la última publicación, aunque el código ya sea otro | lo que David notó: `/docs` de `develop` dice `0.2.0` y no lo es |
| (b) Tras publicar, `develop` pasa a la **prerrelease de la siguiente** (`0.4.0-dev`) | un número que dice "esto va camino de 0.4.0 y no es estable" | un commit más después de cada publicación, y decidir por adelantado si la siguiente es menor o mayor |
| Incorrecta: publicar contenido distinto con el mismo número | — | rompe el punto 3: el número deja de identificar un contenido |

La tercera es la que habría pasado hoy al promover `develop` a `staging` con `0.2.0`: por eso el número sube antes.

**Entonces, ¿"automático" o "puede esperar"?**

- **No puede esperar: anotar el cambio.** El `!` (o el `feat`, o el `fix`) se escribe en el commit que hace el
  cambio, en ese momento. Es lo único que después permite calcular el número sin reconstruir la historia.
- **Puede esperar: el número.** Se calcula al publicar, mirando lo acumulado desde la publicación anterior: si hay
  algún cambio incompatible, MAYOR (o MENOR mientras se esté en `0.y.z`); si no, pero hay algo nuevo, MENOR; si solo
  hay correcciones, PARCHE. Una publicación lleva un solo salto, el mayor de los que le tocan, no uno por commit.
- **Lo que no puede pasar nunca:** que dos contenidos distintos salgan publicados con el mismo número.

Conventional Commits añade una recomendación para la fase inicial (su FAQ): proceder como si el producto ya
estuviera publicado, porque alguien lo está usando y quiere saber qué se arregló y qué se rompió.

## Qué queda por decidir (David)

1. **Qué es "publicar" en este proyecto.** `develop` despliega cada mezcla; `staging` y `main` reciben promociones.
   Propuesta de la sesión Mentor: publicar = promover a `staging`.
2. **Manera (a) o (b)** para lo que muestra `develop` entre dos publicaciones.
3. Si la política se escribe en un ADR (AGENTS §7: es una decisión de proceso que un jurado puede preguntar).

## Qué preguntaría un jurado

- ¿Por qué `0.3.0` y no `1.0.0`, si hubo cambios incompatibles? (Punto 4 y FAQ de SemVer: desarrollo inicial, sin
  usuarios en producción.)
- ¿Cómo sabe qué cambió entre dos versiones? (Los asuntos de los commits y los ADR; el README lo resume.)
- ¿Qué garantiza que `0.3.0` en `staging` y en `main` sean el mismo programa? (La promoción entre ramas y las
  versiones fijadas de las dependencias, ADR-0014; el número solo lo nombra.)
- ¿Dónde vive el número? (En cuatro sitios: `pyproject.toml:7`, `app/main.py:26` y `:207`, y
  `tests/test_main.py:11`. Que sean cuatro copias a mano es una deuda sin fila el día de esta ficha.)

## Después: lo que David decidió el mismo día (ADR-0025)

Las tres preguntas de "Qué queda por decidir" tienen respuesta, y están en ADR-0025:

1. **Prepublicar es promover a `staging`; publicar es llevar la versión a `main`.** La sesión Mentor había propuesto
   llamar "publicar" a lo primero; David lo corrigió: `staging` es preproducción.
2. **`develop` usa la manera (b):** tras prepublicar `0.3.0` pasó a `0.4.0.dev0`. Es la grafía de Python
   (`X.Y.Z.devN`); `0.4.0-dev` es la de SemVer y nombra lo mismo.
3. **El número de `develop` es una previsión.** El definitivo se decide en el PR de versión, mirando lo acumulado:
   si desde `0.3.0` solo hubiera arreglos, la versión sería `0.3.1` aunque `develop` dijera `0.4.0.dev0`.
4. **Un arreglo sube el parche** (`0.3.0` → `0.3.1`). Va por `develop` → `staging` → `main`; si `develop` lleva
   trabajo adelantado que no debe viajar con él, se hace en una rama desde `staging`, va a `main` y después se repite
   en `develop`.
