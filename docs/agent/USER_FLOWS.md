# User-service end-to-end flows

2026-12-20 - [INKFIG-ROLE-DELETE-1220](../collaboration/tasks/INKFIG-ROLE-DELETE-1220.md). Deleting a custom role moves its members to User in one transaction. Cancel leaves the role intact. Review the count again after a conflict.

2026-12-19 - [INKFIG-UNLIMITED-ENTRIES-1219](../collaboration/tasks/INKFIG-UNLIMITED-ENTRIES-1219.md). An 11th or later work follows the same student, permission, college, block, deadline, email and review checks as the first. Resubmissions still require an eligible source.

2026-12-19 - [INKFIG-PARTICIPATION-OTP-1219](../collaboration/tasks/INKFIG-PARTICIPATION-OTP-1219.md). Recheck blocks, college, submission window, permissions and resubmission source. An existing proof cannot override eligibility. Public upload, viewing, ratings and withdrawals retain prior rules.

2026-12-19 - [INKFIG-COLLEGE-1219](../collaboration/tasks/INKFIG-COLLEGE-1219.md). Select a college during registration. For corrections, an authorized administrator edits another eligible user in System Administration. Users cannot change their own college.

2026-12-18 - [INKFIG-AUDIT-1218](../collaboration/tasks/INKFIG-AUDIT-1218.md). Pending withdrawal goes to history. At closing, pending reviews expire and existing approved removal requests remain actionable. Successful search evidence is rechecked against visible works.

2026-12-18 - [INKFIG-RECOVERY-1218](../collaboration/tasks/INKFIG-RECOVERY-1218.md). After Send, correct the address or use Verify email or Sign up from reset, and Sign in or Sign up from verification. No code step or new timer on 409/404. An existing code can still be entered during a cooldown. Sign in still checks the password first.

2026-12-18 - [INKFIG-VERIFY-1218](../collaboration/tasks/INKFIG-VERIFY-1218.md). Sign in or reset password → Verify now → request verification or enter an existing code → confirm → return to the original page. Verification never signs in or starts a reset automatically.

2026-12-17 - [INKFIG-ACCESS-1217](../collaboration/tasks/INKFIG-ACCESS-1217.md). Reviewers choose Yes or No when rejecting. Artists may resubmit only eligible attempts. Admins can edit other users’ eligible work without an upload button. Mention and sidebar searches cancel stale requests.

2026-12-17 - [INKFIG-REJECTION-1217](../collaboration/tasks/INKFIG-REJECTION-1217.md). A reviewer must choose Yes or No. An eligible artist can retry the latest allowed rejection. Deleted files require a replacement. Withdrawal decisions do not ask this question.

2026-12-15 - [INKFIG-EMAIL-072](../collaboration/tasks/INKFIG-EMAIL-072.md). All four InkFig SES templates use English in their subjects, HTML and plain text. Names and moderator-entered reasons retain their original language. In-app notifications still support Arabic and English.

2026-12-15 - [INKFIG-RESTRICTIONS-070](../collaboration/tasks/INKFIG-RESTRICTIONS-070.md). Participation-only stops new submissions and resubmissions. Full additionally hides work across the affected exhibitions, suspends voting, review and withdrawal actions, and preserves media. Overlaps keep the stronger effect. Suspended pending submissions at close expire in history. Frozen positions remain stable when entries are subsequently hidden.

2026-12-15 - [INKFIG-SES-ONLY-065](../collaboration/tasks/INKFIG-SES-ONLY-065.md). Only the user API sends verification and password reset codes. Test both templates with the SES mailbox simulator in Ireland, then check the live profile search for database access. No fixed IP is required.

2026-12-15 - [INKFIG-PROFILE-TOTALS-055](../collaboration/tasks/INKFIG-PROFILE-TOTALS-055.md). On profile entry load just the selected gallery. Successful likes, saves and deletions adjust private counts without opening the affected tabs.

2026-12-15 - [INKFIG-ACCOUNT-RESTRICTIONS-031](../collaboration/tasks/INKFIG-ACCOUNT-RESTRICTIONS-031.md). Admins manage subordinate accounts. System administrators manage other accounts. Public restriction prevents new posts and pending approval, keeps published posts and permits rejection. Exhibition restriction covers retained and replacement media retries.

2026-12-15 — Admins can edit lower-ranked accounts. System administrators can edit other accounts. A duplicate phone returns 409 and keeps the draft. A successful save refreshes the directory and displays confirmation.

2026-12-14 — Users and supervisors can submit reports subject to existing restrictions. Admin and system administrator review and resolve them. Reload the web client to drop old cached administrator filing controls.

2026-12-14 [R2 transfer](../collaboration/tasks/INKFIG-R2-CUTOVER-043.md) - Route avatars, profile references, notifications, administration and scheduled cleanup through the selected provider. Validate staged avatar bytes before publication. Purge replaced public objects.
Updated: 2026-11-15. [Contracts](API_OVERVIEW.md); service/controller source is authoritative.

## Registration and verification
1. Visitor submits required university email/profile/password+confirmation.
2. Backend validates uniqueness/format and prepares pending verification, sends the code through SES.
3. User enters code; verify hash/expiry/attempt limit before account activation.
4. Resend observes cooldown + five-codes/hour policy; errors/cooldown are not new account creation.
5. No pending challenge404 is distinct from existing-account409 or wrong/expired code.
   Never bypass verification by manually creating an account to hide these errors.

## Login, refresh and logout
1. Backend verifies InkFig credentials/eligibility and sets HttpOnly cookies/session metadata.
2. Browser restores session through existing auth flow; authorized401 can refresh then retry once.
3. Refresh session/version/revocation are backend-owned; never assume open sockets renew JWTs.
4. Logout revokes/clears session; frontend disconnects socket and clears account-scoped caches.
   Token lifetime defaults do not establish current production configuration.

## Password and backup-email recovery
- Current-password change verifies current secret then new password/confirmation.
- Forgot password: enumeration-safe request -> emailed code -> verify -> short-lived reset
  token -> new password. Verified code replaces the current-password proof, not all auth.
- Backup email update uses current password and existing validation; recovery may use
  configured backup route. First-login reminder is one-time, not a blocking new profile field.
- Invalid/expired/attempt/send-limit conditions keep errors and retry/wait guidance.
- Code-table cleanup was deferred by owner; do not silently add production jobs.

## Profiles and avatars
- Authenticated users search/visit profiles, follow/unfollow and page follower lists.
- Avatar selection/crop is frontend; scoped upload completion assigns new object.
- Replace/remove cleans old object through existing cleanup logic; scheduled orphan
  job supplements failed/abandoned replacement cleanup. Do not delete referenced files.

## Administration and reporting
- User submits eligible target-specific report; duplicate409 and reporter restriction checked.
- Authorized manager queries status/type/reason/sort before pagination and opens details.
- Restrict reporter vs act on target account/work are separate actions with backend guards.
- User directory role/activity/query filters are server-owned; hierarchy prevents escalation.
- Report count WebSocket signal -> protected summary/list refetch, not unauthenticated broadcast.

## Live notifications
1. Signed-in frontend requests socket ticket from user REST with its cookie.
2. Connect to API Gateway with short-lived ticket; Lambda validates ticket and stores ID.
3. Backend commits notification/action, then emits best-effort invalidation to connected clients.
4. Frontend refetches canonical inbox/count; opening panel marks read, toast alone does not.
5. Offline users see persisted items later; reconnect/open recovers missed signals.
6. Disconnect removes connection; stale send failures clean records per existing adapter.

2026-12-16 - [INKFIG-VERIFY-099](../collaboration/tasks/INKFIG-VERIFY-099.md). Open the user row shield for details. Resend uses normal code limits. A manual confirmation activates only a pending signup and invalidates outstanding codes. Failed notice delivery is reported separately.

2026-12-19 · [INKFIG-ACCOUNT-TYPE-1219](../collaboration/tasks/INKFIG-ACCOUNT-TYPE-1219.md) New and reused uploads check student eligibility again at admission. Backup addresses do not confer eligibility.
