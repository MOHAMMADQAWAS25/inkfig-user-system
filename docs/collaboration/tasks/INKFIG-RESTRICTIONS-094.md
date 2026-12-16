# INKFIG-RESTRICTIONS-094

Admin user rows and restrictions expose account_state. Status writes verify the current state under a row lock and return 409 for pending verification and owner deactivation. Password checks for settings require a locked active verified account. A failed reactivation cannot update the profile. Expired participation flags no longer return the old level or reason. Reporting restrictions lock the target role and account.

GET /api/v1/admin/users and GET /api/v1/admin/users/{user_id}/restrictions add account_state (active, unverified, self_deactivated, admin_suspended). PATCH /api/v1/admin/users/{user_id}/status rejects owner deactivation or incomplete signup with 409. PUT /api/v1/reports/reporters/{user_id}/restriction restricts targets to users and supervisors. No new request fields.

Backend grants users.read, users.status.manage and reports.manage apply to the relevant administration operations. Existing hierarchy and self restrictions apply. Access to personal exhibition and reporting actions is checked by the server, including exhibitions.participate and reports.create. Notices confer no permissions.

System Administration shows inactive totals and separate status labels. Exhibition and reporting controls recheck eligibility on relevant notices. Existing loading, failure, and retry states remain. No new routes or polling.

Deployed directly to the user API via CloudFormation. Verified stack completion and Lambda checksum. No new environment variables or migrations. Main API and workers unchanged.

User API 7f76f61 and web fee267d on main. Roll back web first if required. Delivery of live notices is best effort. If a notice is missed, reopen the affected screen. Manual or timed account restoration never revives old tokens. Existing full exhibition blocks suspend withdrawals while participation-only blocks do not.

python -m pytest -q (208 passed, 1 opt-in skipped)

python -m mypy src tests (141 files)

PostgreSQL restriction test module with rollback (16 passed, including opt-in)

Read-only scheduler metrics for one hour (60 invocations, zero errors or throttles)

Production health, guest and protected endpoints (12 checks)

Main backend regression suite (443 passed, 5 skipped), mypy and separate rollback test for exhibition restrictions
