# Screens supported by the user backend

2026-12-20 - [INKFIG-ROLE-DELETE-1220](../collaboration/tasks/INKFIG-ROLE-DELETE-1220.md). Roles & Permissions shows Delete role for custom roles only. Confirmation names the role and account count. History displays deleted names.

2026-12-19 - [INKFIG-UNLIMITED-ENTRIES-1219](../collaboration/tasks/INKFIG-UNLIMITED-ENTRIES-1219.md). Exhibition upload explains one work per request and no total cap in English and Arabic.

2026-12-19 - [INKFIG-PARTICIPATION-OTP-1219](../collaboration/tasks/INKFIG-PARTICIPATION-OTP-1219.md). On exhibition upload URLs, wait for the private status response before rendering the form. Show eligible students a masked email and code prompt, or show the reason for denial without the prompt.

2026-12-19 - [INKFIG-COLLEGE-1219](../collaboration/tasks/INKFIG-COLLEGE-1219.md). Signup has a bilingual college picker with no default. Settings displays a read-only label. The managed profile dialog edits college.

2026-12-18 - [INKFIG-AUDIT-1218](../collaboration/tasks/INKFIG-AUDIT-1218.md). My submissions and review history include withdrawn and expired labels. Reset offers both destinations. Verification and reset explain conditional delivery.

2026-12-18 - [INKFIG-RECOVERY-1218](../collaboration/tasks/INKFIG-RECOVERY-1218.md). Localized inline alert below the email field with two recovery links. Editing the email clears the notice. Settings respects reset retry timing when the API provides it.

2026-12-18 - [INKFIG-VERIFY-1218](../collaboration/tasks/INKFIG-VERIFY-1218.md). English and Arabic recovery links, university email entry, edit-address and existing-code options, resend timer and explicit continuation to sign in or password reset. A correct password plus a verification-required response opens a prominent action.

2026-12-17 - [INKFIG-ACCESS-1217](../collaboration/tasks/INKFIG-ACCESS-1217.md). Mobile and desktop hide upload for admins. Artwork management respects owner and staff grants. Staff removal of exhibition work remains in the exhibition flow. Rejection notifications show the retry decision.

2026-12-17 - [INKFIG-REJECTION-1217](../collaboration/tasks/INKFIG-REJECTION-1217.md). Review submissions resets the required choice on each rejection. Personal History, details and notifications explain the decision. A locked entry has no retry link.

2026-12-15 - [INKFIG-RESTRICTIONS-070](../collaboration/tasks/INKFIG-RESTRICTIONS-070.md). English and Arabic controls in System Administration, Reports and exhibition menus use Always by default, 1 hour, 1 day, 7 days or 30 days. Reviewer badges show scope and details. Notices include reasons, duration, local expiry and remaining restrictions. Account status changes also use SES.

2026-12-15 - [INKFIG-SES-ONLY-065](../collaboration/tasks/INKFIG-SES-ONLY-065.md). No UI changes. Signup and password reset email templates include the InkFig logo, escaped name, purpose, code and expiry, with a plain text alternative.

2026-12-15 - [INKFIG-PROFILE-TOTALS-055](../collaboration/tasks/INKFIG-PROFILE-TOTALS-055.md). The owner's private profile tabs display all totals on entry. Other profiles keep the existing public layout.

2026-12-15 - [INKFIG-ACCOUNT-RESTRICTIONS-031](../collaboration/tasks/INKFIG-ACCOUNT-RESTRICTIONS-031.md). System Administration user row restrictions dialog covers all five controls. The reviewer menu adds all exhibitions for administrator roles. Reports retains its existing reporter restriction.

2026-12-15 — System Administration → User Management has a pencil beside each eligible account. The localized dialog fetches profile details on demand. Self edits stay in Settings.

2026-12-14 — Profile, artwork and exhibition report controls follow reports.create. The web session strips stale administrator grants. Admin review, restrictions and pending counters still use reports.manage.

2026-12-14 [R2 transfer](../collaboration/tasks/INKFIG-R2-CUTOVER-043.md) - The web app follows server upload instructions and refreshes a failed signed URL in its original access scope. No new screens or Flutter changes.
This repo renders no frontend UI. See
[frontend screens](../../../inkfig-user-FE/docs/agent/SCREENS.md).

- Login/signup/verify/reset: validation, cooldown/expiry/duplicate/enumeration-safe states.
- Settings: editable profile, current-password change, emailed-code recovery, backup email.
- Signup/settings avatars: upload, crop UI, replace/remove; backend stores/cleans objects.
- Own/public profiles: identity, following/followers lists and aggregate likes.
- Account directory: live name search and paginated follow actions.
- Admin users: SQL-filtered query/role/activity, totals and authorized mutations.
- Admin reports: status/type/reason/sort filters, details popup, reporter restrictions/actions.
- Notification panel/toasts/badges: persistent records, counters, read marking and socket invalidations.
- First-login reminder: one-time primary login response flag; optional backup-email setup.
- The frontend /notifications route remains a placeholder despite implemented panel/transport.
Actual rendering/RTL/loading/errors live in frontend; HTTP contracts here are not UI prototypes.

2026-12-16 - [INKFIG-VERIFY-099](../collaboration/tasks/INKFIG-VERIFY-099.md). System Administration → User Management shows a verification shield for manageable accounts. The dialog is localized in English and Arabic.

2026-12-19 · [INKFIG-ACCOUNT-TYPE-1219](../collaboration/tasks/INKFIG-ACCOUNT-TYPE-1219.md) Signup and Settings show account type. Exhibition entry and retry controls are limited to students. Keep historical submission access.
