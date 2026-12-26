# ADR-0040 — El turista acepta una versión concreta de la política de tratamiento de datos, y esa versión reemplaza al booleano en el registro

- **Estado:** aceptado (David, 26 dic 2026, al aprobar el plan de BE-98)
- **Propuesta:** Claude, `plan-redactor` (26 dic 2026), sobre las decisiones de David del 25 dic (la política la sirve el
  backend, con su versión) y del 26 dic (la adenda de la verificación de BE-98)
- **Ubicación en el repo:**
  `docs/adr/0040-el-turista-acepta-una-version-de-la-politica-de-datos-en-lugar-de-un-booleano.md`
- **Supersede parcialmente:** ADR-0037, en tres frases:
  1. punto 7, "**`data_consent` no cambia,** ni su regla ni su significado": el registro ya no lo recibe (punto 4);
  2. punto 3, "y la única": la huella de la política es la segunda excepción a AGENTS §5 (punto 2);
  3. punto 8, "y nada más del alta": la fila `CREATE` lleva también la versión de la política (punto 7).

  El resto de ADR-0037 sigue vigente: los términos, su versión, su ruta y sus columnas no cambian.
- **Origen:** backlog BE-98; RNF-01 (`docs/ERS.md`); `docs/deuda/BE-98/verificacion.md` y `docs/deuda/BE-98/plan.md`.
  Relación: ADR-0002 (las reglas críticas viven también en la base), ADR-0009 (invertir un punto es un ADR nuevo),
  ADR-0012 (inventario de rutas), ADR-0015 (el comando fija el booleano), ADR-0021 (auditoría), ADR-0025 (el commit que
  rompe un contrato) y ADR-0029 (409 o 400).

## Contexto

El registro obligaba a aceptar la política de tratamiento de datos personales con un booleano, `data_consent`. Ninguna
ruta servía el texto que se aceptaba, y la cuenta no guardaba cuándo ni qué. El mismo booleano lo lleva en `true` toda
cuenta que crea un superadmin, que lo envía por otra persona, y la del comando `bootstrap_superadmin`, que lo fija. Los
términos y condiciones ya tenían texto, versión y constancia (ADR-0037). RNF-01 pide un apartado visible que adapte los
manuales físicos de ASOPRADO; ningún documento del repositorio los trae, y el texto definitivo es de la asociación.

## Decisión

1. **`GET /usuarios/politica-de-datos`, pública, devuelve `{"version", "text"}`,** en texto plano con una línea en blanco
   entre párrafos. Es una ruta propia: `GET /usuarios/terminos` no cambia, y un texto cambia sin el otro.
2. **El texto y su versión viven juntos en el código,** en `app/core/privacy_policy.py`, con las reglas que ADR-0037
   (punto 3) puso a los términos: `borrador-N` para un borrador; un texto nuevo lleva una versión nueva y su huella, y una
   huella ya escrita no se cambia ni se quita. La huella está en `tests/test_privacy_policy.py`, que afirma sobre un texto en
   español: es la segunda excepción deliberada a AGENTS §5, con la misma razón que la primera, y no hay más.
3. **De cada aceptación se guarda cuándo y qué versión,** en dos columnas de `users`: `privacy_policy_accepted_at` (con
   zona, la hora del servidor, la misma que `terms_accepted_at`) y `accepted_privacy_policy_version` (40 caracteres). Las
   escribe solo el registro, en el `INSERT` de la cuenta. Un `CHECK`, `ck_users_privacy_policy_accepted_with_version`,
   impide la una sin la otra. Ninguna respuesta las muestra; quien muestre la fecha la muestra en hora de Colombia.
4. **Un campo por aceptación:** `POST /usuarios/registro` exige `accepted_privacy_policy_version` y deja de recibir
   `data_consent`. Enviar la versión es aceptarla, y el servicio deja la columna `data_consent` en `true`. El campo está en
   `TouristRegistration`; el booleano pasa a `UserCreateByAdmin`. Un cliente que siga enviando el booleano al registro no
   falla: se descarta, valga lo que valga.
5. **Ausente, `null`, `false` o vacía es 422. Una versión que no es la vigente es 409**
   (`PrivacyPolicyVersionNotCurrentError`), antes de leer la base y sin crear la cuenta. El cuerpo es `{"detail"}`, y su
   texto dice cuál de los dos venció. Con los dos vencidos responde el de los términos, que ya era la primera
   comprobación. En los dos casos el cliente vuelve a pedir los dos textos.
6. **Las dos columnas vacías significan "no consta aceptación".** Así quedan las cuentas que ya existían (la migración
   `b98d4f1a7c63` no toca ninguna fila), las que crea un superadmin y la del comando. `POST /usuarios/admin` y
   `bootstrap_superadmin` no cambian: siguen con el booleano (ADR-0015, punto 5).
7. **La fila `CREATE` del registro lleva las dos versiones,** la de los términos y la de la política, y nada más del alta.

## Consecuencias

- **Rompe el contrato de `POST /usuarios/registro` por segunda vez** (ADR-0025: el commit lleva `!`): un cliente que no
  envíe el campo no registra cuentas. `staging` y `main` recibirán juntos este cambio y el de ADR-0037.
- **Lo que se sirve es un borrador sin revisión legal,** y el texto no lo dice: lo dicen su versión, este ADR y el
  docstring del módulo. Lleva los datos de ASOPRADO y lo que la aplicación hace. No adapta los manuales físicos que pide
  RNF-01: eso lo hará el texto definitivo `(backlog BE-93)`.
- **El texto no promete suprimir los datos desde la aplicación,** porque borrar una cuenta es un borrado lógico
  `(backlog BE-10)`: la supresión se pide a ASOPRADO por correo. Tampoco promete plazos ni medidas de seguridad.
- **Se declara, sin resolverlo, que un superadmin acepta por otra persona:** `POST /usuarios/admin` le exige
  `data_consent: true` por el dueño de la cuenta. Esa cuenta tiene el booleano y ninguna versión.
- **`data_consent` en `true` no dice qué se aceptó ni quién lo hizo;** la constancia son las dos columnas nuevas.
- **Sin decidir:** si se vuelve a pedir la aceptación a quien no la tiene o aceptó una versión anterior
  `(backlog BE-93)`.
- Bajar la migración borra las aceptaciones guardadas.

## Alternativas consideradas

1. **Esperar el texto de ASOPRADO.** No elegida: detenía el ítem sin fecha.
2. **Rellenar las cuentas que ya existen con una versión "anterior al texto", o volver a pedirles la aceptación.** No
   elegidas: lo primero daría por aceptado lo que no consta, también en las cuentas que creó un superadmin; lo segundo
   necesita una ruta, una regla y una pantalla nuevas.
3. **Guardar cualquier versión que llegue, o que el campo sea opcional.** No elegidas: la cuenta podría decir que aceptó
   un texto que nunca se sirvió, o no decir nada.
4. **Decir cuál venció en un campo nuevo del 409.** No elegida: sería una forma de error nueva en esta API, y el cliente
   vuelve a pedir los dos textos de todos modos.
5. **Dejar `data_consent` junto a la versión en el registro.** No elegida: son dos campos para una aceptación, y el
   booleano solo podría valer `true` (ADR-0037, alternativa 2).
6. **Servir los dos textos en `GET /usuarios/terminos`.** No elegida: rompía su respuesta. RNF-01 pide un solo apartado, y
   eso es la pantalla.
7. **Dejar de pedir el booleano en `POST /usuarios/admin`.** No elegida: cambiaba el contrato de esa ruta, el comando y
   ADR-0015.
8. **El campo en `UserCreate`.** No elegida: lo heredaría `UserCreateByAdmin`, y rompería esa ruta y el comando.

## Evidencia

- `docs/deuda/BE-98/verificacion.md`: no existía nada de la política, y las cuatro sondas (exigir la versión en
  `UserCreate` rompe 55 tests; en `TouristRegistration`, 22). Las demás alternativas no se midieron.
- El contenido mínimo del texto, en la adenda de esa verificación (artículo 13 del Decreto 1377 de 2013, compilado en el
  Decreto 1074 de 2015), leído por la sesión Mentor y sin revisión legal.
