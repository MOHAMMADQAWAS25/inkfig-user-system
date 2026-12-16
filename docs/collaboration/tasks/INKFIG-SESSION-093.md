# INKFIG-SESSION-093

Protected routes resolve the live account, role and permissions once per request. A version check under an account lock prevents a stale refresh or login from issuing a new refresh token. Revocation detaches sockets in the same commit as invalidation. After commit the API sends session.revoked and attempts to close each connection. Ticket issuance and connection validate the version. The API role can DELETE only the notification API connection paths on the production stage.

Direct CloudFormation deployment of ApiFunction, WebSocketFunction and scoped ManageConnections permission. The dependent HTTP and WebSocket integration references were refreshed. User API 571bfef, main API 794ac9e and web 9505681 are coordinated on main. No new environment variables or schema changes. The existing database token_version and role grants remain authoritative. Roll back the web before the APIs and keep the ticket issuer and socket handler compatible. Restoring old backend code would reintroduce the stale access window.

python -m pytest -q (201 passed, 1 skipped)

python -m mypy src tests (141 files)

sam validate --region eu-west-1 and sam build ApiFunction

Both Lambda checksums matched. Health returned 200. Anonymous ticket, counter and administration requests returned 401.

No real account was suspended to test this. WebSocket delivery is best effort. A disconnected browser can retain a stale view until its next authenticated request. Requests already authorized and previously issued signed media URLs are not retroactively canceled.
