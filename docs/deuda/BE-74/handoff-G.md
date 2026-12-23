# Handoff BE-74 · Fase G

Commit: `56704d1` `docs(readme): document the terms route and the version to register`

Es la última fase del plan: `current_target` queda en `null`, como en BE-91.

## Archivos tocados
```
 README.es.md | 6 ++++--
 README.md    | 6 ++++--
 2 files changed, 8 insertions(+), 4 deletions(-)
```
En los dos: la línea de `GET /usuarios/terminos`, la regla de `accepted_terms_version` en la de `POST /usuarios/registro`, y
el campo en el cuerpo de ejemplo.

## Cómo se aplicó
Bloque `diff` del Anexo G, extraído de `plan.md` sin las cercas a un archivo fuera del repo, con `git apply`, sin error.
Ninguna edición a mano: `git diff`, comparado con el bloque, es idéntico. El mensaje del commit se extrajo del plan.

## Evidencia
Ritual de arranque: árbol limpio en `a4a48dc`; `current_target` = `Fase_G`; `git fetch origin` sin error;
`origin/develop` = `1609492` y `merge-base HEAD origin/develop` = `1609492`, igual a `Base develop`. Precondición: la ronda
de David está en `docs/bitacora/2026-12-23.md` (`a4a48dc`): "La ronda no se detuvo en ninguno" de los siete pasos.

Compuerta antes de tocar nada (exit 0), igual a la salida de la fase F: 1570 passed, `TOTAL 1978 9 302 5 99.39%`, ruff format
125 archivos, ruff check 0, mypy 0 en 120, import-linter 4 kept / 0 broken. No es peor que `verificacion.md` (1548, 99.29 %).

| `grep -c "accepted_terms_version"` | RED | GREEN | Plan |
|---|---|---|---|
| `README.md` y `README.es.md` | 0 y 0 | 2 y 2 | 0 y 0 → 2 y 2 |

Sin tests nuevos, como dice el plan. La compuerta corrió antes del commit (exit 0, 1570 passed, 99.39%) y otra vez sobre
`56704d1` (exit 0). De esta última, líneas extraídas de su salida y bloque RESUMEN literal:
```
125 files already formatted
All checks passed!
Success: no issues found in 120 source files
Contracts: 4 kept, 0 broken.
Documentación coherente (reglas: R1 comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).
TOTAL                                       1978      9    302      5  99.39%
1570 passed, 68 warnings in 69.48s (0:01:09)

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```
mypy no fue bloqueado por Application Control en ninguna de las tres corridas; sin `--soft`. La fase no toca ningún `.py`:
no hay `ruff` ni `mypy` por archivo, ni pruebas a las que aplicar `test-sanitizer`.

## Verificación final del plan (con el 15 de E2), sobre `56704d1`
Los quince números y la compuerta coinciden.

| # | Medido | Plan |
|---|---|---|
| 1 | 79 | 79 |
| 2 | 0 | 0 |
| 3 | 9 | 9 |
| 4 | 6 | 6 |
| 5 | 0 | 0 |
| 6 | 2 | 2 |
| 7 | 6 | 6 |
| 8 | 4 | 4 |
| 9 | 2 y 2 | 2 y 2 |
| 10 | `b74c5e1d8a30 (head)` | igual |
| 11 | 0 | 0 |
| 12 | 22 | 22 |
| 13 | vacío | vacío |
| 14 | `feat(auth)!: require the accepted terms version to register` | igual |
| 15 | `.claude/settings.json` | igual (`83b1865`, E2) |
| Compuerta | exit 0; 1570; 99.39 %; 125 archivos; mypy 0 en 120; 4 kept | igual |

`app\schemas\user.py` sale en 97.14 % y solo le falta la línea 112: la 126 está cubierta, como pide el plan.

## Residuales
- El cuerpo de ejemplo de los dos README lleva `"borrador-1"` escrito, como dicta el Anexo G. Cuando llegue el texto
  definitivo (R2), ese ejemplo respondería 409: R2 nombra el texto, la versión y la huella, no los README.
- Siguen los del plan (R1 a R7) y el párrafo de E2 para el texto del PR.

## Dudas
- `README.es.md` dice "En ningún caso se crea la cuenta", tras los dos rechazos. Leída suelta puede entenderse como "nunca";
  la versión en inglés ("in either case") no tiene esa lectura. Es el texto del Anexo G y no se cambió.
