# INKFIG-EXPLICIT-ARTWORK-REPORT-001

- Human owner and integration owner: a7mad.ishaq
- Agent session: feature/explicit-artwork-report-reason
- Scope: accept explicit_content on artwork reports, display its English and Arabic labels, and support admin filtering. Preserve existing and historical reasons.
- Verification: 537 frontend tests, 126 source checks, frontend build, 156 backend tests, and isolated PostgreSQL migration verification passed.
- Release dependency: user-system migration 20261212_027 and API before frontend. Production rollout remains pending.
