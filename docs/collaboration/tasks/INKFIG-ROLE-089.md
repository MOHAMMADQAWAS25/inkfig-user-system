# INKFIG-ROLE-089

2026-12-16. Owner requested removal of Viewer from role assignments. Codex integrated the changes on feat/role-assignment-089 and pushed to main. Existing Viewer accounts can be identified and reassigned. Both administrator roles are prevented from assigning Viewer.

User API d26f8b2 rejects Viewer with HTTP 422 and guards service calls. Web 2afefc6 keeps Viewer in the directory filter and disables it when showing an existing Viewer. No account data, database or infrastructure configuration changes.

197 backend tests passed, one opt-in test skipped. Type checks, SAM and web builds and all 832 web tests passed. Simulated administration screens checked in both languages. Verified live Lambda package checksum, health, OpenAPI role options and both localized administration shells with matching web asset hashes. Cloudflare release cb069a20-9363-4fd9-a598-0d7dd6651f0d.
