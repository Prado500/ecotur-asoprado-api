# Ecotur-ASOPRADO API - Backend Architecture (v0.3.0)

##  Project Context

This repository hosts the transactional backend for **Ecotur-ASOPRADO**, a web and mobile digital ecosystem developed as a degree project to diversify and manage the tourist offerings of the land adaptation district of Prado, Tolima. The architecture was designed under the **Clean Architecture** standard, prioritizing scalability, asynchronous performance, and information security.

###  Scope & Evolution: From v0.2.0 to v0.3.0 (28 Nov 2026)

Minor version under [Semantic Versioning](https://semver.org/), pre-released to `staging` on 28 Nov 2026 and not yet published to `main`; `develop` already carries the next one, `0.4.0.dev0` (ADR-0025). The project is still in initial development (`0.y.z`), so the minor number goes up with each version that adds functionality or changes a contract. Each decision below has its record in `docs/adr/`.

**New**

* **`POST /usuarios/reenviar-verificacion`** (public): a tourist who has not verified their email asks for a new link. It always answers 200 with the same body, whether or not an email is sent, and waits at least 60 seconds between two links (ADR-0023).
* **First superadmin by operator command:** `python -m app.cli.bootstrap_superadmin`, run once per environment. It is not an HTTP route and does not run at start-up (ADR-0015).
* **Configuration validated at start-up:** one `Settings` class reads every environment variable. Six are required (`DATABASE_URL`, `JWT_SECRET_KEY`, `MAIL_USERNAME`, `MAIL_PASSWORD`, `AZURE_STORAGE_CONNECTION_STRING`, `PAYMENT_EVENTS_SECRET`); if one is missing the app does not start (ADR-0013). With `PAYMENT_GATEWAY=wompi`, Wompi's three keys are required too (ADR-0035).
* **Every route of the routers declares its response schema** in the OpenAPI. Services return domain data and routers build the answer (ADR-0024).

**Changed contracts**

* **Email verification:** the `users` table has a new column, `email_verified_at`, which stores the date and time when the tourist verified their email; it is empty until they open the link. The first time the link is opened, the API fills that column, activates the account and answers 200 with "Cuenta verificada exitosamente. Ya puede iniciar sesión.". If the same link is opened again before it expires (15 minutes), the API finds the column filled, does not modify the account and answers 200 with "Su correo ya fue verificado.". Before v0.3.0, that second click activated the account again, even if an administrator had deactivated it after the first one (ADR-0022).
* **Audit log:** an update records only the fields that changed, as `{"field": {"old": ..., "new": ...}}`, and a request that changes nothing leaves no row. Rows written before keep the previous format (ADR-0021).
* **Partial updates:** an explicit `null` on a field whose column does not admit it answers 422; it was 409 (ADR-0020).
* **Administrative accounts** cannot delete or deactivate themselves: 403, it was 200. A superadmin can reactivate another superadmin, and nothing else between peers (ADR-0017, ADR-0018, ADR-0019).
* **`POST /usuarios/admin`** has a superadmin guard: an admin gets 403 before the body is validated (ADR-0012).
* **Only access tokens open protected routes;** an email-verification token is rejected with 401.
* **Emails** are stored and returned in lowercase, and the database enforces it (ADR-0016).
* **Package prices** are written with two decimals in every answer (`"50000.00"`).
* **Images:** `PUT /servicios/{id}` answers 400 when an image URL is outside the project's CDN, and storage failures answer 400, 415 or 503 instead of a generic 500 (ADR-0006).

**Database:** three migrations since v0.2.0: `b51f3c9e2a64` (lowercase emails; it stops if a stored email has uppercase letters), `e50a7c3d9b12` (`email_verified_at`) and `a64d0c2e7f15` (`verification_sent_at`).

**Quality:** `scripts/check.py` (ruff format, ruff, mypy, import-linter, docs coherence, pytest with coverage) runs in CI with nothing tolerated, and every dependency version is pinned in `constraints.txt` (ADR-0014). At this version: 866 tests, 98.74 % coverage.

###  Scope & Evolution: From v0.1.0 to v0.2.0

This major release consolidates the transition from the base MVP (Sprint 1) to a robust, enterprise-grade architecture (Sprint 4) encompassing Data Governance, Cloud Storage, and advanced Role-Based Access Control (RBAC).

* **HU-10 (Identity Verification):** Implementation of mandatory national ID (Cédula) validation for tourists. The system now enforces a Zero-Trust onboarding flow where accounts are created as `is_active=False`. Activation requires verification via an ephemeral JWT (15 minutes) dispatched asynchronously via email; since v0.3.0, opening the same link again changes nothing, see above.
* **HU-11 (Data Governance & Soft Delete):** Eradicated physical `DELETE` statements from the database to maintain historical reservation integrity. Implemented a strict Soft Delete pattern (`is_active`, `deleted_at`) with dedicated REST operations for a Recycle Bin and hierarchical account recovery.
* **HU-12 (Multimedia Cloud CDN):** Transitioned from plaintext URL storage to an Asynchronous Media Staging architecture. The system now receives binary chunks (`multipart/form-data`) in an ephemeral Azure Blob container, returning staging URLs to the frontend. A concurrent I/O reconciliation algorithm executes "Copy & Delete" patterns to promote blobs to permanent storage via strict JSON contracts (`application/json`).


* **HU-13 (Transactional Robustness):** Enforced strict financial precision limits (`base_price` >= 40,000 COP) and integrated global exception handlers to translate database Integrity Errors (HTTP 409) and Pydantic validation errors (HTTP 422) into sanitized responses.
* **Audit Trail Ecosystem:** Engineered a JSONB-based audit log repository to silently intercept and persist structural or state mutations triggered by administrative personnel across all domain entities, preventing O(N) memory exhaustion via limit-offset pagination.
* **CI/CD Refactoring:** Decoupled pipelines to inject a Pytest Quality Gate requiring 100% success on PRs before enabling merges. Replaced Azure ARM deployments with webhook-based asynchronous triggers to bypass Entra ID tenant restrictions.

---

##  Architectural Decisions & Component Interrelation

The architecture strictly enforces the **Separation of Concerns (SoC)** through modern Python packaging (`pyproject.toml`) and Inversion of Control (IoC):

1. **Slim Controllers (`app/api/routers/`)**: Endpoints are decoupled from the database. They receive HTTP requests, parse tokens, and immediately delegate payloads to the Service layer.
2. **Business Logic Layer (`app/services/`)**: Validates complex domain rules. For instance, the `UserService` enforces a 3-tier Hybrid RBAC algorithm (Superadmin -> Admin -> Tourist) ensuring strict precedence policies for U+D operations.
3. **Data Access Layer (`app/repositories/`)**: The only layer containing SQLAlchemy 2.0 instructions. It shields the business logic from direct SQL dialects and handles ORM relationships.


4. **Asynchronous I/O Delegation (`app/core/`)**: External network egress (SMTP emails, Azure Blob Storage uploads) is dispatched concurrently via `asyncio.gather` and FastAPI `BackgroundTasks` to prevent blocking the main event loop.

---

##  Directory Structure (Clean Architecture)

```text
📦 ECOTUR-ASOPRADO
 ┣ 📂 .azure-pipelines/  # CI/CD flow definition (Pipeline as Code)
 ┣ 📂 alembic/           # Database version control and scripts
 ┣ 📂 app/               # Main application source code
 ┃ ┣ 📂 adapters/        # Payment gateways behind the port of the services: the fake one and Wompi
 ┃ ┣ 📂 api/             # Routers (Slim Controllers) and Dependency Injection
 ┃ ┣ 📂 cli/             # Commands run by an operator or a scheduler (a second adapter next to HTTP)
 ┃ ┣ 📂 core/            # Global configs, security (JWT), storage clients, and emails
 ┃ ┣ 📂 db/              # Central metadata directory (SQLAlchemy 2.0 DeclarativeBase)
 ┃ ┣ 📂 models/          # Entities and relational mapping (ORM)
 ┃ ┣ 📂 repositories/    # Data Access Layer (Isolated SQL queries)
 ┃ ┣ 📂 schemas/         # Input/output validators and DTOs (Pydantic)
 ┃ ┣ 📂 services/        # Business Logic Layer and transactional rules
 ┃ ┗ 📜 main.py          # FastAPI application entry point with global exception handlers
 ┣ 📂 docs/              # Context, plan, backlog, decision records (ADR) and daily logs
 ┣ 📂 scripts/           # Quality gate (`check.py`) and docs coherence check
 ┣ 📂 tests/             # Automated Pytest suite (Async Mocks, SQLite In-Memory)
 ┣ 📜 .python-version    # Strict project runtime declaration (3.14, ADR-0004)
 ┣ 📜 alembic.ini        # Native migration engine config
 ┣ 📜 docker-compose.yml # Local services orchestration (API + DB)
 ┣ 📜 constraints.txt    # Exact version of every installed dependency (ADR-0014)
 ┣ 📜 Dockerfile         # Container image build recipe
 ┣ 📜 pyproject.toml     # Modern dependency management and configuration (PEP 518)
 ┗ 📜 .env.example       # Secure environment variables template

```

---

##  Deployed Environments (CI/CD - Azure DevOps)

| Environment | Branch | API Base URL |
| --- | --- | --- |
| **Development (DEV)** | `develop` | `[https://api-ecoturasoprado-dev-f2aaejf9cdc0e3er.canadacentral-01.azurewebsites.net](https://api-ecoturasoprado-dev-f2aaejf9cdc0e3er.canadacentral-01.azurewebsites.net)`<br> |
| **Staging (STG)** | `staging` | `[https://api-ecoturasoprado-stg-gxb5bxcmcub3ftfx.canadacentral-01.azurewebsites.net](https://api-ecoturasoprado-stg-gxb5bxcmcub3ftfx.canadacentral-01.azurewebsites.net)`<br> |
| **Production (MAIN)** | `main` | `[https://api-ecoturasoprado-main-bucve5dfdfbnffgh.canadacentral-01.azurewebsites.net](https://api-ecoturasoprado-main-bucve5dfdfbnffgh.canadacentral-01.azurewebsites.net)`<br> |

### Scheduled task: expire unpaid reservations

Every 10 minutes an Azure Container Apps job runs `expire-reservations`, apart from the Web App: it marks `expired` every `pending` reservation whose payment window ended, with an audit row by `system` (ADR-0032). An operator creates one job per environment, once the CD has migrated the reservations schema there and published an image that carries the command (today, only `develop`); it is not a step of the CD. From Azure Cloud Shell, in Bash, block by block:

In every Cloud Shell session, before any step (its variables are lost when it closes):

```bash
RG="<resource-group>"
```

1. The Container Apps environment, one for all the jobs: it is created once. Without `--environment-mode`, Azure creates an "express" one, which does not admit jobs. That argument comes with the `containerapp` extension of the CLI (in preview), which a new Cloud Shell session does not bring.

```bash
az extension add --name containerapp --upgrade
az containerapp env create --name env-ecotur-jobs --resource-group "$RG" \
  --location canadacentral --logs-destination none --environment-mode WorkloadProfiles \
  --query properties.provisioningState -o tsv
```

2. The `DATABASE_URL` of that environment's Web App (with `ssl=`, never `sslmode=`): paste it and press Enter; nothing is shown.

```bash
read -rs DBURL
```

3. The job. For another environment, change its name, the tag of the image and the URL.

```bash
az containerapp job create --name job-expire-reservations-dev --resource-group "$RG" \
  --environment env-ecotur-jobs --trigger-type Schedule --cron-expression "*/10 * * * *" \
  --replica-timeout 300 --replica-retry-limit 0 \
  --image "docker.io/daldeoscoder/ecotur-api:develop" --cpu 0.25 --memory 0.5Gi \
  --secrets "db-url=$DBURL" --env-vars "DATABASE_URL=secretref:db-url" \
  --command expire-reservations --query properties.provisioningState -o tsv
unset DBURL
```

4. Its history. Nobody is alerted when a run fails: here it says `Failed`. The list brings the most recent runs (20), not all of them.

```bash
az containerapp job execution list --name job-expire-reservations-dev --resource-group "$RG" -o table
```

Shortly after each run, this count is 0:

```sql
SELECT count(*) FROM reservations WHERE status = 'pending' AND expires_at <= now();
```

The `develop` job was created with these blocks on 16 Dec 2026; on 17 Dec its runs ended in `Succeeded` every 10 minutes, and it expired a reservation left unpaid in `develop`, with its audit row by `system`. The jobs of `staging` and `main` have not been created. A cron with fixed hours is read in UTC. The logs are off, so a failed run leaves no output: run the command by hand to see its error (`docker run --rm -e DATABASE_URL=... <image> expire-reservations`, or locally `python -m app.cli.expire_reservations`). If the job stops, no answer of the API is wrong: every reader decides by the clock (ADR-0028), and the next booking marks what is overdue.

### Payments: use Wompi in an environment

`PAYMENT_GATEWAY` names the gateway of each environment (ADR-0034, ADR-0035): `fake`, the default, charges nothing and calls nobody; `wompi` takes the tourist to Wompi's Web Checkout. To use Wompi, with its panel in the mode that matches (Sandbox for tests):

1. Set four variables in that environment, with the keys of "Desarrollo > Programadores". They are secrets, except the public key, and never go in the repository. The private key is not used.

| Variable | Value | Prefix in Sandbox |
| --- | --- | --- |
| `PAYMENT_GATEWAY` | `wompi` | |
| `WOMPI_PUBLIC_KEY` | Public key | `pub_test_` |
| `WOMPI_INTEGRITY_SECRET` | Integrity secret: signs the payment page | `test_integrity_` |
| `WOMPI_EVENTS_SECRET` | Events secret: signs the notices | `test_events_` |

2. In the same panel, set the events URL to `<API Base URL>/pagos/eventos`. Wompi keeps one URL for Sandbox and one for Production, so Sandbox notifies a single environment at a time.
3. Set `FRONTEND_URL` to the base of the client as the browser opens it, ending in `/#` if its routes carry a hash (`https://client.example/#`): the app never adds it. Wompi's page brings the tourist back to that address plus `/mis-reservas/` and the id of the reservation, so a wrong one leads to a page that does not exist, and nothing warns about it (ADR-0046).

If a key is missing, is in the place of another or belongs to another mode than the other two, the app does not start and the error names the variable, never its value. `PAYMENT_EVENTS_SECRET` is still required: it signs the notices of the fake gateway, and Wompi's are never checked with it.

`PAYMENT_RETURN_ENABLED` says whether Wompi's page brings the tourist back. It is on by default, and a deployed environment does not set it. It is turned off (`false`) where the client runs on `localhost`, because Wompi answers 403 to that return; the payment page then goes without a way back. With `PAYMENT_GATEWAY=wompi`, the return on and `FRONTEND_URL` on `localhost` (its default) or `127.0.0.1`, the app does not start, and the error names both variables, never their values.

---

##  Tech Stack

* **Language:** Python 3.14 — a single version across local, CI and production (`docs/adr/0004`)


* **Framework:** FastAPI (Asynchronous)


* **ORM:** SQLAlchemy 2.0


* **Data Validation:** Pydantic V2


* **Migrations:** Alembic


* **Database:** PostgreSQL


* **Cloud Storage:** Azure Blob Storage SDK (`azure-storage-blob`)
* **Testing:** Pytest, pytest-asyncio, httpx, aiosqlite
* **Quality gate:** `scripts/check.py` runs ruff, mypy, import-linter, the docs check and pytest-cov from one entry point, always with the Python of the virtual environment (`pip install -e ".[test,dev]" -c constraints.txt`). Project rules for humans and agents live in `AGENTS.md`; state, plan, backlog and decisions in `docs/`.
* **Containers:** Docker & Docker Compose



---

##  Local Setup & Execution

**1. Clone the repository**

```bash
git clone https://github.com/Prado500/ecotur-asoprado-api
cd ecotur-asoprado-backend

```

**2. Environment Variables**
Create a `.env` file in the project root by copying the `.env.example` structure and assigning the local credentials.

**3. Run with Docker (Recommended)**

```bash
docker-compose up -d --build

```

Once up and running, initialize the database by executing the migrations:

```bash
docker-compose exec web alembic upgrade head

```

**4. Ignore the formatting commits in `git blame` (optional)**
Run `git config blame.ignoreRevsFile .git-blame-ignore-revs` once per clone, so `git blame` skips the mass-formatting commits listed in that file (PR #70) and points at the real author of each line.

---

##  Main Endpoints and Payloads

###  Public Routes

* **`GET /usuarios/terminos`**: The current terms and conditions: `version` and `text` (plain text). The client shows the text and sends the version back when registering.
* **`GET /usuarios/politica-de-datos`**: The current personal data policy: `version` and `text` (plain text), used like the terms (ADR-0040).
* **`POST /usuarios/registro`**: Registration enforcing national ID (`cedula`) and triggering the asynchronous verification email. `accepted_terms_version` and `accepted_privacy_policy_version` are the versions of the two texts the client showed and the tourist accepted: without either of them, 422; with one that is not the current one, 409. No account is created in either case (ADR-0037, ADR-0040).


* **`POST /usuarios/login`**: Returns HTTP 403 if the user is inactive or HTTP 401 for invalid credentials.
* **`POST /usuarios/reenviar-verificacion`**: Asks for a new verification link; always answers 200 with the same body.
* **`POST /usuarios/recuperar-contrasena`**: Asks for a link to replace a forgotten password: `{"email": "..."}`. It always answers 200 with the same body, whether or not the account exists. Every account that is not deleted gets the link, whatever its role, active or not, with at least 60 seconds between two (ADR-0048).
* **`POST /usuarios/restablecer-contrasena`**: Sets the new password with the `token` of that link, which lasts 15 minutes and works once: `{"token": "...", "new_password": "..."}`. It closes every open session of the account, opens none, does not activate an inactive account, and a notice goes to its email. A used, an expired and a false link answer the same 400, never 401. 422 if the password breaks the registration rules or is longer than 72 bytes (ADR-0048).
* **`GET /servicios/`**: Public catalog (automatically omits soft-deleted services via ORM filters).
* **`GET /servicios/{id}/disponibilidad?date_from=2027-01-01&date_to=2027-01-31`**: The days of the range a package can be booked on, as a list of dates. Days before its lead time or more than 365 days ahead are left out, not refused; an inactive package, or one with no free day, answers `[]`; a package in the recycle bin answers 404; a range that ends before it starts, 422. It only reads (ADR-0031).
* **`POST /servicios/{id}/vistas`**: The client says that someone opened a package, once per opening. No token and no body: it answers 204 and never gives the count. An inactive package answers 409, and one in the recycle bin, or an unknown one, 404; neither counts. The client does not call it when the session is an admin's or a superadmin's, and nothing limits the calls, so the count can be inflated (ADR-0044).
* **`POST /pagos/eventos`**: The webhook: the payment gateway notifies here the result of a payment, never the client. No token: the gateway signs each notice. One without a valid signature, or that cannot be read, answers 400 and changes nothing; every other answers 200, also a repeated one, one of a payment nobody started and one that is not about a payment. Each transaction of the gateway is kept in a row of its own and counts once, also a payment made again on the page of a refused one (ADR-0034, ADR-0035, ADR-0036).

**Payload Example (`/usuarios/registro`):**

```json
{
  "email": "mario.turista@rutadelarroz.com",
  "first_name": "Mario",
  "last_name": "Pacheco",
  "phone": "3111111111",
  "cedula": "1002345678",
  "password": "Ciscocisco123",
  "accepted_terms_version": "borrador-2",
  "accepted_privacy_policy_version": "borrador-4"
}

```

###  Private Routes (Require Bearer Token)

* **`GET /usuarios/mi-perfil`**: Returns specific profile data (Authenticated Users).


* **`POST /upload-images/`**: Accepts `List[UploadFile]` up to 10 files and returns an array of ephemeral CDN URLs (Admins Only).
* **`POST /servicios/`**: Creates a package consuming the staging URLs returned by the endpoint above (Admins Only).


* **`GET /auditoria/?entity_name=User&action=UPDATE&date_from=2026-12-01&date_to=2026-12-31`**: The audit trail, newest first (Admins/Superadmins Only). Optional parameters that combine: `performed_by` (the cedula of who made the change, or `system`), `entity_name` (`User`, `TouristService`, `Reservation` or `PaymentAttempt`), `entity_id`, `action`, `date_from` and `date_to` (days in Colombia, both included), `limit` (20 by default, 1 to 100) and `offset`. An admin does not see the changes to admin or superadmin accounts, their own included (ADR-0041).
* **`GET /usuarios/?search=nunez&role=tourist&limit=20&offset=0`**: The accounts, newest first (Admins/Superadmins Only). Four optional parameters that combine: `search` finds a fragment of the full name or the email, whatever the case and the accents; `role`; and the page, `limit` (20 by default, 1 to 100) and `offset`. An admin sees only tourists, so any other role answers `[]` (ADR-0039).
* **`GET /usuarios/admin/eliminados`**: Retrieves the directory of soft-deleted accounts, with the same four parameters and the same visibility (Admins/Superadmins Only).
* **`PATCH /usuarios/{cedula}`**: Updates only the fields sent of an account (Authenticated Users). An admin or a superadmin changes a tourist's email; a superadmin, an admin's and their own. A tourist or an admin who sends another email for their own account gets 403 and nothing is saved; sending the one it already has passes. A tourist whose email was changed is left inactive until they open the verification link sent to the new one. Two accounts get no link and end up inactive: one that the same request deactivates, verified or not, and a verified one that an administrator had already deactivated; the latter does get it if the request sends `is_active: true` (ADR-0048).

**Payload Example (`/servicios/`):**

```json
{
  "name": "Ruta de la Cascada Prado",
  "description": "Detalle exhaustivo de la experiencia de ecoturismo...",
  "category": "recreacional",
  "base_price": 85000.00,
  "party_size": 15,
  "min_lead_days": 3,
  "is_available": true,
  "availability_mode": "date_ranges",
  "availability_windows": [
    {"start_date": "2027-01-08", "end_date": "2027-01-17"},
    {"start_date": "2027-03-20", "end_date": "2027-03-20"}
  ],
  "image_urls": [
    "https://ecoturasopradocdn.blob.core.windows.net/temp-ecotur-images/uuid-1.jpg",
    "https://ecoturasopradocdn.blob.core.windows.net/temp-ecotur-images/uuid-2.jpg"
  ]
}

```

`availability_mode` is required: `always` (any day, no windows) or `date_ranges` (only the days of its windows, at least one). A window includes both ends, a single date is a one-day window, and two windows never share a day. A request cannot add a day before today or more than 365 days ahead, in Colombian time. `PUT /servicios/{id}` takes the whole list as it must stay (ADR-0027). `min_lead_days` is optional: how many days ahead a tourist must book, from 1 to 365; without it, a new package gets 1. A request that sets it and leaves the package with no day to book answers 409 (ADR-0038).

* **`POST /reservas/`**: A tourist books a package on a date (Tourists Only: an admin or a superadmin gets 403).

**Payload Example (`/reservas/`):**

```json
{
  "service_id": 12,
  "reservation_date": "2027-01-10"
}
```

The answer (201) is the `pending` reservation, with the tourist's `cedula`, the package's price and party size frozen, and `expires_at`, the instant (UTC) its payment window ends; the window's length is the `RESERVATION_PAYMENT_MINUTES` setting. The date must be past the package's lead time (`min_lead_days`) and at most 365 days ahead, in Colombian time (400). A package in the recycle bin answers 404, as one that does not exist. The package must be active and offer the date; a tourist holds one unpaid reservation at a time; one who let `UNPAID_RESERVATIONS_LIMIT` reservations expire unpaid within `UNPAID_RESERVATIONS_WINDOW_HOURS` hours waits; a date held by another live reservation is taken (all 409, ADR-0029). `PUT /servicios/{id}` also answers `reservations_left_outside`: the live reservations, from today on, on dates the package no longer offers (ADR-0028).

* **`POST /reservas/{reservation_id}/pagos`**: Starts paying one of the caller's own `pending` reservations (Tourists Only). No body. It answers 201 with a new attempt, or 200 with the same body if one still waits for its result: treat both alike.

**Answer Example (`/reservas/{reservation_id}/pagos`):**

```json
{
  "reference": "0f8fad5bd9cb469fa16570867728950e",
  "status": "pending",
  "amount": "85000.00",
  "expires_at": "2026-12-21T15:30:00Z",
  "checkout_url": "https://checkout.wompi.co/p/?public-key=..."
}
```

The client takes the tourist to `checkout_url` as it is: its data is signed. `expires_at` is the instant (UTC) the reservation's payment window ends. The result does not come back in this answer nor when the tourist returns: it reaches the webhook, and `GET /reservas/mias` shows it. After a declined payment, calling again starts another attempt while the reservation is alive. A reservation that is paid, cancelled or expired, or whose package no longer offers its date, answers 409; one that does not exist or is another tourist's, 404 (ADR-0034).

With the return on, Wompi offers the tourist to go back to that reservation in the client, `<FRONTEND_URL>/mis-reservas/<reservation id>?id=<transaction id>`, after an approved payment and after a declined one. Going back is not having paid: the signed notice decides, and it may arrive after the tourist. The client looks for that `id` in `GET /reservas/mias/{reservation_id}`; while it is not there, the payment is still being confirmed (ADR-0046).

* **`GET /reservas/mias?group=all&status=confirmed&date_from=2027-01-01&date_to=2027-01-31`**: The caller's own reservations (Tourists Only), with optional parameters that combine: `group`, `status` (`pending`, `confirmed`, `cancelled` or `expired`) and the day of the service (`date_from`, `date_to`, both included). Groups: `upcoming` (the default) and `past` are the live ones by their day in Colombia; `cancelled` and `expired` the ones that did not happen; `all`, every one, latest day first.
* **`GET /reservas/mias/{reservation_id}`**: One of the caller's own reservations (Tourists Only): the fields of the listing, `payments`, `unapproved_payments` and four about cancelling it. `payments` has the payment that confirmed it and any approved one that waits to be refunded (`refund_due`), each with `settled_at`, `reference` (the app's) and `gateway_transaction_id` (the gateway's). `unapproved_payments` has the ones that were not approved, each with `gateway_transaction_id` and `status` (`declined`, `voided` or `error`); an attempt still without a result is in neither (ADR-0046). `can_cancel` says whether it can be cancelled now, and `refund_if_cancelled` what cancelling it now gives back (`"0.00"` if nothing, `null` if it cannot be cancelled); once cancelled, `refund_amount` is what the tourist is owed for it (`null` if nothing) and `refunded_at` the instant (UTC) that refund was marked as done, `null` until then (ADR-0047). Another tourist's reservation answers 404, as one that does not exist (ADR-0042).
* **`PATCH /reservas/{reservation_id}/cancelar`**: Cancels one of the caller's own reservations, paid or not, until 23:59 of the day before its date, in Colombian time (Tourists Only). The body is the `refund_if_cancelled` the tourist read, as it came: `{"expected_refund": "40000.00"}`. It answers 200 with `id`, `status` (`cancelled`) and `refund_amount`, here `"0.00"` if nothing is owed, and the date is free again. A paid reservation is owed 80 % of its price if it is cancelled up to 36 hours before, counted back from 23:59 of the day before its date; later, nothing. 409 if it is already cancelled, expired or its day has come, and also if the refund is no longer `expected_refund`: nothing is cancelled, and the client reads the detail again. 404 for another tourist's or one that does not exist; 422 if `expected_refund` is missing, negative or has more than two decimals (ADR-0047).
* **`GET /reservas/?search=ana&status=live&date_from=2027-01-01&date_to=2027-01-31&sort=service_day`**: The platform's reservations, with six optional filters that combine: `search` (part of the tourist's name or email, whatever its case and accents), `cedula`, `service_id`, `status` (`pending`, `confirmed`, `cancelled`, `expired`, `live` or `refund_pending`, the cancelled ones whose refund is not marked as done yet), the day of the service (`date_from`, `date_to`) and the day of creation (`created_from`, `created_to`) (Admins/Superadmins Only). `sort` is `newest` (the default) or `service_day`. A filter not in use is not sent: an empty one answers 422, an empty `cedula`, `[]`, and a blank `search` filters nothing.
* **`GET /reservas/por-estado?created_from=2026-12-01&created_to=2026-12-31`**: How many reservations have each status; without a period, all of them (Admins/Superadmins Only).
* **`GET /reservas/por-paquete?created_from=2026-12-01&created_to=2026-12-31`**: Every package, active, inactive or in the recycle bin (`deleted_at`), by `id` and with no page, with its `views` in the period and its reservations created in it: the four counts, `initiated` (their sum), `confirmed_amount` and `conversion_rate` (confirmed over initiated, 0 to 1 with four decimals; `null` when none was initiated). It also gives the platform's `totals`, `total_views` and `active_packages`. Without a period, all the reservations and all the views (Admins/Superadmins Only) (ADR-0043, ADR-0044).
* **`GET /reservas/{reservation_id}`**: Any reservation (Admins/Superadmins Only): the fields of the listing; `payments`, every attempt, also the declined ones, by `id`; and `audit_trail`, its changes and those of its payments, oldest first (ADR-0042).
* **`PATCH /reservas/{reservation_id}/devolucion`**: Marks as done the refund of a cancelled reservation, which ASOPRADO pays outside the app (Admins/Superadmins Only). The body is its receipt, from 1 to 100 characters without the spaces around it: `{"refund_receipt": "Transfer 0012345"}`. It answers 200 with `id`, `refund_amount`, `refunded_at` and `refund_receipt`. It cannot be undone: 409 if it is already marked, and also if nothing is owed. 404 if the reservation does not exist; 422 if the receipt is missing, blank or too long (ADR-0047).

Every listing and count shows the real status: a `pending` reservation whose payment window ended is `expired`, whether or not a booking or the scheduled task has marked it yet (ADR-0028). Listings page with `limit` (20 by default, 1 to 100) and `offset`. Each reservation carries `service_id` and `service_name`, the package's current name, also when it is inactive or in the recycle bin; the admin's listing also shows each tourist's `cedula`, `first_name`, `last_name`, `email` and `tourist_deleted_at`, never the account's id, and the refund of a cancelled reservation, `refund_amount`, `refunded_at` and `refund_receipt`, `null` if there is none (the tourist is never shown the receipt); a filter that matches nothing answers `[]`. A day of creation is a day in Colombia, and a range that ends before it starts answers 422.

---

##  Security & Critical Notes

* **Data Serialization Warning:** When interacting with the `AuditLog` JSONB implementation, ensure that complex Pydantic types (like `Decimal` or `HttpUrl`) are strictly sanitized to standard Python primitives via `.model_dump(mode='json')` before persistence to prevent `StatementError` crashes.
* **RBAC Hierarchy:** The account listings show a standard admin only tourists: no superadmin, no other admin and not their own account (ADR-0039). Standard admins are hard-blocked (HTTP 403) from soft-deleting or recovering equal or higher-tier accounts.
* **CDN I/O Mutability:** The backend handles physical Azure file promotions via an internal `resolve_url` wrapper concurrently. The frontend must only submit valid HTTP URLs to avoid transaction validation failures (HTTP 422).