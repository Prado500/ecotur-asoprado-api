# Handoff BE-102 · Fase D

Commit: `a7cd273` `docs(auth): record the password computation off the loop in ADR-0045`

Es la última fase: `current_target` queda en `null`.

## Archivos tocados
```
 ...alcula-fuera-del-bucle-y-sin-conexion-tomada.md | 113 +++++++++++++++++++++
 1 file changed, 113 insertions(+)
```

- `docs/adr/0045-la-clave-se-calcula-fuera-del-bucle-y-sin-conexion-tomada.md` (nuevo): el texto del plan, extraído del bloque con un comando y no
  reescrito. `diff` contra el plan da una sola línea distinta, la del hueco `{fecha}`, que lleva `29 dic 2026`. Trae ya la consecuencia de E2.
  Los archivos del repositorio que nombra por su ruta existen.

## Evidencia
Arranque: árbol limpio en `ee05d53`; `current_target` = `Fase_D`; `git fetch origin` sin error; `origin/develop` y
`merge-base HEAD origin/develop` = `63d153f`, igual a `Base develop`. `ronda-postgres.md` estaba ya en el repositorio (`547199e`): 37
comprobaciones en la segunda corrida, todas pasan.

| | Verificación | Antes de tocar nada | Con la fase |
|---|---|---|---|
| pytest | 1954 passed, 0 failed | 1977 passed, 0 failed | 1977 passed, 0 failed |
| Cobertura | 99.54 % | 99.55 % | 99.55 % |
| ruff check | 0 errores | 0 errores | 0 errores |
| mypy | 0 errores en 138 archivos | 0 errores en 139 archivos | 0 errores en 139 archivos |
| import-linter | 4 kept, 0 broken | 4 kept, 0 broken | 4 kept, 0 broken |

No hay RED: el plan no pide tests para esta fase. `ruff check` y `mypy` por archivo no aplican: no se tocó ningún `.py`. Por lo mismo no se
aplicó `test-sanitizer`.

Compuerta con el ADR puesto, antes del commit (`./venv/Scripts/python.exe scripts/check.py`, código 0):
```
144 files already formatted
All checks passed!
Success: no issues found in 139 source files
Contracts: 4 kept, 0 broken.
TOTAL                                       2306      8    350      4  99.55%
Required test coverage of 92.0% reached. Total coverage: 99.55%
1977 passed, 129 warnings in 101.06s (0:01:41)

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)
  ✔ pytest + cobertura

Compuerta superada.
```

"Verificación final" del plan, sobre `a7cd273` (el punto 12 es la compuerta de arriba, corrida sobre el mismo contenido):

| Punto | Esperado | Resultado |
|---|---|---|
| 1. `to_thread` en `app/` | sin salida | sin salida |
| 2. Claves en el hilo reservado | 3, en `user_service.py` | 3: `user_service.py:137`, `:310` y `:568` |
| 3. Un ejecutor y un número | 2, en `password_thread.py` | 2: `password_thread.py:20` y `:22` |
| 4. Llamadas directas a las funciones de clave | 1 | 1: `superadmin_bootstrap.py:59` |
| 5. Dónde se suelta la conexión | 4, en `user_service.py` | 4: `user_service.py:177`, `:279`, `:309` y `:567` |
| 6. Confirmaciones en repositorios | 9 | 9 |
| 7. Construcciones de `UserService`; fondo configurado | 3; 0 | 3; 0 |
| 8. Lo que no se toca | sin salida | sin salida |
| 9. Commits que rompen el contrato | sin salida | sin salida |
| 10. El ADR; `{fecha}` sin poner | un archivo; 0 | un archivo; 0 |
| 11. Archivos del ítem | 9 | 9 |
| 12. Compuerta | 0; 1977 o más; 99,54 % o más; 4 KEPT | 0; 1977; 99,55 %; 4 KEPT |

`AGENTS.md` cambia en el rango `36d2c45..HEAD`, pero no en esta fase: es el residual 1, commiteado aparte en `ee05d53`.

## Residuales
- **El residual 4 del plan no tiene fila en `docs/backlog.md`:** las rutas de imágenes retienen su conexión mientras esperan a Azure. No la escribe
  esta fase, que deja ese archivo fuera de alcance. Los demás ya están anotados: el 1, en `AGENTS.md` (`ee05d53`); el 2 y el 3, en
  `(backlog BE-99)`, letras (g) e (i); y el 5, en `(backlog BE-103)`.
- **Las cifras y las tres páginas web que cita el ADR no se comprobaron aquí:** se copian del plan.
- **Context7 no conectó en esta sesión.** No hizo falta: la fase copia un texto ya aprobado.

## Dudas
Ninguna.
