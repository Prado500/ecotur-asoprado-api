# ADR-0039 — Los listados de cuentas se buscan en una columna normalizada, se paginan y muestran a un admin solo turistas

- **Estado:** aceptado (David, 25 dic 2026, al aprobar el plan de BE-97)
- **Propuesta:** Claude, `plan-redactor` (25 dic 2026), sobre las decisiones de David en la adenda de la verificación de
  BE-97 (25 dic)
- **Ubicación en el repo:** `docs/adr/0039-los-listados-de-cuentas-se-buscan-paginan-y-muestran-a-un-admin-solo-turistas.md`
- **Origen:** backlog BE-97 y A8; HU-11, criterio 1 (`docs/ERS.md`). Relación: ADR-0012 (la política decide lo que depende
  del dato), ADR-0016 (el correo en minúsculas y el precedente de no usar una extensión), ADR-0021 (auditoría), ADR-0031
  (la paginación de las reservas).

## Contexto

`GET /usuarios/` devolvía todas las cuentas e ignoraba cualquier parámetro. El ERS pide buscar por nombre o correo y
filtrar por rol. Los nombres se guardan con acentos, y quien busca no siempre los escribe: `ILIKE` no los iguala, y en
SQLite, donde corre la suite, tampoco iguala "Á" con "á". Además, un admin veía a los demás admins, aunque solo puede
gestionar turistas, y esa regla se aplicaba en Python después de traer todas las filas: una página cortada en SQL
habría salido incompleta.

## Decisión

1. **Cada cuenta guarda su texto de búsqueda en `users.search_text`:** el nombre, el apellido y el correo, en ese orden y
   separados por un espacio, en minúsculas, sin acentos (la "ñ" queda como "n") y con un solo espacio entre palabras.
2. **La columna la llena el modelo `User` al guardar.** Ningún servicio la nombra, no sale en ninguna respuesta ni en la
   auditoría, y una cuenta borrada la conserva.
3. **Una búsqueda encuentra la cuenta si lo buscado, pasado por la misma regla, es un fragmento de ese texto.** `%` y `_` se
   buscan como letras. Una búsqueda vacía o de solo espacios equivale a no buscar.
4. **`GET /usuarios/` y `GET /usuarios/admin/eliminados` reciben lo mismo:** `search`, `role`, `limit` (20 por defecto, de 1 a
   100) y `offset`, todos opcionales y combinables. Un rol desconocido, una búsqueda de más de 150 caracteres o una página
   fuera de rango es 422. El orden es `id` descendente y la respuesta no trae el total.
5. **Un admin ve solo cuentas de turista en los dos listados:** ni superadmins, ni otros admins, ni la suya, que sigue en
   `GET /usuarios/mi-perfil`. Un superadmin ve los tres roles. Quien filtra por un rol que no ve recibe 200 y una lista vacía.
6. **La política dice qué roles se ven y el repositorio los recibe.** La visibilidad, el estado borrado, la búsqueda y la
   página van en la misma consulta.

## Consecuencias

- Rompe el contrato de las dos rutas: sin `limit` llegan 20 cuentas y no todas, y un admin deja de recibir admins.
- **En el despliegue que lleva esta migración,** entre que la base migra y la aplicación cambia de imagen, la versión
  anterior no llena `search_text`, que es obligatoria: crear una cuenta falla en ese intervalo y se repite después. Se
  prefiere eso a darle a la columna un valor vacío por defecto, que dejaría cuentas que ninguna búsqueda encuentra.
- SQLite y PostgreSQL comparan dos textos ya normalizados, así que la suite prueba la misma búsqueda que corre en
  producción.
- **Límites declarados.** No hay índice: cada búsqueda lee la tabla entera. Quien escriba el nombre o el correo por SQL,
  fuera del modelo, deja la columna sin poner al día. Un fragmento puede coincidir entre dos campos: `perez jose` encuentra
  a José Pérez, `jose@correo.com`. No se corrigen errores de tecleo.
- Cambiar la regla de normalización exige una migración que vuelva a llenar la columna.

## Alternativas consideradas

1. **`unaccent`, `citext` o `pg_trgm`.** No elegida por David: son extensiones que habría que habilitar en las tres bases, y
   no existen en SQLite. Es la razón con la que ADR-0016 descartó `citext`.
2. **`ILIKE` sobre las tres columnas.** No elegida: distingue los acentos y no encuentra un nombre completo.
3. **Filtrar en el cliente sobre la lista completa.** No elegida por David (24 dic): obliga a descargar todas las cuentas.
4. **No paginar.** No elegida por David: la auditoría y las reservas ya paginan.
5. **Que un admin siga viendo a los demás admins.** No elegida por David: no puede gestionarlos.
6. **Un 403 a quien filtra por un rol que no ve.** No elegida por David: la petición es válida y no hay nada que mostrarle.

## Evidencia

- `docs/deuda/BE-97/verificacion.md`: los parámetros ignorados, los acentos, los comodines y el nombre completo, medidos.
- `docs/deuda/BE-97/plan.md`: la sonda del mecanismo de la columna.
