# Gaps — BE-98

## Auditoría Fase A — 2026-12-26
**Veredicto Fase A: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos.

Qué se comprobó, sobre `a09d097` con el árbol limpio:

- `progress.json`: `Fase_A` `completed` con `commit` `7c23e70`, que `git show` confirma; `current_target` `Fase_B`; `last_handoff`
  presente; `edit_rules` y las otras cinco fases, sin cambios. `plan.md` no cambia desde `136ff4a`.
- Archivos: solo los tres de la fase; el registro (`a09d097`) toca solo `handoff-A.md` y `progress.json`.
- Mensaje del commit: título y cuerpo idénticos a los del plan (`diff` vacío), más su `Co-Authored-By`.
- Cambios exactos: `PrivacyPolicyVersionNotCurrentError(DomainError)` junto a `TermsVersionNotCurrentError` y con su forma
  (`app/core/exceptions.py:376`); 409 en `_DOMAIN_ERROR_STATUS` (`app/main.py:167`); el nombre del campo en `field_dict`, letra por
  letra el del plan (`app/main.py:57`), con la entrada de `data_consent` en su sitio (`:55`).
- Fuera de alcance respetado: nada en `app/` lanza la excepción todavía.
- Test: el caso nuevo está en la tabla de códigos (`tests/test_domain_error_handler.py:60`) y afirma el 409 y el cuerpo `{"detail"}`
  exacto. Ninguna otra línea del archivo cambia, salvo el import.
- RED, repetido en una copia de `136ff4a` fuera del repositorio: con `app/` sin tocar, `ImportError` al recoger el archivo; con la
  clase y sin su código, `1 failed, 21 passed` (500 en lugar de 409).
- AGENTS §3, §4 y §5: excepción registrada en el mismo commit que la crea; código en inglés con docstrings Google; ninguna aserción
  sobre texto en español.
- Compuerta re-ejecutada por el auditor (exit 0): 1714 passed (línea base 1713); cobertura 99.49% (línea base 99.48%); ruff format
  129 archivos; ruff check 0; mypy 0 en 124; import-linter 4 kept, 0 broken; docs coherente. Igual a lo que pegó el ejecutor.
  `ruff check` y `mypy` sobre los tres archivos, sin errores.
- Previsto en el plan, no es hallazgo: el docstring de la excepción cita ADR-0040, que se escribe en la F. La entrada de
  `field_dict` no tiene test propio: el plan no lo pide.
- La "Verificación final" del plan corresponde a la fase F; no se corrió.

## Auditoría Fase B — 2026-12-26
**Veredicto Fase B: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos. **Un criterio de aceptación sigue abierto y no lo cierra esta auditoría:** la ronda de David contra su PostgreSQL
(plan, "Pasos de David"), que va después de este bloque y antes de la fase C. El plan la pone en ese orden; no es un hallazgo.

Qué se comprobó, sobre `cffced3` con el árbol limpio:

- `progress.json`: `Fase_B` `completed` con `commit` `1f4de5d`, que `git show` confirma; `current_target` `Fase_C`; `last_handoff`
  presente; `edit_rules` y las otras cinco fases, sin cambios. `plan.md` no cambia desde `136ff4a`.
- Archivos: solo los cinco de la fase; el registro (`cffced3`) toca solo `handoff-B.md` y `progress.json`. Nada en `app/services/`.
- Mensaje del commit: título y cuerpo idénticos a los del plan (`diff` vacío), más su `Co-Authored-By`.
- Modelo: las dos columnas `Mapped[... | None]` con su tipo explícito (`app/models/user.py:102-103`), el `CHECK` con la forma del de los
  términos (`:66-69`) y el comentario que dice quién las escribe y qué significa vacías (`:99-101`). Nada en `app/` las escribe todavía.
- Migración: hija de `b97e2c5a1d40`, una sola cabeza (`alembic heads`: `b98d4f1a7c63 (head)`), primera línea del docstring la del plan y
  la forma de `b74c5e1d8a30`; no toca ninguna fila. Su SQL para PostgreSQL, generado sin conexión: dos `ADD COLUMN` que admiten nulo
  (`TIMESTAMP WITH TIME ZONE` y `VARCHAR(40)`) y el `ADD CONSTRAINT`; `downgrade` quita las tres cosas. **No se ejecutó en PostgreSQL.**
- Tests: los cuatro casos nuevos cubren lo que pide el plan (las tres cuentas, lo demás de cada fila igual, las dos mitades rechazadas
  por el nombre del `CHECK`, y la bajada que quita solo lo suyo); las columnas y el `CHECK`, en `EXPECTED` y `EXPECTED_CHECKS`.
- RED, repetido en una copia de `e60c958` fuera del repositorio: con los tests y sin modelo ni migración, `2 failed, 26 passed,
  4 errors`; con el modelo y sin la migración, los mismos 4 errores; con todo, `32 passed`. El `tests/test_migration_terms_acceptance.py`
  anterior falla sobre el código nuevo en su línea 122: el cambio que el plan manda era necesario.
- AGENTS §3, §4 y §5: la regla vive también en la base; la nulabilidad sale solo de la anotación; ningún DTO lleva las columnas;
  código en inglés con docstrings; cuentas de `make_user`; ninguna aserción sobre texto en español.
- Compuerta re-ejecutada por el auditor (exit 0): 1718 passed (línea base 1713; la fase A dejó 1714); cobertura 99.49% (línea base
  99.48%); ruff format 130 archivos; ruff check 0; mypy 0 en 125; import-linter 4 kept, 0 broken; docs coherente. Igual a lo que pegó
  el ejecutor. `ruff check` y `mypy` sobre los cinco archivos, sin errores.
- Diferencia menor con el handoff, sin efecto: su RED suma 33 tests y no nombra los archivos que corrió; los tres de la fase suman 32.
  El total de la suite cuadra (1714 + 4).
- Previsto en el plan, no es hallazgo: los comentarios y docstrings citan ADR-0040, que se escribe en la F.
- La "Verificación final" del plan corresponde a la fase F; no se corrió.

## Auditoría Fase C — 2026-12-26
**Veredicto Fase C: PASS (0 bloqueantes, 1 opcionales).**

[OPCIONAL] — Fase B — El resultado de la ronda de David contra su PostgreSQL no consta en el repositorio, y el plan la pone antes de la
fase C (`plan.md:321`). No es un defecto del código de la C: falta la constancia de un criterio de la B. — evidencia: `handoff-C.md:5-7`;
consultas de solo lectura del auditor sobre `ecotur_postgres`: `alembic_version` = `b98d4f1a7c63`, las dos columnas con el tipo del paso 4 y
con `YES`, el `CHECK` creado, y 38 cuentas con `0` y `0` en las columnas nuevas. **Sin comprobar:** que los tres números del paso 2 no
cambiaran al migrar, el rechazo del paso 5 y el `alembic check` del paso 6. Lo cierra David, antes del PR.

Qué se comprobó, sobre `ae1ed0a` con el árbol limpio:

- `progress.json`: `Fase_C` `completed` con `commit` `aa16c64`, que `git show` confirma; `current_target` `Fase_D`; `last_handoff`
  presente; `edit_rules` y las otras cinco fases, sin cambios. `plan.md` no cambia desde `136ff4a`.
- Archivos: solo los cinco de la fase; el registro (`ae1ed0a`) toca solo `handoff-C.md` y `progress.json`.
- Mensaje del commit: título y cuerpo idénticos a los del plan; el `diff` solo da su `Co-Authored-By`.
- Texto: `CURRENT_PRIVACY_POLICY.text` es igual, carácter por carácter, al bloque de `plan.md` (diez párrafos, versión `borrador-1`), y
  su SHA-256 es `a0a2200f3c3a00a98481cea74f14fc7f6790f214b108318c5f6bb6a49ce35480`, el de E1. El docstring del módulo dice que es un
  borrador y que el texto no lo dice (`app/core/privacy_policy.py:9-10`).
- Ruta: en `public_router`, junto a `/terminos`, devuelve la constante bajo su `response_model` (`app/api/routers/user.py:88-101`). El
  DTO hereda de `BaseModel`, sin validadores. En `PUBLIC_ROUTES` y, con 200, en `_ANONYMOUS_ON_PUBLIC_ROUTE`.
- Fuera de alcance respetado: `app/core/terms.py`, `app/schemas/terms.py` y `tests/test_terms.py`, sin cambios desde `136ff4a`; el
  registro no usa todavía la política.
- RED, repetido en una copia fuera del repositorio con el código de `2ed1b78` y los tests de la fase: `ModuleNotFoundError` en
  `tests/test_privacy_policy.py`, y `2 failed, 87 passed` en `tests/test_route_guards.py`. Con la fase, 93 pasan.
- El handoff declara que no vio fallar cada aserción por separado. Tres de las cuatro, probadas en esa copia, fallan solas cuando deben:
  un texto cambiado sin su versión y una versión cambiada sin su texto (la huella); dos versiones con la misma huella; y una versión de
  41 caracteres. La de la ruta no se probó aparte.
- Párrafo 5 del texto, que E1 dejó sin comprobar: es cierto para una cuenta de turista, que un admin puede modificar
  (`app/services/user_access_policy.py`, `assert_can_update`); el historial, `GET /auditoria/`, lleva guard de admin.
- AGENTS §3, §4 y §5: el router arma la respuesta con su `response_model`; ruta en el inventario; código en inglés con docstrings; la
  única aserción sobre texto en español es la huella, declarada en el docstring del archivo y pedida por el plan.
- Compuerta re-ejecutada por el auditor (exit 0): 1723 passed (línea base 1713; la fase B dejó 1718); cobertura 99.49% (línea base
  99.48%); ruff format 133 archivos; ruff check 0; mypy 0 en 128; import-linter 4 kept, 0 broken; docs coherente. Igual a lo que pegó
  el ejecutor. `ruff check` y `mypy` sobre los cinco archivos, sin errores.
- Previsto en el plan, no es hallazgo: los docstrings citan ADR-0040, y el de `tests/test_terms.py` dice "the only one" hasta la F; el
  de `PrivacyPolicyResponse` nombra el campo del registro que llega en la E.
- La "Verificación final" del plan corresponde a la fase F; no se corrió.

## Auditoría Fase D — 2026-12-26
**Veredicto Fase D: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos nuevos. **Sigue abierto el opcional de la auditoría de la fase C:** la ronda de David contra su PostgreSQL no consta entera
en el repositorio. No es de esta fase y no se cuenta otra vez; lo cierra David, antes del PR.

Qué se comprobó, sobre `bd2fdb7` con el árbol limpio:

- `progress.json`: `Fase_D` `completed` con `commit` `edf215d`, que `git show` confirma; `current_target` `Fase_E`; `last_handoff`
  presente; `edit_rules` y las otras cinco fases, sin cambios. `plan.md` no cambia desde `136ff4a`.
- Archivos: solo los cinco de la fase, todos de `tests/`; nada en `app/` ni en `alembic/`. El registro (`bd2fdb7`) toca solo
  `handoff-D.md` y `progress.json`.
- Mensaje del commit: título y cuerpo idénticos a los del plan; el `diff` solo da su `Co-Authored-By`.
- Cambios exactos: los cuatro cuerpos de registro llevan `accepted_privacy_policy_version`, leída de `CURRENT_PRIVACY_POLICY`
  (`tests/test_email_case.py:52`, `tests/test_user_response.py:43`, `tests/test_user_search_text.py:72`,
  `tests/test_verification_resend.py:156`); el caso feliz del bootstrap comprueba las dos columnas vacías
  (`tests/test_superadmin_bootstrap.py:70`). Ninguna aserción se quita ni se debilita.
- **Los cuerpos sirven para la fase E.** Hoy ninguna aserción lo comprueba, porque la aplicación descarta el campo. En una copia fuera
  del repositorio, con el cambio de la E simulado en `app/` (el campo obligatorio y comparado con la versión vigente, y el booleano solo en
  `UserCreateByAdmin`), los cinco archivos de antes de la fase dan `6 failed, 71 passed`; los de la fase, `77 passed`. Es una simulación
  del auditor, no el código de la E.
- La aserción del bootstrap falla cuando debe: en esa copia, con el servicio llenando las dos columnas, `1 failed, 11 passed`, en ella.
- Ningún otro archivo registra turistas, salvo `tests/test_auth.py` y `tests/test_user_service.py`, que el plan deja para la E.
- Residual del handoff, cierto y sin efecto: son cuatro, y no dos como dice el plan (`plan.md:79`), los cuerpos de estos archivos que
  seguirán enviando `data_consent` al registro después de la E. La simulación pasa con los cuatro.
- AGENTS §4 y §5: código en inglés; ninguna aserción sobre texto en español; las versiones se leen de la constante, no se escriben fijas.
- Compuerta re-ejecutada por el auditor (exit 0): 1723 passed (línea base 1713; la fase C dejó 1723, el número que pide el plan);
  cobertura 99.49% (línea base 99.48%); ruff format 133 archivos; ruff check 0; mypy 0 en 128; import-linter 4 kept, 0 broken; docs
  coherente. Igual a lo que pegó el ejecutor. `ruff check` y `mypy` sobre los cinco archivos, sin errores.
- Previsto en el plan, no es hallazgo: la fase no tiene RED.
- La "Verificación final" del plan corresponde a la fase F; no se corrió.

## Auditoría Fase E — 2026-12-26
**Veredicto Fase E: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos nuevos. **Sigue abierto el opcional de la auditoría de la fase C:** la ronda de David contra su PostgreSQL no consta entera
en el repositorio. No es de esta fase y no se cuenta otra vez; lo cierra David, antes del PR.

Qué se comprobó, sobre `c5669af` con el árbol limpio:

- `progress.json`: `Fase_E` `completed` con `commit` `2d28f01`, que `git show` confirma; `current_target` `Fase_F`; `last_handoff`
  presente; `edit_rules` y las otras cinco fases, sin cambios. `plan.md` no cambia desde `136ff4a`.
- Archivos: solo los cinco de la fase; el registro (`c5669af`) toca solo `handoff-E.md` y `progress.json`.
- Mensaje del commit: título, cuerpo y `BREAKING CHANGE` idénticos a los del plan; el `diff` solo da su `Co-Authored-By`.
- Schemas: `TouristRegistration` exige `accepted_privacy_policy_version` con la forma de la de los términos (`app/schemas/user.py:138`);
  `data_consent` y `check_consent` pasan sin cambios a `UserCreateByAdmin` (`:151-164`), que no recibe la versión.
- Servicio: la política se compara después de los términos y antes de leer la base, con el `detail` del plan, letra por letra
  (`app/services/user_service.py:117-121`); las dos columnas van en el mismo `INSERT`, con el `now` de los términos (`:143-144`), y
  `data_consent=True` (`:138`); la fila `CREATE` lleva las dos versiones y nada más (`:156-159`). En el router cambia solo el docstring.
- Tests: están todos los que pide el plan. Los que eran solo de los términos corren ahora para los dos campos; ninguno se borra y ninguna
  aserción se debilita. Los tres casos de `data_consent` del registro tienen su equivalente en `POST /usuarios/admin`.
- RED, repetido en una copia fuera del repositorio, sobre los dos archivos de tests: con `app/` de `65a12c3`, `23 failed, 68 passed`; con
  el schema y sin el servicio, `11 failed, 80 passed`; con todo, `91 passed`. Igual a lo que dice el handoff.
- Mutaciones, en otra copia; cada una hace fallar el test que debe: otra hora para la política (3 fallos); `data_consent=False` (3); la
  fila `CREATE` sin la versión de la política (4); la política antes que los términos (1); la política después de leer la base (1); el
  booleano opcional en `POST /usuarios/admin` (1).
- Los cinco archivos de tests que el criterio pide en verde: `193 passed`. Cuatro no cambian desde `d82cf3d`;
  `tests/test_superadmin_bootstrap.py` cambió en la D, como manda el plan, y no en esta fase.
- Comandos 2, 3 y 8 de la "Verificación final", adelantados: dos líneas, las dos en `app/services/user_service.py`; sin salida; y sin
  salida (el 8, solo sobre sus rutas de `app/` y `tests/`). La sección completa corresponde a la fase F.
- AGENTS §3, §4 y §5: el servicio no importa FastAPI y lanza una excepción ya registrada (409); ninguna respuesta lleva las columnas;
  código en inglés con docstrings; ninguna aserción sobre texto en español; el commit lleva `!` y `BREAKING CHANGE` (ADR-0025).
- Compuerta re-ejecutada por el auditor (exit 0): 1733 passed (línea base 1713; la fase D dejó 1723); cobertura 99.49% (línea base
  99.48%); ruff format 133 archivos; ruff check 0; mypy 0 en 128; import-linter 4 kept, 0 broken; docs coherente. Igual a lo que pegó
  el ejecutor. `ruff check` y `mypy` sobre los cinco archivos, sin errores.
- Previsto en el plan, no es hallazgo: hasta la F, el cuerpo de ejemplo de los dos README responde 422, y los docstrings citan ADR-0040,
  que se escribe en ella.

## Auditoría Fase F — 2026-12-26
**Veredicto Fase F: PASS (0 bloqueantes, 0 opcionales).**

Sin hallazgos nuevos. **Sigue abierto el opcional de la auditoría de la fase C:** la ronda de David contra su PostgreSQL no consta entera
en el repositorio. No es de esta fase y no se cuenta otra vez; lo cierra David, antes del PR.

Qué se comprobó, sobre `596575d` con el árbol limpio:

- `progress.json`: `Fase_F` `completed` con `commit` `a2da635`, que `git show` confirma; `current_target` `null`, porque no quedan fases;
  `last_handoff` presente; `edit_rules` y las otras cinco fases, sin cambios. `plan.md` no cambia desde `136ff4a`.
- Archivos: solo los cinco de la fase; el registro (`596575d`) toca solo `handoff-F.md` y `progress.json`.
- Mensaje del commit: título y cuerpo idénticos a los del plan; el `diff` solo da su `Co-Authored-By`.
- ADR-0040: igual, carácter por carácter, al texto del plan con `26 dic 2026` en el lugar de `<fecha>`, como manda E2.
- ADR-0037: cambia solo su línea "Estado", con el texto del plan y la misma fecha; la frase en negrita va en una sola línea.
- README: las líneas de las dos rutas, letra por letra las del plan, en los dos idiomas; en el cuerpo de ejemplo sale `data_consent` y
  entra la versión de la política.
- El cuerpo de ejemplo de los dos README, enviado a `POST /usuarios/registro` en una copia fuera del repositorio: 201, con la versión
  guardada y la misma hora que los términos. Sin la versión de la política y con `data_consent`: 422.
- `tests/test_terms.py`: cambia solo el docstring, que nombra la otra excepción (`tests/test_privacy_policy.py`, ADR-0040).
- Previsto en el plan, no es hallazgo: la fase no lleva tests; y `AGENTS.md` §3 sigue llamando "la única" a la excepción de los términos
  hasta que la sesión Mentor coloque el residual 1.
- Compuerta re-ejecutada por el auditor (exit 0): 1733 passed (línea base 1713; la fase E dejó 1733); cobertura 99.49% (línea base
  99.48%); ruff format 133 archivos; ruff check 0; mypy 0 en 128; import-linter 4 kept, 0 broken; docs coherente. Igual a lo que pegó
  el ejecutor. `ruff check` y `mypy` sobre `tests/test_terms.py`, sin errores.

"Verificación final" del plan, ejecutada entera por el auditor; todo sale como el plan lo espera:

| # | Resultado |
|---|---|
| 1 | `alembic/versions/b98d4f1a7c63_users_privacy_policy_acceptance.py`; `b98d4f1a7c63 (head)` |
| 2 | 2 líneas: `app/services/user_service.py:143` y `:144` |
| 3 | sin salida |
| 4 | 1 línea: `tests/test_privacy_policy.py:21` |
| 5 | `README.md` 2 y `README.es.md` 2; 1 y 1; sin salida |
| 6 | el archivo de ADR-0040; 1; sin salida |
| 7 | sin salida |
| 8 | sin salida |
| 9 | 27 |
| 10 | `feat(auth)!: require the accepted data policy version to register` |
| 11 | exit 0; 1733 passed; 99.49%; 4 contratos KEPT |
