# Handoff BE-19 · Fase A

Commit: `1478ef8` `docs(adr): fix the names of the booking schema and add ADR-0026` (mensaje exacto del bloque
"Fase A" del plan; comparado con `sed -n '334,352p' plan.md`: idéntico salvo el salto final que añade `git log %B`).

Plan de registro: encabezado de `plan.md` ("aprobado por David el 1 dic 2026, 15:12, con E0 y E1") y "Enmiendas
aprobadas" (E0 punto 2 reescribe esta fase; E1 punto 2 la deja igual). El addendum de ADR-0009 (E1) es `dc40043`, un
commit anterior que no es de esta fase: no se tocó.

## Ritual de arranque
- `git status --short`: limpio. HEAD `21c5cb9` en `item/be-19`. `current_target` = `Fase_A`. Sin `gaps.md`.
- `git fetch origin`: correcto. `Base develop` de `verificacion.md` = `aa60d86`; `git rev-parse --short origin/develop`
  = `aa60d86`; `git rev-parse --short $(git merge-base HEAD origin/develop)` = `aa60d86`. Línea base vigente.
- Compuerta completa antes de tocar nada (`./venv/Scripts/python.exe scripts/check.py`):
  - **Primera corrida: exit 1**, solo mypy en rojo, sin llegar a analizar código:
    `ImportError: DLL load failed while importing 6ec57f84c680d3a3778b__mypyc: An Application Control policy has
    blocked this file.` Es el mismo tipo de bloqueo que AF-17 describe para `_rustgrimp`, pero sobre el binario de
    mypyc. E0 punto 4 no cubre mypy, así que no se usó `--soft`: se volvió a correr.
  - `./venv/Scripts/python.exe -m mypy app` a continuación: `Success: no issues found in 39 source files` (el
    bloqueo no se repitió).
  - **Segunda corrida completa: exit 0**, igual que la verificación:
    `75 files already formatted` · `All checks passed!` · `Success: no issues found in 70 source files` ·
    `Contracts: 4 kept, 0 broken.` · `Documentación coherente …` · `TOTAL 1114 10 160 6 98.74%` ·
    `866 passed, 29 warnings in 35.37s` · `Compuerta superada.`

## Archivos tocados
`docs/adr/0002-modelo-de-reservas.md` (solo líneas añadidas al final), y
`docs/adr/0026-un-paquete-nace-sin-fechas-y-borrar-nunca-borra-reservas.md` (nuevo).

```
 docs/adr/0002-modelo-de-reservas.md                | 38 ++++++++++++
 ...ace-sin-fechas-y-borrar-nunca-borra-reservas.md | 71 ++++++++++++++++++++++
 2 files changed, 109 insertions(+)
```

## Cómo se copiaron los anexos (byte a byte, por rango de líneas)
- Anexo A = `sed -n '752,789p' docs/deuda/BE-19/plan.md` (entre la valla ```` ```markdown ```` de la línea 751 y la de
  cierre de la 790; empieza con la línea vacía y la línea horizontal que fija E0 punto 7 y termina en
  `*Fin del addendum del 1 dic 2026.*`). ADR-0002 nuevo = `git show HEAD:docs/adr/0002-modelo-de-reservas.md` + Anexo A.
- Anexo A2 = `sed -n '797,867p'` (vallas en 796 y 868). ADR-0026 = Anexo A2.
- Comprobado tras el commit: `cmp <(git show HEAD:docs/adr/0026-…md) anexoA2.md` → igual;
  `cmp <(git show HEAD:docs/adr/0002-…md) <(cat adr0002_head.md anexoA.md)` → igual; `git diff` de ADR-0002 antes del
  commit: 0 líneas borradas, y sus líneas añadidas comparadas con `cmp` contra el Anexo A → iguales.
- Sin marcadores que sustituir (E0 punto 3): la fecha `1 dic 2026` ya venía escrita.
- Finales de línea: la copia de trabajo de ADR-0002 estaba en CRLF (checkout antiguo; `.gitattributes` fija
  `eol=lf`). Se reescribió desde el blob LF de `HEAD`, así que en el commit no cambia ningún byte de lo anterior
  (`git ls-files --eol`: `i/lf w/lf` en los dos archivos).

## Compuerta de salida (`./venv/Scripts/python.exe scripts/check.py --no-tests`, como dice la fase) · exit 0
```
75 files already formatted
All checks passed!
Success: no issues found in 70 source files
Analyzed 57 files, 152 dependencies.
Contracts: 4 kept, 0 broken.
Documentación coherente (reglas: R1 comandos, R2 fechas de cronograma, R3 bloques, R4 decisiones, R5 deadline).

=== RESUMEN ===
  ✔ ruff format --check
  ✔ ruff check
  ✔ mypy
  ✔ import-linter
  ✔ docs (coherencia)

Compuerta superada.
```
pytest/cobertura: no corren con `--no-tests` (la fase solo añade Markdown); la última corrida completa, la del
arranque sobre `21c5cb9`, da `866 passed` y `98.74%`. E0 punto 4 no aplicó: import-linter evaluó los 4 contratos sin
`--soft`.

## Residuales y dudas
- **Bloqueo intermitente de mypyc por Application Control** en esta máquina (primera corrida del arranque). No se
  repitió ni en la segunda corrida ni en la de salida. E0 punto 4 solo prevé el caso de import-linter; si el bloqueo
  de mypy vuelve en una fase con código, el plan no dice cómo aceptarla. Candidato a sumarse a `(backlog AF-17)`;
  no se tocó el backlog (fuera de alcance de la fase).
- La descripción de `Fase_A` en `progress.json` nombra solo el addendum; E0 la declara informativa y no se cambió.
- Siguiente: M0 de David antes de la fase B.
