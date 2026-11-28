# ADR-0024 — El servicio devuelve datos del dominio y el router arma la respuesta

- **Estado:** aceptado (David, 28 nov 2026, al aprobar el plan de BE-65)
- **Propuesta:** Claude, `plan-redactor` (27 nov 2026), sobre la adenda de David a la verificación (27 nov, 17:27 a
  17:48)
- **Ubicación en el repo:** `docs/adr/0024-el-servicio-devuelve-datos-y-el-router-arma-la-respuesta.md`
- **Origen:** backlog BE-65; `docs/deuda/BE-65/verificacion.md` (veredicto, rincones 1 a 5 y adenda);
  `docs/deuda/BE-65/plan.md`. Relación: ADR-0003 (el servicio no conoce el transporte; los errores ya salen como
  excepciones de dominio), ADR-0015 (`app.cli` es un segundo adaptador que no quiere un `dict` pensado para HTTP),
  ADR-0023 (crea `MessageResponse`; su servicio ya devuelve `VerificationResend | None` y el router arma el cuerpo),
  ADR-0022 (la regla del enlace no cambia), ADR-0021 (la auditoría sigue donde está).

## Contexto

Siete rutas no declaraban `response_model` y devolvían el `dict` que armaba el servicio: `{"success": True,
"message": …}`, a veces con claves de más (`UID`; `cc`, `correo`, `nombre`, `apellido`). Sin schema, nada limitaba
qué claves salían y el OpenAPI las publicaba con un schema vacío. Seis funciones de servicio escribían así `success` y
el texto que lee el usuario, que son forma de una respuesta HTTP, aunque ADR-0003 ya saca el transporte de los
servicios para los errores. Un segundo adaptador, como los comandos de `app/cli/` (ADR-0015), recibiría un `dict`
pensado para la API. BE-64 ya había hecho lo contrario en su ruta: el servicio devuelve un dato y el router arma el
cuerpo con un texto constante.

## Decisión

1. **Un servicio devuelve un dato del dominio o nada:** una entidad (`User`), un `NamedTuple` (`RegistrationResult`,
   `VerificationResend`), un `bool` cuando el resultado es uno de dos casos, o `None`. Nunca un `dict` de respuesta,
   ni `success`, ni un texto para el usuario final. Un fallo sigue siendo una excepción de dominio (ADR-0003), así que
   ningún router escribe `success: False`.
2. **El router arma el cuerpo y declara su `response_model`:** un schema de salida en `app/schemas/`, sobre
   `BaseModel` o sobre otro DTO de salida, sin validadores y sin heredar de un DTO de entrada (backlog A9). El handler
   anota el retorno con el tipo que devuelve (`dict[str, …]`, como la ruta de ADR-0023); `response_model` manda en la
   validación, el filtrado y la documentación.
3. **Los textos de éxito son constantes del módulo del router**, como `RESEND_VERIFICATION_MESSAGE`; el que lleva
   datos es una plantilla con `str.format`. Se mueven sin cambiar una letra, y `success` sigue siendo `True`
   constante, porque es contrato con el cliente.
4. **Aplicación inmediata (BE-65):**

   | Función | Antes | Después | Ruta y schema |
   |---|---|---|---|
   | `verify_email_account` | `dict` | `bool`: `True` si este enlace verificó el correo | `GET /usuarios/verificar-email` · `MessageResponse` |
   | `delete_user_account` | `dict` | `User` borrado | `DELETE /usuarios/{cedula}` · `MessageResponse` |
   | `recover_user_account` | `dict` | `User` recuperado | `PATCH /usuarios/{cedula}/recuperar` · `UserRecoveryResponse` |
   | `toggle_package_status` | `dict` | `None` | `PATCH /servicios/{id}/activar` y `…/desactivar` · `MessageResponse` |
   | `soft_delete_package` | `dict` | `None` | `DELETE /servicios/{id}` · `ServiceMessageResponse` |
   | `recover_package` | `dict` | `None` | `PATCH /servicios/{id}/recuperar` · `ServiceMessageResponse` |

   El código nuevo nace así.
5. **Fuera de esta decisión:** los textos de error (`detail` de las excepciones de dominio) siguen en los servicios,
   como manda ADR-0003; `image_uploader` sigue devolviendo `{"image_urls": […]}`, que lleva solo el dato y cuya ruta
   ya declara `ServiceImageOutput` (decisión 9 de la adenda); `GET /` de `app/main.py` no declara schema (decisión 7).

## Consecuencias

- El OpenAPI documenta las siete respuestas y `response_model` deja salir solo las claves del schema. El cuerpo que
  recibe el cliente no cambia: medido byte a byte en las siete rutas (`docs/deuda/BE-65/plan.md`).
- Los servicios se prueban sobre datos (`result is True`, `result is target`) y no sobre un `dict`.
- Los textos que lee el usuario quedan repartidos: los de éxito en los routers, los de error en los servicios. Unificar
  dónde viven es trabajo de `(backlog P2)` (campo `code` estable), no de esta decisión.
- Los campos de `UserRecoveryResponse` y `ServiceMessageResponse` se llaman como las claves que ya recibe el cliente
  (`cc`, `correo`, `nombre`, `apellido`, `UID`): son contrato con el cliente, como las rutas en español que exceptúa
  AGENTS §4 (b), y renombrarlas es `(backlog P2)`.
- El orden de los campos del schema es el orden de las claves en el cuerpo; el orden del `dict` que arma el router no
  cuenta.
- Una clave que el router añada y el schema no tenga se descarta sin aviso; una que el schema pida y el `dict` no
  traiga es un 500. Por eso los tests fijan el cuerpo exacto de cada ruta.
- Una letra cambiada en un texto no la detecta la suite, que no afirma sobre texto en español (AGENTS §5); la detecta
  la verificación final del plan, que busca cada texto literal.

## Alternativas consideradas

1. **Solo `response_model`, y el servicio sigue armando el `dict`** (recomendación de la sesión Mentor). Rechazada por
   David: el servicio seguiría escribiendo la respuesta HTTP.
2. **El servicio construye el schema de salida** (`MessageResponse(...)`). El contrato de capas lo permite. Rechazada:
   el texto y `success` seguirían en el servicio.
3. **Un `Enum` de resultado para `verify_email_account`.** Rechazado por YAGNI: hay dos casos y un `bool` con su
   docstring basta; un tercer caso lo cambiaría.
4. **Nombres en inglés con `serialization_alias`** (`cedula: str = Field(serialization_alias="cc")`). Medido en una
   copia: el cuerpo sale igual byte a byte y el OpenAPI publica las claves del alias. No elegido: el `dict` del router
   tendría que usar el nombre del campo y no el de la clave (con la clave, FastAPI lanza `ResponseValidationError`: medido, un 500), y el
   cambio de nombres es de `(backlog P2)`.
5. **Los textos en un módulo compartido** (`app/api/messages.py`). Rechazado: cada texto lo usa una sola ruta y el
   precedente de ADR-0023 lo deja en su router.
6. **Que el manejador devuelva la instancia del schema** (`return MessageResponse(success=True, message=…)`) en vez
   de un `dict`. FastAPI admite las dos formas ("Response Model - Return Type"). Con la instancia, mypy marca antes de
   ejecutar una clave que falte o esté mal escrita (medido el 28 nov, con el plugin `pydantic.mypy`); con el `dict`,
   ese error es un 500 al ejecutar, que hoy atrapan los tests de cuerpo exacto. No elegida (David, 28 nov): el `dict`
   bajo `response_model` es el patrón de la ruta de ADR-0023, ya en `develop`, y lo decidido en la adenda; el schema
   valida, filtra y documenta igual lo que sale.

## Evidencia

- Verificación (27 nov): las siete rutas, las seis funciones y las tres formas, leídas en el código y con `grep`
  global; adenda con las decisiones 1 a 10.
- Plan: RED y GREEN de cada fase, compuerta completa, comparación byte a byte de las siete respuestas antes y después
  y mutantes, medidos en copias del repositorio (`docs/deuda/BE-65/plan.md`).
- FastAPI, "Response Model - Return Type" (https://fastapi.tiangolo.com/tutorial/response-model/): si una operación
  declara a la vez un tipo de retorno y `response_model`, manda `response_model`, que valida, filtra y documenta la
  salida. Leído en Context7 (`/websites/fastapi_tiangolo`, documentación vigente; FastAPI instalada 0.135.1).
- Pydantic 2.12.5, "Models · Field ordering" (https://github.com/pydantic/pydantic/blob/v2.12.5/docs/concepts/models.md): el orden
  de los campos se conserva al serializar y en el JSON Schema. Leído en Context7 (`/pydantic/pydantic`, v2.12.5).
