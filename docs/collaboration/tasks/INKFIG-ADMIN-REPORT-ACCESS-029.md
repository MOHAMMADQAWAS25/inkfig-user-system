# INKFIG-ADMIN-REPORT-ACCESS-029

Project owner requested removal of report filing from both administrator roles. Codex integration covers inkfig-user-system and inkfig-user-FE. The main service and Flutter are unchanged.

POST /api/v1/reports and GET /api/v1/reports/eligibility require explicit reports.create and a current active account with the role grant. Both administrator roles receive 403.

Keep report filing separate from report management. The system.manage override excludes reports.create. Deny old admin tokens and recheck the live role grant for promotions.

User migration 029 removes only the admin and system_administrator reports.create grants. User and supervisor retain filing rights. Existing reports and restrictions remain.

Profile, artwork and exhibition report controls follow reports.create. The web session strips stale administrator grants. Admin review, restrictions and pending counters still use reports.manage.

Users and supervisors can submit reports subject to existing restrictions. Admin and system administrator review and resolve them. Reload the web client to drop old cached administrator filing controls.

Deploy the user API, apply only user migration 20261214_029_remove_administrator_report_creation.sql, then publish the frontend. Verify all four roles and both report targets. Reversal needs an explicit forward migration restoring those two grants plus reverting the API exception and web session cleanup. Do not remove ledger entries.
