# Project state - inkfig-user-system

2026-12-20 - [INKFIG-ROLE-DELETE-1220](../collaboration/tasks/INKFIG-ROLE-DELETE-1220.md). System Administrator may delete generated custom roles, automatically returning affected accounts to User.

2026-12-20 - [INKFIG-VIEWER-LOCK-1220](../collaboration/tasks/INKFIG-VIEWER-LOCK-1220.md). Reject any Viewer permission update and expose its read-only status.

2026-12-20 - [INKFIG-ROLE-SYNC-1220](../collaboration/tasks/INKFIG-ROLE-SYNC-1220.md). Resolve reporting and participation restrictions from current grants and seed suggestion management.

2026-12-20 - [INKFIG-ROLE-UNLOCK-1220](../collaboration/tasks/INKFIG-ROLE-UNLOCK-1220.md). Allow the System Administrator to change all role permissions.

2026-12-19 - [INKFIG-ROLE-EDITOR-1219](../collaboration/tasks/INKFIG-ROLE-EDITOR-1219.md). Manage protected role grants, custom roles and audit history.

2026-12-19 - [INKFIG-UNLIMITED-ENTRIES-1219](../collaboration/tasks/INKFIG-UNLIMITED-ENTRIES-1219.md). Eligible students may submit any number of works to an exhibition while submissions are open.

2026-12-19 - [INKFIG-PARTICIPATION-OTP-1219](../collaboration/tasks/INKFIG-PARTICIPATION-OTP-1219.md). Eligible students confirm access to their primary university email once per exhibition before uploading or resubmitting.

2026-12-19 - [INKFIG-COLLEGE-1219](../collaboration/tasks/INKFIG-COLLEGE-1219.md). College is required at signup. Existing profiles start in Information Technology. Administrators can correct it within their existing target scope.

2026-12-18 - [INKFIG-AUDIT-1218](../collaboration/tasks/INKFIG-AUDIT-1218.md). Offer the same reset choices regardless of account status and give neutral replies on missing destinations, unavailable accounts and delivery failures. Preserve send limits and valid-code checks.

2026-12-18 - [INKFIG-RECOVERY-1218](../collaboration/tasks/INKFIG-RECOVERY-1218.md). Forgot Password and Verify Email now return to an editable email field with combined guidance if the requested code is unavailable. This supersedes the previous neutral request behavior.

2026-12-18 - [INKFIG-VERIFY-1218](../collaboration/tasks/INKFIG-VERIFY-1218.md). Standalone email verification is available from sign in and password reset. Existing signup still enters the code step directly.

2026-12-17 - [INKFIG-ACCESS-1217](../collaboration/tasks/INKFIG-ACCESS-1217.md). Integrate rejection choice with migrations 058–060. Admin upload removed. Ownership and staff edit rights remain separate. Account and mention search now start at one character.

2026-12-17 - [INKFIG-REJECTION-1217](../collaboration/tasks/INKFIG-REJECTION-1217.md). The feature branch adds a mandatory Yes/No choice to exhibition rejection. Release pending. Apply main migration 059 before either API and release web last.

2026-12-16 - [INKFIG-REPORTS-100](../collaboration/tasks/INKFIG-REPORTS-100.md). User migration 034 replaces Reviewed with pending queues and action history. Reports share live totals. Exhibition removal uses its own permission and workflow. No reporter outcome notices.

2026-12-16 - [INKFIG-RESTRICTIONS-094](../collaboration/tasks/INKFIG-RESTRICTIONS-094.md). Protect owner deactivation and signup during restriction changes.

2026-12-16 - [INKFIG-SESSION-093](../collaboration/tasks/INKFIG-SESSION-093.md). Enforce live session state and disconnect revoked sockets.

2026-12-16 - [INKFIG-ROLE-089](../collaboration/tasks/INKFIG-ROLE-089.md). Existing Viewer accounts can be identified and reassigned. Both administrator roles are prevented from assigning Viewer.

2026-12-15 - [INKFIG-EMAIL-072](../collaboration/tasks/INKFIG-EMAIL-072.md). All four InkFig SES templates use English in their subjects, HTML and plain text. Names and moderator-entered reasons retain their original language. In-app notifications still support Arabic and English.

2026-12-15 - [INKFIG-RESTRICTIONS-070](../collaboration/tasks/INKFIG-RESTRICTIONS-070.md). Shared DB requires user 032 and main 053. EventBridge Scheduler invokes the user expiry Lambda once per minute. Account changes use SES.

Updated: 2026-11-15. Evidence: synchronized source at 396a54c plus this docs-only setup.
Start with [instructions](../../AGENTS.md) and [active handoff](../collaboration/tasks/INKFIG-COLLAB-001.md).

## Latest operational checkpoint

2026-12-15 - [INKFIG-SES-ONLY-065](../collaboration/tasks/INKFIG-SES-ONLY-065.md). Amazon SES in eu-west-1 is the sole sender for InkFig email codes. The user API runs outside the dedicated Brevo VPC. No migration required.

2026-12-15 - [INKFIG-PROFILE-TOTALS-055](../collaboration/tasks/INKFIG-PROFILE-TOTALS-055.md). The user API returns visible Posts, Saved and Likes totals to the owner on the existing profile request. No migration required.

2026-12-15 - [INKFIG-ACCOUNT-RESTRICTIONS-031](../collaboration/tasks/INKFIG-ACCOUNT-RESTRICTIONS-031.md). Independent publishing and submission restrictions. Apply user migration 031 before releasing either backend, then release web.

2026-12-15 — INKFIG-ADMIN-PROFILE-EDIT-030. Managed profile editing for administrators. Newly granted permissions appear after a fresh sign-in.

2026-12-14 — INKFIG-ADMIN-REPORT-ACCESS-029. Administrator roles can manage reports but cannot file them. See the task handoff for migration and verification.

2026-12-14 [R2 activation](../collaboration/tasks/INKFIG-R2-CUTOVER-043.md) supersedes preparation below. Both stacks live on R2 with schema 043. Legacy public copies remain accessible pending approval. Writes resumed. Use R2-compatible rollback only.

2026-12-14 [R2 transfer](../collaboration/tasks/INKFIG-R2-CUTOVER-043.md) - Branch storage/r2-cutover-1214 prepared only. Use the operator guide in inkfig-main-system/docs/PRIVATE_MEDIA.md. No production changes.

2026-12-14 direct release of 24db8b1 from perf/feed-lambda-1214. User API, WebSocket and avatar cleanup released directly from the PC. All three functions use the SAM build with deferred client imports. sam build, three Lambda SHA-256 and status checks and GET /health (HTTP 200, production).

2026-12-14: [Home feed and Lambda startup](../collaboration/tasks/INKFIG-FEED-LAMBDA-022.md) on perf/feed-lambda-1214 for review only. Keep EC2_MIGRATION.md in inkfig-main-system current when operational requirements change. No deployment or migration.

2026-12-09: [Exhibition upload-only and public visibility release](../collaboration/tasks/INKFIG-EXHIBITION-VISIBILITY-RELEASE-001.md) verified live. Main migrations 029 and 030 applied.

2026-12-07: [Admin directory profile pictures](../collaboration/tasks/INKFIG-ADMIN-AVATARS-001.md). Optional avatar URLs in the paginated management API. Deploy the identity API before the frontend.

2026-11-30: [Production network fixes](../collaboration/tasks/INKFIG-NETWORK-HOTFIX-001.md) deployed from `b6ed4f3`. The browser diagnostic completed without failed requests. See the handoff for deployment and audit scope.


## Current objective and approved scope
Establish useful bounded project memory and three-person collaboration.
Owner's attached 2026-11-15 workflow authorizes documentation/instruction changes,
preserving application behavior and existing work. No runtime/config/data changes.
Status: setup complete; no next application-implementation task has been claimed.
Task: INKFIG-COLLAB-001; human: project owner; agent: owner-primary-2026-11-15 (/root).
Default integration decision-maker: owner, until explicitly delegated.
No partner workstreams or checkout/session assignments have been approved.

## Implemented in current source (not a live certification)
- InkFig-owned signup/email verification/login, JWT/refresh sessions, logout and reset.
- Primary/backup-email recovery, first-login reminder, settings and account status.
- Profiles/follows, avatar upload/replacement/removal and scheduled orphan cleanup.
- RBAC administration, report queues/restrictions, server-filtered pagination.
- Persistent notifications, WebSocket tickets/connections and recent search history.
- Recent commits: c7de3a3 exhibition notifications, 7262b4c reporting restrictions/counts,
  396a54c server-filtered report/user pagination; migrations through 20261019_024 exist.

## Git and preserved work
- Baseline branch main, origin/main synchronized at 396a54c.
- Local samconfig.toml modification and untracked aws file preserved, not read/copied/staged.
- Git authors evidence: MOHAMMADQAWAS25/mohammadqawas25, a7mad.ishaq, anasmazen;
  contributions do not establish exclusive ownership.
- Public GitHub issue queries returned no open issues on 2026-11-15.
  Other checkouts, private conversations and unpublished changes are not visible.
- Setup task issue URL unavailable: no authenticated issue-writing tool/gh here.
  Repository handoffs are publishable coordination, not locks.

## Verification / deployment distinction
- This setup passed documentation links, memory size bounds, selected secret/path
  patterns, staged Markdown-only review and whitespace checks; see handoff.
- Application suites NOT rerun for docs-only changes. Last recorded results:
  149 pytest passed, mypy 124 files, per 2026-10-20 log. Historical reports are not a new verification claim.
- Configured workflow: [.github/workflows/deploy.yml](../../.github/workflows/deploy.yml).
- No manual migrations, deployment, production writes or live browser tests authorized/run.
- [skip ci] on setup commits avoids existing automatic production workflows.
- Setup commit 8664a9bb0f33c84805ad2aeed313dbd8504cb430 pushed successfully to origin/main.
  Final checkpoint/log commit follows it in Git history; no production deployment claimed.

## Applicable verification commands (not run for this docs-only setup)
python -m pytest; python -m mypy src tests. For SAM changes: sam validate --lint; sam build.
Do not run manual migrations/deployments or production fixtures without explicit approval.

## Partial / pending / known limits
- Supabase Auth is not the current identity provider; superseded README prose corrected.
- WebSocket transport is best effort, not durable event delivery; REST remains canonical.
- Full notification route is a frontend placeholder; the panel/inbox is the working UI.
- Report/admin offset pages and separately computed counts are not a frozen snapshot.
- AWS source 1bb532d released on 2026-11-30. Production health and sign-in passed. No user migration was pending.
- No authenticated Search Console access/browser bridge established in this session.
- Personalization/tags remain proposals, not approval to implement a trained recommender.
- Expired/used email-code cleanup was deferred by owner until later; user service owns it.
- Physical-device and real PostgreSQL concurrency/plan certification are not implied by tests.

## Exact next actions
1. Setup is documented/published; preserve existing local files, do not repeat it.
2. Owner/partners each establish independent clones and publish one bounded task claim.
3. Confirm human -> checkout/session mappings and integration owner for shared changes.
4. On next implementation, inspect current source and relevant memory; update its handoff.
5. Request explicit approval for manual migration/deploy/production mutation if needed.

2026-12-16 - [INKFIG-VERIFY-099](../collaboration/tasks/INKFIG-VERIFY-099.md). Account verification is available in System Administration. User migration 033 precedes the API and web release.

2026-12-19 · [INKFIG-ACCOUNT-TYPE-1219](../collaboration/tasks/INKFIG-ACCOUNT-TYPE-1219.md) Exhibition submissions and resubmissions require a verified student address and existing participation grants.
