# Project state - inkfig-user-system
Updated: 2026-11-15. Evidence: synchronized source at 396a54c plus this docs-only setup.
Start with [instructions](../../AGENTS.md) and [active handoff](../collaboration/tasks/INKFIG-COLLAB-001.md).

## Current objective and approved scope
Establish useful bounded project memory and three-person collaboration.
Owner's attached 2026-11-15 workflow authorizes documentation/instruction changes,
preserving application behavior and existing work. No runtime/config/data changes.
Task: INKFIG-COLLAB-001; human: project owner; agent/session: /root.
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
- This setup: documentation link/line-bound/secret-pattern/diff checks; see handoff.
- Application suites NOT rerun for docs-only changes. Last recorded results:
  149 pytest passed, mypy 124 files, per 2026-10-20 log. Historical reports are not a new verification claim.
- Configured workflow: [.github/workflows/deploy.yml](../../.github/workflows/deploy.yml).
- No manual migrations, deployment, production writes or live browser tests authorized/run.
- [skip ci] on setup commits avoids existing automatic production workflows.
- Final setup hashes/push status: active handoff and Git history, not implied by a build.

## Partial / pending / known limits
- Supabase Auth is not the current identity provider; superseded README prose corrected.
- WebSocket transport is best effort, not durable event delivery; REST remains canonical.
- Full notification route is a frontend placeholder; the panel/inbox is the working UI.
- Report/admin offset pages and separately computed counts are not a frozen snapshot.
- Deployment versions, pending production migrations and live health are unverified.
- No authenticated Search Console access/browser bridge established in this session.
- Personalization/tags remain proposals, not approval to implement a trained recommender.
- Expired/used email-code cleanup was deferred by owner until later; user service owns it.
- Physical-device and real PostgreSQL concurrency/plan certification are not implied by tests.

## Exact next actions
1. Validate/publish this setup's documentation-only commits; preserve existing local files.
2. Owner/partners each establish independent clones and publish one bounded task claim.
3. Confirm human -> checkout/session mappings and integration owner for shared changes.
4. On next implementation, inspect current source and relevant memory; update its handoff.
5. Request explicit approval for manual migration/deploy/production mutation if needed.
