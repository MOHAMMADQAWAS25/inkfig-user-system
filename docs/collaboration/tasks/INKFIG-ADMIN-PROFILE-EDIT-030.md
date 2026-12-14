# INKFIG-ADMIN-PROFILE-EDIT-030

InkFig owner requested administrator profile editing. Codex integrated inkfig-user-system and inkfig-user-FE. No main service or Flutter changes.

GET and PUT /api/v1/admin/users/{user_id}/profile require users.profile.edit. Both return only full_name, phone_number, gender and date_of_birth with private no-store caching. PUT requires all four fields.

Reuse Settings validation and persistence. The server checks the active actor and grant from PostgreSQL, holds shared role locks and applies the existing account hierarchy before either operation.

User migration 030 grants users.profile.edit to admin and system_administrator. No extra profile columns, directory fields or account security changes.

System Administration → User Management has a pencil beside each eligible account. The localized dialog fetches profile details on demand. Self edits stay in Settings.

Admins can edit lower-ranked accounts. System administrators can edit other accounts. A duplicate phone returns 409 and keeps the draft. A successful save refreshes the directory and displays confirmation.

Release user API, user migration 20261215_030_admin_edit_user_profile.sql, then web. Existing administrator sessions may require a new sign-in. To roll back access revoke only these two mappings in a forward migration, then revert frontend and API. Do not revert profile data. No production account edits are required for verification.
