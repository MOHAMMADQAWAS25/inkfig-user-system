# Identity and community domain model

2026-12-20 - [INKFIG-ROLE-DELETE-1220](../collaboration/tasks/INKFIG-ROLE-DELETE-1220.md). User migration 20261220_038_custom_role_deletion.sql adds a named deletion event. Retain per-account assignment history. Built-in roles are protected.

2026-12-19 - [INKFIG-UNLIMITED-ENTRIES-1219](../collaboration/tasks/INKFIG-UNLIMITED-ENTRIES-1219.md). Main migration 068 replaces inkfig_internal.submission_denial and preserves access restrictions. Existing works and proofs are unchanged.

2026-12-19 - [INKFIG-PARTICIPATION-OTP-1219](../collaboration/tasks/INKFIG-PARTICIPATION-OTP-1219.md). Main migration 067 adds private challenge and proof tables scoped by student and exhibition, bound to the current primary email and its confirmation time. The main API checks proof on writes.

2026-12-19 - [INKFIG-COLLEGE-1219](../collaboration/tasks/INKFIG-COLLEGE-1219.md). User migration 20261219_035_profile_college.sql adds public.user_profiles.college, varchar(40) NOT NULL with a 13-value check constraint. College is independent of role and email-derived account type.

2026-12-18 - [INKFIG-AUDIT-1218](../collaboration/tasks/INKFIG-AUDIT-1218.md). No migration required.

2026-12-18 - [INKFIG-RECOVERY-1218](../collaboration/tasks/INKFIG-RECOVERY-1218.md). No migration. Existing separate hashed quotas continue to prevent an ineligible attempt from delaying the first eligible code. Verification and reset challenges retain their existing lifetimes.

2026-12-18 - [INKFIG-VERIFY-1218](../collaboration/tasks/INKFIG-VERIFY-1218.md). No migration required. Reuse pending verification records and email rate limits. No new account is created during recovery. Throttling keys are hashed and separated from actual signup/reset delivery for ineligible attempts.

2026-12-17 - [INKFIG-ACCESS-1217](../collaboration/tasks/INKFIG-ACCESS-1217.md). Migration 060 assigns works.edit_own and works.delete_own to user, supervisor, admin and system_administrator. 058 removes works.upload for the last two. 059 preserves resubmission for previous rejections.

2026-12-17 - [INKFIG-REJECTION-1217](../collaboration/tasks/INKFIG-REJECTION-1217.md). Main migration 059 adds exhibition_submissions.allow_resubmission, default false. Previously rejected entries retain permission. Only a rejected attempt can be retried.

2026-12-15 - [INKFIG-RESTRICTIONS-070](../collaboration/tasks/INKFIG-RESTRICTIONS-070.md). Current timers are keyed by account, scope and optional exhibition. A newer decision retires the previous timer. Closed boards retain scores independently of live artwork records.

2026-12-15 - [INKFIG-SES-ONLY-065](../collaboration/tasks/INKFIG-SES-ONLY-065.md). No schema change. The user service still owns code generation, hashing, expiry, attempt limits and cooldowns.

2026-12-15 - [INKFIG-PROFILE-TOTALS-055](../collaboration/tasks/INKFIG-PROFILE-TOTALS-055.md). Section likes count the viewer's liked artworks. The header like_count still measures likes received. Exclude unpublished works and inactive artists.

2026-12-15 - [INKFIG-ACCOUNT-RESTRICTIONS-031](../collaboration/tasks/INKFIG-ACCOUNT-RESTRICTIONS-031.md). User migration 031 adds publishing_blocked and participation_blocked on user_accounts with independent actor and time fields. Both default false. The main API reads locked rows during admission and publication.

2026-12-15 — User migration 030 grants users.profile.edit to admin and system_administrator. No extra profile columns, directory fields or account security changes.

2026-12-14 — User migration 029 removes only the admin and system_administrator reports.create grants. User and supervisor retain filing rights. Existing reports and restrictions remain.

2026-12-14 [R2 transfer](../collaboration/tasks/INKFIG-R2-CUTOVER-043.md) - No migration required in this repository. Keep existing avatar keys. Main backend coordinates the manual reference switch.
Updated: 2026-11-15. Models/migrations are source of exact columns/FKs:
[models](../../src/infrastructure/db/postgres/models),
[migrations](../../migrations), [DTOs](../../src/entities/dto).

## Entities and ownership
- user_accounts: primary email, password hash, verification/account state, token version.
- user_profiles: name, phone, gender, DOB, avatar path, backup email and first-login state.
- roles/permissions/user_roles/role_permissions: access model separate from profile fields.
- Pending verification: profile/credential challenge and hashed email-code state.
- Password-reset challenges: hashed code/attempt/expiry, short-lived verified reset state.
- Refresh sessions/tokens: server-tracked lifecycle; raw credentials never project memory.
- Email-code rate limits: per-email send budget/block state, shared policy across flows.
- User follows: follower/following pair; no self-follow; counts/lists are paginated.
- Notifications: durable actor/recipient/action/target/read state, separate from transport.
- WebSocket connections: API Gateway connection_id -> user; connect/disconnect/stale cleanup.
- Avatar cleanup: existing scheduled orphan candidate cleanup, not general code cleanup.
- Reports: user/work target, reporter/reason/details/status; duplicate guards persist.
- Reporter restriction: ability to create reports, NOT account deactivation or target ban.
- Search history: per-user recent queries + selected artist; bounded20, recency/dedup.
- Main-system works/events/votes reference identity; user backend does not own their rules.

## Business invariants
- Ordinary signup primary email is university-scoped; backend validates all required fields.
  Admin bootstrap/recovery are separate authorized flows, not public signup exceptions.
- Email/phone uniqueness and role hierarchy live in backend/DB, not only forms.
- Account verification and active/suspended/deactivated states are not interchangeable.
- New ordinary account role is user. Viewer denotes anonymous/read-only presentation;
  do not grant protected API actions from frontend role labels.
- Cookie/session expiration, code expiry, failed-attempt cap and hourly-send cap differ.
  Defaults are documented separately from deployment values.
- Reset requests must not expose whether an address exists; backend decides send eligibility.
- Notifications exist offline; WebSocket signals alone are not durable inbox records.
- Toast display != read; save does not create like notifications.
- Avatar removal/replacement and later orphan cleanup must preserve active references.
- Report restrictions apply to reporter; moderation target and reporter are distinct IDs.
- Operation-specific active/verified/hierarchy guards vary; trace real service/repository.
- Purging expired/used verification/reset codes remains deferred, not an existing general job.

2026-12-16 - [INKFIG-VERIFY-099](../collaboration/tasks/INKFIG-VERIFY-099.md). Manual verification records the account, reviewer, timestamp and private reason in inkfig_internal.manual_email_verifications. An existing timestamp without an audit row or matching consumed code has an unknown method.

2026-12-19 · [INKFIG-ACCOUNT-TYPE-1219](../collaboration/tasks/INKFIG-ACCOUNT-TYPE-1219.md) Primary email determines student (eight ASCII digits at students.hebron.edu), teacher (valid hebron.edu address) or no affiliation (legacy external account). Roles remain independent.
