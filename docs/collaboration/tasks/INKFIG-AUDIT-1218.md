## INKFIG-AUDIT-1218 · 2026-12-18

### Request
Apply the approved audit fixes and preview web changes. Leave videos and legacy uploads untouched.

### Changes
Offer the same reset choices regardless of account status and give neutral replies on missing destinations, unavailable accounts and delivery failures. Preserve send limits and valid-code checks.

### Repositories
inkfig-user-system, inkfig-main-system and inkfig-user-FE. Integration owner is the project owner through Codex on fix/audit-1218.

### Files
src/app/services/password_reset_service.py src/entities/dto/authentication.py src/interface/api/routes/password_reset.py src/interface/api/routes/registration.py tests/test_password_reset.py

### API
POST /auth/password-reset/request without a destination prompts for delivery choice. Explicit destinations return 202. POST /auth/resend-verification returns the same shape for unavailable requests. Rate limits still apply.

### Database
No migration required.

### Permissions and scope
Existing authorization applies. No production test email, private artwork download or destructive backfill.

### Frontend
My submissions and review history include withdrawn and expired labels. Reset offers both destinations. Verification and reset explain conditional delivery.

### Verification
233 distinct tests passed including the opt-in expiry test. mypy passed.

### Deployment
Direct release order is identity, migrations, main Lambda and EC2, then Cloudflare. Verify health and public pages independently. Keep additive database history if application code is rolled back.

### Git
Synchronize with main before publishing. Direct release replaces the automatic CI deployment for this change.

### Notes
Review the unlinked records separately before any cleanup. Response contents are neutral, delivery timing is not guaranteed constant.
