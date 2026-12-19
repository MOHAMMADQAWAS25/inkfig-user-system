## INKFIG-COLLEGE-1219 · 2026-12-19

### Request
Collect a mandatory Hebron University college once at registration and allow administrative corrections. Project owner and Codex handle integration. No issue link supplied.

### Changes
College is required at signup. Existing profiles start in Information Technology. Administrators can correct it within their existing target scope. Use 13 stable slugs across locales. Assign information-technology once to existing accounts and remove the database default immediately. Pending signup retries preserve the stored value.

### Repositories
inkfig-user-system and inkfig-user-FE. No artwork API changes.

### Files
scripts/create_system_admin.py, src/app/services/registration_service.py, src/entities/dto/administration.py, src/entities/dto/registration.py, src/entities/dto/settings.py, src/infrastructure/db/postgres/models/user_profile.py, src/infrastructure/repositories/settings_repository.py, src/infrastructure/repositories/user_profile_repository.py, tests/test_admin_profile_edit.py, tests/test_authentication.py, tests/test_registration.py, tests/test_server_filtered_pagination.py, tests/test_settings.py, tests/test_system_admin_bootstrap.py, migrations/20261219_035_profile_college.sql, src/entities/enums/college.py, tests/test_college.py

### API
POST /auth/signup and PUT /admin/users/{id}/profile require college. Both private profile GETs return it. PUT /settings/profile rejects college.

### Database
User migration 20261219_035_profile_college.sql adds public.user_profiles.college, varchar(40) NOT NULL with a 13-value check constraint. College is independent of role and email-derived account type. The administrator bootstrap script requires --college for new profiles and preserves existing choices on repair.

### Permissions and scope
Existing users.profile.edit checks, target hierarchy and self-edit restrictions apply. No public artist profile, eligibility or feed changes.

### Frontend
Signup has a bilingual college picker with no default. Settings displays a read-only label. The managed profile dialog edits college. Select a college during registration. For corrections, an authorized administrator edits another eligible user in System Administration. Users cannot change their own college.

### Verification
259 user API tests passed with the opt-in restriction test skipped. Mypy passed. 131 Node checks and 815 Vitest tests passed. The production build succeeded. Headless Chrome confirmed selection, required status and no horizontal overflow at widths 320, 390, 820 and 1280 in English or Arabic. The transaction rehearsal confirmed 10 profiles, no remaining default and no anonymous or authenticated direct college write grants.

### Deployment
Direct release sequence is user migration 035, user Lambda, then Cloudflare. CI skipped to avoid a duplicate rollout. Check health, missing college validation, profile counts and both signup languages after deployment.

### Git
Independent checkout from fe3f615 with explicit staging for main.

### Notes
The existing-user assignment is an owner-selected initial value. It does not verify affiliation. Professions and Applied Sciences uses the supplied Arabic label برامج الدبلوم المتوسط.
