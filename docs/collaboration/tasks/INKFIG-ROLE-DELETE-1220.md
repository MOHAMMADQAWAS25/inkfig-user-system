# INKFIG-ROLE-DELETE-1220 - Custom role deletion

### Request
Allow deletion only for created roles and move all assigned accounts to User.
### Changes
Custom role deletion shares the assignment lock. Check current authority, verify the expected account count, move every member to User, record individual assignments and the named deletion, then commit and send access.changed. The dialog captures the name and account count for confirmation.
### Repositories
Codex integrates inkfig-user-system and inkfig-user-FE. No main API change.
### Files
src/entities/enums/role.py src/interface/api/routes/roles.py src/infrastructure/repositories/role_deletion.py tests/test_role_catalog.py migrations/20261220_038_custom_role_deletion.sql
src/features/admin/roleCatalog.ts src/features/admin/RolesPage.tsx src/features/admin/roleEditor.css tests/role-editor.test.ts tests/role-deletion.test.tsx
### API
DELETE /api/v1/admin/roles/{code}?affected=N. The role catalog includes deletable. History includes role_name and previous_role_name for deleted roles. Return 409 if membership count changed.
### Database
User migration 20261220_038_custom_role_deletion.sql extends the audit log. It changes no assignments.
### Permissions and scope
Only System Administrator can manage roles. Require a generated custom code. Preserve all five built-ins. Live account permissions follow the new role on the next request. A missed socket signal is covered by the visible-tab access refresh.
### Frontend
System Administration, Roles & Permissions. Review the number of affected accounts, cancel or confirm. History preserves role names through deletion and name reuse.
### Verification
307 backend tests passed, 1 skipped. mypy clean across 154 files. Local isolated PostgreSQL and HTTP tests passed for stale counts, protected roles, zero and two members, same-session permissions, audit names and socket delivery invocation. Web tests 132 Node and 877 Vitest passed. Production build passed.
### Deployment
Apply the audit migration before the user API and frontend. No production role used for destructive testing.
### Git
Independent main-based worktrees, direct release and push with duplicate deployments skipped.
### Notes
Deletion is permanent. Recreating the same display name creates a new role identifier. The current permissions of User apply to all reassigned accounts.
