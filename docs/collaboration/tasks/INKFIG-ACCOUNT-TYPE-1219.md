## INKFIG-ACCOUNT-TYPE-1219 · 2026-12-19

### Request
Classify university accounts at signup and restrict exhibition participation to students.

### Changes
Primary email determines student (eight ASCII digits at students.hebron.edu), teacher (valid hebron.edu address) or no affiliation (legacy external account). Roles remain independent. Reject malformed dots, overlong local parts and non-ASCII student digits.

### Repositories
inkfig-user-system, inkfig-main-system and inkfig-user-FE.

### Files
src/entities/dto/administration.py, src/entities/dto/authentication.py, src/entities/dto/registration.py, src/entities/dto/settings.py, tests/test_auth_cookies.py, tests/test_registration.py.

### API
Signup, session, settings and managed user responses expose read-only account_type. Non-students get no eligible exhibitions and admission fails with 403.

### Database
No migration required. No backfill.

### Permissions and scope
Preserve role grants, existing submissions, withdrawal access, ratings, public publishing and review rights. Block only new exhibition entries and retries for non-students.

### Frontend
Signup and Settings show account type. Exhibition entry and retry controls are limited to students. Keep historical submission access.

### Verification
248 pytest passed, 1 opt-in skip. mypy passed.

### Deployment
Direct release to user Lambda under owner release policy. Verify live health and signup.

### Git
Independent feature/account-kind-1219 checkout based on 05297b9. Owner integration via Codex.

### Notes
Derive account type from the existing primary address to avoid drift and classify current accounts without rewriting records. Teacher is a domain label, not a verified job title.
