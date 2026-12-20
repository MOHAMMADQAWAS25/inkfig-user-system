# User API overview

2026-12-20 - [INKFIG-ROLE-DELETE-1220](../collaboration/tasks/INKFIG-ROLE-DELETE-1220.md). DELETE /api/v1/admin/roles/{code}?affected=N uses the System Administrator gate. Catalog returns deletable and history resolves deleted role names.

2026-12-19 - [INKFIG-UNLIMITED-ENTRIES-1219](../collaboration/tasks/INKFIG-UNLIMITED-ENTRIES-1219.md). Existing eligible listing, identity status, send and verify calls and upload endpoints no longer exclude students based on entry count. Pagination is unchanged.

2026-12-19 - [INKFIG-PARTICIPATION-OTP-1219](../collaboration/tasks/INKFIG-PARTICIPATION-OTP-1219.md). Identity POST /settings/exhibitions/{exhibition_id}/participation accepts status, send or verify and optional source_id. Only verify accepts a six-digit code. The destination always comes from the account.

2026-12-19 - [INKFIG-COLLEGE-1219](../collaboration/tasks/INKFIG-COLLEGE-1219.md). POST /auth/signup and PUT /admin/users/{id}/profile require college. Both private profile GETs return it. PUT /settings/profile rejects college.

2026-12-18 - [INKFIG-AUDIT-1218](../collaboration/tasks/INKFIG-AUDIT-1218.md). POST /auth/password-reset/request without a destination prompts for delivery choice. Explicit destinations return 202. POST /auth/resend-verification returns the same shape for unavailable requests. Rate limits still apply.

2026-12-18 - [INKFIG-RECOVERY-1218](../collaboration/tasks/INKFIG-RECOVERY-1218.md). POST /auth/password-reset/request returns 409 if there is no eligible destination. POST /auth/resend-verification returns 404 when no pending challenge exists. Both endpoints report throttling with 429 and Retry-After. No new response fields.

2026-12-18 - [INKFIG-VERIFY-1218](../collaboration/tasks/INKFIG-VERIFY-1218.md). POST /auth/resend-verification returns the normal cooldown response when no pending challenge exists, with no delivery. Missing challenges at code entry follow the invalid-code path. Reset requests before verification use a separate throttling identifier.

2026-12-17 - [INKFIG-ACCESS-1217](../collaboration/tasks/INKFIG-ACCESS-1217.md). Uploads, publication and status require works.upload explicitly. PATCH uses edit grants and checks the target. Owner DELETE requires works.delete_own. Profile search accepts 1–60 nonblank characters and treats wildcards literally.

2026-12-17 - [INKFIG-REJECTION-1217](../collaboration/tasks/INKFIG-REJECTION-1217.md). PATCH /api/v1/exhibitions/{id}/submissions/{sid} requires boolean allow_resubmission for rejection, alongside the reason. Private history, attempts and rejection notifications carry the decision.

2026-12-15 - [INKFIG-RESTRICTIONS-070](../collaboration/tasks/INKFIG-RESTRICTIONS-070.md). Shared contracts follow.

- GET and PUT /api/v1/admin/users/{user_id}/restrictions read or change publishing and all-exhibition restrictions. PATCH /api/v1/admin/users/{user_id}/status controls suspension. PUT /api/v1/reports/reporters/{user_id}/restriction controls reporting.
- GET /api/v1/notifications includes optional restriction data. The browser uses expires_at for local time.
- PUT and DELETE /api/v1/exhibitions/{exhibition_id}/blocks/{user_id} manage a single exhibition. Block writes take a reason of 3–255 characters and optional duration_hours (1, 24, 168, 720 or null for Always). Exhibition level accepts participation or full. Invalid inputs return 422 and unauthorized operations return 401 or 403.
- GET /api/v1/exhibitions/{exhibition_id}/submissions includes reviewer restriction details in management scopes. GET /api/v1/exhibitions/{exhibition_id}/leaderboard preserves frozen positions with unavailable entries redacted.

2026-12-15 - [INKFIG-SES-ONLY-065](../collaboration/tasks/INKFIG-SES-ONLY-065.md). No API changes. The API uses EMAIL_SENDER_EMAIL and EMAIL_SENDER_NAME with SES. Signup, resend and password reset keep the existing validation and failure responses.

2026-12-15 - [INKFIG-PROFILE-TOTALS-055](../collaboration/tasks/INKFIG-PROFILE-TOTALS-055.md). GET /profiles/{user_id} includes section_counts with posts, saved and likes only when the authenticated viewer owns the profile. The owner response uses private, no-store.

2026-12-15 - [INKFIG-ACCOUNT-RESTRICTIONS-031](../collaboration/tasks/INKFIG-ACCOUNT-RESTRICTIONS-031.md). User GET/PUT /admin/users/{id}/restrictions uses users.status.manage. PUT changes publishing or participation with blocked boolean. Main GET /exhibitions/participant-blocks/{id} returns paginated exhibition choices and existing single-event reasons for administrators.

2026-12-15 — GET and PUT /api/v1/admin/users/{user_id}/profile require users.profile.edit. Both return only full_name, phone_number, gender and date_of_birth with private no-store caching. PUT requires all four fields.

2026-12-14 — POST /api/v1/reports and GET /api/v1/reports/eligibility require explicit reports.create and a current active account with the role grant. Both administrator roles receive 403.

2026-12-14 [R2 transfer](../collaboration/tasks/INKFIG-R2-CUTOVER-043.md) - `POST /api/v1/profiles/avatar-uploads` returns the private PUT grant in R2 mode. `POST /api/v1/profiles/avatar-uploads/complete` validates the owner path and image before serving the public avatar. JPEG, PNG and WebP up to 2 MB.
Base configuration: https://user-api.inkfig-hu.com/api/v1.
[Routes/controllers](../../src/interface/api), [DTOs](../../src/entities/dto),
[repositories](../../src/infrastructure/repositories) are authoritative, not this summary.

## Identity and sessions
- POST /auth/signup: required profile/credential fields; pending code challenge,
  not Supabase Auth and not immediate activation.
- POST /auth/verify-email: validated code -> account activation; optional avatar completion.
- POST /auth/resend-verification: challenge/cooldown/hourly send restrictions.
- POST /auth/login, /auth/refresh, /auth/logout: InkFig sessions and revocation.
- POST /auth/password-reset/request, /verify, /confirm: eligible recovery challenge,
  verified short-lived reset token, password replacement/session invalidation.
- Cookies are set by [auth_cookies](../../src/interface/security/auth_cookies.py):
  HttpOnly access/refresh, distinct SameSite/path, Secure configured for deployment.
- Defaults: access15min, refresh30days; code/reset-token10min, five failed attempts,
  resend60sec, five sends/hour, socket ticket60sec. Check actual config before live claims.
- [JWT permission dependency](../../src/interface/dependencies/authorization.py):
  signature/issuer/claims gating; service/repository also enforces operation-specific rules.

## Profile and administration
- GET /profiles/search: bounded live directory pages; profile/follower/following reads.
- POST /profiles/avatar-uploads and /avatar-uploads/complete; DELETE /profiles/avatar.
- PUT/DELETE /profiles/{id}/follow; no self-follow or client-selected actor bypass.
- GET/PUT /settings/profile; PUT /settings/password, /account-status, /backup-email.
- GET /admin/users: users.read; query/role/is_active before page plus totals/summary.
- PATCH /admin/users/{id}/role or /status: hierarchy/permissions enforced backend-side.
- Account/profile IDs join main-system works; no duplicate auth implementation in main.

## Reports, history and live notification
- POST /reports: reports.create and current eligibility; duplicate conflicts persist.
- GET /reports: reports.manage, status/type/reason/sort filters before pagination,
  total/type_counts. PATCH /reports/{id}: authorized review/action.
- GET /reports/eligibility, /reports/pending-count; PUT /reports/reporters/{id}/restriction.
  [Exact filters/scopes](../server-filtered-pagination.md).
- GET/POST/DELETE /search-history; DELETE /search-history/{entryId}; user-scoped
  bounded history (20 entries), selected artist stored explicitly.
- GET /notifications, /notifications/unread-count; PUT /notifications/read.
- POST /notifications/socket-ticket: authenticated short-lived ticket + configured URL.
  API Gateway connection IDs handled by [websocket_handler](../../src/websocket_handler.py).
- Event names used by consumers include notifications.changed, reports.changed,
  exhibitions.changed; signals invalidate protected REST, not replace durable state.
- Notification previews/toasts are frontend presentation, not automatic read receipts.

## Compatibility
Root/prefixed /health are infrastructure checks only. Preserve error codes401/403/
404/409/422/429/503 per endpoint. Do not expose reset eligibility, private codes,
other users' notification payloads or credentials. Main depends on shared user tables,
JWT issuer/key and notification transport; coordinate contract changes first.

2026-12-16 - [INKFIG-VERIFY-099](../collaboration/tasks/INKFIG-VERIFY-099.md). GET /api/v1/admin/users/{user_id}/verification (users.status.manage) returns private details on demand. POST requires users.verify and system_administrator, email, reason and ownership_confirmed=true. Conflict 409 on stale or ineligible signup.

2026-12-19 · [INKFIG-ACCOUNT-TYPE-1219](../collaboration/tasks/INKFIG-ACCOUNT-TYPE-1219.md) Signup, session, settings and managed user responses expose read-only account_type. Non-students get no eligible exhibitions and admission fails with 403.
