# ADR-0025 — Versionado: el número se fija al prepublicar en `staging`, se publica en `main`, y `develop` lleva el siguiente en desarrollo

- **Estado:** aceptado (David, 28 nov 2026, 15:02)
- **Propuesta:** sesión Mentor (28 nov 2026), sobre las decisiones de David de ese día (10:59 a 12:43)
- **Ubicación en el repo:** `docs/adr/0025-versionado-prepublicar-en-staging-publicar-en-main.md`
- **Origen:** bitácora `2026-11-28` (tramos de la versión `0.3.0`, de la puesta en `staging` y de versionado);
  `docs/aprendizaje/fichas/versionado.md`; backlog BE-67. Relación: ADR-0014 (versiones de las dependencias, no la
  del proyecto), ADR-0004 (una sola versión de Python), ADR-0024 y los anteriores (los cambios de contrato que una
  versión agrupa).

## Contexto

El número de versión (`pyproject.toml`, `FastAPI(version=…)`, texto de `GET /`) se fijó en `0.2.0` el 2 sep 2026 y no
volvió a tocarse. El 28 nov `develop` iba 687 commits por delante de `staging`, con una ruta pública nueva, un comando
de operador, tres migraciones y varios cambios de contrato, y los tres entornos decían `0.2.0`. No había regla escrita
sobre qué número sube, cuándo, ni qué significa que un entorno muestre un número. Dos hechos lo hicieron visible:

- Al ir a promover `develop` a `staging`, el mismo número habría nombrado dos programas distintos.
- El 2 nov un PR de documentos se mezcló por error en `main` (`46f0e9c`): `main` sirve desde entonces código de
  `develop` de ese día con el número `0.2.0` de septiembre `(backlog BE-67)`.

Los commits ya seguían Conventional Commits (AGENTS §9), pero de los cambios de contrato desde `0.2.0` solo cuatro
llevan la marca `!`.

## Decisión

1. **Significado del número: Semantic Versioning 2.0.0.** `MAYOR.MENOR.PARCHE`. La API pública que el número describe
   es el contrato HTTP (rutas, códigos y cuerpos: lo que publica `/openapi.json`) y los comandos de `app/cli/`.
2. **Mientras el proyecto esté en `0.y.z`** (desarrollo inicial: ningún entorno tiene usuarios reales), una versión
   que añade funcionalidad o cambia un contrato sube la cifra del medio, y una que solo corrige sube la de parche.
   Pasar a `1.0.0` es una decisión aparte, de David, para cuando haya usuarios en producción.
3. **Tres etapas, una por rama:**

   | Etapa | Rama y entorno | Qué número lleva | ¿Puede cambiar su contenido? |
   |---|---|---|---|
   | En desarrollo | `develop` | el de la versión siguiente con sufijo de desarrollo, `X.Y.0.dev0` | sí, en cada mezcla |
   | **Prepublicada** | `staging` (preproducción) | el definitivo, `X.Y.Z` | sí, con un arreglo, que sube el parche (punto 6) |
   | **Publicada** | `main` (producción) | el mismo `X.Y.Z` que se probó en `staging` | no: cualquier cambio es otra versión |

   **Prepublicar es promover `develop` a `staging`; publicar es promover `staging` a `main`.** `staging` y `main`
   reciben el mismo árbol y el mismo número: lo que se publica es lo que se probó.
4. **El número definitivo se fija en el PR de versión, justo antes de prepublicar** (`chore(release): …`, sobre
   `develop`): quita el sufijo, pone el número que corresponde a lo acumulado desde la versión anterior (punto 2: el
   número de `develop` es una previsión, no un compromiso) y añade al README la sección de lo que cambió.
5. **Después de prepublicar, `develop` pasa al número siguiente con sufijo de desarrollo** (tras `0.3.0`,
   `0.4.0.dev0`), en un PR corto. Así ningún entorno muestra el número de una versión con un contenido que ya no es
   el suyo.
6. **Arreglos sobre una versión prepublicada o publicada:**
   - **Camino normal:** se corrige en `develop` cuando se detecta y viaja por `develop` → `staging` → `main`, con su
     PR de versión (punto 4).
   - **Si `develop` lleva trabajo adelantado que no debe viajar con el arreglo:** se corrige en una rama creada desde
     `staging`, con PR a `staging` y de `staging` a `main`, y después se corrige también en `develop`, sobre la base
     que ya tiene.
   - En los dos caminos, **un arreglo sube la cifra de parche** (`0.3.0` → `0.3.1`), en `staging` y en `main`.
7. **La grafía es la de Python** (especificación "Version specifiers" de la PyPA, antes PEP 440), porque el número
   vive en un paquete de Python: `0.4.0.dev0`. Equivale al `0.4.0-dev` de SemVer; las herramientas aceptan esa forma
   y la normalizan a la primera. Se escribe igual en todos los sitios donde aparece.
8. **El cambio se marca cuando se hace, no al publicar:** `fix`, `feat` y, si rompe un contrato, `!` o `BREAKING
   CHANGE` (Conventional Commits 1.0.0), en el commit que lo introduce. Es lo que permite calcular el número del punto
   4 sin reconstruir la historia.

## Consecuencias

- El 28 nov: `0.3.0` está prepublicada en `staging` (PR #108) y no publicada. `develop` pasa a `0.4.0.dev0`. `main`
  dice `0.2.0` con un contenido que nadie publicó a propósito; se resuelve al publicar, con `(backlog BE-67)`.
- `GET /` y `/docs` de `develop` dirán `0.4.0.dev0`: quien mire sabe que no es una versión terminada.
- Cada prepublicación cuesta dos PR cortos sobre `develop` (el de versión antes; el del número siguiente después).
- El número vive hoy en cuatro sitios escritos a mano (`pyproject.toml`, dos líneas de `app/main.py` y
  `tests/test_main.py`); cada cambio los toca todos. Dejarlo en uno solo es trabajo aparte.
- El README lleva en su título la última versión prepublicada, no el número de `develop`.
- Un arreglo hecho en `staging` existe en dos sitios hasta que se repite en `develop`: quien lo hace anota el segundo
  paso en el PR del primero.
- La lista de commits con `!` es un piso: si alguien olvida la marca, el cambio no aparece. El PR de versión se
  escribe contrastando también los ADR.

## Alternativas consideradas

1. **Publicar es promover a `staging`** (propuesta de la sesión Mentor). Rechazada por David: `staging` es
   preproducción; lo publicado es lo que está en `main`.
2. **`develop` conserva el número de la última versión hasta la siguiente** (lo que pasó de septiembre a noviembre).
   Rechazada por David: `develop` mostraría un número que ya no describe su contenido.
3. **Subir el número en cada PR que cambie un contrato.** Rechazada: SemVer versiona publicaciones, y una versión
   lleva un solo salto, el mayor de los acumulados; el número se movería varias veces sin que nadie recibiera nada.
4. **Un sufijo de candidata en `staging`** (`0.3.0rc1`) **y el número limpio solo en `main`.** Rechazada: obligaría
   a cambiar un archivo entre `staging` y `main`, y lo publicado dejaría de ser idéntico a lo probado.
5. **La grafía de SemVer, `0.4.0-dev`.** Rechazada: `pyproject.toml` la normaliza a `0.4.0.dev0` y habría dos formas
   del mismo número (medido).
6. **No versionar hasta `1.0.0`.** Rechazada: el número ya se muestra en `/docs` y en `GET /`, y un número que no
   cambia afirma algo falso.

## Evidencia

- Repositorio, 28 nov: `5ad3475` fija `0.2.0` (2 sep); `git rev-list --count origin/staging..origin/develop` → 687
  antes del PR de versión; cuatro asuntos con `!` (`349a329`, `717fc73`, `dc7195d`, `53ea731`); `46f0e9c` en `main`.
- Medido el 28 nov en una copia, con `packaging` y `setuptools` del entorno de `constraints.txt`:
  `Version("0.4.0-dev")` → `0.4.0.dev0`; `0.3.0 < 0.4.0.dev0 < 0.4.0`; con `version = "0.4.0.dev0"` el paquete se
  instala y sus metadatos dicen `0.4.0.dev0`.
- Semantic Versioning 2.0.0 (https://semver.org/): puntos 1 (API pública), 3 (una versión publicada no cambia), 4
  (`0.y.z`), 6, 7 y 8 (qué cifra sube), 9 (prerrelease) y su FAQ (en `0.y.z`, subir la cifra del medio en cada
  publicación; cuándo pasar a `1.0.0`). La especificación no dice en qué momento se edita el número en el código.
- Conventional Commits 1.0.0 (https://www.conventionalcommits.org/en/v1.0.0/): puntos 11 a 13 (`!` y `BREAKING
  CHANGE`) y la correspondencia de `fix`, `feat` y cambio incompatible con parche, menor y mayor.
- PyPA, "Version specifiers" (https://packaging.python.org/specifications/version-specifiers/): forma canónica
  `[N!]N(.N)*[{a|b|rc}N][.postN][.devN]`; una versión de desarrollo `X.Y.devN` ordena inmediatamente antes de la
  versión a la que corresponde.
- Las tres fuentes se leyeron el 28 nov en resúmenes y extractos de consultas web, no en la página entera.
