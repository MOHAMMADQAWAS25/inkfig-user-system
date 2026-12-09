# INKFIG-WEBSOCKET-COUNTERS-001

- Owner and integration decision-maker ? Mohammad Qawasmi. Codex implemented and tested locally.
- Scope ? InkFig web frontend and both backends.
- GitHub issue ? no issue link. This handoff identifies the work.
- Code commit in `inkfig-user-system` ? `0190fac` on `fix/websocket-counters-only`.
- Push ? successful.
- State ? production rollout pending.

## Request contract

| WebSocket message | Web requests |
| --- | --- |
| `exhibitions.changed` | `GET /exhibitions/pending-counts` |
| `reports.changed` | `GET /reports/pending-count` |
| `notifications.unread-changed` | `GET /notifications/unread-count` |
| `notifications.changed` | `GET /notifications/unread-count` and `GET /notifications?limit=5` |

The local Chrome production-build trace used mocked HTTP and a mocked socket. The exhibition page made one initial public submissions request and zero after the exhibition badge signal. The trace also verified the exact request paths above. Suites are recorded in the feature log.

After production approval, deploy the web frontend before the User backend. Deploy the Main backend in the same release. No migration belongs to this ticket.

## Production release completed

Activated `inkfig-user-system-api` from `00750d9` using the existing live dependency package and a revision-checked update.

Cloudflare served `index-Cbg2FKS0.js` on the public domain. Both API health checks and the public feed returned 200. Anonymous requests for the three protected counters returned 401. Both migration ledgers have zero pending files (User 27/27, Main 33/33). The live Chrome trace observed one initial artwork-list request and zero after a simulated exhibition signal. Signed-in production WebSocket delivery was not exercised.
