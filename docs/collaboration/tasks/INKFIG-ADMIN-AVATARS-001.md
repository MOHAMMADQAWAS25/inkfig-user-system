# INKFIG-ADMIN-AVATARS-001

- Owner and integration owner: a7mad.ishaq
- Agent session: admin-user-avatars
- GitHub issue: unavailable through the local CLI. Temporary task ID above.
- Scope: Return optional avatar URLs on the existing permission-gated admin user response and display them in the existing directory slot with an initial fallback.
- Intended modules: admin DTO, repository, route dependency and pagination test; frontend admin page, API type and avatar styling.
- Dependency: Deploy identity API first. Frontend accepts missing URLs from older API versions.

Verification: 151 pytest tests passed. Mypy passed across 125 files. No migration required.
