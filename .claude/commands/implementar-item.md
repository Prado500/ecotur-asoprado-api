---
description: Ejecuta todas las fases pendientes de un plan aprobado, una tras otra y cada una con su auditoría, y se detiene en un bloqueante, en una parada de David o al terminar. Uso: /implementar-item BE-92
argument-hint: <ID>
---

Argumento: `$ARGUMENTS` (el ID). Precondiciones: `docs/deuda/<ID>/plan.md` existe y yo (David, el humano) lo
aprobé explícitamente en la sesión de `/deuda-planear`; y `git status --short` no muestra cambios sin
commitear. Si falta alguna, detente y dímelo.

Repite este ciclo, empezando por la fase que diga `current_target` en `docs/deuda/<ID>/progress.json`:

1. Usa el subagente `fase-ejecutor` con la instrucción: "Implementa la fase <Fase> del plan
   `docs/deuda/<ID>/plan.md` según tu protocolo completo (ritual de arranque, TDD, compuerta, commit exacto,
   progress.json, handoff)". Si el ejecutor se detiene sin completar la fase, detente tú también y muéstrame
   por qué.
2. Usa el subagente `handoff-auditor` con la instrucción: "Audita la fase <Fase> del ítem <ID> según tu
   protocolo completo".
3. Lee el veredicto, la primera línea del último bloque de `docs/deuda/<ID>/gaps.md`, y commitea ese archivo
   y ningún otro: `git add docs/deuda/<ID>/gaps.md` y `git commit` con el asunto
   `docs(item-<id en minúsculas, sin guion>): phase <Fase> audit <PASS o GAPS> (<N> blocking, <M> optional)`,
   con las cifras de esa línea (para BE-92, fase A: `docs(item-be92): phase A audit PASS (0 blocking, 1 optional)`).
   Sin ese commit, el ejecutor de la fase siguiente encuentra el árbol sucio y se detiene. Después:
   - `GAPS` (hay bloqueantes): **detente.** No relances la fase por tu cuenta.
   - `PASS`: si la fase lleva `Parada de David: sí` en el plan, **detente** para que yo haga mi paso (por
     ejemplo, una ronda contra mi PostgreSQL local); si no, sigue con la fase siguiente.
4. Cuando no queden fases pendientes, detente.

Tú solo lanzas los subagentes, uno cada vez y nunca dos a la vez, lees lo que dejan y haces el commit de
`gaps.md` del paso 3. No edites código, ni el plan, ni `progress.json`, no corrijas lo que un subagente dejó a
medias y no resuelvas ningún hallazgo opcional: esos los resolvemos al final la sesión Mentor y yo, uno por uno.

Al detenerte, por la causa que sea, muéstrame: por qué te detuviste; una línea por fase ejecutada en esta
corrida (letra, hash de su commit y veredicto de su auditoría); la salida literal del último RESUMEN de la
compuerta; los pasos que el plan me asigna a mí y siguen pendientes; todos los hallazgos opcionales acumulados
en esta corrida, cada uno con su fase y su evidencia; y el comando con el que sigo (`/implementar-item <ID>`
otra vez tras una parada mía, o `/implementar <ID> <Fase>` si hay bloqueantes).