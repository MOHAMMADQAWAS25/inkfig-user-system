# Database migrations

Timestamped PostgreSQL `.sql` migrations live in this directory and are applied in
filename order by `python -m migrations.run`. Applied filenames are recorded in
`public.schema_migrations`, so deployed migrations must never be edited or renamed.

Set `DATABASE_URL` to the Supabase Session Pooler SQLAlchemy URL before running the
command. The runner converts the `postgresql+asyncpg://` prefix for asyncpg.

Manual execution requires explicit owner approval and target/pending-file inspection.
Do not run this during documentation setup or merely after pulling. Shared ledger
filenames must be unique across repositories. Main-system features depend on user
tables/permissions/notification schema, so coordinate user migration/API first.
SYSTEM_ADMIN_EMAIL, if configured, also causes a role-assignment step in the runner;
this is a production authorization mutation, not just a schema check.

Existing main-branch GitHub deployment runs pending migrations automatically. Explain
effects before production-triggering pushes; this docs-only setup uses [skip ci].
Do not edit applied SQL or expose connection/credential values in logs or docs.
