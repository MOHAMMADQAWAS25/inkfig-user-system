## INKFIG-ROLE-SYNC-1220 · 2026-12-20
### Request
Verify grants, revocations, and custom roles across protected actions and active sessions.
### Changes
Resolve reporting and participation restrictions from current grants and seed suggestion management. Use explicit grants for actions. Show all dependent changes before save. Preserve existing assignments. Restriction responses include can_report and can_participate. Shared suggestion management uses suggestions.manage.
### Repositories
inkfig-user-system, inkfig-main-system, inkfig-user-FE. Owner and Codex coordinate.
### Files
src/app/services/administration_service.py src/app/services/role_policy.py src/entities/dto/administration.py src/infrastructure/repositories/administration_repository.py src/interface/api/routes/reports.py tests/test_admin_profile_edit.py tests/test_report_live_counts.py tests/test_server_filtered_pagination.py migrations/20261220_037_suggestion_permission.sql
### API
User API /api/v1/admin/roles GET, POST, PUT /{code}/permissions, GET /options, /history and /access. Assignment uses PATCH /admin/users/{id}/role. WebSocket access.changed refreshes current rights.
### Database
User migration 20261220_037_suggestion_permission.sql seeds Admin and System Administrator only on first installation. Apply before backend updates.
### Permissions and scope
All 29 grants are editable, including on Viewer and the default signup role. The active System Administrator retains editor access by role. No other role gains the editor through system.manage. Target hierarchy, account verification, exhibition eligibility and block checks still apply.
### Frontend
System administration, Roles & Permissions, User Management assignment. Refresh grants on access.changed and check visible tabs every minute. Reset cached and mounted views on real access changes.
### Verification
294 tests passed, 1 skipped. mypy passed. Isolated PostgreSQL ran 037 twice with intervening revocation, custom role creation, assignment, session invalidation, 29 permission guard probes and full / empty / restore on six roles.
### Deployment
Apply 037 then release APIs before the frontend. Verify role controls, health, anonymous denial and deployed assets.
### Git
Independent checkout from fecc939, main with duplicate CI deployment skipped.
### Notes
New signups inherit User permissions. Treat changes to this role as affecting future signups too.
