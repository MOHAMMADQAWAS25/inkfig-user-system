# Production network fixes

Completed 2026-11-30. The project owner requested a live browser Network audit and fixes. Source release: `b6ed4f3`.

## Implementation

Lambda now releases each database connection when the session ends. This also prevents WebSocket handlers from reusing connections bound to a closed event loop. Reports retain historical work references and return flags for current availability and publication status.

## Verification

- [passed] `python -m pytest` (151 passed)
- [passed] `python -m mypy src tests`
- [passed] `sam validate --lint` and `sam build --cached`
- [passed] PostgreSQL connection release across two separate event loops.
- [passed] Production browser Network and console retest covering 28 visits. Two clean runs each recorded 19 successful WebSocket handshakes. The initial post-release pass showed intermittent missing CORS headers on four requests. The diagnostic pass observed valid CORS headers on all 45 targeted requests.
- [passed] CloudWatch showed no repeat of the original database pool saturation or event-loop exceptions after release.

## Deployment

The production AWS SAM stack updated the API, WebSocket and scheduled cleanup functions in place. `/health` returned 200. Direct deployment followed GitHub Actions run 46486348639, which ended before executing job steps.

No migration required. The browser audit exercised read flows and sign-in. Active writes and sustained traffic were outside the audit. GitHub workflow execution remains a separate issue.
