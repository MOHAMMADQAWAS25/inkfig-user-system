## INKFIG-ROLE-EDITOR-1219 · 2026-12-19
### Request
Let the System Administrator grant and revoke role permissions and create assignable custom roles with zero grants.
### Changes
Manage protected role grants, custom roles and audit history. Separate exhibition review from creation/editing and admin-only deletion. Keep existing assignments and invalidate sessions on reassignment.
### Repositories
inkfig-user-system, inkfig-main-system, inkfig-user-FE. Owner and Codex coordinate.
### Files
src/app/services/administration_service.py src/entities/dto/administration.py src/entities/enums/role.py src/infrastructure/repositories/administration_repository.py src/main.py tests/test_participation.py migrations/20261219_036_role_permissions.sql src/app/services/role_policy.py src/interface/api/routes/roles.py tests/test_role_catalog.py
### API
User API /api/v1/admin/roles GET, POST, PUT /{code}/permissions, GET /options, /history and /access. Assignment uses PATCH /admin/users/{id}/role. WebSocket access.changed refreshes current rights.
### Database
20261219_036_role_permissions.sql adds two permissions, a unique name index and private role_changes audit table.
### Permissions and scope
System Administrator and Viewer are protected. Default User is limited to personal actions. Admin can only assign regular built-in roles below its level. Custom roles have unique codes and ranks 41 through 79. Account eligibility and other business rules remain independent of grants.
### Frontend
System administration, Roles & Permissions, User Management assignment. Show dependent permission changes and affected account counts before saving.
### Verification
293 passed, one skipped, mypy clean. Local PostgreSQL with synthetic accounts exercised migration twice, assignment, session revocation, access updates, stale conflicts, protected permissions and audit history.
### Deployment
Release migration 036, user API, main API and web in that order. Direct release. Verify health and protected routes.
### Git
Independent checkout from 0804fbf, main with duplicate CI deployment skipped.
### Notes
Audit history starts with this feature. Never remove the new permissions while their APIs are active.
