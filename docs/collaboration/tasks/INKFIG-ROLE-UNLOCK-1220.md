## INKFIG-ROLE-UNLOCK-1220 · 2026-12-20
### Request
Remove every role editor permission lock for the System Administrator.
### Changes
Allow the System Administrator to change all role permissions. Use explicit grants for actions. Show all dependent changes before save. Keep existing assignments and permission rows unchanged.
### Repositories
inkfig-user-system, inkfig-main-system, inkfig-user-FE. Owner and Codex coordinate.
### Files
src/app/services/administration_service.py src/app/services/role_policy.py src/entities/enums/role.py src/infrastructure/repositories/administration_repository.py src/interface/api/routes/administration.py src/interface/api/routes/roles.py src/interface/dependencies/authorization.py src/websocket_handler.py tests/test_admin_profile_edit.py tests/test_manual_verification.py tests/test_report_live_counts.py tests/test_role_assignment.py tests/test_role_catalog.py
### API
User API /api/v1/admin/roles GET, POST, PUT /{code}/permissions, GET /options, /history and /access. Assignment uses PATCH /admin/users/{id}/role. WebSocket access.changed refreshes current rights.
### Database
No migration required. Uses the existing role catalog and audit ledger.
### Permissions and scope
All 28 grants are editable, including on Viewer and the default signup role. The active System Administrator retains editor access by role. No other role gains the editor through system.manage. Target hierarchy, account verification, exhibition eligibility and block checks still apply.
### Frontend
System administration, Roles & Permissions, User Management assignment. Show dependent permission changes and affected account counts before saving.
### Verification
293 passed, 1 skipped, mypy clean. Isolated PostgreSQL test granted, cleared and restored every permission on all five built-ins and a new custom role. The owner retained editor access after clearing all grants.
### Deployment
Release APIs before the frontend. Verify role controls, health, anonymous denial and deployed assets.
### Git
Independent checkout from 98d2c73, main with duplicate CI deployment skipped.
### Notes
New signups inherit User permissions. Treat changes to this role as affecting future signups too.
