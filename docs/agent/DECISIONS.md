# User-system decisions

2026-12-20 - [INKFIG-ROLE-DELETE-1220](../collaboration/tasks/INKFIG-ROLE-DELETE-1220.md). Serialize with assignment and grant changes. Reject stale counts, retain active sessions and signal access.changed after commit.

2026-12-19 - [INKFIG-UNLIMITED-ENTRIES-1219](../collaboration/tasks/INKFIG-UNLIMITED-ENTRIES-1219.md). Remove count checks at preflight, listing, draft creation and publication. Retain the event lock and all participation safeguards.

2026-12-19 - [INKFIG-PARTICIPATION-OTP-1219](../collaboration/tasks/INKFIG-PARTICIPATION-OTP-1219.md). Check eligibility before access to verification, sending or confirming. Use the identity SES gateway with a separate per-student quota across exhibitions. Code delivery does not alter account verification.

2026-12-19 - [INKFIG-COLLEGE-1219](../collaboration/tasks/INKFIG-COLLEGE-1219.md). Use 13 stable slugs across locales. Assign information-technology once to existing accounts and remove the database default immediately. Pending signup retries preserve the stored value.

2026-12-18 - [INKFIG-AUDIT-1218](../collaboration/tasks/INKFIG-AUDIT-1218.md). Keep private submission lineage, neutral recovery replies and grouped autocomplete. Retain the one-user policy. No new provider calls.

2026-12-18 - [INKFIG-RECOVERY-1218](../collaboration/tasks/INKFIG-RECOVERY-1218.md). The owner requested combined errors to avoid suggesting successful delivery. A single error groups multiple causes. Comparing success and error across endpoints still permits account enumeration. Revert to uniform responses for stronger privacy.

2026-12-18 - [INKFIG-VERIFY-1218](../collaboration/tasks/INKFIG-VERIFY-1218.md). Keep password checks first. Use neutral wording for unknown addresses. Never store a password, code or reset token in navigation state. Only pending registrations receive verification codes and only verified accounts receive reset codes.

2026-12-17 - [INKFIG-ACCESS-1217](../collaboration/tasks/INKFIG-ACCESS-1217.md). Never infer owner edit or delete from works.upload on the API. Require an explicit upload grant even for system.manage. Keep the existing distinction between regular and exhibition staff grants.

2026-12-17 - [INKFIG-REJECTION-1217](../collaboration/tasks/INKFIG-REJECTION-1217.md). Keep the decision per attempt. Check the stored choice for reuse and replacement, including final publication. Replayed decisions cannot flip the choice.

2026-12-15 - [INKFIG-RESTRICTIONS-070](../collaboration/tasks/INKFIG-RESTRICTIONS-070.md). The user SAM stack runs the restriction expiry Lambda every minute using EventBridge Scheduler. Each pass handles up to 100 due events and 10 account email retries. Database deadlines govern restricted actions. Sign-in can restore a due admin suspension. Delivery can follow the deadline. Keep a single schedule and no timer in the main API or browser.

2026-12-15 - [INKFIG-SES-ONLY-065](../collaboration/tasks/INKFIG-SES-ONLY-065.md). Use the user API execution role for ses:SendEmail on the verified mail identity with a sender condition. Preserve account suppression for hard bounces and complaints. Do not retry an ambiguous send through another provider.

2026-12-15 - [INKFIG-PROFILE-TOTALS-055](../collaboration/tasks/INKFIG-PROFILE-TOTALS-055.md). Count visible works in the existing profile query to avoid loading all three galleries or counting just the first page.

2026-12-15 - [INKFIG-ACCOUNT-RESTRICTIONS-031](../collaboration/tasks/INKFIG-ACCOUNT-RESTRICTIONS-031.md). The global submission block only stops new entries and retries. It does not hide existing entries or affect votes. Keep the single-event block separate and retain its visibility and voting behavior.

2026-12-15 — Reuse Settings validation and persistence. The server checks the active actor and grant from PostgreSQL, holds shared role locks and applies the existing account hierarchy before either operation.

2026-12-14 — Keep report filing separate from report management. The system.manage override excludes reports.create. Deny old admin tokens and recheck the live role grant for promotions.

2026-12-14 [R2 transfer](../collaboration/tasks/INKFIG-R2-CUTOVER-043.md) - Preserve mixed legacy storage by default. Enable the R2 setting only after verified copy and before public R2 retirement.
Updated: 2026-11-15. Approval references are owner instructions in this project/session;
source and cited feature docs specify current behavior.

- InkFig owns authentication/passwords/session issuance; Supabase Auth is NOT used.
  This supersedes the original signup README. Supabase remains DB/storage.
- [Architecture](../ARCHITECTURE.md): async FastAPI services/ports and infrastructure;
  no imported delivery-domain rules. Python 3.12 SAM/Mangum on AWS Lambda.
- Browser access/refresh credentials use HttpOnly cookies, not JS local storage tokens.
  [Cookie policy](../../src/interface/security/auth_cookies.py); Secure/domain are
  deployment configuration, not implied by local defaults.
- Settings defaults: access15min, refresh30days, email-code10min, five bad attempts,
  resend60sec and five sends/hour with hourly block. Do not claim deployed overrides.
- Registration primary email: eight digits@students.hebron.edu or valid @hebron.edu;
  required full name/10-digit phone/gender/past DOB/password+confirmation.
  Backend validates; [DTO](../../src/entities/dto/registration.py).
- Standard signup uses emailed verification codes through SES. See the manual exception in INKFIG-VERIFY-099.
- Roles: viewer, user, supervisor, admin, system_administrator; permissions are separate.
  [Role enum](../../src/entities/enums/role.py), authorization dependency and administration service.
  New ordinary accounts start user; admin cannot grant/administer equal/higher hierarchy
  where service guards restrict it. Do not infer all routes query live DB permissions.
- Password recovery is enumeration-resistant; registered/verified eligibility and reset
  challenge/token policy are backend-owned. Backup email recovery exists; no code cleanup
  job is approved merely because old codes are expired/used.
- Notification records persist independently of connection state; WebSocket invalidates
  REST views. Save actions do not notify. Read marking is panel-open behavior, not toast display.
- API Gateway creates connection IDs; user Lambda validates short-lived socket JWT tickets
  and stores/removes connections. This is not Supabase Realtime.
- Avatar replacement/removal and scheduled orphan cleanup are implemented; do not confuse
  the existing avatar job with deferred verification/reset-code cleanup.
- Reports/admin queries filter before SQL pagination; roles/status/reporter restriction
  remain protected. [Pagination](../server-filtered-pagination.md).
- 2026-11-15 owner workflow: independent clones, direct-main routine verified changes,
  bounded memory, published task claims, no implicit manual production operations.
  Supersedes old complete-feature-log rereads, never log history preservation.

2026-12-16 - [INKFIG-VERIFY-099](../collaboration/tasks/INKFIG-VERIFY-099.md). Manual verification is an exception for independently confirmed email ownership. The current users.verify grant and system_administrator role are both required. Signup codes remain the default.

2026-12-19 · [INKFIG-ACCOUNT-TYPE-1219](../collaboration/tasks/INKFIG-ACCOUNT-TYPE-1219.md) Derive account type from the existing primary address to avoid drift and classify current accounts without rewriting records. Teacher is a domain label, not a verified job title.
