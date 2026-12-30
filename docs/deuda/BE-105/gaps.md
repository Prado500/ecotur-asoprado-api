# Gaps — BE-105

## Auditoría Fase A — 2026-12-30
**Veredicto Fase A: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Comprobado en esta auditoría, sobre `1caa88c` con el árbol limpio:

- **Compuerta:** código en verde; 1990 passed (línea base, 1977); cobertura 99,55 % (igual); 4 contratos KEPT; ruff y mypy, 0 errores, también por archivo.
- **Commit `b5178da`:** asunto y cuerpo iguales a los del plan; toca solo los cuatro archivos de la fase; ninguna línea quitada en los tests.
- **RED repetido** en una copia fuera del repositorio, con el `app/core/config.py` de `05a06d0`: 14 failed, 62 passed (los 13 casos nuevos y
  `OPTIONAL_DEFAULTS`). Con el de `b5178da`: 76 passed.
- **C4, ejecutado aparte:** tampoco arranca con `LOCALHOST`, con `https://localhost` ni sin `FRONTEND_URL`.
- **Límite ya declarado, no es un hallazgo:** con Wompi y el interruptor encendido sí arranca con `localhost:3000` (sin esquema), con
  `FRONTEND_URL` vacía y con `http://[::1]:3000` o `http://0.0.0.0:3000`. El plan deja fuera validar más que los dos hosts de C4, y el texto
  de ADR-0046 dice que el punto 8 solo detecta esos dos, y ninguno si falta el esquema.

## Auditoría Fase B — 2026-12-30
**Veredicto Fase B: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Comprobado en esta auditoría, sobre `ba2ec2c` con el árbol limpio:

- **Compuerta:** código 0; 1990 passed (línea base, 1977; los mismos que tras la fase A: esta fase no añade tests); cobertura 99,55 % (igual);
  4 contratos KEPT; ruff y mypy, 0 errores, también en los cinco archivos de la fase.
- **Commit `81738c3`:** asunto y cuerpo iguales a los del plan; toca solo los cinco archivos de la fase; `app/adapters/` no cambia desde `86ba71e`.
- **RED repetido** en una copia fuera del repositorio, con el puerto y el servicio de `e415a0f`: 3 failed, 45 passed, y
  `tests/test_wompi_payment_gateway.py` no se importa (`TypeError`). Con los de `81738c3`: 132 passed.
- **`attempt.id` en lugar de `attempt.reservation_id`, en la copia:** 1 failed, 131 passed. Lo detecta el test del primer pago, gracias a la reserva
  anterior que el ejecutor añadió. El del intento abierto no lo detecta, porque ahí los dos ids valen 1; los dos caminos pasan por el mismo `_checkout`.
- **Criterio de aceptación:** las aserciones de los dos archivos de los adaptadores no cambian, y ninguna dirección de pago cambia.

## Auditoría Fase C — 2026-12-30
**Veredicto Fase C: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. Comprobado en esta auditoría, sobre `92d5364` con el árbol limpio:

- **Compuerta:** superada; 1990 passed (línea base, 1977; los mismos que tras la fase B: el plan no pide tests nuevos); cobertura 99,55 % (igual);
  4 contratos KEPT; ruff y mypy, 0 errores, también en los dos `.py` de la fase.
- **Commit `6951dfc`:** asunto y cuerpo iguales a los del plan; toca solo los cuatro archivos de la fase; en `tests/test_privacy_policy.py` no se quita ninguna línea.
- **Texto, comparado por programa con el del plan:** el punto 6 es igual letra por letra, y es el único de los diez que cambia. Huella calculada
  aparte: `a5a6ebab…` para `borrador-2` y `a0a2200f…` para el texto anterior.
- **RED repetido** en una copia fuera del repositorio, con el texto nuevo, la versión vieja y la tabla sin `borrador-2`: 1 failed, 3 passed, en
  `test_the_current_text_is_the_one_its_version_published`. Con la fase entera: 4 passed.
- **Registro, en la misma copia,** con el cuerpo de ejemplo de cada README: 201; con `borrador-1` en la política: 409.
- **Orden:** `"redirect-url"` no aparece en `app/`: nada envía el número todavía.
- **`borrador-1` como versión vigente de la política** queda en `docs/para-el-cliente.md:63` y `docs/CONTEXT.md:251`: son los residuales 3 y 5 del plan, no un hallazgo.
