## INKFIG-VIEWER-LOCK-1220 · 2026-12-20
### Request
Make Viewer permissions read-only, including for the System Administrator.
### Changes
Reject any Viewer permission update and expose its read-only status. No role assignments or grants change.
### Repositories
inkfig-user-system and inkfig-user-FE. Owner and Codex coordinate.
### Files
src/app/services/role_policy.py src/interface/api/routes/roles.py tests/test_role_catalog.py
### API
GET /api/v1/admin/roles returns read_only and the existing locked list. PUT /api/v1/admin/roles/viewer/permissions returns 403 before any write.
### Database
No migration.
### Permissions and scope
Only Viewer is locked. Role management stays exclusive to System Administrator.
### Frontend
Keep Viewer selectable with a lock icon and localized read-only label. Disable its switches, hide the review changes action and keep role creation and history available.
### Verification
296 passed, 1 skipped. mypy clean. Local PostgreSQL and API integration rejected all Viewer requests without audit writes, with grants and revocations passing on the other roles.
### Deployment
Release user API then web and verify health and deployed assets.
### Git
Independent checkout from 130648d with duplicate CI deployment skipped.
### Notes
The frontend also locks Viewer with older catalog responses.
