# INKFIG-VERIFY-099 — Managed signup verification

Owner and integrator: InkFig owner with Codex. GitHub issue link unavailable (gh unavailable).
Scope: inkfig-user-system and inkfig-user-FE. Leave artwork service and mobile unchanged.
Approval: implement the reviewed System Administration preview and release.
Require independent proof, an explicit System Administrator grant, an audit entry and code invalidation.
Preserve suspension, owner deactivation, account hierarchy and resend limits.

Account verification is available in System Administration. User migration 033 precedes the API and web release.
Manual verification records the account, reviewer, timestamp and private reason in inkfig_internal.manual_email_verifications. An existing timestamp without an audit row or matching consumed code has an unknown method.
Manual verification is an exception for independently confirmed email ownership. The current users.verify grant and system_administrator role are both required. Signup codes remain the default.
Open the user row shield for details. Resend uses normal code limits. A manual confirmation activates only a pending signup and invalidates outstanding codes. Failed notice delivery is reported separately.
System Administration → User Management shows a verification shield for manageable accounts. The dialog is localized in English and Arabic.
GET /api/v1/admin/users/{user_id}/verification (users.status.manage) returns private details on demand. POST requires users.verify and system_administrator, email, reason and ownership_confirmed=true. Conflict 409 on stale or ineligible signup.

User migration 033 applied and verified. Direct AWS user API 30f0abe passed checksum, health and anonymous GET/POST denial (401). Cloudflare web 05f3cf2, version def80935-e4ad-467d-8b60-2e81fe92ada5 passed English and Arabic route checks and bundle SHA256. No new environment settings. Both code commits pushed to main. Local tests passed. No production account was verified. Next step is authorized use with independent ownership evidence.
