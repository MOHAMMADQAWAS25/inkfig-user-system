# InkFig User System Architecture

This InkFig service uses FastAPI and practical clean architecture. These are
technical layer boundaries, not another project's business rules:

```text
src/
|-- entities/
|   |-- dto/             Request and response contracts
|   |-- enums/           Domain enumerations
|   |-- exceptions/      Domain and application errors
|   `-- repositories/    Persistence ports used by services
|-- app/
|   `-- services/        Business use cases and workflow decisions
|-- interface/
|   |-- api/
|   |   |-- controllers/ HTTP-to-application coordination
|   |   `-- routes/      FastAPI route declarations
|   |-- dependencies/    FastAPI dependency providers
|   `-- middleware/      HTTP middleware
`-- infrastructure/
    |-- config/          Runtime settings
    |-- db/postgres/     SQLAlchemy setup and models
    |-- integrations/    Email and external adapters
    `-- repositories/    PostgreSQL repository implementations
```

Tests live in `tests/`. Versioned migrations already live in `migrations/` and
use the existing `python -m migrations.run` runner/schema_migrations ledger.
Running it manually requires explicit approval; see the migration README.
Public APIs are versioned under `/api/v1`; root `/health` is also an infrastructure check.

## Dependency rules

- `entities` does not import FastAPI, SQLAlchemy, or infrastructure code.
- `app` depends on entity contracts and repository ports, never HTTP request objects or SQLAlchemy queries.
- `interface` validates HTTP input, applies authentication and permissions, invokes services, and translates errors.
- `infrastructure` implements persistence and external-service details.
- Controllers never return raw SQLAlchemy models.

## Service responsibility

The user system owns InkFig authentication/passwords/sessions (not Supabase Auth),
users/profiles/follows/avatars, roles/permissions/status, settings/backup recovery,
reports/reporter restrictions, search history, notifications and WebSocket tickets/connections.
Main owns artwork and exhibition workflows/ratings/leaderboards.
See docs/agent for current contracts, operational limits and remaining work.
