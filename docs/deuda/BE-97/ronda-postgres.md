# Ronda de BE-97 contra PostgreSQL — 25 dic 2026

**Qué es.** La búsqueda, el rol, la visibilidad y las páginas de `GET /usuarios/` y de `GET /usuarios/admin/eliminados`,
ejecutadas contra el PostgreSQL local de David (38 cuentas reales, ya migradas a `b97e2c5a1d40`), después de las cinco
fases. La suite corre en SQLite y la ronda de la mañana cubrió la migración, no las consultas: esto es lo que el auditor
dejó como "no comprobado" (`gaps.md`, auditoría de la fase E).

**Quién hizo qué.** El guion lo escribió la sesión Mentor y lo probó antes en su contenedor, con las versiones del
repositorio (CPython 3.14.6, FastAPI 0.135.1, SQLAlchemy 2.0.48), contra una base SQLite de prueba con 42 cuentas. David
lo corrió una vez, a las 15:45, con `venv\Scripts\python.exe build\be97\ronda.py`, sobre el commit `b319439`. La
sesión leyó la salida del archivo que el guion deja.

**Cómo comprueba.** Llama a la aplicación dentro del mismo proceso, con un token que firma la propia aplicación para un
superadmin y un admin que ya existen; solo hace `SELECT` y `GET`. Cada respuesta se compara con lo esperado, calculado
aparte en Python sobre las filas de la tabla, con una copia propia de la regla de la adenda (D). No imprime nombres,
correos, cédulas ni tokens: solo ids, roles y códigos HTTP.

**Resultado.** Las 81 comprobaciones pasan. Los dos opcionales de la fase D quedan reproducidos (apartado 5): un
carácter nulo en `search` responde 500, y también en el filtro `cedula` de `GET /reservas/`; un `offset` responde 200
hasta 9223372036854775807 y 500 desde 9223372036854775808, en las cuentas y en las reservas.

## Salida literal

```text
Motor: postgresql (asyncpg) | migracion: b97e2c5a1d40
Cuentas: 38 | borradas: 8 | superadmin: 3 | admin: 7 | tourist: 28
Filas cuyo search_text no es el de la regla: ninguna
Quien consulta como superadmin: id 2
Quien consulta como admin: id 46

1. Busqueda (cada respuesta, contra lo calculado aqui sobre las filas)
  PASA  listado  superadmin search='miguel': [55, 53, 52, 50]
  PASA  papelera superadmin search='miguel': []
  PASA  listado  admin      search='miguel': [55, 53, 52, 50]
  PASA  papelera admin      search='miguel': []
  PASA  listado  superadmin search='MIGUÉL': [55, 53, 52, 50]
  PASA  papelera superadmin search='MIGUÉL': []
  PASA  listado  admin      search='MIGUÉL': [55, 53, 52, 50]
  PASA  papelera admin      search='MIGUÉL': []
  PASA  listado  superadmin search='Miguél': [55, 53, 52, 50]
  PASA  papelera superadmin search='Miguél': []
  PASA  listado  admin      search='Miguél': [55, 53, 52, 50]
  PASA  papelera admin      search='Miguél': []
  PASA  listado  superadmin search='andalucia': [75]
  PASA  papelera superadmin search='andalucia': []
  PASA  listado  admin      search='andalucia': []
  PASA  papelera admin      search='andalucia': []
  PASA  listado  superadmin search='butata': [79, 78]
  PASA  papelera superadmin search='butata': [77]
  PASA  listado  admin      search='butata': [79, 78]
  PASA  papelera admin      search='butata': [77]
  PASA  listado  superadmin search='BUTATÁ': [79, 78]
  PASA  papelera superadmin search='BUTATÁ': [77]
  PASA  listado  admin      search='BUTATÁ': [79, 78]
  PASA  papelera admin      search='BUTATÁ': [77]
  PASA  listado  superadmin search='jose manuel': [56]
  PASA  papelera superadmin search='jose manuel': [68]
  PASA  listado  admin      search='jose manuel': [56]
  PASA  papelera admin      search='jose manuel': [68]
  PASA  listado  superadmin search='nunez': []
  PASA  papelera superadmin search='nunez': []
  PASA  listado  admin      search='nunez': []
  PASA  papelera admin      search='nunez': []
  PASA  listado  superadmin search='gmail.com': [69, 67, 60, 59, 56, 55, 53, 52, 50, 44, 40, 7]
  PASA  papelera superadmin search='gmail.com': [68, 54, 45, 43]
  PASA  listado  admin      search='gmail.com': [60, 59, 56, 55, 53, 52, 50, 44, 40, 7]
  PASA  papelera admin      search='gmail.com': [68, 54, 45]
  PASA  listado  superadmin search='a_': []
  PASA  papelera superadmin search='a_': []
  PASA  listado  admin      search='a_': []
  PASA  papelera admin      search='a_': []
  PASA  listado  superadmin search='%': []
  PASA  papelera superadmin search='%': []
  PASA  listado  admin      search='%': []
  PASA  papelera admin      search='%': []
  PASA  listado  superadmin search='   ': [82, 81, 80, 79, 78, 76, 75, 74, 73, 72, 71, 70]... (20)
  PASA  papelera superadmin search='   ': [77, 68, 54, 49, 47, 45, 43, 41]
  PASA  listado  admin      search='   ': [82, 81, 80, 79, 78, 76, 74, 72, 66, 60, 59, 56]... (20)
  PASA  papelera admin      search='   ': [77, 68, 54, 47, 45, 41]
  PASA  listado  superadmin search='zzzqqq': []
  PASA  papelera superadmin search='zzzqqq': []
  PASA  listado  admin      search='zzzqqq': []
  PASA  papelera admin      search='zzzqqq': []

2. Rol y visibilidad
  PASA  listado  superadmin sin parametros: [82, 81, 80, 79, 78, 76, 75, 74, 73, 72, 71, 70]... (20)
  PASA  papelera superadmin sin parametros: [77, 68, 54, 49, 47, 45, 43, 41]
  PASA  listado  superadmin role=tourist: [82, 81, 80, 79, 78, 76, 74, 72, 66, 60, 59, 56]... (20)
  PASA  papelera superadmin role=tourist: [77, 68, 54, 47, 45, 41]
  PASA  listado  superadmin role=admin: [73, 70, 69, 67, 46]
  PASA  papelera superadmin role=admin: [49, 43]
  PASA  listado  superadmin role=superadmin: [75, 71, 2]
  PASA  papelera superadmin role=superadmin: []
  PASA  listado  superadmin role=tourist y search='jose': [82, 76, 60, 56, 55, 40, 7]
  PASA  listado  admin      sin parametros: [82, 81, 80, 79, 78, 76, 74, 72, 66, 60, 59, 56]... (20)
  PASA  papelera admin      sin parametros: [77, 68, 54, 47, 45, 41]
  PASA  listado  admin      role=tourist: [82, 81, 80, 79, 78, 76, 74, 72, 66, 60, 59, 56]... (20)
  PASA  papelera admin      role=tourist: [77, 68, 54, 47, 45, 41]
  PASA  listado  admin      role=admin: []
  PASA  papelera admin      role=admin: []
  PASA  listado  admin      role=superadmin: []
  PASA  papelera admin      role=superadmin: []
  PASA  listado  admin      role=tourist y search='jose': [82, 76, 60, 56, 55, 40, 7]

3. Paginas
  PASA  listado  superadmin de 7 en 7: 30 cuentas, sin repetir ni saltar
  PASA  papelera superadmin de 7 en 7: 8 cuentas, sin repetir ni saltar
  PASA  listado  admin      de 7 en 7: 22 cuentas, sin repetir ni saltar
  PASA  papelera admin      de 7 en 7: 6 cuentas, sin repetir ni saltar

4. Lo que debe responder 422
  PASA  {'role': 'nope'}: HTTP 422
  PASA  {'role': ''}: HTTP 422
  PASA  {'limit': 0}: HTTP 422
  PASA  {'limit': 101}: HTTP 422
  PASA  {'offset': -1}: HTTP 422
  PASA  {'search': '<151 caracteres>'}: HTTP 422
  PASA  search de 150 caracteres: HTTP 200

5. Los dos opcionales de la fase D (no cuentan como fallo: se anota lo que pasa)
  O2 listado  search=%00: HTTP 500 | DBAPIError <- Error: (sqlalchemy.dialects.postgresql.asyncpg.Error) <class 'asyncpg.exceptions.CharacterNotInRepertoireError'>: inv
  O2 papelera search=%00: HTTP 500 | DBAPIError <- Error: (sqlalchemy.dialects.postgresql.asyncpg.Error) <class 'asyncpg.exceptions.CharacterNotInRepertoireError'>: inv
  O2 listado  search='a%00b': HTTP 500 | DBAPIError <- Error: (sqlalchemy.dialects.postgresql.asyncpg.Error) <class 'asyncpg.exceptions.CharacterNotInRepertoireError'>: inv
  O3 listado  offset=2147483647: HTTP 200
  O3 listado  offset=2147483648: HTTP 200
  O3 listado  offset=9223372036854775807: HTTP 200
  O3 listado  offset=9223372036854775808: HTTP 500 | DBAPIError <- Error: (sqlalchemy.dialects.postgresql.asyncpg.Error) <class 'asyncpg.exceptions.DataError'>: invalid input for query
  O3 listado  offset=10**30: HTTP 500 | DBAPIError <- Error: (sqlalchemy.dialects.postgresql.asyncpg.Error) <class 'asyncpg.exceptions.DataError'>: invalid input for query
  O3 reservas offset=2147483648 (ya pasaba): HTTP 200
  O3 reservas offset=10**30 (ya pasaba): HTTP 500 | DBAPIError <- Error: (sqlalchemy.dialects.postgresql.asyncpg.Error) <class 'asyncpg.exceptions.DataError'>: invalid input for query
  O2 reservas cedula=%00 (ya pasaba): HTTP 500 | DBAPIError <- Error: (sqlalchemy.dialects.postgresql.asyncpg.Error) <class 'asyncpg.exceptions.CharacterNotInRepertoireError'>: inv

RESULTADO: TODO PASA
```

## Segunda corrida — 26 dic 2026, con la fase F

David corrió el mismo guion a las 09:24, sobre `7bb49e1` (la fase F, `e1d18d7`, ya ejecutada y auditada). Los apartados
1 a 4 salen idénticos, línea por línea, a los de la primera corrida (comparados por la sesión Mentor con un
programa, sin contar los finales de línea). El apartado 5 cambia: lo que respondía 500 responde 422.

```text
5. Los dos opcionales de la fase D (no cuentan como fallo: se anota lo que pasa)
  O2 listado  search=%00: HTTP 422
  O2 papelera search=%00: HTTP 422
  O2 listado  search='a%00b': HTTP 422
  O3 listado  offset=2147483647: HTTP 200
  O3 listado  offset=2147483648: HTTP 200
  O3 listado  offset=9223372036854775807: HTTP 200
  O3 listado  offset=9223372036854775808: HTTP 422
  O3 listado  offset=10**30: HTTP 422
  O3 reservas offset=2147483648 (ya pasaba): HTTP 200
  O3 reservas offset=10**30 (ya pasaba): HTTP 422
  O2 reservas cedula=%00 (ya pasaba): HTTP 422

RESULTADO: TODO PASA
```

## El guion

Vive fuera de git (`build/` está ignorada); se copia aquí para que la ronda se pueda repetir.

```python
"""Ronda de BE-97 contra la base que la aplicación tiene configurada (solo lectura).

Qué hace: llama a GET /usuarios/ y a GET /usuarios/admin/eliminados dentro del mismo proceso
(sin levantar un servidor), con un token que firma la propia aplicación para una cuenta de
superadmin y otra de admin que ya existen, y compara cada respuesta con lo que se espera,
calculado aquí en Python sobre las filas de la tabla, con una copia propia de la regla.

Qué no hace: no escribe en la base (solo SELECT y GET), no pide ni imprime ninguna contraseña
ni ningún token, y no imprime nombres, correos ni cédulas: solo ids, roles y códigos HTTP.

Uso, desde la raíz del repositorio:  venv\\Scripts\\python.exe build\\be97\\ronda.py
La salida queda también en build/be97/salida.txt.
"""

import asyncio
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import httpx  # noqa: E402
from sqlalchemy import select, text  # noqa: E402

from app.core.security import create_access_token  # noqa: E402
from app.db.database import AsyncSessionLocal, engine  # noqa: E402
from app.main import app  # noqa: E402
from app.models.user import User, UserRole  # noqa: E402

engine.echo = False
OUT = Path(__file__).resolve().parent / "salida.txt"
LINES: list[str] = []
FAILS: list[str] = []


def say(line: str = "") -> None:
    LINES.append(line)
    print(line.encode("ascii", "backslashreplace").decode("ascii"))


def norm(value: str) -> str:
    """Copia propia de la regla de la adenda (D): minúsculas, sin acentos, un espacio."""
    decomposed = unicodedata.normalize("NFD", value.casefold())
    return " ".join("".join(c for c in decomposed if unicodedata.category(c) != "Mn").split())


def expected(rows, viewer_role, *, deleted, search=None, role=None, limit=20, offset=0):
    visible = set(UserRole) if viewer_role == UserRole.superadmin else {UserRole.tourist}
    if role is not None:
        visible &= {UserRole(role)}
    fragment = norm(search or "")
    ids = [
        r.id
        for r in rows
        if r.role in visible
        and (r.deleted_at is not None) == deleted
        and (not fragment or fragment in norm(f"{r.first_name} {r.last_name} {r.email}"))
    ]
    ids.sort(reverse=True)
    return ids[offset : offset + limit]


async def main() -> int:
    async with AsyncSessionLocal() as session:
        version = (await session.execute(text("SELECT version_num FROM alembic_version"))).scalar()
        rows = list((await session.execute(select(User))).scalars().all())
    by_cedula = {r.cedula: r for r in rows}
    say(f"Motor: {engine.dialect.name} ({engine.dialect.driver}) | migracion: {version}")
    say(
        f"Cuentas: {len(rows)} | borradas: {sum(r.deleted_at is not None for r in rows)} | "
        + " | ".join(f"{role.value}: {sum(r.role == role for r in rows)}" for role in UserRole)
    )
    stale = [r.id for r in rows if r.search_text != norm(f"{r.first_name} {r.last_name} {r.email}")]
    say(f"Filas cuyo search_text no es el de la regla: {stale or 'ninguna'}")
    if stale:
        FAILS.append("search_text desactualizado")

    def pick(role):
        usable = [r for r in rows if r.role == role and r.is_active and r.deleted_at is None]
        return min(usable, key=lambda r: r.id) if usable else None

    viewers = {"superadmin": pick(UserRole.superadmin), "admin": pick(UserRole.admin)}
    for name, viewer in viewers.items():
        say(f"Quien consulta como {name}: " + (f"id {viewer.id}" if viewer else "NO HAY cuenta activa"))
    headers = {
        name: {"Authorization": "Bearer " + create_access_token({"sub": v.email, "role": v.role.value})}
        for name, v in viewers.items()
        if v
    }
    if "superadmin" not in headers:
        say("Sin superadmin activo no se puede hacer la ronda.")
        return 2

    transport = httpx.ASGITransport(app=app, raise_app_exceptions=False)
    async with httpx.AsyncClient(transport=transport, base_url="http://ronda") as client:

        async def get(path, who, params):
            return await client.get(path, params=params, headers=headers[who])

        async def check(label, path, who, params, *, deleted):
            response = await get(path, who, params)
            want = expected(rows, viewers[who].role, deleted=deleted, **params)
            got = (
                [by_cedula[item["cedula"]].id for item in response.json()]
                if response.status_code == 200
                else f"HTTP {response.status_code}"
            )
            ok = got == want
            if not ok:
                FAILS.append(label)
            shown = got if isinstance(got, str) or len(got) <= 12 else f"{got[:12]}... ({len(got)})"
            say(f"  {'PASA ' if ok else 'FALLA'} {label}: {shown}" + ("" if ok else f" | esperado {want}"))

        directory, trash = "/usuarios/", "/usuarios/admin/eliminados"
        say()
        say("1. Busqueda (cada respuesta, contra lo calculado aqui sobre las filas)")
        terms = ["miguel", "MIGUÉL", "Miguél", "andalucia", "butata", "BUTATÁ", "jose manuel",
                 "nunez", "gmail.com", "a_", "%", "   ", "zzzqqq"]
        for term in terms:
            for who in headers:
                await check(f"listado  {who:<10} search={term!r}", directory, who, {"search": term}, deleted=False)
                await check(f"papelera {who:<10} search={term!r}", trash, who, {"search": term}, deleted=True)

        say()
        say("2. Rol y visibilidad")
        for who in headers:
            await check(f"listado  {who:<10} sin parametros", directory, who, {}, deleted=False)
            await check(f"papelera {who:<10} sin parametros", trash, who, {}, deleted=True)
            for role in ("tourist", "admin", "superadmin"):
                await check(f"listado  {who:<10} role={role}", directory, who, {"role": role}, deleted=False)
                await check(f"papelera {who:<10} role={role}", trash, who, {"role": role}, deleted=True)
            await check(f"listado  {who:<10} role=tourist y search='jose'", directory, who,
                        {"role": "tourist", "search": "jose"}, deleted=False)

        say()
        say("3. Paginas")
        for who in headers:
            for path, deleted, name in ((directory, False, "listado "), (trash, True, "papelera")):
                everything = expected(rows, viewers[who].role, deleted=deleted, limit=10**6)
                walked, offset = [], 0
                while True:
                    response = await get(path, who, {"limit": 7, "offset": offset})
                    page = [by_cedula[item["cedula"]].id for item in response.json()]
                    walked += page
                    offset += 7
                    if len(page) < 7:
                        break
                ok = walked == everything
                if not ok:
                    FAILS.append(f"paginas {name} {who}")
                say(f"  {'PASA ' if ok else 'FALLA'} {name} {who:<10} de 7 en 7: {len(walked)} cuentas, "
                    f"{'sin repetir ni saltar' if ok else f'esperado {everything}, llego {walked}'}")

        say()
        say("4. Lo que debe responder 422")
        for params in ({"role": "nope"}, {"role": ""}, {"limit": 0}, {"limit": 101}, {"offset": -1},
                       {"search": "a" * 151}):
            response = await get(directory, "superadmin", params)
            ok = response.status_code == 422
            if not ok:
                FAILS.append(f"422 {params}")
            label = {k: (v if len(str(v)) < 20 else f"<{len(v)} caracteres>") for k, v in params.items()}
            say(f"  {'PASA ' if ok else 'FALLA'} {label}: HTTP {response.status_code}")
        response = await get(directory, "superadmin", {"search": "a" * 150})
        say(f"  {'PASA ' if response.status_code == 200 else 'FALLA'} search de 150 caracteres: HTTP {response.status_code}")

        say()
        say("5. Los dos opcionales de la fase D (no cuentan como fallo: se anota lo que pasa)")
        probes = [
            ("O2 listado  search=%00", directory, {"search": "\x00"}),
            ("O2 papelera search=%00", trash, {"search": "\x00"}),
            ("O2 listado  search='a%00b'", directory, {"search": "a\x00b"}),
            ("O3 listado  offset=2147483647", directory, {"offset": 2**31 - 1}),
            ("O3 listado  offset=2147483648", directory, {"offset": 2**31}),
            ("O3 listado  offset=9223372036854775807", directory, {"offset": 2**63 - 1}),
            ("O3 listado  offset=9223372036854775808", directory, {"offset": 2**63}),
            ("O3 listado  offset=10**30", directory, {"offset": 10**30}),
            ("O3 reservas offset=2147483648 (ya pasaba)", "/reservas/", {"offset": 2**31}),
            ("O3 reservas offset=10**30 (ya pasaba)", "/reservas/", {"offset": 10**30}),
            ("O2 reservas cedula=%00 (ya pasaba)", "/reservas/", {"cedula": "\x00"}),
        ]
        for label, path, params in probes:
            response = await get(path, "superadmin", params)
            detail = ""
            if response.status_code >= 500:
                raising = httpx.ASGITransport(app=app, raise_app_exceptions=True)
                async with httpx.AsyncClient(transport=raising, base_url="http://ronda") as loud:
                    try:
                        await loud.get(path, params=params, headers=headers["superadmin"])
                    except Exception as exc:  # noqa: BLE001 - the probe reports whatever the app raised
                        cause = exc.__cause__ or exc.__context__
                        names = [type(exc).__name__] + ([type(cause).__name__] if cause else [])
                        detail = " | " + " <- ".join(names) + ": " + str(exc).splitlines()[0][:110]
            say(f"  {label}: HTTP {response.status_code}{detail}")

    await engine.dispose()
    say()
    say("RESULTADO: " + ("TODO PASA" if not FAILS else f"{len(FAILS)} FALLAS: {FAILS}"))
    return 1 if FAILS else 0


if __name__ == "__main__":
    code = asyncio.run(main())
    OUT.write_text("\n".join(LINES) + "\n", encoding="utf-8")
    sys.exit(code)
```
