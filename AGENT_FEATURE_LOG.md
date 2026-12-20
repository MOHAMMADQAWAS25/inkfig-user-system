# Agent Feature Log

This file is the repository's running implementation history for agent-assisted work.

## Working rule

- Read this file before making any change in this repository.
- After completing work, add a dated entry describing what changed and how it was verified.
- State whether a database migration is required and name it when applicable.
- Keep entries concise, factual, and limited to this repository.

## Entries

### 2026-09-28 - Retest Supabase database connectivity

- Verified the corrected `DATABASE_URL` has the asyncpg driver, complete direct Supabase host, port `5432`, database name, username, and a populated password without exposing secret values.
- Verified the authenticated Supabase API request still succeeds.
- The read-only PostgreSQL check reached connection setup but failed DNS resolution because the direct Supabase database endpoint requires IPv6 in this environment; use the project's Session Pooler connection string for IPv4 access.
- Verification: Supabase API passed; database `SELECT 1` was not reached because direct-host DNS resolution failed.
- Migration required: No.

### 2026-09-28 - Validate Supabase connectivity configuration

- Confirmed the ignored local environment contains all three required Supabase variables without exposing their values.
- Verified an authenticated request to the configured Supabase API succeeds.
- The read-only PostgreSQL `SELECT 1` check could not start because the configured `DATABASE_URL` is malformed with an empty port; the URL must be replaced with a complete single-line connection string.
- Verification: Supabase API passed; database URL parsing failed before any database connection was attempted.
- Migration required: No.

### 2026-09-28 - Make database configuration Supabase-only

- Removed the local `POSTGRES_*` fallback fields from application settings, `.env.example`, and the ignored local `.env` file.
- Made `DATABASE_URL` the single PostgreSQL connection setting alongside the Supabase project URL and backend secret key.
- Added a regression test confirming that no localhost/PostgreSQL-host fallback remains.
- Verification: 3 pytest tests passed; mypy reported no issues in 29 source files; Python byte-compilation and `git diff --check` passed.
- Migration required: No.

### 2026-09-28 - Add local Supabase configuration placeholders

- Added blank `SUPABASE_URL`, `SUPABASE_SECRET_KEY`, and `DATABASE_URL` placeholders to `.env.example`.
- Created the ignored local `.env` file with the same blank placeholders for developer-supplied secrets.
- Verification: confirmed `.env` exists locally, is ignored by Git, and contains no secret values; `git diff --check` passed.
- Migration required: No.

### 2026-09-28 - Establish the FastAPI architecture foundation

- Added the `entities -> app -> interface/infrastructure` package structure based on Shadow's practical clean architecture, adapted for the InkFig domain.
- Added a FastAPI application factory, configurable CORS and `/api/v1` prefix, root and versioned health endpoints, environment template, PostgreSQL-ready dependencies, test/type-check configuration, and architecture documentation.
- Reserved organized locations for DTOs, enums, exceptions, repository ports, services, routes, controllers, dependencies, middleware, SQLAlchemy models, repositories, integrations, and timestamped migrations.
- Verification: 2 pytest tests passed; mypy reported no issues in 29 source files; Python byte-compilation and `git diff --check` passed.
- Migration required: No. The migrations directory is structural only.

### 2026-09-28 - Document the InkFig product vision

- Added `README.md` with the project's university context, art-community purpose, planned discovery and interaction features, AI-assisted image search, teacher event moderation workflow, and access-control direction.
- Clarified that this repository owns authentication, accounts, profiles, roles, permissions, scopes, and account status.
- Verification: reviewed the rendered Markdown structure and ran Git's whitespace validation.
- Migration required: No.

### 2026-09-27 - Initialize agent feature log

- Added this repository-level feature log and established the read-before-work and update-after-work convention.
- Verification: confirmed the file exists in the repository.
- Migration required: No.

## 2026-09-28 - Standardize agent feature log requirements

### Request

Require every repository to use a root `AGENT_FEATURE_LOG.md`, read it fully before each ticket, preserve its history, and append every completed ticket using the prescribed structured sections.

### Changes

- Renamed the existing root feature log to the exact uppercase filename while preserving all previous entries unchanged.
- Adopted the required entry format for this and all future tickets.
- Intentionally left application behavior, authorization, APIs, database configuration, and dependencies unchanged.

### Repositories

- `delivery-main-system`: standardized the root feature-log filename and adopted the structured ticket record.
- `delivery-user-system`: standardized the root feature-log filename and adopted the structured ticket record.
- `delivery-user-FE`: standardized the root feature-log filename and adopted the structured ticket record.

### Files

- `AGENT_FEATURE_LOG.md`: renamed from `agent_feature_log.md` and appended this structured entry.

### API

No API changes.

### Database

No migration required.

### Permissions and scope

- No permissions or role access changed.
- No organization or domain scope changed.
- Backend authorization behavior is unchanged.

### Frontend

No frontend changes.

### Verification

- `[passed] git status --short` - confirmed the case-only rename is tracked.
- `[passed] git diff --check`
- `[not run] application tests and builds` - documentation-only filename and log-format change.

### Deployment

No special deployment steps.

### Git

- Branch: `main`
- Commit: `2ce6971`
- Push: `successful`

### Notes

Historical entries retain their original format; the required structured format applies from this entry onward.

## 2026-09-28 - Verify live Supabase connections

### Request

Retest the backend connection after replacing the direct IPv6 PostgreSQL URL with the Supabase Session Pooler connection string.

### Changes

- Performed read-only live checks against the configured Supabase API and PostgreSQL database without printing credentials.
- Confirmed the Session Pooler connection works with SQLAlchemy and asyncpg.
- Removed the temporary diagnostic script after verification.
- Intentionally left runtime application code and configuration values unchanged.

### Repositories

- `delivery-main-system`: verified its local Supabase API and database configuration.
- `delivery-user-system`: verified its local Supabase API and database configuration.

### Files

- `AGENT_FEATURE_LOG.md`: recorded the successful live connection verification.

### API

No API changes.

### Database

No migration required.

### Permissions and scope

- No permissions or roles changed.
- No organization or domain scope changed.
- Backend authorization behavior is unchanged.

### Frontend

No frontend changes.

### Verification

- `[passed] authenticated GET to the configured Supabase REST API root`
- `[passed] SQLAlchemy asyncpg connection through the Supabase Session Pooler`
- `[passed] SELECT 1`
- `[not run] pytest and mypy` - no application source code changed.

### Deployment

- Configure `SUPABASE_URL`, `SUPABASE_SECRET_KEY`, and the Session Pooler `DATABASE_URL` in each deployed backend environment.
- No migrations must run before deployment.

### Git

- Branch: `main`
- Commit: `023a33c`
- Push: `successful`

### Notes

The verified local `.env` secrets remain ignored by Git and were not printed or committed.

## 2026-09-29 - Add AWS SAM Lambda deployment template

### Request

Prepare the InkFig user FastAPI backend for deployment to AWS Lambda using AWS SAM and add a root `template.yaml`.

### Changes

- Added a Mangum adapter that exposes the existing FastAPI application as an AWS Lambda handler.
- Added a SAM template with Python 3.13, x86_64 Lambda, API Gateway HTTP API root/proxy events, tracing, resource tags, and API/function outputs.
- Added deployment parameters for environment, trusted CORS origins, Supabase URL, backend secret key, Session Pooler database URL, and project name; secret parameters use `NoEcho`.
- Added Mangum to backend dependencies and excluded `.aws-sam/` build output from Git.
- Made the existing settings regression test inspect model defaults without loading local secrets.
- Documented SAM validation, build, and guided deployment commands.
- Intentionally left FastAPI routes, authorization behavior, database schema, and custom-domain configuration unchanged.

### Repositories

- `delivery-main-system`: added its Lambda handler, SAM template, deployment documentation, dependency, and focused test.
- `delivery-user-system`: added its Lambda handler, SAM template, deployment documentation, dependency, and focused test.

### Files

- `template.yaml`: defines the user-system Lambda and API Gateway HTTP API.
- `src/lambda_handler.py`: wraps FastAPI with Mangum.
- `requirements.txt`: adds Mangum.
- `tests/test_health.py`: verifies the Lambda handler and avoids loading secret configuration in assertions.
- `.gitignore`: excludes SAM build artifacts.
- `README.md`: documents validation, build, deployment, and parameter handling.
- `AGENT_FEATURE_LOG.md`: records this ticket.

### API

- `ANY /`: API Gateway forwards root requests to FastAPI.
- `ANY /{proxy+}`: API Gateway forwards all nested paths, including `/api/v1/*`, to FastAPI.
- No request fields, responses, filters, validation, permission checks, or application error contracts changed.

### Database

No migration required.

### Permissions and scope

- No application permissions, roles, or access scopes changed.
- Existing and future backend authorization remains authoritative inside FastAPI.
- The SAM template creates only the Lambda execution role required by the serverless function; no domain-specific IAM permissions were added.

### Frontend

No frontend changes.

### Verification

- `[passed] Python YAML compose check for template.yaml`
- `[passed] py -m pytest` - 4 tests passed.
- `[passed] py -m mypy src tests` - no issues in 30 source files.
- `[passed] py -m compileall -q src tests`
- `[passed] git diff --check`
- `[failed] initial py -m pytest` - the pre-existing settings test loaded local `.env` data and was corrected to inspect field defaults without exposing values.
- `[not run] sam validate --lint` - AWS SAM CLI is not installed in this environment.
- `[not run] sam build` - AWS SAM CLI is not installed in this environment.

### Deployment

- Deploy `delivery-user-system` as its own SAM/CloudFormation stack.
- Run `sam validate --lint`, `sam build`, and `sam deploy --guided` on a machine with AWS SAM CLI and configured AWS credentials.
- Provide `CorsOrigins`, `SupabaseUrl`, `SupabaseSecretKey`, and the Session Pooler `DatabaseUrl` during deployment; do not save secrets in committed files.
- No migrations must run before deployment.

### Git

- Branch: `main`
- Commit: `7c278ee`
- Push: `successful`

### Notes

Custom domains and ACM certificates remain follow-up work after the production domains are chosen. The database password appeared in failed test output and must be rotated before deployment.

## 2026-09-29 - Align local folders with renamed repositories

### Request

Rename the local repository folders to match the new InkFig GitHub repository names.

### Changes

- Renamed the local folder from `delivery-user-system` to `inkfig-user-system`.
- Updated `origin` from the legacy redirected repository URL to the canonical `inkfig-user-system` GitHub URL.
- Removed only the empty old folder remnant left by the Windows move operation.
- Intentionally left application code, configuration values, dependencies, and runtime behavior unchanged.

### Repositories

- `inkfig-main-system`: renamed its local folder and updated its canonical `origin` URL.
- `inkfig-user-system`: renamed its local folder and updated its canonical `origin` URL.
- `inkfig-user-FE`: renamed its local folder and updated its canonical `origin` URL.

### Files

- `AGENT_FEATURE_LOG.md`: recorded the local folder and remote URL alignment.
- No application files changed.

### API

No API changes.

### Database

No migration required.

### Permissions and scope

- No permissions, roles, authorization checks, or access scopes changed.
- Backend authorization behavior is unchanged.

### Frontend

No frontend changes.

### Verification

- `[passed] git status --short --branch` - repository remained clean after the move.
- `[passed] git remote get-url origin` - canonical InkFig remote URL is configured.
- `[passed] git ls-remote --exit-code origin refs/heads/main` - renamed GitHub repository is reachable.
- `[passed] workspace directory inspection` - only the three new repository folder names remain.
- `[not run] application tests and builds` - no application files changed.

### Deployment

- Update local scripts or external deployment jobs that still reference the old `delivery-user-system` folder or repository URL.
- No migrations must run before deployment.

### Git

- Branch: `main`
- Commit: `ebefdcc`
- Push: `successful`

### Notes

The old GitHub URL redirected successfully, but the canonical URL is now configured directly.
## 2026-09-29 - Align AWS SAM runtime with local Python 3.12

### Request

Fix the AWS SAM build failure caused by the template requiring Python 3.13 while the development machine provides Python 3.12.

### Changes

- Changed the Lambda runtime from `python3.13` to `python3.12` so SAM can use the installed interpreter.
- Aligned mypy's configured Python version and the README development documentation with Python 3.12.
- Left application behavior, authentication, API contracts, and deployment topology unchanged.

### Repositories

- `inkfig-user-system`: aligned the SAM, type-checking, and documented Python runtime.
- `inkfig-main-system`: received the matching runtime alignment in its own repository.

### Files

- `template.yaml`: changed the Lambda runtime to `python3.12`.
- `mypy.ini`: changed the type-checking target to Python 3.12.
- `README.md`: documented Python 3.12 as the backend development version.
- `AGENT_FEATURE_LOG.md`: recorded this ticket.

### API

No API changes.

### Database

No migration required.

### Permissions and scope

- No permissions or role scopes changed.
- Existing backend authorization remains unchanged and backend-enforced.

### Frontend

No frontend changes.

### Verification

- `[passed] sam build`
- `[passed] py -m pytest` — 4 tests passed.
- `[passed] py -m mypy src tests` — no issues in 30 source files.
- `[passed] py -m compileall -q src tests`
- `[passed] git diff --check`

### Deployment

- Deploy `inkfig-user-system` when this runtime correction is needed in AWS.
- No migration is required before deployment.
- No environment-variable or configuration-value changes are required; rebuild the SAM artifact before deployment.

### Git

- Branch: `main`
- Commit: `fadd3c5`
- Push: `successful`

### Notes

Python 3.12 is an AWS Lambda-supported runtime and matches the installed local interpreter. Using `sam build --use-container` remains an optional alternative when a matching local interpreter is unavailable.
## 2026-09-29 - Configure the user API custom domain

### Request

Configure `user-api.inkfig-hu.com` as the Cloudflare-managed hostname for the user backend.

### Changes

- Added a regional API Gateway custom domain secured by an ACM certificate supplied at deployment.
- Mapped the custom domain root path to the HTTP API `$default` stage using TLS 1.2.
- Added stack outputs for the public custom URL and the generated API Gateway hostname required as the Cloudflare CNAME target.
- Assigned the user backend its own CloudFormation stack and S3 prefix so it cannot collide with the main backend deployment.
- Documented ACM region and Cloudflare DNS/proxy requirements.
- Left FastAPI behavior, authorization, APIs, and database access unchanged.

### Repositories

- `inkfig-user-system`: configured `user-api.inkfig-hu.com` and its deployment outputs.
- `inkfig-main-system`: separately configured `main-api.inkfig-hu.com`.

### Files

- `template.yaml`: added the certificate parameter, API Gateway custom domain, API mapping, and domain outputs.
- `samconfig.toml`: added the repository-specific deployment stack configuration.
- `README.md`: documented certificate and Cloudflare CNAME setup.
- `AGENT_FEATURE_LOG.md`: recorded this ticket.

### API

- `ANY https://user-api.inkfig-hu.com/`: maps to the existing HTTP API `$default` stage.
- `ANY https://user-api.inkfig-hu.com/{proxy+}`: continues forwarding nested FastAPI routes.
- No request, response, validation, filtering, or error-contract changes.

### Database

No migration required.

### Permissions and scope

- No application permissions, roles, or scopes changed.
- Existing backend authorization remains authoritative and backend-enforced.

### Frontend

No frontend changes.

### Verification

- `[passed] sam validate --lint`
- `[passed] sam build`
- `[passed] py -m pytest` — 4 tests passed.
- `[passed] py -m mypy src tests` — no issues in 30 source files.
- `[passed] git diff --check`

### Deployment

- Deploy the `inkfig-user-system` stack in `eu-west-1` and provide an ACM certificate ARN valid for `user-api.inkfig-hu.com` from that region.
- After deployment, create Cloudflare CNAME `user-api` pointing to the `CloudflareCnameTarget` stack output; use DNS-only during initial validation.
- No migration is required before deployment.
- Existing Supabase, database, CORS, and environment parameters remain required.

### Git

- Branch: `main`
- Commit: `6ea895c`
- Push: `successful`

### Notes

Cloudflare DNS cannot be completed until AWS deploys the custom domain and returns its unique regional hostname. If Cloudflare proxying is enabled later, use Full (strict) SSL/TLS mode.
## 2026-09-29 - Order API domain mapping after stage creation

### Request

Fix the API Gateway custom-domain deployment failure reporting `Invalid stage identifier specified` while creating the domain mapping.

### Changes

- Added an explicit CloudFormation dependency so `ApiDomainMapping` waits for the SAM-generated `$default` HTTP API stage.
- Applied the correction to both backends to prevent the same creation-order race during fresh deployments or resource replacement.
- Preserved locally generated `samconfig.toml` deployment values without committing them.
- Left application behavior, API contracts, authorization, and database access unchanged.

### Repositories

- `inkfig-user-system`: added the stage dependency that resolves the observed failed deployment.
- `inkfig-main-system`: added the same dependency as a preventive correction.

### Files

- `template.yaml`: made `ApiDomainMapping` depend on `HttpApiApiGatewayDefaultStage`.
- `AGENT_FEATURE_LOG.md`: recorded this ticket.

### API

No API changes.

### Database

No migration required.

### Permissions and scope

- No permissions, roles, or access scopes changed.
- Existing backend authorization remains backend-enforced.

### Frontend

No frontend changes.

### Verification

- `[passed] sam validate --lint`
- `[passed] sam build`
- `[passed] py -m pytest` — 4 tests passed.
- `[passed] py -m mypy src tests` — no issues in 30 source files.
- `[passed] git diff --check -- template.yaml`
- `[failed] prior sam deploy --guided` — `ApiDomainMapping` raced the generated `$default` stage and API Gateway returned `Invalid stage identifier specified`.

### Deployment

- Delete the failed `inkfig-user-system` stack, rebuild, and deploy the corrected template using the issued ACM certificate.
- No migration is required and no new environment variables are needed.

### Git

- Branch: `main`
- Commit: `3bbc3b0`
- Push: `successful`

### Notes

The certificate and custom-domain resource were valid; only the missing creation-order dependency caused the failure.
## 2026-09-29 - Deploy the user backend from GitHub Actions

### Request

Automatically test and deploy the user backend to AWS whenever changes are pushed to the `main` branch.

### Changes

- Added a GitHub Actions workflow triggered by pushes to `main` and manual dispatches.
- Added Python 3.12 dependency installation, pytest, mypy, SAM validation, SAM build, non-interactive deployment, and production health verification.
- Used GitHub OIDC and temporary AWS credentials instead of permanent AWS access keys.
- Serialized production deployments to prevent overlapping CloudFormation updates.
- Passed production backend configuration from GitHub secrets without relying on local `samconfig.toml` values.
- Documented the required GitHub environment, secrets, and AWS deployment-role responsibilities.
- Left runtime behavior, APIs, authorization, and database schema unchanged.

### Repositories

- `inkfig-user-system`: added automated deployment for the user backend.
- `inkfig-main-system`: added the corresponding main-backend deployment workflow.

### Files

- `.github/workflows/deploy.yml`: tests, validates, builds, deploys, and health-checks the user backend.
- `README.md`: documents OIDC and required GitHub secrets.
- `AGENT_FEATURE_LOG.md`: recorded this ticket.

### API

No API changes.

### Database

No migration required.

### Permissions and scope

- The workflow requests only `contents: read` and `id-token: write` GitHub permissions.
- AWS access is obtained through an IAM role restricted by its GitHub OIDC trust policy and AWS permissions.
- No application roles or backend authorization rules changed.

### Frontend

No frontend changes.

### Verification

- `[passed] Python YAML parse of .github/workflows/deploy.yml`
- `[passed] py -m pytest` — 4 tests passed.
- `[passed] py -m mypy src tests` — no issues in 30 source files.
- `[passed] git diff --check -- .github/workflows/deploy.yml README.md`
- `[not run] GitHub Actions deployment` — requires the production environment, OIDC role, and repository secrets to be configured in GitHub.

### Deployment

- Configure the GitHub `production` environment and the documented secrets before relying on automatic deployment.
- Configure the AWS GitHub OIDC provider and deployment role, restricted to this repository's `main` branch.
- After setup, every push to `main` deploys the `inkfig-user-system` stack in `eu-west-1`.
- No migration is required.

### Git

- Branch: `main`
- Commit: `0449170`
- Push: `successful`

### Notes

The first workflow run will fail at AWS authentication until `AWS_DEPLOY_ROLE_ARN` and the other required secrets exist. Local `samconfig.toml` changes and the pre-existing empty untracked `aws` file were preserved and intentionally excluded.
## 2026-09-29 - Review and map the current project foundation

### Request

Read the InkFig repositories and establish an accurate understanding of the product, service boundaries, implementation status, and deployment model before future feature work.

### Changes

- Reviewed the product documentation, architecture rules, runtime entry points, health request flow, configuration, tests, SAM infrastructure, and deployment workflow.
- Confirmed this service owns registration, authentication, users, profiles, roles, permissions, access scopes, university membership, account status, and user lookup.
- Confirmed the repository currently provides architecture and deployment foundations plus health endpoints; authentication, account, authorization, and persistence workflows are not yet implemented.
- Intentionally left application behavior and configuration unchanged.

### Repositories

- `inkfig-user-system`: reviewed and documented the current identity-backend baseline.
- `inkfig-main-system`: reviewed alongside this service to verify ownership boundaries.
- `inkfig-user-FE`: reviewed alongside this service to verify client integration and deployment boundaries.

### Files

- `AGENT_FEATURE_LOG.md`: recorded the project-understanding pass.

### API

No API changes.

### Database

No migration required.

### Permissions and scope

No permissions, roles, authorization behavior, or access scopes changed.

### Frontend

No frontend changes.

### Verification

- `[passed] repository source, architecture, configuration, tests, and deployment files reviewed`
- `[passed] git diff --check`
- `[not run] application tests and builds` - documentation-only change.

### Deployment

No deployment changes or special steps.

### Git

- Branch: `main`
- Commit and push: performed after verification.

### Notes

This entry records understanding only; it does not claim that planned identity capabilities are already implemented.
## 2026-09-29 - Preserve JSON configuration in automated SAM deployment

### Request

Fix the backend deployment workflow's handling of structured CORS configuration after the same workflow pattern caused a production startup failure in the main service.

### Changes

- Replaced shell-expanded SAM overrides with an ephemeral structured JSON parameter file generated on the GitHub runner.
- Preserved the exact production CORS JSON and passed Supabase, database, and certificate secrets without printing them.
- Applied the correction to both backend workflows so the user service cannot receive the malformed `CORS_ORIGINS` value observed in the main service.
- Left application behavior, API contracts, authorization, and database schema unchanged.

### Repositories

- `inkfig-user-system`: corrected automated SAM parameter handling.
- `inkfig-main-system`: corrected the workflow responsible for the observed production 500.

### Files

- `.github/workflows/deploy.yml`: generates and supplies a structured SAM deployment-parameter file.
- `AGENT_FEATURE_LOG.md`: recorded this ticket.

### API

No API changes.

### Database

No migration required.

### Permissions and scope

- GitHub OIDC and AWS IAM permissions remain unchanged.
- No application permissions, roles, or authorization scopes changed.

### Frontend

No frontend changes.

### Verification

- `[passed] Python YAML parse of .github/workflows/deploy.yml`
- `[passed] py -m pytest` — 4 tests passed.
- `[passed] py -m mypy src tests` — no issues in 30 source files.
- `[passed] git diff --check -- .github/workflows/deploy.yml`
- `[not run] corrected GitHub Actions deployment` — triggered by pushing this fix and verified after the push.

### Deployment

- Pushing this correction triggers deployment of the `inkfig-user-system` stack and its production health check.
- No environment-secret changes or database migrations are required.

### Git

- Branch: `main`
- Commit: `39b7542`
- Push: `successful`

### Notes

The structured parameter file prevents SAM's command-line parser from truncating JSON values containing quotation marks.
## 2026-09-29 - Use a SAM-supported deployment parameter file

### Request

Complete the automated CORS deployment correction after the first structured-parameter workflow run failed immediately in the SAM deploy step.

### Changes

- Changed the ephemeral parameter filename from `.json` to `.yaml`, one of the file extensions supported by the installed SAM CLI parameter parser.
- Retained JSON-formatted content because JSON is valid YAML and preserves the CORS array and secret strings exactly.
- Left application behavior, APIs, authorization, infrastructure resources, and database schema unchanged.

### Repositories

- `inkfig-user-system`: corrected the deployment parameter-file extension.
- `inkfig-main-system`: applied the same correction.

### Files

- `.github/workflows/deploy.yml`: writes the structured parameter document with a SAM-supported `.yaml` extension.
- `AGENT_FEATURE_LOG.md`: recorded this ticket.

### API

No API changes.

### Database

No migration required.

### Permissions and scope

- No GitHub, AWS IAM, application permission, role, or scope changes.

### Frontend

No frontend changes.

### Verification

- `[passed] installed SAM CLI parameter parser loaded the YAML file and returned ["https://inkfig-hu.com"] exactly`
- `[passed] Python YAML parse of .github/workflows/deploy.yml`
- `[passed] git diff --check -- .github/workflows/deploy.yml`
- `[failed] prior corrected GitHub Actions deployment` — SAM rejected `.json` as an unsupported parameter-file extension before contacting CloudFormation.

### Deployment

- Pushing this correction triggers the user production deployment again.
- No secret, configuration-value, or migration changes are required.

### Git

- Branch: `main`
- Commit: `484d9e0`
- Push: `successful`

### Notes

The parameter document remains structured and ephemeral; only its extension changed for SAM CLI compatibility.

## 2026-09-30 - Add Hebron University account registration

### Request

Create the first-visit signup flow with required university email, full name, phone number, gender, date of birth, password, and password confirmation fields, with authoritative backend validation and database persistence.

### Changes

- Added a clean-architecture registration workflow that creates an active Supabase Auth user and its application profile.
- Enforced backend-only organization rules: exactly eight digits before `@students.hebron.edu`, or a non-empty valid local part before `@hebron.edu`.
- Required every field, normalized email/phone/full name, required a past birth date, restricted gender to `male` or `female`, required an 8-128 character password, and required matching confirmation.
- Added compensation that deletes the newly created Auth user when profile persistence fails.
- Kept network and database initialization lazy and request-scoped for future Lambda SnapStart compatibility.
- Intentionally left login, email verification, roles, permissions, and the main business service unchanged.

### Repositories

- `inkfig-user-system`: added registration API, Supabase Auth integration, profile persistence, migration runner, migration, tests, and deployment migration step.
- `inkfig-user-FE`: added the matching first-visit and signup experience in its own repository.

### Files

- `src/entities/dto/registration.py`: defines and validates registration contracts.
- `src/app/services/registration_service.py`: coordinates Auth and profile creation with compensation.
- `src/infrastructure/integrations/supabase_auth.py`: creates and deletes Supabase Auth users with the backend secret.
- `src/infrastructure/db/postgres/models/user_profile.py`: maps persisted user profiles.
- `src/infrastructure/repositories/user_profile_repository.py`: persists profile records transactionally.
- `src/interface/api/routes/registration.py`: exposes the public signup endpoint and error mapping.
- `migrations/20260930_001_create_user_profiles.sql`: creates and protects the profile table.
- `migrations/run.py`: applies timestamped SQL migrations once.
- `.github/workflows/deploy.yml`: runs database migrations before Lambda deployment.
- `tests/test_registration.py`: covers email formats, required fields, password matching, successful registration, and compensation.

### API

- `POST /api/v1/auth/signup`: accepts required `email`, `full_name`, `phone_number`, `gender`, `date_of_birth`, `password`, and `password_confirmation`; returns `201` with the non-secret user profile, `409` for an existing email, `422` for validation failures, and `503` when Supabase Auth is unavailable.
- Passwords and password confirmation are never persisted in `user_profiles` or returned.

### Database

- Migration: `20260930_001_create_user_profiles.sql`
- Creates `public.user_profiles` keyed to `auth.users(id)` with `ON DELETE CASCADE`, required profile columns, active default, timestamps, gender/birth-date/university-email constraints, a case-insensitive unique email index, and an active-account index.
- Enables RLS, removes direct `anon` and `authenticated` table access, and grants service-role access; the backend PostgreSQL connection performs registration writes.
- The migration is additive and idempotently tracked in `public.schema_migrations`; rollback requires dropping `user_profiles` only after preserving profile data and considering Auth-user dependencies.

### Permissions and scope

- Signup is public and requires no existing role or permission.
- Only Hebron University student/staff email formats are accepted.
- Profile storage is inaccessible directly to anonymous/authenticated database roles; validation and creation are backend-controlled.

### Frontend

- The corresponding frontend ticket adds welcome and signup routes, required fields, localized feedback, loading/success/error states, and responsive RTL/LTR styling.

### Verification

- `[passed] py -3.12 -m pytest` - 19 tests passed.
- `[passed] py -3.12 -m mypy src tests` - no issues in 44 source files.
- `[passed] py -3.12 -m compileall -q src tests migrations`
- `[passed] sam validate --lint`
- `[passed] sam build`
- `[passed] git diff --check`
- `[not run] live signup against production Supabase` - migration and deployment are intentionally performed by the protected main-branch workflow after merge.

### Deployment

- Deploy `inkfig-user-system`; the workflow applies the database migration before SAM deployment.
- The existing `SUPABASE_URL`, `SUPABASE_SECRET_KEY`, and Session Pooler `DATABASE_URL` secrets are required; no new environment variables are needed.
- Deploy the frontend after or with the backend so the signup API exists when the form becomes public.

### Git

- Branch: `feature/user-signup`
- Commit: `c3ab400`
- Push: `successful`

### Notes

Supabase email confirmation is currently set to confirmed at backend account creation because this ticket validates organization format but does not introduce an email-verification workflow. Rate limiting and login remain follow-up authentication work.

## 2026-09-30 - Require ten-digit signup phone numbers

### Request

Confirm the Hebron University email validation and require signup phone numbers to contain exactly 10 digits.

### Changes

- Confirmed the backend continues to accept only eight-digit `@students.hebron.edu` addresses and valid non-empty `@hebron.edu` addresses.
- Changed authoritative phone validation from a variable international length to exactly 10 numeric digits.
- Continued normalizing spaces and hyphens before validation and persistence; plus-prefixed/international-length values are rejected.
- Added focused rejection coverage for 9-digit, 11-digit, plus-prefixed, and alphanumeric phone values.
- Intentionally left all other signup fields, Supabase Auth creation, profile persistence, compensation, and account status unchanged.

### Repositories

- `inkfig-user-system`: tightened the backend registration contract and tests.
- `inkfig-user-FE`: mirrored the exact 10-digit rule in the signup experience.
- `inkfig-main-system`: no changes required.

### Files

- `src/entities/dto/registration.py`: requires exactly 10 normalized digits.
- `tests/test_registration.py`: updates the valid fixture and adds invalid-length/content cases.
- `README.md`: documents the authoritative phone requirement.

### API

- `POST /api/v1/auth/signup`: `phone_number` must normalize to exactly 10 digits; invalid values return `422`. Request and response field names are unchanged.

### Database

No migration required. The existing `phone_number` column already stores the normalized value and is large enough for 10 digits.

### Permissions and scope

- Signup remains public and grants no role or permission.
- Hebron organization and phone validation remain backend-enforced.
- No account, company, role, permission, or data-scope behavior changed.

### Frontend

- The frontend mirrors the rule for immediate feedback; backend validation remains authoritative.

### Verification

- `[passed] py -3.12 -m pytest` - 23 tests passed.
- `[passed] py -3.12 -m mypy src tests` - no issues in 44 source files.
- `[passed] py -3.12 -m compileall -q src tests migrations`
- `[passed] git diff --check`

### Deployment

- Push to `main` triggers the existing user-backend AWS deployment workflow.
- No migration, environment-variable, or configuration change is required.
- Deploy the user backend before the frontend so the authoritative API rule is active first.

### Git

- Branch: `main`
- Commit: this ticket's focused commit
- Push: `successful`

### Notes

Phone validation checks digit count only; country/carrier ownership verification is outside this ticket.

## 2026-09-30 - Verify signup email before account activation

### Request

Generate and email a time-limited code after signup, validate the submitted code, and make the account usable only after successful verification.

### Changes

- Signup now creates an unconfirmed Supabase identity and an inactive profile, generates a cryptographically random six-digit code, stores only its HMAC-SHA256 hash, and sends the code through the configured Brevo template.
- Codes expire after 10 minutes, are single-use, allow at most five failed attempts, and can be resent after a 60-second cooldown; resending invalidates the previous code.
- Successful verification confirms the Supabase email and activates the profile; signup compensation deletes the pending identity if database persistence or email delivery fails.
- Existing active accounts remain active and are backfilled as previously verified.
- Hebron email, ten-digit phone, password, profile, and role behavior outside verification remain unchanged.

### Repositories

- `inkfig-user-system`: added verification domain contracts, workflow, Brevo and Supabase integrations, persistence, API endpoints, migration, deployment configuration, and tests.
- `inkfig-user-FE`: added the verification and resend user experience.
- `inkfig-main-system`: no changes required.

### Files

- `src/app/services/registration_service.py`: coordinates pending signup, secure code verification, activation, expiry, attempts, and resend cooldown.
- `src/entities/dto/registration.py`: adds verification request, response, and persistence contracts.
- `src/entities/exceptions/registration.py`: adds verification and email-delivery errors.
- `src/entities/repositories/registration.py`: expands the authentication, persistence, and email gateway interfaces.
- `src/infrastructure/integrations/brevo_email.py`: sends the English Brevo transactional template without logging the code or API key.
- `src/infrastructure/integrations/supabase_auth.py`: creates unconfirmed identities and confirms them after code verification.
- `src/infrastructure/db/postgres/models/user_profile.py`: maps inactive profiles, verification state, and hashed-code records.
- `src/infrastructure/repositories/user_profile_repository.py`: persists, locks, consumes, replaces, and activates verification challenges.
- `migrations/20260930_002_add_email_verification.sql`: adds email verification persistence and profile verification state.
- `src/interface/api/controllers/registration_controller.py`, `src/interface/api/routes/registration.py`, `src/interface/dependencies/registration.py`: expose and wire the verification workflow.
- `.env.example`, `template.yaml`, `.github/workflows/deploy.yml`: document and deploy Brevo configuration.
- `tests/test_registration.py`: covers pending signup, hashed codes, successful verification, invalid attempts, expiry, and compensation.

### API

- `POST /api/v1/auth/signup`: now returns the normalized email, `verification_required`, code lifetime, and resend cooldown after creating an inactive pending account and sending its code; returns `409` for duplicates and `503` for provider/email failures.
- `POST /api/v1/auth/verify-email`: accepts `email` and an exact six-digit `code`; activates the account on success and returns `400` for an incorrect code, `404` when no pending challenge exists, `410` when expired, `429` after the attempt limit, and `503` for provider failure.
- `POST /api/v1/auth/resend-verification`: accepts `email`, sends a replacement code, invalidates the previous code, and returns lifetime/cooldown data; returns `404`, `429`, or `503` as applicable.

### Database

- Migration: `20260930_002_add_email_verification.sql`
- Adds nullable `user_profiles.email_verified_at`, changes the default for new profiles to inactive, and backfills active existing profiles with their creation timestamp.
- Adds `email_verification_codes` with profile foreign key/cascade, hash, expiry, attempt limit, consumed/invalidated timestamps, pending and expiry indexes, RLS, and service-role-only access.
- Rollback must preserve or export verification audit data before dropping the table/column; restoring the former active default would re-enable unverified signup and is not recommended.

### Permissions and scope

- Signup, verification, and resend are public endpoints and grant no application role or permission.
- Only Hebron University email formats are accepted; account activation is limited to the matching pending identity.
- Supabase service-role and database service credentials remain backend-only; Brevo credentials never reach the frontend.
- Verification state, attempt limits, expiry, and activation are validated by the backend.

### Frontend

- Signup redirects to the localized `/:language/verify-email` route with the email prefilled.
- The responsive RTL/LTR form accepts exactly six digits, displays expiry/invalid/attempt errors, provides a resend cooldown, and links to login only after success.
- Existing visual language, theme behavior, welcome/login/signup routes, and navigation remain unchanged.

### Verification

- `[passed] py -3.12 -m pytest` - 26 tests passed.
- `[passed] py -3.12 -m mypy src tests` - no issues in 45 source files.
- `[passed] py -3.12 -m compileall -q src tests`
- `[passed] sam validate --lint`
- `[passed] sam build`
- `[passed] git diff --check`
- `[failed] initial py -3.12 -m mypy src tests` - the deliberate failing repository test double lacked the expanded protocol methods; the double was completed and the rerun passed.
- `[not run] live Brevo delivery and production signup` - no recipient address was supplied and production migration/deployment is handled by the protected workflow.

### Deployment

- Deploy `inkfig-user-system`; migration `20260930_002_add_email_verification.sql` must run before the SAM deployment and the existing workflow does so.
- Production requires `BREVO_API_KEY`, `BREVO_SENDER_EMAIL`, `BREVO_SENDER_NAME`, and `BREVO_VERIFY_EMAIL_TEMPLATE_ID` GitHub environment secrets in addition to the existing Supabase/database secrets.
- Deploy `inkfig-user-FE` after the backend deployment succeeds.

### Git

- Branch: `main`
- Commit: this ticket's focused commit
- Push: `successful`

### Notes

Pending identities and profiles exist only to hold the password securely in Supabase; they remain unconfirmed and inactive until the code succeeds. Rotating `SUPABASE_SECRET_KEY` invalidates outstanding code hashes, so users with pending codes must request replacements after a rotation.

## 2026-09-30 - Resume pending signup instead of reporting a duplicate account

### Request

Fix signup returning `409 An account with this email already exists` for an email whose earlier registration is still pending verification.

### Changes

- Distinguished a pending, inactive signup from a completed account when Supabase reports that the identity already exists.
- A repeated signup now resumes the existing verification flow and sends a replacement code when the resend cooldown has elapsed.
- During the cooldown, the existing verification remains valid and the response reports the remaining expiry and cooldown durations.
- Completed accounts and orphaned provider identities without a pending application profile continue to return `409`.

### Repositories

- `inkfig-user-system`: corrected pending-registration recovery and added regression coverage.
- `inkfig-user-FE`: no changes required because the successful signup response contract is unchanged.
- `inkfig-main-system`: no changes required.

### Files

- `src/app/services/registration_service.py`: resumes an existing pending verification after a duplicate Supabase identity response.
- `tests/test_registration.py`: covers pending-signup recovery and preserves conflicts for completed accounts.
- `AGENT_FEATURE_LOG.md`: records this fix.

### API

- `POST /api/v1/auth/signup`: returns the existing `201` pending-verification response for an inactive account with a pending challenge; genuine completed-account duplicates still return `409`.
- Request and response fields are unchanged.

### Database

No migration required.

### Permissions and scope

- Signup remains public and grants no role or permission.
- Only an existing inactive profile with a pending verification challenge can be resumed.
- The retry does not replace the existing Supabase password or take over an active account.

### Frontend

No frontend change is required. The existing signup success path proceeds to the email-verification screen.

### Verification

- `[passed] py -3.13 -m pytest` - 28 tests passed.
- `[passed] py -3.13 -m mypy src tests` - no issues in 45 source files.
- `[passed] py -3.13 -m compileall -q src tests migrations` using a workspace bytecode cache because existing source cache directories are not writable in this environment.
- `[passed] git diff --check`
- `[not run] py -3.12 verification` - Python 3.12 is not installed in this environment; Python 3.13 completed the full suite.
- `[not run] live production signup` - requires deployment through the protected main-branch workflow and a real university mailbox.

### Deployment

- Merge this backend branch into `main` to trigger tests, SAM build, database migration runner, AWS deployment, and the production health check.
- No new migration, secret, environment variable, or frontend deployment is required.

### Git

- Branch: `fix/resume-pending-signup`
- Commit: this ticket's focused commit.
- Push: feature branch pushed to `origin` for pull-request review.

### Notes

The retry intentionally keeps the password from the original pending registration; changing an existing identity's password through a public signup retry would be unsafe.

## 2026-09-30 - Recover orphaned unconfirmed Supabase signup identities

### Request

Fix signup still returning `409` for `22220013@students.hebron.edu` when no matching account appears in the application profile table.

### Changes

- Added recovery for an unconfirmed Supabase Auth identity that has no matching pending application profile.
- The backend locates the exact normalized Auth email, refuses recovery when the identity is confirmed, and replaces only an unconfirmed orphan before recreating the normal pending profile and verification challenge.
- Preserved pending-profile resume behavior and completed-account duplicate protection.
- Kept network clients request-scoped and generated identity, code, and timestamp state during the request for future Lambda SnapStart compatibility.

### Repositories

- `inkfig-user-system`: added orphaned Auth identity recovery and regression coverage.
- `inkfig-main-system`: no changes required.
- `inkfig-user-FE`: no changes required because the signup contract is unchanged.

### Files

- `src/entities/repositories/registration.py`: extends the Auth gateway contract with safe unconfirmed-user replacement.
- `src/infrastructure/integrations/supabase_auth.py`: finds an exact Auth user and replaces it only when unconfirmed.
- `src/app/services/registration_service.py`: invokes orphan recovery only when no pending profile exists.
- `tests/test_registration.py`: verifies recovery creates the normal pending verification flow.
- `AGENT_FEATURE_LOG.md`: records this ticket.

### API

- `POST /api/v1/auth/signup`: an unconfirmed Supabase identity without a profile can now restart registration and receive the existing `201` verification response.
- Confirmed identities continue to return `409`; request and response fields are unchanged.

### Database

No migration required.

### Permissions and scope

- Recovery applies only to the exact normalized email and only when Supabase reports that it is unconfirmed and no pending application profile exists.
- The user must still prove mailbox ownership using the newly issued verification code.
- Confirmed identities and active profiles cannot be replaced through public signup.

### Frontend

No frontend changes. The existing successful-signup path continues to the verification screen.

### Verification

- `[passed] py -3.13 -m pytest -p no:cacheprovider` - 29 tests passed.
- `[passed] py -3.13 -m mypy src tests` - no issues in 45 source files.
- `[passed] py -3.13 -m compileall -q src tests migrations` using a workspace bytecode cache.
- `[passed] git diff --check`
- `[failed] initial verification run` - a misplaced response-parsing block caused an indentation error; it was corrected before the full suite passed.
- `[not run] production Auth lookup` - this checkout has no production `.env`; no credentials were exposed or added.

### Deployment

- Push `inkfig-user-system` directly to `main` to run tests, migrations, SAM build, AWS deployment, and the production health check.
- No migration, new secret, environment variable, frontend deployment, or deployment-order change is required.

### Notes

Supabase Auth identities are stored separately from `public.user_profiles`, so an orphan can exist even when the application table contains no matching email.

## 2026-09-30 - Move authentication ownership into InkFig

### Request

Use Supabase only as the hosted PostgreSQL database and move user credentials, email activation, login, JWTs, refresh tokens, and logout into the InkFig backend.

### Changes

- Removed all Supabase Auth API integration and configuration from the user backend.
- Signup now generates its user ID, hashes the password with salted PBKDF2-HMAC-SHA256 at 600,000 iterations, and transactionally stores the InkFig user, profile, and verification challenge in PostgreSQL.
- Email verification now activates the InkFig user and profile without calling Supabase Auth.
- Added backend login with generic credential errors and explicit inactive/unverified-account rejection.
- Added InkFig-signed HS256 access JWTs with issuer, subject, email, token-version, issued-at, expiry, and token-type claims; the signing secret must contain at least 32 bytes.
- Added opaque refresh tokens stored only as SHA-256 hashes, rotated on every refresh, and revoked on logout.
- Preserved Hebron email, ten-digit phone, Brevo verification, code expiry, attempt limits, and resend cooldown behavior.

### Repositories

- `inkfig-user-system`: owns credentials, authentication workflows, token issuance, persistence, migration, APIs, deployment configuration, and tests.
- `inkfig-user-FE`: connects the login and logout UI to InkFig authentication.
- `inkfig-main-system`: no changes required.

### Files

- `src/app/services/authentication_service.py`: implements login, access/refresh issuance, refresh rotation, and logout.
- `src/app/services/registration_service.py`: replaces Supabase Auth creation/confirmation with local password hashing and activation.
- `src/entities/dto/authentication.py`, `src/entities/exceptions/authentication.py`, `src/entities/repositories/authentication.py`: define authentication contracts and domain errors.
- `src/infrastructure/security/passwords.py`: implements salted PBKDF2 password hashing and constant-time verification.
- `src/infrastructure/repositories/authentication_repository.py`: reads InkFig users and persists/rotates/revokes refresh tokens.
- `src/infrastructure/repositories/user_profile_repository.py`: creates InkFig users with profiles and activates both after verification.
- `src/infrastructure/db/postgres/models/user_profile.py`: maps `users` and `refresh_tokens` and redirects foreign keys from Supabase Auth.
- `src/infrastructure/integrations/supabase_auth.py`: deleted because Supabase Auth is no longer used.
- `src/interface/api/routes/authentication.py`, `src/interface/api/controllers/authentication_controller.py`, `src/interface/dependencies/authentication.py`: expose and wire authentication endpoints.
- `migrations/20260930_003_move_authentication_to_inkfig.sql`: creates InkFig authentication storage and redirects ownership.
- `.env.example`, `template.yaml`, `.github/workflows/deploy.yml`: replace Supabase Auth settings with InkFig JWT settings.
- `tests/test_authentication.py`, `tests/test_registration.py`, `tests/test_health.py`: cover password hashing, login, JWT claims, inactivity, refresh rotation, and the revised signup flow.

### API

- `POST /api/v1/auth/login`: accepts `email` and `password`; returns an InkFig access JWT, opaque refresh token, expiry, and user summary; returns `401` for invalid credentials and `403` until email verification/activation.
- `POST /api/v1/auth/refresh`: accepts `refresh_token`, consumes it once, and returns a rotated session; returns `401` for invalid, expired, reused, or inactive-account tokens.
- `POST /api/v1/auth/logout`: accepts `refresh_token`, revokes it idempotently, and returns `204`.
- `POST /api/v1/auth/signup`, `/verify-email`, and `/resend-verification`: preserve their public contracts but now use only InkFig-owned database identities.

### Database

- Migration: `20260930_003_move_authentication_to_inkfig.sql`
- Creates `public.user_accounts` with unique normalized email, password hash, active/verified state, token version, timestamps, and Hebron-email constraint; the dedicated name avoids the pre-existing unrelated `public.users` table.
- Creates `public.refresh_tokens` with unique token hash, expiry/revocation timestamps, user cascade, and lookup/expiry indexes.
- Backfills existing profiles into `users`, preserves IDs/status/timestamps, and redirects profile/verification foreign keys from `auth.users` to `public.users`.
- Existing accounts receive a non-authenticating password sentinel because Supabase Auth passwords are intentionally not imported; they require a future password-reset flow.
- Enables RLS and restricts both new tables to backend service-role database access. Rollback requires restoring the old `auth.users` foreign keys and Supabase Auth identities before removing these tables.

### Permissions and scope

- Signup, verification, login, refresh, and logout remain public authentication endpoints and grant no domain role.
- Only active, email-verified InkFig users receive tokens; backend checks are authoritative.
- JWT claims currently contain no domain permissions; future protected endpoints must load backend roles/scopes and validate the InkFig issuer/signature/expiry/token version.
- Supabase Auth keys are no longer deployed or used by this service; Supabase provides PostgreSQL hosting only.

### Frontend

- The login form now calls InkFig login, handles invalid credentials and unverified accounts, stores the returned session, and enables authenticated navigation.
- Logout calls the InkFig revocation endpoint and clears local session state even if the network request fails.

### Verification

- `[passed] py -3.12 -m pytest -q` - 31 tests passed.
- `[passed] py -3.12 -m mypy src tests` - no issues in 55 source files.
- `[passed] py -3.12 -m compileall -q src tests migrations`
- `[passed] sam validate --lint`
- `[passed] sam build`
- `[passed] git diff --check`
- `[not run] production login` - requires migration and deployment through the protected workflow.

### Deployment

- Deploy `inkfig-user-system`; migration `20260930_003_move_authentication_to_inkfig.sql` must run before Lambda deployment and the workflow runs it first.
- Production requires the new `JWT_SECRET` secret with at least 32 bytes; it was supplied in the GitHub `production` environment before push.
- `SUPABASE_URL` and `SUPABASE_SECRET_KEY` are no longer passed to this service; `DATABASE_URL` remains required for the Supabase-hosted PostgreSQL database.
- Deploy `inkfig-user-FE` only after the backend workflow succeeds.

### Git

- Branch: `main`
- Commit: this ticket's focused commit
- Push: `successful`

### Notes

Existing Supabase Auth rows are deliberately left untouched but are no longer read or written by InkFig. A password-reset feature is required before legacy users can authenticate through the new backend.

## 2026-09-30 - Recover migrated legacy accounts through verified signup

### Request

Allow `22220013@students.hebron.edu` and other accounts migrated from Supabase Auth to register in InkFig instead of receiving `409 An account with this email already exists`.

### Changes

- Signup now detects only accounts carrying the migration's non-authenticating `!password-reset-required!` sentinel.
- A recoverable legacy account keeps its user ID, receives the newly submitted password hash and profile fields, becomes inactive/unverified, revokes old refresh tokens, invalidates old challenges, and receives a new verification code.
- The account becomes usable only after the normal email-code verification succeeds.
- Current InkFig accounts with real password hashes remain protected and continue returning `409`.

### Repositories

- `inkfig-user-system`: added safe legacy-account recovery during signup.
- `inkfig-user-FE`: no changes required; the signup success contract is unchanged.
- `inkfig-main-system`: no changes required.

### Files

- `src/app/services/registration_service.py`: chooses the migrated user ID and starts its verification flow.
- `src/entities/repositories/registration.py`: adds legacy lookup/restart repository contracts.
- `src/infrastructure/repositories/user_profile_repository.py`: atomically replaces only sentinel credentials, refresh tokens, verification challenges, and profile state.
- `tests/test_registration.py`: covers migrated-account recovery and identity preservation.

### API

- `POST /api/v1/auth/signup`: migrated sentinel accounts now return the normal `201` verification-required response; active/current InkFig duplicates still return `409`. Request and response fields are unchanged.

### Database

No migration required. Recovery uses the sentinel written by `20260930_003_move_authentication_to_inkfig.sql` and existing account/profile/verification tables.

### Permissions and scope

- Signup remains public and grants no role or permission.
- Recovery is backend-limited to exact normalized emails with the migration sentinel and still requires mailbox ownership through the six-digit code.
- Current credentials cannot be replaced through this path; backend validation is authoritative.

### Frontend

No frontend changes. Successful recovery follows the existing localized verification screen and resend workflow.

### Verification

- `[passed] py -3.12 -m pytest -q` - 32 tests passed.
- `[passed] py -3.12 -m mypy src tests` - no issues in 55 source files.
- `[passed] py -3.12 -m compileall -q src tests migrations`
- `[passed] git diff --check`
- `[not run] live signup for 22220013@students.hebron.edu` - deployment must complete before sending a real verification email.

### Deployment

- Deploy `inkfig-user-system` through the existing AWS workflow.
- No migration, new secret, environment-variable, or frontend deployment is required.

### Git

- Branch: `main`
- Commit: this ticket's focused commit
- Push: `successful`

### Notes

Recovery deliberately reuses the migrated user ID so profiles and future references remain stable.

## 2026-09-30 - Fix false duplicate-email response during new signup

### Request

Reproduce and resolve the persistent `409 An account with this email already exists` response for `22220013@students.hebron.edu` using production API and database diagnostics.

### Changes

- Confirmed through targeted production queries that the email had no InkFig account, profile, verification challenge, legacy public-user row, or Supabase Auth identity.
- Reproduced the production `409` and then reproduced the underlying repository failure in a rolled-back ORM transaction.
- Fixed creation ordering by flushing the new `user_accounts` row before inserting its dependent profile and verification challenge.
- Restricted duplicate-email translation to PostgreSQL unique violations (`23505`); foreign-key and other integrity failures are no longer incorrectly reported as duplicate accounts.
- Removed the temporary diagnostic script after verification and intentionally left frontend behavior unchanged.

### Repositories

- `inkfig-user-system`: corrected transactional account creation and error classification.
- `inkfig-user-FE`: no changes required.
- `inkfig-main-system`: no changes required.

### Files

- `src/infrastructure/repositories/user_profile_repository.py`: enforces parent-before-child flush ordering and maps only unique violations to `EmailAlreadyRegisteredError`.
- `AGENT_FEATURE_LOG.md`: records the diagnosis, fix, and verification.

### API

- `POST /api/v1/auth/signup`: genuinely new emails can now create their account/profile/challenge; `409` is returned only for actual unique conflicts. Request and successful response fields are unchanged.

### Database

No migration required. Existing foreign keys are correct; the defect was ORM flush ordering. All diagnostic inserts were transactionally rolled back and created no records.

### Permissions and scope

- Signup remains public and limited to validated Hebron University emails.
- Email verification remains mandatory before activation.
- Backend database constraints and error classification remain authoritative.

### Frontend

No frontend changes. The existing signup and verification pages consume the unchanged API contract.

### Verification

- `[passed] production read-only account-state queries` - no record existed in the five relevant locations for the reported email.
- `[passed] production API reproduction` - confirmed the pre-fix `409`.
- `[passed] rolled-back raw SQL insert` - schema accepted the complete account graph.
- `[failed] initial rolled-back ORM flush` - exposed `email_verification_codes_user_id_fkey` because the child flushed first.
- `[passed] corrected rolled-back ORM flush` - parent-first ordering succeeded without persisting data.
- `[passed] py -3.12 -m pytest -q` - 32 tests passed.
- `[passed] py -3.12 -m mypy src tests` - no issues in 55 source files.
- `[passed] git diff --check`

### Deployment

- Deploy `inkfig-user-system` through the existing AWS workflow.
- No migration, new secret, environment-variable, or frontend deployment is required.

### Git

- Branch: `main`
- Commit: this ticket's focused commit
- Push: `successful`

### Notes

The in-app browser control was unavailable in this session; the same deployed signup endpoint was exercised directly and the production database was inspected without exposing secrets or password hashes.

## 2026-09-30 - Verify corrected signup in production

### Request

Confirm the reported email can register after the false-conflict fix and leave it ready for the user's real registration.

### Changes

- Submitted the complete production signup request for `22220013@students.hebron.edu` after deployment and received the expected verification-required response.
- Deleted only the temporary test account afterward; foreign-key cascades removed its temporary profile and verification challenge so the user can register with their real fields and password.
- Intentionally left application behavior unchanged after the verified fix.

### Repositories

- `inkfig-user-system`: recorded production verification and targeted test-data cleanup.

### Files

- `AGENT_FEATURE_LOG.md`: records the live result and cleanup.

### API

- `POST /api/v1/auth/signup`: production returned `201` with `verification_required: true`, a 600-second lifetime, and 60-second resend cooldown.

### Database

No migration required. One temporary test `user_accounts` row was deleted by exact email and its dependent test rows were cascade-deleted.

### Permissions and scope

- No permissions or roles changed.
- Backend Hebron-email validation and mandatory email verification remain authoritative.

### Frontend

No frontend changes.

### Verification

- `[passed] production POST /api/v1/auth/signup` - returned `201` for the previously failing email.
- `[passed] targeted database cleanup` - returned `DELETE 1` for the temporary test account.

### Deployment

No special deployment steps. The behavioral fix was already deployed successfully.

### Git

- Branch: `main`
- Commit: this ticket's verification-log commit
- Push: `successful`

### Notes

The verification email produced by the temporary test is intentionally invalid because its corresponding test challenge was removed. The user must submit the signup form again to receive the real code.

## 2026-09-30 - Reset forgotten passwords with an email code

### Request

Allow a user who forgot their password to request an email verification code, verify it, and securely choose a new password.

### Changes

- Added a three-step password-reset workflow: request code, verify code, and confirm a new password.
- Returns the same request response for eligible and unknown accounts to reduce email-account enumeration.
- Stores only HMAC hashes of six-digit codes and opaque reset tokens, enforces 10-minute lifetimes and five code attempts, and prevents code/token reuse.
- Hashes the replacement password with the existing PBKDF2 implementation, increments the account token version, and revokes all active refresh tokens.
- Sends an English Brevo reset email and HTML-escapes user-controlled names.
- Existing signup, email verification, login, and logout behavior was intentionally left unchanged.

### Repositories

- `inkfig-user-system`: added password-reset persistence, domain/application services, Brevo delivery, API endpoints, configuration, and tests.
- `inkfig-user-FE`: consumes this API in the login recovery workflow; its changes are recorded in that repository.

### Files

- `migrations/20260930_004_add_password_reset.sql`: creates password-reset challenge storage.
- `src/app/services/password_reset_service.py`: implements request, code verification, and password confirmation rules.
- `src/entities/dto/authentication.py`: adds reset request and response DTOs.
- `src/entities/repositories/password_reset.py`: defines reset persistence and email ports.
- `src/infrastructure/repositories/password_reset_repository.py`: persists challenges, changes password hashes, and revokes sessions.
- `src/infrastructure/integrations/brevo_email.py`: sends the English reset-code email.
- `src/interface/api/routes/password_reset.py`: exposes the reset endpoints.
- `src/interface/api/controllers/password_reset_controller.py`: delegates HTTP requests to the service.
- `src/interface/dependencies/password_reset.py`: wires reset dependencies and configuration.
- `src/infrastructure/config/settings.py`, `.env.example`, `template.yaml`: define reset lifetimes and attempt limits.
- `tests/test_password_reset.py`: verifies security and workflow behavior.

### API

- `POST /api/v1/auth/password-reset/request`: accepts `email`, always returns a neutral accepted response for valid-format emails, and sends a code only for active verified accounts.
- `POST /api/v1/auth/password-reset/verify`: accepts `email` and a six-digit `code`; returns a short-lived opaque `reset_token`; returns 400 for an invalid code, 410 for expiry, and 429 after five failed attempts.
- `POST /api/v1/auth/password-reset/confirm`: accepts `email`, `reset_token`, `password`, and `password_confirmation`; validates matching 8-128 character passwords and returns 204 after changing the password.

### Database

- Migration: `20260930_004_add_password_reset.sql`
- Adds `password_reset_codes` with an account foreign key, hashed code/token fields, expiry timestamps, attempt constraints, verification/consumption/invalidation timestamps, a unique token hash, pending and expiry indexes, RLS, and service-role access.
- Rollback requires dropping `public.password_reset_codes`; no existing account data is rewritten.

### Permissions and scope

- No authenticated permission is required because password recovery must be public.
- Only active, email-verified InkFig accounts can receive a reset challenge.
- Account eligibility, code validity, token validity, password replacement, and session revocation are validated by the backend.

### Frontend

No frontend changes in this repository. The corresponding localized page and login link are in `inkfig-user-FE`.

### Verification

- `[passed] py -3.12 -m pytest -q` - 37 tests passed.
- `[passed] py -3.12 -m mypy src tests` - no issues in 62 files.
- `[passed] py -3.12 -m compileall -q src tests`
- `[passed] sam validate --lint`
- `[passed] sam build`
- `[passed] git diff --check`

### Deployment

- Deploy `inkfig-user-system`; the existing workflow must run migration 004 before the Lambda deployment.
- Deploy `inkfig-user-FE` after the backend succeeds.
- Existing Brevo and JWT secrets are reused; no new secret is required. Optional reset TTL/attempt environment values have defaults in the SAM template.

### Git

- Branch: `main`
- Commit: this ticket's focused commit
- Push: `successful`

### Notes

Requesting another reset code invalidates any earlier unconsumed challenge. Successful reset revokes refresh tokens, while already-issued short-lived access tokens also become invalid because the account token version is incremented.

## 2026-09-30 - Reuse the verification email template for password resets

### Request

Send password-reset codes with the same branded Brevo template used for signup email verification.

### Changes

- Replaced the reset email's inline HTML with the configured shared Brevo template ID.
- Added a `code_purpose` template parameter so signup and password-reset messages can display context-appropriate wording in the same design.
- Overrides the reset message subject with `Your InkFig password reset code`.
- Existing code generation, expiry, attempt limits, account eligibility, and password-reset behavior were intentionally left unchanged.

### Repositories

- `inkfig-user-system`: changed Brevo payload construction and added regression coverage.

### Files

- `src/infrastructure/integrations/brevo_email.py`: uses one template for both code-email purposes.
- `tests/test_brevo_email.py`: verifies both messages use the same template and that reset no longer sends inline HTML.

### API

No API changes.

### Database

No migration required.

### Permissions and scope

- No permissions, roles, or access scopes changed.
- Signup and password-reset eligibility continue to be validated by the backend.

### Frontend

No frontend changes.

### Verification

- `[passed] py -3.12 -m pytest -q` - 38 tests passed.
- `[passed] py -3.12 -m mypy src tests` - no issues in 63 files.
- `[passed] py -3.12 -m compileall -q src tests`
- `[passed] git diff --check`

### Deployment

- Deploy `inkfig-user-system` through the existing AWS workflow.
- No migration or new environment variable is required.
- Update the existing Brevo template sentence to use `{{ params.code_purpose }}` so its wording matches signup and reset messages.

### Git

- Branch: `main`
- Commit: this ticket's focused commit
- Push: `successful`

### Notes

The shared Brevo template should say `Use the verification code below to {{ params.code_purpose }}:`. Existing `full_name`, `verification_code`, and `expires_minutes` parameters remain available.

## 2026-09-30 - Limit verification-code emails to five per hour

### Request

Limit registration and password-reset code emails to five, then prevent another code for one hour and explain the lock to the user.

### Changes

- Added a shared database-backed limiter for registration and password-reset emails.
- Allows one send every 60 seconds; the fifth code is delivered and starts a one-hour lock.
- During the lock, no code is generated, no active challenge is replaced, and no email is sent.
- Uses HMAC email identifiers rather than storing additional plaintext email addresses.
- Uses a PostgreSQL transaction advisory lock so concurrent Lambda requests cannot bypass the counter.
- Applies password-reset tracking to unknown addresses as well, preserving the neutral response and preventing account discovery.
- Existing code expiry, five incorrect-code attempts, verification, and password-reset authorization were intentionally left unchanged.

### Repositories

- `inkfig-user-system`: added persistent rate limiting, API response metadata, configuration, migration, and tests.
- `inkfig-user-FE`: displays the lock message and countdown; its changes are recorded in that repository.

### Files

- `migrations/20260930_005_add_email_code_rate_limits.sql`: creates hashed per-purpose rate-limit state.
- `src/entities/dto/email_code_rate_limit.py`: defines limiter decisions.
- `src/entities/repositories/email_code_rate_limit.py`: defines the persistence port.
- `src/entities/exceptions/email_code_rate_limit.py`: carries hourly retry information.
- `src/infrastructure/repositories/email_code_rate_limit_repository.py`: atomically reserves email sends.
- `src/infrastructure/db/postgres/models/user_profile.py`: maps the rate-limit table.
- `src/app/services/registration_service.py`: applies limits to signup and resend emails.
- `src/app/services/password_reset_service.py`: applies neutral limits to reset requests.
- `src/entities/dto/registration.py`, `src/entities/dto/authentication.py`: expose resend delay and hourly-lock state.
- `src/interface/api/routes/registration.py`: returns 429 and `Retry-After` for a locked verification email.
- `src/infrastructure/config/settings.py`, `.env.example`, `template.yaml`: configure five sends and the one-hour block.
- `tests/test_registration.py`, `tests/test_password_reset.py`: verify fifth-send and locked-send behavior.

### API

- `POST /api/v1/auth/signup`: response adds `hourly_limit_reached`; returns 429 with `Retry-After` when the email is already locked.
- `POST /api/v1/auth/resend-verification`: response adds `hourly_limit_reached`; the fifth send returns a 3600-second delay, while locked requests return 429.
- `POST /api/v1/auth/password-reset/request`: response adds `resend_after_seconds` and `hourly_limit_reached`; it continues returning neutral 202 responses for unknown, ineligible, cooldown-limited, and hourly-limited emails.

### Database

- Migration: `20260930_005_add_email_code_rate_limits.sql`
- Adds `email_code_rate_limits` with composite purpose/hash primary key, nonnegative send counter, last-send and blocked-until timestamps, a partial block-expiry index, RLS, and service-role-only access.
- Existing users and challenges require no backfill. Rollback drops only the limiter table and removes enforcement state.

### Permissions and scope

- No authenticated permission is required for public registration or password recovery.
- Limits are isolated by normalized email and purpose, so registration and password reset have independent counters.
- Eligibility, resend limits, challenge creation, and email delivery decisions are backend-enforced.

### Frontend

No frontend changes in this repository. The frontend consumes the new delay and lock fields.

### Verification

- `[passed] py -3.12 -m pytest -q` - 41 tests passed.
- `[passed] py -3.12 -m mypy src tests` - no issues in 67 files.
- `[passed] py -3.12 -m compileall -q src tests`
- `[passed] sam validate --lint`
- `[passed] sam build`
- `[passed] git diff --check`

### Deployment

- Deploy `inkfig-user-system`; migration 005 must run before the Lambda update.
- Deploy `inkfig-user-FE` after the backend succeeds.
- No new secrets are required; SAM supplies defaults of five sends and a 3600-second block.

### Git

- Branch: `main`
- Commit: this ticket's focused commit
- Push: `successful`

### Notes

The hour begins when the fifth code is issued. After it expires, the counter resets. AWS WAF/IP throttling remains a complementary future defense against distributed abuse.

## 2026-09-30 - Enforce unique registration phone numbers

### Request

Require both email addresses and phone numbers to be unique during signup and return a clear conflict for either field.

### Changes

- Added database-enforced phone-number uniqueness alongside the existing email constraints.
- Maps PostgreSQL phone uniqueness violations to a dedicated domain error and HTTP 409 response.
- Applies the same protection when restarting a migrated legacy account.
- Existing email format, ten-digit phone validation, verification, login, and account scopes were intentionally unchanged.

### Repositories

- `inkfig-user-system`: added the constraint, conflict mapping, migration, and API response.
- `inkfig-user-FE`: displays the field-specific conflict and records its UI work separately.

### Files

- `migrations/20260930_006_add_unique_phone_number.sql`: creates the unique phone index.
- `src/infrastructure/db/postgres/models/user_profile.py`: maps the named unique index.
- `src/entities/exceptions/registration.py`: adds the phone conflict domain error.
- `src/infrastructure/repositories/user_profile_repository.py`: classifies unique conflicts and safely rolls back.
- `src/interface/api/routes/registration.py`: returns the phone-specific 409 response.

### API

- `POST /api/v1/auth/signup`: returns 409 with `An account with this phone number already exists.` when the normalized submitted phone is already stored; the existing email 409 remains unchanged.

### Database

- Migration: `20260930_006_add_unique_phone_number.sql`
- Adds named unique index `user_profiles_phone_number_unique_idx` on `user_profiles.phone_number`; no backfill or default is required. Existing duplicates would prevent migration application. Rollback drops this index.

### Permissions and scope

- Signup remains public and requires no authenticated permission.
- Uniqueness applies globally to every account, regardless of role.
- Validation and conflict enforcement are performed by the backend and PostgreSQL.

### Frontend

No frontend changes in this repository.

### Verification

- `[passed] uv run --with-requirements requirements.txt pytest` - 41 tests passed.
- `[passed] uv run --with-requirements requirements.txt mypy src tests`
- `[passed] focused ruff check` - all changed backend Python files passed.
- `[passed] migration runner` - migration 006 applied to the configured Supabase database.
- `[failed] full ruff check` - pre-existing formatting and lint findings remain in unrelated files.
- `[failed] sam validate --lint` - template validated, but SAM telemetry could not access its user metadata path in the sandbox.
- `[passed] git diff --check`

### Deployment

- Deploy `inkfig-user-system`; migration 006 has already run before deployment.
- No environment-variable or secret changes are required.

### Git

- Branch: `main`
- Commit: this ticket's focused commit
- Push: `successful`

### Notes

The unique index stores and compares the already validated ten-digit representation exactly.

## 2026-10-05 - Store authentication tokens in secure cookies

### Request

Move access and refresh tokens out of browser storage and protect them with secure HTTP-only cookies.

### Changes

- Login and refresh now set tokens as cookies instead of returning token values in JSON.
- Access cookie is HttpOnly, Secure in production, SameSite=Lax, shared with InkFig API subdomains, and expires with the 15-minute access token.
- Refresh cookie is HttpOnly, Secure in production, SameSite=Strict, host-only to the user API, limited to the authentication path, and expires after 30 days.
- Refresh rotates both tokens; logout revokes the refresh token and expires both cookies.
- Local development keeps configurable cookie security and domain values.

### Repositories

- `inkfig-user-system`: issues, rotates, clears, and configures secure authentication cookies.
- `inkfig-main-system`: authenticates access cookies.
- `inkfig-user-FE`: uses credentialed requests and automatic refresh.

### Files

- `src/interface/security/auth_cookies.py`: cookie creation, deletion, and safe session response mapping.
- `src/interface/api/routes/authentication.py`: cookie-based login, refresh, and logout.
- `src/entities/dto/authentication.py`: token-free public session response.
- `src/infrastructure/config/settings.py`, `.env.example`, `template.yaml`: cookie configuration.
- `tests/test_auth_cookies.py`: security-attribute and deletion tests.

### API

- `POST /api/v1/auth/login`: returns user/session metadata and sets access and refresh cookies; token values are omitted from JSON.
- `POST /api/v1/auth/refresh`: reads the HTTP-only refresh cookie, rotates it, sets a new access cookie, and returns metadata; 401 when absent, invalid, expired, or revoked.
- `POST /api/v1/auth/logout`: reads and revokes the refresh cookie when present and expires both cookies.

### Database

No migration required. Existing hashed, rotating refresh-token storage is unchanged.

### Permissions and scope

- Cookies authenticate only the account that received them.
- Token signing, account-active checks, rotation, expiry, and revocation remain backend-enforced.
- JavaScript cannot read either token.

### Frontend

- Paired frontend removes token values from localStorage and automatically refreshes expired access.

### Verification

- `[passed] pytest — 43 tests passed`
- `[passed] mypy src tests — no issues in 70 source files`
- `[passed] focused ruff check`
- `[passed] git diff --check`

### Deployment

- Deploy main backend compatibility first, then user backend, then frontend.
- Production sets `COOKIE_DOMAIN=inkfig-hu.com` and `COOKIE_SECURE=true` through SAM.
- No migration or new secret is required.

### Git

- Branch: `main`
- Commit: `01c165f`
- Push: `successful`

### Notes

The `__Host-` prefix cannot be used because the access cookie must be shared from `user-api.inkfig-hu.com` to `main-api.inkfig-hu.com`; the refresh cookie remains host-only.
## 2026-10-05 - Establish role and permission authorization

### Request

Implement the five-role InkFig authorization model with new accounts defaulting to user and protected role/account administration.

### Changes

- Added viewer, user, supervisor, admin, and system-administrator roles with normalized permissions.
- New and existing accounts receive user by default; login and refresh tokens now include authoritative role and permission claims.
- Added user listing, role assignment, banning, and activation endpoints.
- Admins may manage only lower-ranked accounts and cannot assign admin or system-administrator; system administrators can manage all other accounts.
- Role/status changes revoke the target's refresh sessions and increment its token version.

### Repositories

- `inkfig-user-system`: owns RBAC persistence, session claims, and account administration.
- `inkfig-main-system`: consumes permission claims for work endpoints.
- `inkfig-user-FE`: consumes roles and permissions for navigation and administration.

### Files

- `migrations/20261005_007_add_rbac.sql`: creates and seeds RBAC tables and default-role trigger.
- `src/app/services/administration_service.py`: enforces hierarchy rules.
- `src/infrastructure/repositories/administration_repository.py`: persists role/status changes and revokes sessions.
- `src/interface/api/routes/administration.py`: exposes protected administration endpoints.
- Authentication DTO, repository, service, cookies, migration runner, and deployment workflow now carry RBAC data.

### API

- `GET /api/v1/admin/users`: lists accounts for users.read.
- `PATCH /api/v1/admin/users/{user_id}/role`: changes a role subject to backend hierarchy rules.
- `PATCH /api/v1/admin/users/{user_id}/status`: bans or activates a lower-ranked account.
- Login and refresh responses add role and populated permissions.

### Database

- Migration: `20261005_007_add_rbac.sql`
- Creates roles, permissions, role_permissions, and user_roles with foreign keys, uniqueness, RLS, service-role grants, canonical seeds, existing-account backfill, and automatic user assignment.
- Rollback must drop the trigger/function and four RBAC tables after dependent code is rolled back.

### Permissions and scope

- `users.read`, `users.role.manage`, and `users.status.manage` protect administration.
- Admin cannot manage peers/higher roles or assign admin/system-administrator.
- Only system-administrator can assign admin or system-administrator.
- Backend validates every management decision.

### Frontend

No frontend changes in this repository.

### Verification

- `[passed] py -3.12 -m pytest -q - 43 tests passed`
- `[passed] py -3.12 -m mypy src tests - 77 files`
- `[passed] py -3.12 -m compileall -q src tests`
- `[passed] git diff --check`

### Deployment

- Deploy this service first and run migration 007 before either consumer.
- Add GitHub production secret `SYSTEM_ADMIN_EMAIL` containing the existing account that owns the system.
- No new application secret is required.

### Git

- Branch: `main`
- Commit: `502b304`
- Push: `successful`

### Notes

Role/status changes force refresh-session revocation; the short-lived access cookie expires within 15 minutes.

## 2026-10-05 - Grant artwork save permission

### Request

Allow registered users, but not viewer-only accounts, to save and unsave published artwork.

### Changes

- Added the works.save permission through an append-only RBAC migration.
- Granted it to user, supervisor, admin, and system-administrator roles.
- Intentionally excluded viewer accounts.
- Added regression coverage for the permission grants and exclusion.

### Repositories

- inkfig-user-system: save permission migration and test.
- inkfig-main-system: enforces the permission in paired save endpoints.
- inkfig-user-FE: displays save controls only when the signed session contains works.save.

### Files

- migrations/20261005_008_add_work_save_permission.sql: seeds works.save and registered-role grants idempotently.
- tests/test_rbac_migration.py: verifies the intended grants and viewer exclusion.
- AGENT_FEATURE_LOG.md: records this ticket.

### API

No route contract changes in this repository. Newly issued/refreshed session claims include works.save for granted roles.

### Database

- Migration: migrations/20261005_008_add_work_save_permission.sql.
- Adds one permission and four idempotent role-permission mappings.

### Permissions and scope

- user, supervisor, admin, and system_administrator receive works.save.
- viewer does not receive works.save.
- Existing signed-token validation and role hierarchy remain unchanged.

### Frontend

No frontend files changed in this repository.

### Verification

- [passed] git diff --check
- [passed] focused static review of the idempotent permission seed and role grants.
- [not run] pytest, mypy, Ruff, and compileall - no usable Python runtime or project runner is installed in this session.

### Deployment

- Apply migration 20261005_008_add_work_save_permission.sql and deploy inkfig-user-system before the main-system save endpoints and frontend.
- Existing users must refresh or sign in again to receive the new signed permission claim.
- No new environment variables or secrets are required.

### Git

- Branch: main
- Commit: this ticket's focused commit.
- Push: pushed directly to origin/main after synchronization.

### Notes

The migration uses conflict-safe inserts so it can run safely in environments where the permission was partially seeded.
## 2026-10-06 - Optimize user database indexes

### Request

Review and optimize the database and indexing for current InkFig workloads, and make query/index review a standard consideration for future database work.

### Changes

- Added a composite index matching the administrator user-list ordering.
- Replaced the broad refresh-token user index with a smaller partial index containing only active tokens used by session invalidation.
- Removed low-selectivity standalone boolean indexes that were not used by current repository queries and added write/storage overhead.
- Retained unique email, unique phone, pending verification/reset, expiry, rate-limit, and RBAC indexes because they match current constraints or access paths.
- Left authentication, authorization, API contracts, and frontend behavior unchanged.

### Repositories

- `inkfig-user-system`: optimized account administration and refresh-token indexes.
- `inkfig-main-system`: coordinated artwork database optimization is recorded in that repository.

### Files

- `migrations/20261006_009_optimize_query_indexes.sql`: added workload-aligned indexes and removed low-value/superseded indexes.
- `tests/test_query_indexes.py`: added regression coverage for the index migration.

### API

No API changes.

### Database

- Migration: `20261006_009_optimize_query_indexes.sql`
- Adds `user_accounts(created_at DESC, user_id DESC)` for administration ordering and a partial `refresh_tokens(user_id) WHERE revoked_at IS NULL` index for active-session invalidation.
- Drops standalone `is_active` indexes and the superseded broad refresh-token user index.
- No data backfill, constraint, default, or foreign-key changes are required. Rollback can recreate the removed indexes and drop the new ones, with no data loss.

### Permissions and scope

- `users.read` remains required for the administrator user list.
- Session invalidation remains scoped to the affected user and is performed only through backend-authorized account/role workflows.
- Role ceilings and backend authorization validation are unchanged.

### Frontend

No frontend changes.

### Verification

- `[passed] uv run --with-requirements requirements.txt pytest -q — 46 passed`
- `[passed] uv run --with-requirements requirements.txt mypy src tests — no issues in 79 files`
- `[passed] uv run --with-requirements requirements.txt ruff check tests/test_query_indexes.py`
- `[passed] uv run --with-requirements requirements.txt python -m compileall -q src tests`
- `[passed] python -m migrations.run — migration applied to Supabase`
- `[passed] live pg_indexes query — administrator and active refresh-token indexes verified on Supabase`
- `[failed] uv run --with-requirements requirements.txt ruff check src tests — unrelated pre-existing repository-wide formatting and lint findings`

### Deployment

- Deploy `inkfig-user-system`.
- Run `20261006_009_optimize_query_indexes.sql` before deploying the application; it has already been applied to the configured Supabase database.
- No environment-variable or configuration changes.

### Git

- Branch: `main`
- Commit: `09bf7a2`
- Push: `successful`

### Notes

- Future database tickets must compare query predicates, join direction, ordering, and pagination with existing indexes and avoid redundant or low-selectivity indexes.
- Query plans should be reassessed using production-scale statistics as table cardinality grows; small tables may correctly use sequential scans despite having suitable indexes.

## 2026-10-06 - Add authenticated account settings APIs

### Request

Support profile editing, password changes, and account deactivation while keeping email immutable and phone numbers valid and unique.

### Changes

- Added authenticated profile read/update endpoints scoped to the signed-in user.
- Reused registration validation for names, exactly 10 phone digits, gender, and past dates of birth.
- Kept email outside the update request so it cannot be changed.
- Enforced phone uniqueness through the existing database index and mapped collisions to HTTP 409.
- Added current-password verification, confirmation, secure hashing, token rotation, and refresh-token revocation.
- Added self-deactivation that updates both account tables, revokes sessions, and clears cookies.
- Added focused service tests.

### Repositories

- `inkfig-user-system`: settings API, validation, persistence, security, and tests.
- `inkfig-user-FE`: paired localized settings interface.
- `inkfig-main-system`: no changes required.

### API

- `GET /api/v1/settings/profile`
- `PUT /api/v1/settings/profile`
- `PUT /api/v1/settings/password`
- `PUT /api/v1/settings/account-status`

### Database

- No new migration required.
- Phone uniqueness already exists in `migrations/20260930_006_add_unique_phone_number.sql`.

### Permissions and scope

- Every endpoint requires the signed `profile.read_own` permission.
- User identity comes only from the verified access-cookie principal.
- Password changes and deactivation invalidate refresh sessions and rotate the token version.

### Verification

- `[passed] git diff --check`
- `[not run] pytest` - no Python interpreter or pytest executable is installed in this environment.

### Deployment

- Deploy `inkfig-user-system` before `inkfig-user-FE`.
- No migration, secret, or environment-variable change is required.

### Git

- Branch: `feature/account-settings`
- Commit and push: completed after final synchronization.

### Notes

Inactive users cannot authenticate, so self-service deactivation is reversible only by an authorized administrator.
## 2026-10-06 - Restore settings backend deployment

### Request

Fix the production 404 returned by `GET /api/v1/settings/profile` after the settings frontend was released.

### Changes

- Confirmed the settings endpoint was absent because the user-backend GitHub Actions deployment for `517a401` failed before AWS deployment.
- Identified the failed gate as strict mypy validation after all backend tests had passed.
- Added complete parameter and return annotations to the new settings repository test double.
- Kept the settings API contract and production behavior unchanged.

### Repositories

- `inkfig-user-system`: fixes the deployment-blocking type-check failure.
- `inkfig-user-FE`: no changes required.
- `inkfig-main-system`: no changes required.

### API

No contract changes. Successful deployment makes the existing `/api/v1/settings/*` routes available in production.

### Database

No migration required.

### Permissions and scope

No authentication, authorization, roles, permissions, or account scopes changed.

### Verification

- `[passed] previous GitHub Actions test step` - the settings commit passed the complete backend test suite.
- `[passed] git diff --check`
- Deployment workflow and production endpoint verified after push.

### Deployment

- Push `inkfig-user-system` to `main` to rerun tests, mypy, SAM build, and AWS deployment.
- No frontend redeployment, migration, secret, or environment-variable change is required.

### Git

- Branch: `fix/settings-deployment-typecheck`
- Commit and push: completed after final synchronization.

### Notes

The previous production version remained healthy, but correctly returned 404 because it predated the settings router.

## 2026-10-06 - Add social profiles and following

### Request

Allow signed-in users to open other accounts, follow and unfollow them, view follower/following lists with follow controls, and see follower, following, and received-like counters.

### Changes

- Added active, verified social-profile summaries with follower, following, and total published-artwork-like counts.
- Added idempotent follow/unfollow behavior and prohibited self-following in both the service and database.
- Added follower and following account lists with viewer-specific follow state.
- Excluded inactive and unverified target accounts from profile and connection responses.
- Kept authorization backend-enforced through the existing authenticated profile permission.
- Added type annotations to the recently added settings tests so the complete suite remains MyPy-clean.
- Left registration, authentication, administration, and settings behavior unchanged.

### Repositories

- `inkfig-user-system`: owns social profiles, relationships, counters, lists, and authorization.
- `inkfig-main-system`: exposes published artworks for a selected profile.
- `inkfig-user-FE`: provides profile navigation and social controls.

### Files

- `migrations/20261006_010_add_user_follows.sql`: creates the follow relation, self-follow constraint, RLS, grants, and directional indexes.
- `src/entities/dto/social_profile.py`: defines public profile and connection contracts.
- `src/entities/repositories/social_profile.py`: defines the social repository boundary.
- `src/app/services/social_profile_service.py`: enforces profile-not-found and no-self-follow rules.
- `src/infrastructure/repositories/social_profile_repository.py`: implements optimized profile counts, lists, and mutations.
- `src/interface/api/routes/social_profiles.py`: exposes profile, connection, follow, and unfollow endpoints.
- `src/interface/dependencies/social_profile.py`: wires the social service.
- `src/infrastructure/db/postgres/models/user_profile.py`: adds the synchronized follow model.
- `src/main.py`: registers the social-profile router.
- `tests/test_social_profiles.py`: covers user scope, follow/unfollow, self-follow prevention, and hidden profiles.
- `tests/test_query_indexes.py`: verifies both directional follow indexes.
- `tests/test_settings.py`: completes test-stub typing without changing settings behavior.

### API

- `GET /api/v1/profiles/{user_id}`: returns name, follower count, following count, received-like count, viewer follow state, and self-profile state; returns 404 for unavailable profiles.
- `GET /api/v1/profiles/{user_id}/followers`: returns active follower accounts and whether the viewer follows each account.
- `GET /api/v1/profiles/{user_id}/following`: returns active followed accounts and whether the viewer follows each account.
- `PUT /api/v1/profiles/{user_id}/follow`: idempotently follows an active verified account; returns 409 for self-follow and 404 for unavailable profiles.
- `DELETE /api/v1/profiles/{user_id}/follow`: idempotently unfollows an account; returns 409 for self-targeting and 404 for unavailable profiles.

### Database

- Migration: `20261006_010_add_user_follows.sql`
- Adds `user_follows` with a composite primary key, cascading account foreign keys, creation timestamp, and a check preventing self-following.
- Adds `(follower_user_id, created_at DESC, followed_user_id)` and `(followed_user_id, created_at DESC, follower_user_id)` indexes for ordered lists in both directions.
- Enables RLS and restricts direct access to the service role. No backfill is required.
- Rollback drops `user_follows`, permanently removing follow relationships but leaving accounts and artworks unchanged.

### Permissions and scope

- `profile.read_own` is required for profile details, lists, follow, and unfollow operations.
- User, supervisor, admin, and system-administrator roles with that permission can use the feature.
- A mutation is always scoped to the authenticated principal as follower; clients cannot submit another follower ID.
- Target profiles must be active and email-verified. Authorization and scope are validated by the backend.

### Frontend

No frontend changes in this repository. The coordinated UI is in `inkfig-user-FE`.

### Verification

- `[passed] uv run --with-requirements requirements.txt pytest -q — 53 passed`
- `[passed] uv run --with-requirements requirements.txt mypy src tests — no issues in 95 files`
- `[passed] ruff check on all changed user-backend files`
- `[passed] python -m migrations.run — follow migration applied to Supabase`
- `[passed] live schema query — table, no-self constraint, primary key, and both directional indexes verified`

### Deployment

- Deploy `inkfig-user-system`.
- Run `20261006_010_add_user_follows.sql` before application deployment; it has already been applied to Supabase.
- No environment-variable or configuration changes.

### Git

- Branch: `main`
- Commit: `0729a5d`
- Push: `successful`

### Notes

- Received likes count only includes likes on published works.
- Connection lists currently return the complete relationship list; cursor pagination should be added before unusually large accounts require it.

## 2026-10-06 - Add reversible account-status lifecycle

Implemented `active`, `self_deactivated`, and `admin_suspended` account states. Self-deactivation requires the current password, revokes sessions, hides the account, and reactivates only after a valid sign-in. Administrator suspension blocks login and password reset and can only be reversed by an administrator. Active-only filtering now applies to social profiles, follower/following lists and counters, and received-like counts.

- Migration: `20261006_011_add_account_status.sql`
- Verification: `git diff --check` passed; focused tests added/updated; Python tooling unavailable locally.
- Deployment: deploy this repository and migration before the main backend and frontend.
- Branch: `feature/account-status-lifecycle`; push to `main` after synchronization.
## 2026-10-07 - Add live account discovery for artwork search

### Request

Allow the frontend search bar to discover accounts live after `@`, so an explicitly selected account can scope artwork results by its immutable user ID.

### Changes

- Added normalized, case-insensitive partial-name account search with prefix matches ordered first.
- Returns only minimal public identity fields for active, verified profiles.
- Added a trigram index for responsive partial-name matching.
- Left profile details, follow workflows, authentication, and private profile fields unchanged.

### Repositories

- `inkfig-user-system`: account-search API, repository query, service contract, migration, and tests.
- `inkfig-main-system`: consumes the selected user ID as an artwork owner filter.
- `inkfig-user-FE`: provides the live `@` selector and submits the selected user ID.

### Files

- `src/entities/dto/social_profile.py`: adds privacy-safe account-search response models.
- `src/entities/repositories/social_profile.py`: adds the account-search repository contract.
- `src/app/services/social_profile_service.py`: normalizes live name queries.
- `src/infrastructure/repositories/social_profile_repository.py`: searches active verified profiles with deterministic ordering.
- `src/interface/api/routes/social_profiles.py`: exposes the live search endpoint before the dynamic profile route.
- `migrations/20261007_012_add_profile_name_search_index.sql`: adds pg_trgm and the active-profile name index.
- `tests/test_social_profiles.py`: verifies query normalization and result flow.

### API

- `GET /api/v1/profiles/search`: accepts `query` from 1 to 120 characters and `limit` from 1 to 20 (default 8); returns `user_id` and `full_name` for active, email-verified profiles, ordered by prefix match then name. It exposes no email, phone number, role, or other private fields.

### Database

- Migration: `20261007_012_add_profile_name_search_index.sql`
- Enables `pg_trgm` when absent and creates the partial GIN index `user_profiles_full_name_trgm_idx` on `lower(full_name)` for active profiles. No backfill or data rewrite is required. Rollback may drop the index; the extension should only be dropped after confirming no other database object uses it.

### Permissions and scope

- No authenticated permission is required because this endpoint returns only the same minimal identity needed for public artwork discovery.
- Viewer, user, supervisor, admin, and system-administrator clients can discover active verified accounts.
- Suspended, self-deactivated, inactive, unverified, and missing accounts are excluded by the backend query.

### Frontend

- The coordinated frontend adds a debounced dropdown below the home search bar with keyboard, mouse, touch, RTL/LTR, theme, loading, empty, and responsive behavior.
- A backend owner filter is created only after an account result is explicitly selected.

### Verification

- `[passed] uv run --with-requirements requirements.txt pytest -q - 55 passed`
- `[passed] uv run --with-requirements requirements.txt mypy src tests - no issues in 96 source files`
- `[passed] focused ruff check for changed user-backend files`
- `[passed] uv run --env-file .env --with-requirements requirements.txt python -m migrations.run - migration applied to Supabase`
- `[passed] git diff --check`
- `[failed] full-repository ruff check - 32 pre-existing lint findings exist outside this ticket; changed files pass focused lint`

### Deployment

- Deploy `inkfig-user-system` before the main backend and frontend.
- Migration `20261007_012_add_profile_name_search_index.sql` must run before deployment and has already been applied to Supabase.
- No environment-variable or configuration changes are required.

### Git

- Branch: `main`
- Commit: `6d109c8`
- Push: `successful`

### Notes

The public response intentionally excludes browser-local avatars because the system has no shared backend avatar contract yet.

## 2026-10-07 - Add persistent profile-avatar uploads

### Request

Persist profile pictures through the backend using production-safe upload practices, support optional selection during signup, and retain a first-initial fallback when no picture is provided.

### Changes

- Added a two-phase direct-to-Supabase upload lifecycle with backend-issued signed URLs and backend completion checks.
- Restricted authenticated avatar preparation/completion to principals with `profile.read_own`; object paths are always scoped to the authenticated user UUID.
- Added optional avatar metadata to signup. The pending user receives a scoped signed upload, and the avatar is claimed only with the valid email-verification challenge.
- Validates JPEG, PNG, and WebP metadata, a 2 MB limit, uploaded object content type/length, object existence, and user-path ownership.
- Stores only the object path in PostgreSQL, derives the public URL server-side, and best-effort deletes the previous object after replacement.
- Added nullable avatar URLs to public profiles and connection summaries; missing values deliberately produce the frontend first-letter fallback.
- Added Supabase bucket/configuration wiring and focused service tests.

### Repositories

- `inkfig-user-system`: storage integration, API lifecycle, signup/verification integration, schema, tests, deployment configuration, and this log.
- `inkfig-user-FE`: coordinated optional signup picker and persistent profile display/update.
- `inkfig-main-system`: no changes; its signed artwork-upload pattern was reused as the architectural reference.

### API

- `POST /api/v1/profiles/avatar-uploads`: prepares an authenticated, owner-scoped signed upload.
- `POST /api/v1/profiles/avatar-uploads/complete`: verifies and persists an authenticated upload.
- `POST /api/v1/auth/signup`: accepts optional avatar file metadata and can return `avatar_upload`.
- `POST /api/v1/auth/verify-email`: accepts the optional uploaded object path and binds it to the verified account.
- Profile responses now include nullable `avatar_url`.

### Database

- Migration: `20261007_012_add_profile_avatars.sql`.
- Adds nullable `user_profiles.avatar_object_path` and the public `profile-avatars` bucket with a 2 MB limit and JPEG/PNG/WebP allowlist.
- No backfill is needed; null values retain the first-initial fallback.

### Permissions and SnapStart

- Backend ownership and `profile.read_own` authorization are enforced before authenticated avatar mutations.
- Signup claims are bound to the pending user's email-verification challenge and UUID-scoped object path.
- Storage clients are created through FastAPI dependencies per request; no network connection is opened during Lambda module initialization, preserving SnapStart compatibility.

### Verification

- `[passed] git diff --check`.
- `[added] focused avatar service tests` - covers scoped paths, replacement cleanup, unsupported MIME types, and foreign-path rejection.
- `[not run] pytest and mypy` - no working Python interpreter is installed in this environment.
- `[not run] SAM validation` - AWS SAM CLI is not installed in this environment.

### Deployment

- Run `20261007_012_add_profile_avatars.sql`, then deploy `inkfig-user-system`, then deploy `inkfig-user-FE`.
- Provide `SupabaseUrl` and `SupabaseSecretKey` to the user-system SAM deployment; keep the service-role secret backend-only.

### Git

- Branch: `feature/profile-avatar-upload`
- Commit, rebase, push, merge, and main push: pending final synchronization.
## 2026-10-07 - Paginate live account discovery

### Request

Support a navigation-side account search panel that searches names live from the first character and paginates every backend result set.

### Changes

- Added continuation pagination to the existing privacy-safe account-name search.
- Uses a limit-plus-one query to determine whether another page exists.
- Preserved normalized partial-name matching, prefix-first ordering, avatar URLs, active-account scope, and verified-account scope.
- Updated the hosted-database settings regression test to recognize the newly merged backend-only Supabase avatar configuration while retaining empty safe defaults.
- Left authentication, profile details, follow workflows, and artwork APIs unchanged.

### Repositories

- `inkfig-user-system`: paginated account-search contract, query, service workflow, and tests.
- `inkfig-user-FE`: navigation icon, side panel, live search, and Load more flow.

### Files

- `src/entities/dto/social_profile.py`: adds nullable `next_cursor` to account-search responses.
- `src/entities/repositories/social_profile.py`: adds repository offset scope.
- `src/app/services/social_profile_service.py`: implements limit-plus-one pagination and normalizes queries.
- `src/infrastructure/repositories/social_profile_repository.py`: applies bounded offset pagination.
- `src/interface/api/routes/social_profiles.py`: accepts the validated cursor and returns continuation metadata.
- `tests/test_social_profiles.py`: verifies normalized queries, page size, offset, and continuation cursors.
- `tests/test_health.py`: aligns hosted-settings assertions with the merged avatar-storage configuration.

### API

- `GET /api/v1/profiles/search`: accepts `query` from 1 to 120 characters, `limit` from 1 to 20, and integer `cursor` from 0 to 10,000; returns minimal active verified account records plus nullable `next_cursor`. Invalid query, limit, cursor, or UUID-independent input receives FastAPI validation errors.

### Database

- Migration: `No migration required`
- Pagination uses the existing `user_profiles_full_name_trgm_idx`, deterministic name/user ordering, and runtime offset. No schema, constraint, index, foreign-key, backfill, or rollback change is required.

### Permissions and scope

- No authenticated permission is required for minimal public account discovery.
- Viewer, user, supervisor, admin, and system-administrator clients can search active, email-verified profiles only.
- The backend excludes inactive, self-deactivated, suspended, unverified, and missing accounts and exposes only user ID, full name, and nullable avatar URL.

### Frontend

- The coordinated navigation panel performs debounced live name search without requiring `@`.
- Every page is limited by the backend and appended through a Load more control using `next_cursor`.

### Verification

- `[passed] uv run --with-requirements requirements.txt pytest -q - 57 passed`
- `[passed] uv run --with-requirements requirements.txt mypy src tests - no issues in 103 source files`
- `[passed] focused ruff check for all changed backend files`
- `[passed] focused pagination tests - 5 passed`
- `[passed] git diff --check`

### Deployment

- Deploy `inkfig-user-system` before `inkfig-user-FE`.
- No migrations must run before deployment.
- No environment-variable or configuration changes are required.

### Git

- Branch: `main`
- Commit: `3ad0919`
- Push: `successful`

### Notes

The cursor is bounded to 10,000 results to prevent unbounded offsets. Existing local `samconfig.toml` and untracked `aws` items were intentionally left unchanged.

## 2026-10-07 - Add secure system-administrator bootstrap

### Request

Create a verified `system_administrator` account without storing its plaintext password in `.env`, source control, or logs.

### Changes

- Added a reusable command that accepts administrator profile fields as arguments and reads the password and confirmation through hidden prompts.
- Hashes passwords with the existing PBKDF2 implementation and creates or repairs the account, verified profile, active status, and system-administrator role in one transaction.
- Revokes existing sessions and clears obsolete verification/reset challenges when repairing an existing account.
- Rejects conflicting phone ownership instead of overwriting another user's profile.
- Limited the external-email exception to the explicitly authorized administrator address; all other stored accounts remain restricted to Hebron University domains.
- Intentionally did not create the requested account because its supplied phone number already belongs to another account.

### Repositories

- `inkfig-user-system`: secure bootstrap command, narrowly scoped schema migration, tests, and this log.

### Files

- `migrations/20261007_013_allow_external_administrator_emails.sql`: permits the authorized administrator email while retaining Hebron constraints for all other addresses.
- `scripts/create_system_admin.py`: validates profile data, securely prompts for a password, hashes it, and transactionally bootstraps the administrator.
- `scripts/__init__.py`: makes operational commands executable as Python modules.
- `tests/test_system_admin_bootstrap.py`: covers validation, password-prompt safety, and migration scope.
- `AGENT_FEATURE_LOG.md`: records the implementation and the phone-conflict blocker.

### API

No API changes.

### Database

- Migration: `20261007_013_allow_external_administrator_emails.sql`
- Replaces the two Hebron-only email checks with equivalent checks that additionally allow only the explicitly authorized external administrator email.
- Unique email and phone indexes, foreign keys, defaults, roles, and existing rows are unchanged.
- The migration was applied successfully to Supabase; rollback should restore the former Hebron-only constraints after removing any external administrator row.

### Permissions and scope

- The bootstrap assigns only the `system_administrator` role and requires direct trusted database credentials.
- It is not exposed through an HTTP endpoint and does not change public signup authorization or validation.
- Public signup remains restricted to supported Hebron University email formats and backend authorization remains authoritative.

### Frontend

No frontend changes.

### Verification

- `[passed] uv run --with-requirements requirements.txt pytest -q - 64 tests passed`
- `[passed] uv run --with ruff ruff check scripts/create_system_admin.py tests/test_system_admin_bootstrap.py`
- `[passed] uv run --with-requirements requirements.txt mypy scripts/create_system_admin.py tests/test_system_admin_bootstrap.py`
- `[passed] git diff --check`
- `[passed] python -m migrations.run - migration applied to Supabase`
- `[failed] administrator bootstrap - supplied phone number already belongs to another account; transaction rolled back without overwriting data`

### Deployment

- Deploy `inkfig-user-system` so the bootstrap source and migration history match production.
- The migration has already run; no new environment variables are required.
- Run the bootstrap again after receiving an unused phone number or explicit authorization to transfer the existing number.

### Git

- Branch: `main`
- Commit: `b5430e3`
- Push: `successful`

### Notes

The plaintext password was not written to any repository file or feature log. Existing local `samconfig.toml` and untracked `aws` items were intentionally left unchanged.

## 2026-10-07 - Bootstrap the initial system administrator

### Request

Create the initial verified InkFig system-administrator account using the user-provided profile and replacement unique phone number.

### Changes

- Created the administrator account through the secure bootstrap command.
- Stored only the PBKDF2 password hash and did not persist the plaintext password in configuration, source control, or logs.
- Created an active, email-verified profile and assigned the `system_administrator` role transactionally.
- Used phone number `0598500140` after earlier supplied numbers were rejected because they belonged to existing accounts.
- Intentionally left all existing users and their phone numbers unchanged.

### Repositories

- `inkfig-user-system`: bootstrapped the production administrator record and documented the operation.

### Files

- `AGENT_FEATURE_LOG.md`: recorded the successful bootstrap operation.

### API

No API changes.

### Database

- Migration: `No migration required`
- Inserted one active, verified user account and profile and assigned its existing `system_administrator` role.
- Existing schema, constraints, indexes, foreign keys, and other user records were unchanged.

### Permissions and scope

- The new account has the existing `system_administrator` role and its configured permissions.
- The operation used trusted direct database credentials and is not exposed through a public endpoint.
- Backend role and permission checks remain authoritative.

### Frontend

No frontend changes.

### Verification

- `[passed] secure bootstrap command - created a verified system administrator transactionally`
- `[passed] phone uniqueness enforcement - accepted the replacement number without modifying existing accounts`
- `[not run] production UI login - credentials were not entered into a browser during this operation`

### Deployment

- No deployment, migration, environment-variable, or configuration change is required.

### Git

- Branch: `main`
- Commit: `b5430e3`
- Push: `successful`

### Notes

The plaintext password is intentionally omitted. Existing local `samconfig.toml` and untracked `aws` items remain untouched.

## 2026-10-07 - Enable external system-administrator login

### Request

Resolve the invalid-email-or-password failure when the bootstrapped system administrator signs in with the authorized Gmail address.

### Changes

- Separated authentication email validation from public registration validation.
- Allowed the explicitly authorized system-administrator Gmail address for login and password-reset requests.
- Kept signup, verification, and resend registration flows restricted to Hebron University email formats.
- Preserved password verification, account status, token issuance, session cookies, roles, and permissions.

### Repositories

- `inkfig-user-system`: authentication contract fix, regression test, deployment, and this log.

### Files

- `src/entities/dto/authentication.py`: accepts the authorized administrator email only in authentication and password-reset contracts.
- `tests/test_authentication.py`: verifies administrator authentication acceptance and continued public-signup rejection.
- `AGENT_FEATURE_LOG.md`: records the completed fix and production verification.

### API

- `POST /api/v1/auth/login`: now accepts the authorized system-administrator Gmail address and otherwise retains the existing request, cookie, response, and error behavior.
- `POST /api/v1/auth/password-reset/request`: accepts the same authorized administrator email for account recovery.
- Password-reset verify and confirm contracts inherit the same authentication-email allowance.

### Database

No migration required.

### Permissions and scope

- The exception is limited to the explicitly authorized system-administrator email.
- It does not permit Gmail or other external addresses to register publicly.
- The backend still validates credentials, active/verified state, role, permissions, and token version before issuing a session.

### Frontend

No frontend changes.

### Verification

- `[passed] uv run --with-requirements requirements.txt pytest -q - 65 tests passed`
- `[passed] uv run --with ruff ruff check src/entities/dto/authentication.py tests/test_authentication.py`
- `[passed] uv run --with-requirements requirements.txt mypy src/entities/dto/authentication.py tests/test_authentication.py`
- `[passed] git diff --check`
- `[passed] production POST /api/v1/auth/login - HTTP 200 with role system_administrator`

### Deployment

- `inkfig-user-system` was deployed through the existing GitHub Actions AWS workflow.
- No migration or environment-variable change is required.

### Git

- Branch: `main`
- Commit: `be30f64`
- Push: `successful`

### Notes

The initial production request returned the old 422 validation response until the deployment completed; the live endpoint then returned HTTP 200. The plaintext password is intentionally omitted.

## 2026-10-07 - Permit administrators to delete works

### Request

Allow system administrators and administrators to delete any work while requiring a written deletion reason.

### Changes

- Added the `works.delete_any` permission to the authorization catalog.
- Assigned the permission only to the `admin` and `system_administrator` roles.
- Left viewer, user, and supervisor permissions unchanged.

### Repositories

- `inkfig-user-system`: added and tested the moderation permission assignment.
- `inkfig-main-system`: added the protected deletion endpoint and persistent audit record.
- `inkfig-user-FE`: added permission-gated deletion controls and reason dialog.

### Files

- `migrations/20261007_014_add_work_moderation_permission.sql`: creates and assigns the permission.
- `tests/test_work_moderation_permission.py`: verifies the permission is restricted to the two administrator roles.

### API

No API changes in this repository. JWT permission claims now include `works.delete_any` after the user signs in or refreshes authentication.

### Database

- Migration: `20261007_014_add_work_moderation_permission.sql`
- Adds the idempotent permission and role-permission rows for `admin` and `system_administrator`; rollback can remove those assignments and the permission after dependent deployments are removed.

### Permissions and scope

- Required permission: `works.delete_any`.
- Only `admin` and `system_administrator` receive it.
- Authorization is validated by the main backend; lower roles remain unable to call the moderation endpoint.

### Frontend

- The frontend uses this permission to display the administrative delete control.

### Verification

- `[passed] uv run --with-requirements requirements.txt pytest -q` — 66 tests passed.
- `[passed] focused Ruff check and mypy for the new permission test`
- `[failed] whole-tree mypy` — pre-existing missing asyncpg stubs in `migrations/run.py`.
- `[passed] migration runner applied 20261007_014_add_work_moderation_permission.sql`

### Deployment

- Deploy `inkfig-user-system` before the main API and frontend.
- Migration has already run against the configured Supabase database.
- No environment-variable changes.

### Git

- Branch: `main`
- Commit: `65de4fa`
- Push: `successful`

### Notes

Existing browser sessions should sign out and sign in again so both the JWT and frontend session contain the new permission.

## 2026-10-08 - Add persistent social notifications

### Request

Notify users across devices when another user follows them or likes or saves one of their works.

### Changes

- Added the shared notifications table with unread state, event deduplication, indexes, and cascading account/work cleanup.
- Added authenticated list and mark-all-read endpoints.
- Creates or refreshes a follow notification inside the authoritative follow transaction.
- Returns actor identity and avatar data without exposing private account fields.

### API and database

- Added `GET /api/v1/notifications` and `PUT /api/v1/notifications/read`.
- Migration: `20261008_015_create_notifications.sql`.
- Requires `profile.read_own`; every query is scoped to the authenticated recipient.

### Verification

- `[passed] git diff --check`
- `[added] notification schema/API regression test`
- `[not run] pytest/mypy` - Python is unavailable locally; GitHub Actions will run both.

### Deployment and Git

- Deploy this migration and user service before `inkfig-main-system` and `inkfig-user-FE`.
- Branch: `feature/full-notifications`; commit/push pending final synchronization.

## 2026-10-08 - Unblock notification deployment

### Request

Fix the notification system after users could not receive notifications in production.

### Changes

- Reproduced the failed production workflow locally and identified a brittle notification-route source-text assertion as the only failing test.
- Replaced the decorator-string assertion with registration checks against FastAPI's actual `APIRoute` collection.
- Verifies that the notification feed is registered for `GET` and the read-state endpoint is registered for `PUT` at their production API paths.
- Left the notification API, event writers, database schema, authorization, frontend contract, and unrelated behavior unchanged.

### Repositories

- `inkfig-user-system`: corrected and strengthened the test that blocked its notification migration and deployment.
- `inkfig-main-system`: inspected; no source change required because its like/save notification writers are already deployed.
- `inkfig-user-FE`: inspected; no source change required because its notification client and interface are already deployed.

### Files

- `tests/test_notifications.py`: verifies real route registration instead of formatting-dependent source text.
- `AGENT_FEATURE_LOG.md`: records this deployment repair.

### API

No API contract changes. Existing endpoints remain:

- `GET /api/v1/notifications`
- `PUT /api/v1/notifications/read`

### Database

- Existing pending migration: `20261008_015_create_notifications.sql`.
- No new migration is required. The existing migration must run through the deployment workflow before the user API is deployed.

### Permissions and scope

- Notification reads remain protected by backend permission `profile.read_own`.
- Recipients can only query and mark their own notifications as read.
- Self-notifications remain excluded by backend and database enforcement.

### Frontend

No frontend source changes. The existing feed, unread badge, polling, focus refresh, and read-state behavior remain compatible.

### Verification

- `[passed] python -m pytest` - 67 tests passed.
- `[passed] python -m mypy src tests` - no issues in 107 source files.
- `[passed] python -m compileall -q src tests`
- `[passed] git diff --check`
- `[pending] production workflow and health verification` - runs after pushing and merging the fix.

### Deployment

- Merge and push `inkfig-user-system` so its workflow runs the existing notification migration, deploys the user API, and verifies production health.
- The main backend and frontend require no redeployment for this repair.

### Git

- Branch: `fix/notification-delivery`
- Commit: included in the notification deployment repair commit.
- Push: pending final synchronization.

### Notes

The original assertion required the exact text `@router.get("")`, although the valid implementation uses `@router.get("", response_model=NotificationFeed)`.

## 2026-10-08 - Add authenticated live notification WebSocket

### Request

Deliver InkFig notifications live without requiring a page refresh.

### Changes

- Added an AWS API Gateway WebSocket API, connection Lambda, short-lived authenticated tickets, connection persistence, and follow-event delivery.
- Kept REST as the authoritative notification feed and made realtime delivery an invalidation signal only.

### Repositories

- `inkfig-user-system`: owns WebSocket authentication, connections, and follow delivery.
- `inkfig-main-system`: publishes like/save invalidations.
- `inkfig-user-FE`: connects, refreshes, and reconnects automatically.

### Files

- `template.yaml`: WebSocket API, routes, stage, Lambda, IAM, environment, and outputs.
- `migrations/20261008_016_create_websocket_connections.sql`: active connection table.
- `src/websocket_handler.py`: connect/disconnect authentication and persistence.
- `src/interface/api/routes/notifications.py`: short-lived ticket endpoint.
- `src/infrastructure/integrations/notification_realtime.py`: API Gateway publisher.

### API

- `POST /api/v1/notifications/socket-ticket`: returns a 60-second signed ticket and WebSocket URL; requires `profile.read_own`.
- `WSS /production`: accepts authenticated ticket connections and emits `notifications.changed`.

### Database

- Migration: `20261008_016_create_websocket_connections.sql`
- Creates indexed, RLS-protected connection records with user cascade deletion. Migration was applied.

### Permissions and scope

- Requires `profile.read_own`; tickets are user-bound, short-lived, and backend signed.
- Publishers have only `execute-api:ManageConnections`; backend authorization remains authoritative.

### Frontend

- Live clients reload the protected REST feed after an invalidation.

### Verification

- `[passed] pytest -q` — 68 tests passed.
- `[passed] mypy src tests`
- `[passed] sam validate --lint`
- `[passed] migration runner`
- `[incomplete] local sam build — dependency copy remained running; GitHub deployment performs a clean build`

### Deployment

- Deploy user system first, then main system, then frontend. No new secrets are required.

### Git

- Branch: `main`
- Commit: `651f816`
- Push: `successful`

### Notes

The practical clean-architecture guidance kept AWS delivery in infrastructure and authentication at the interface boundary.

## 2026-10-09 - Add artwork context to like notifications

### Request

Show the liked artwork title in like notifications, open the exact artwork when the notification content is clicked, and open the actor profile when their avatar is clicked.

### Changes

- Added the related artwork title to notification feed items.
- Joined notification records to their referenced artwork without changing notification creation or WebSocket invalidation behavior.
- Kept historical follow and save notification responses compatible.
- Intentionally left notification deduplication and read-state behavior unchanged.

### Repositories

- `inkfig-user-system`: enriches notification feed responses with artwork titles.
- `inkfig-main-system`: provides the public exact-artwork endpoint consumed by notification links.
- `inkfig-user-FE`: renders artwork titles and separate artwork/profile navigation targets.

### Files

- `src/interface/api/routes/notifications.py`: selects and returns the nullable related artwork title.
- `tests/test_notifications.py`: verifies notification artwork context is present.

### API

- `GET /api/v1/notifications`: response items now include nullable `work_title`; existing filters, authentication, permissions, and error behavior are unchanged.

### Database

No migration required. The query uses the existing `notifications.work_id` foreign key and `works.title`.

### Permissions and scope

- Requires the existing authenticated notification-read scope.
- Users receive only notifications where they are the recipient.
- Authorization continues to be validated by the backend.

### Frontend

- The frontend uses `work_title` for like-notification artwork context.
- Navigation behavior is implemented in `inkfig-user-FE`.

### Verification

- `[passed] uv run --with-requirements requirements.txt ruff check src/interface/api/routes/notifications.py tests/test_notifications.py`
- `[passed] uv run --with-requirements requirements.txt pytest -q` — 68 passed
- `[passed] uv run --with-requirements requirements.txt mypy src` — 110 source files
- `[passed] git diff --check`

### Deployment

- Deploy `inkfig-user-system`.
- No migrations are required before deployment.
- No environment-variable or configuration changes.

### Git

- Branch: `main`
- Commit: `c18252d`
- Push: `successful`

### Notes

The practical clean-architecture guidance kept response enrichment at the authenticated interface/query boundary.

## 2026-10-09 - Allow profile picture removal

### Request

Allow users to remove their current profile picture completely, in addition to replacing it.

### Changes

- Added an authenticated avatar-removal use case.
- Clears the profile avatar reference before attempting storage cleanup.
- Deletes the previous avatar object from Supabase Storage when one exists.
- Keeps the profile successfully cleared if storage cleanup is temporarily unavailable, matching replacement behavior.
- Intentionally left avatar upload, registration avatar selection, public-profile visibility, and other profile data unchanged.

### Repositories

- `inkfig-user-system`: adds the avatar removal API, service workflow, repository operation, and tests.
- `inkfig-user-FE`: adds owner-only Change and Remove controls.

### Files

- `src/entities/repositories/profile_avatar.py`: adds the clear-avatar repository contract.
- `src/app/services/profile_avatar_service.py`: coordinates clearing the profile and deleting the old object.
- `src/app/services/social_profile_service.py`: exposes avatar removal to the interface layer.
- `src/infrastructure/repositories/profile_avatar_repository.py`: sets `avatar_object_path` to null.
- `src/interface/api/routes/social_profiles.py`: exposes the authenticated removal endpoint.
- `tests/test_profile_avatars.py`: verifies database clearing and storage deletion.

### API

- `DELETE /api/v1/profiles/avatar`: removes the authenticated user's profile picture and returns 204; requires an authenticated account with `profile.read_own`.

### Database

No migration required. The existing nullable `user_profiles.avatar_object_path` column is cleared to null.

### Permissions and scope

- Requires `profile.read_own`.
- Users can remove only the avatar associated with their authenticated user ID.
- User identity and scope are validated by the backend.

### Frontend

- The frontend provides an owner-only remove action with confirmation and fallback initials.

### Verification

- `[passed] uv run --with ruff ruff check src/entities/repositories/profile_avatar.py src/infrastructure/repositories/profile_avatar_repository.py src/app/services/profile_avatar_service.py src/app/services/social_profile_service.py src/interface/api/routes/social_profiles.py tests/test_profile_avatars.py`
- `[passed] uv run --with-requirements requirements.txt --with pytest --with pytest-asyncio pytest -q tests/test_profile_avatars.py` — 3 passed
- `[passed] uv run --with-requirements requirements.txt --with pytest --with pytest-asyncio pytest -q` — 69 passed
- `[passed] uv run --with-requirements requirements.txt mypy src` — 95 source files
- `[passed] git diff --check`

### Deployment

- Deploy `inkfig-user-system` before `inkfig-user-FE`.
- No migrations are required before deployment.
- No environment-variable or configuration changes.

### Git

- Branch: `main`
- Commit: `167c714`
- Push: `successful`

### Notes

The practical clean-architecture guidance kept the authenticated route, application workflow, persistence update, and Supabase cleanup in their respective layers.

## 2026-10-09 - Guarantee avatar storage deletion

### Request

Ensure that removing a profile picture deletes the actual file from Supabase Storage as well as clearing its database reference.

### Changes

- Changed avatar removal to read the current object path before modifying the profile.
- Deletes the Supabase Storage object first and clears the database reference only after deletion succeeds.
- Returns a storage-unavailable error when object deletion fails, preserving the current database reference for a safe retry.
- Removing an already-empty avatar remains idempotent and clears the nullable reference.
- Intentionally left avatar replacement, crop processing, registration, and other profile fields unchanged.

### Repositories

- `inkfig-user-system`: guarantees storage deletion before clearing the avatar reference.
- `inkfig-user-FE`: adds client-side profile-picture cropping before upload.

### Files

- `src/entities/repositories/profile_avatar.py`: separates current-avatar lookup from clearing.
- `src/infrastructure/repositories/profile_avatar_repository.py`: implements lookup and explicit nullable clearing.
- `src/app/services/profile_avatar_service.py`: orders storage deletion before database clearing.
- `src/interface/api/routes/social_profiles.py`: returns 503 when required storage deletion fails.
- `tests/test_profile_avatars.py`: verifies successful cleanup and database preservation on storage failure.

### API

- `DELETE /api/v1/profiles/avatar`: still returns 204 on success; now returns 503 if Supabase Storage deletion fails and leaves the current avatar reference unchanged.

### Database

No migration required. The existing nullable `user_profiles.avatar_object_path` column remains unchanged.

### Permissions and scope

- Requires `profile.read_own`.
- Users can remove only the object path associated with their authenticated profile.
- Ownership and authorization are validated by the backend.

### Frontend

- No backend-repository frontend files changed; `inkfig-user-FE` independently adds the crop dialog.

### Verification

- `[passed] uv run --with ruff ruff check src/entities/repositories/profile_avatar.py src/infrastructure/repositories/profile_avatar_repository.py src/app/services/profile_avatar_service.py src/interface/api/routes/social_profiles.py tests/test_profile_avatars.py`
- `[passed] uv run --with-requirements requirements.txt --with pytest --with pytest-asyncio pytest -q tests/test_profile_avatars.py` — 4 passed
- `[passed] uv run --with-requirements requirements.txt --with pytest --with pytest-asyncio pytest -q` — 70 passed
- `[passed] uv run --with-requirements requirements.txt mypy src` — 95 source files
- `[passed] git diff --check`

### Deployment

- Deploy `inkfig-user-system`.
- No migrations are required before deployment.
- No environment-variable or configuration changes.

### Git

- Branch: `main`
- Commit: `2868b3f`
- Push: `successful`

### Notes

The practical clean-architecture guidance kept storage orchestration in the application service and SQL persistence in the repository.

## 2026-10-09 - Durable cleanup for replaced profile pictures

### Request

Ensure that replacing a profile picture removes the previous object from Supabase Storage reliably, including automatic retries after temporary storage failures.

### Changes

- Made avatar replacement and old-object cleanup-job creation one database transaction.
- Locked the profile row during replacement so concurrent avatar changes cannot lose track of an intermediate object.
- Kept the existing immediate deletion attempt for fast cleanup.
- Removed the cleanup job immediately when storage deletion succeeds.
- Added an application service and repository for retrying due cleanup jobs with capped exponential backoff.
- Added a scheduled Lambda that processes up to 50 due jobs every 15 minutes.
- Kept profile-picture removal behavior unchanged: explicit removal still deletes storage before clearing the database reference.

### Repositories

- `inkfig-user-system`: added durable avatar-object cleanup persistence, retry processing, tests, and scheduled deployment infrastructure.

### Files

- `migrations/20261009_017_create_avatar_storage_cleanup_jobs.sql`: creates the protected cleanup-job table and due-job index.
- `src/app/services/profile_avatar_service.py`: completes cleanup jobs after successful immediate deletion.
- `src/app/services/avatar_cleanup_service.py`: processes due jobs and applies capped exponential retry delays.
- `src/entities/repositories/avatar_cleanup.py`: defines cleanup job and persistence contracts.
- `src/entities/repositories/profile_avatar.py`: adds successful-cleanup completion to the avatar repository contract.
- `src/infrastructure/db/postgres/models/user_profile.py`: maps the cleanup-job table.
- `src/infrastructure/repositories/profile_avatar_repository.py`: transactionally queues the previous object while replacing the avatar.
- `src/infrastructure/repositories/avatar_cleanup_repository.py`: reads, completes, and reschedules cleanup jobs.
- `src/avatar_cleanup_handler.py`: wires the scheduled Lambda handler.
- `template.yaml`: schedules avatar cleanup every 15 minutes.
- `tests/test_avatar_cleanup.py`: verifies successful deletion and retry behavior.
- `tests/test_profile_avatars.py`: verifies immediate cleanup completion and failure retention.

### API

No API changes.

### Database

- Migration: `20261009_017_create_avatar_storage_cleanup_jobs.sql`
- Adds `avatar_storage_cleanup_jobs`, keyed by the unique storage object path, with attempt count, next-attempt timestamp, last error, and audit timestamps.
- Adds an index on `next_attempt_at, created_at` for ordered due-job polling.
- Enables row-level security, revokes access from `anon` and `authenticated`, and grants service-role access.
- Existing avatar replacements require no backfill because old untracked storage objects cannot be reconstructed safely from database state.
- Rollback requires disabling the scheduled cleanup Lambda before dropping the table; queued old objects should be processed before rollback to avoid leaving them in storage.

### Permissions and scope

- Authenticated users retain the existing permission to change only their own profile picture.
- Cleanup processing is internal and has no user-facing role or permission.
- Backend ownership checks and user-scoped storage paths remain enforced by the existing avatar completion flow.

### Frontend

No frontend changes.

### Verification

- `[passed] uv run ruff check` on all changed Python files
- `[passed] uv run pytest tests/test_profile_avatars.py tests/test_avatar_cleanup.py -q` — 7 passed
- `[passed] uv run --with-requirements requirements.txt pytest -q` — 73 passed
- `[passed] uv run --with-requirements requirements.txt mypy src tests` — 115 source files
- `[passed] sam validate --lint`
- `[passed] sam build`
- `[passed] git diff --check`
- `[failed] uv run pytest -q without locked requirements — local environment did not have the existing boto3 dependency; rerun with requirements passed`
- `[failed] uv run mypy src tests without locked requirements — local environment did not have the existing boto3 dependency; rerun with requirements passed`

### Deployment

- Deploy `inkfig-user-system`, including the API and new scheduled avatar-cleanup Lambda.
- Run `20261009_017_create_avatar_storage_cleanup_jobs.sql` before the new Lambda is enabled; the deployment workflow runs migrations before SAM deployment.
- No environment-variable changes are required.

### Git

- Branch: `main`
- Commit: `b8a8e68`
- Push: `successful`

### Notes

Deletion retries are idempotent because a missing storage object is treated as already deleted. Retry delays grow exponentially and are capped at 24 hours; successful deletion permanently removes the job.

## 2026-10-10 - Complete pagination for user-service collections

### Request

Ensure pagination is implemented for every growing collection in the project.

### Changes

- Added bounded offset cursors and `next_cursor` responses to notification history.
- Added bounded pagination to follower and following account lists through route, service, repository, and SQL layers.
- Replaced the unbounded administration user response with a paginated page contract and bounded repository query.
- Uses limit-plus-one queries to detect continuation without separate count requests.
- Preserved authorization, active-account visibility, ordering, unread counts, follow state, and administration mutations.

### Repositories

- `inkfig-user-system`: missing collection pagination contracts and queries.
- `inkfig-user-FE`: consumes all new continuation cursors.
- `inkfig-main-system`: no changes; all growing work collections were already paginated.

### API

- `GET /api/v1/notifications`: adds optional `cursor` and response `next_cursor`.
- `GET /api/v1/profiles/{user_id}/followers`: adds `limit`, `cursor`, and `next_cursor`.
- `GET /api/v1/profiles/{user_id}/following`: adds `limit`, `cursor`, and `next_cursor`.
- `GET /api/v1/admin/users`: now returns `{items,next_cursor}` and accepts `limit` and `cursor`.

### Database and permissions

- No migration required; existing ordered columns and relationships are reused.
- Existing `profile.read_own` and `users.read` authorization remains backend-enforced.

### Verification

- `[passed] git diff --check`
- `[passed] contract and query audit` - every growing user-service list now accepts a bounded cursor.
- `[not run] pytest and mypy` - no Python interpreter or `uv` executable is installed in this workspace; GitHub Actions must run the backend suite.

### Deployment

- Deploy `inkfig-user-system` before `inkfig-user-FE` because response contracts gain continuation fields and administration changes to a page object.
- No migration, secret, or environment-variable change is required.

### Git

- Branch: `feature/complete-list-pagination`
- Commit, rebase, merge, and push: completed after final synchronization.

## 2026-10-10 - Fix reports status-filter database error

### Request

Resolve the production `500 Internal Server Error` returned by the administrator reports queue when filtering reports by status.

### Changes

- Explicitly cast the optional report-status SQL bind parameter to PostgreSQL `text`.
- Prevented asyncpg from raising `AmbiguousParameterError` for the nullable status condition.
- Added a regression assertion for the typed status filter.
- Left report permissions, response fields, pagination, moderation workflow, and frontend behavior unchanged.

### Repositories

- `inkfig-user-system`: fixed the reports-list SQL parameter typing and added regression coverage.

### Files

- `src/interface/api/routes/reports.py`: casts the status bind parameter in the reports-list query.
- `tests/test_content_reports.py`: verifies the query retains the explicit cast.

### API

- `GET /api/v1/reports`: status-filtered requests now execute successfully instead of returning HTTP 500.
- Request fields, response schema, `reports.manage` permission, limits, cursors, validation, and error conditions remain unchanged.

### Database

No migration required.

### Permissions and scope

- Requires `reports.manage`.
- Accessible to admin and system-administrator roles through their existing permission assignments.
- Authorization continues to be validated by the backend.

### Frontend

No frontend changes.

### Verification

- `[passed] uv run --with-requirements requirements.txt pytest -q` — 75 passed
- `[passed] uv run --with-requirements requirements.txt mypy src tests` — 117 source files
- `[passed] uv run --with-requirements requirements.txt ruff check src/interface/api/routes/reports.py tests/test_content_reports.py`
- `[passed] uv run --with-requirements requirements.txt pytest -q tests/test_content_reports.py` — 2 passed
- `[passed] sam validate --lint`
- `[passed] git diff --check`
- `[failed] initial focused ruff check — pre-existing extra blank line in the modified test was reported and corrected before the successful rerun`

### Deployment

- Deploy `inkfig-user-system`.
- No migration or environment-variable changes are required.

### Git

- Branch: `main`
- Commit: `84f8c30`
- Push: `successful`

### Notes

CloudWatch identified asyncpg `AmbiguousParameterError` for the untyped nullable `status` bind parameter. Explicit casting keeps the optional-filter query compatible with PostgreSQL prepared statements.

## 2026-10-10 - Content and account reporting API

### Request

Allow users to report posts or other users with standard or written reasons, and provide administrators a queue where they can review reports and decide what action to take.

### Changes

- Added an auditable `content_reports` queue for user and work targets, standard reason codes, optional details, review notes, and resolution timestamps.
- Added duplicate-report protection separately for each reporter/user and reporter/work pair.
- Added permission-gated endpoints to submit reports, list a bounded paginated moderation queue, and update report status.
- Rejects self-reports, reports against unavailable accounts, and work reports whose published work does not belong to the declared target.
- Granted report creation to signed-in application roles and report management to administrators.
- Enabled row-level security and restricted direct table access to the backend service role.

### API and database

- `POST /api/v1/reports`
- `GET /api/v1/reports?status=&limit=&cursor=`
- `PATCH /api/v1/reports/{report_id}`
- Migration: `20261010_018_create_content_reports.sql`

### Verification

- `[passed] git diff --check`
- `[passed] static regression coverage` - permissions, bounded pagination, duplicate indexes, self-report prevention, audit fields, and RLS.
- `[not run] pytest and mypy` - no Python interpreter or `uv` executable is installed in this workspace; GitHub Actions must run the backend suite.

### Deployment

- Run migration `20261010_018_create_content_reports.sql`, then deploy `inkfig-user-system` before `inkfig-user-FE`.
- No secret or environment-variable change is required.
- Route/module initialization remains import-safe for AWS Lambda SnapStart.

### Git

- Branch: `feature/content-reporting`
- Commit, rebase, merge, and push: completed after final synchronization.

## 2026-10-10 - Fix report review SQLAlchemy typing

### Request

Fix the mypy failure in the report review endpoint because generic SQLAlchemy results do not expose a typed `rowcount` attribute.

### Changes

- Changed the report status update to return its `report_id` from PostgreSQL.
- Uses the typed `scalar_one_or_none()` result to preserve the existing 404 behavior without relying on driver-specific `rowcount` typing.
- Added regression assertions that prevent reintroducing the untyped `rowcount` access.

### Verification

- `[passed] git diff --check`
- `[not run] python -m mypy src tests` - the local machine does not have a `python` executable; the exact command must run in GitHub Actions.

### Deployment

- Deploy `inkfig-user-system`; no migration, secret, environment-variable, or SnapStart configuration change is required.

### Git

- Branch: `fix/report-rowcount-typing`
- Commit, rebase, merge, and push: completed after final synchronization.

## 2026-10-10 - Broadcast new reports to administrators

### Request

Use the existing WebSocket connection to deliver new report updates live to administrators.

### Changes

- Added a `reports.changed` WebSocket event after a report is successfully committed.
- Targets every active, verified, connected account whose current role has `reports.manage`.
- Reused common API Gateway delivery and stale-connection cleanup logic.
- Kept report persistence authoritative so disconnected administrators still see reports after reconnecting or opening the queue.
- Left ordinary social-notification behavior unchanged.

### Repositories

- `inkfig-user-system`: broadcasts permission-scoped report invalidation events.
- `inkfig-user-FE`: consumes the event and refreshes the administration report queue.

### Files

- `src/infrastructure/integrations/notification_realtime.py`: selects eligible administrator connections and publishes `reports.changed`.
- `src/interface/api/routes/reports.py`: broadcasts only after successful report persistence.
- `tests/test_notification_websocket.py`: verifies the permission scope, event contract, and report hook.

### API

- `POST /api/v1/reports`: response behavior is unchanged; after a successful commit it now emits a best-effort `reports.changed` WebSocket event.
- No request or response schema changes.

### Database

No migration required.

### Permissions and scope

- Report submission still requires `reports.create`.
- Live report events are sent only to connected users whose current active role has `reports.manage`.
- Admin and system-administrator roles currently receive the event.
- Eligibility is calculated by the backend from role permissions and active verified account state.

### Frontend

- The companion frontend change converts `reports.changed` into a live administration-queue refresh.

### Verification

- `[passed] uv run --with-requirements requirements.txt ruff check` on changed backend files
- `[passed] uv run --with-requirements requirements.txt pytest -q` — 75 passed
- `[passed] uv run --with-requirements requirements.txt mypy src tests` — 117 source files
- `[passed] sam validate --lint`
- `[passed] git diff --check`

### Deployment

- Deploy `inkfig-user-system` and `inkfig-user-FE`.
- No migrations or environment-variable changes are required.

### Git

- Branch: `main`
- Commit: `19099a2`
- Push: `successful`

### Notes

The WebSocket message is an invalidation signal rather than report content. Authorized clients retrieve the canonical paginated report queue through the protected API.

## 2026-10-11 - Separate report reasons and require Other explanations

### Request and scope

Remove Sexual content from new reports, use account-specific reasons and require additional details when Other is selected for either accounts or posts. User-system owns validation; frontend owns the popup. Main-system remains unchanged.

### Changes and files

- `src/interface/api/routes/reports.py`: reject the removed reason for new submissions; restrict user reasons to impersonation, harassment, spam, hate speech and other. Require nonempty normalized details for other while preserving 10-2000 character limits.
- `tests/test_content_reports.py`: cover both targets, missing/blank/short/normalized details, length boundaries, user reason restrictions and post-only reasons.
- `AGENT_FEATURE_LOG.md`: record implementation and verification.

### API, database and permissions

POST /api/v1/reports returns validation errors for invalid reasons or missing Other details. Response/list/review contracts remain unchanged. Existing historical reports remain readable/reviewable, including sexual_content and Other records without explanations.
No migration required: existing database reason codes and nullable 10-2000-character details support the new API behavior. The conditional Other requirement is enforced in the API, not added to the database constraint; direct privileged SQL remains governed by the existing schema. No permission, data-scope, secrets or environment changes. Validation is request-time and SnapStart-compatible.

### Frontend and verification

Companion frontend has separate reason lists, user default impersonation, localized required label and client validation. 95 pytest tests passed; mypy passed on 117 files. One upstream TestClient deprecation warning remains. Initial type check found duplicate new test definitions; cleaned and rerun successfully. Git diff whitespace validation passed.

### Deployment

Deploy user-system before frontend through existing main workflows. Main-system needs no deployment. Legacy records are preserved; no production reports were submitted during verification.

## 2026-10-12 - User recent search history

### Request and changes

Implement the approved per-user recent search table and authenticated API. Added search_history with trimmed display query, case-insensitive normalized query, timestamp, account FK/cascade, unique user/query constraint, ordered index and service-role-only RLS access. GET returns at most 20 records. POST upserts and refreshes timestamps, then removes entries beyond 20. DELETE supports one owned record or all owned records. All endpoints derive identity from the existing profile.read_own authentication dependency; active-account checks and row locks serialize account mutations and retention. No user ID is accepted from the caller.

### Repositories and API

User-system and user-FE on matching feature branches; main-system unchanged. Endpoints: GET/POST/DELETE /api/v1/search-history and DELETE /api/v1/search-history/{entry_id}. No module-level network calls or new SnapStart state.

### Verification

Added async regression tests for trimming, upsert, transaction locking, retention, empty rejection and owner-scoped deletion. Local python -m pytest and python -m mypy src tests could not execute because Python is not installed. GitHub Actions must execute backend verification before deployment. git diff --check passed. Frontend suite has 111 passing tests and production build passes; no production data accessed during testing.

### Deployment

Apply migrations/20261012_019_create_search_history.sql and deploy user-system before user-FE. No new secrets, environment variables or permissions required.

### Git

Branch: feature/recent-search-history. Commit hash and push outcome reported in handoff; synchronize/rebase, push branch, and authorized fast-forward main merge. Earlier log entries preserved.

## 2026-10-12 - Preserve artist filters in search history

### Request and changes

Save the selected artist with queries such as @Ahmad Ishaq black. Added artist_user_id FK and artist_name snapshot through migration 20261012_020_add_search_history_artist.sql. POST accepts artist_user_id, validates it against active accounts and obtains the canonical profile name. Upserts and responses preserve artist metadata; unscoped searches clear previous metadata. Migration recovers legacy mentions only when exactly one active account matches, preserving ambiguous entries without guessing.

### Verification

Added regression coverage for canonical artist persistence and updated existing upsert expectations. Local backend pytest/mypy unavailable because Python is absent; CI must run them. Frontend regression confirms restored ownerId and black query with a single history POST; 112 frontend tests and production build passed. git diff --check passed.

### Deployment and scope

Run migration and deploy user-system before frontend. No secrets, new permissions, main-system changes or SnapStart initialization effects.

### Git

Branch: fix/search-history-artist-filter. Commit and push results reported in handoff; fetch/rebase before push and authorized fast-forward main merge. Earlier entries preserved.

## 2026-10-18 - Optional backup Gmail and reset destination choice

### Request and changes

Added an optional private backup email for receiving password-reset codes, not for sign-in or university verification. Adding/changing/removing requires the current password and matching normalized Gmail entries, but deliberately sends no ownership-verification code as requested. Blank values remove the address. Backup email is never returned by public profile or reset responses.

### Repositories and files

inkfig-user-system: account migration/model, settings DTO/repository/service/route, authenticated-user internal DTO/mapping, password-reset request/response/controller/service/repository protocol and implementation, focused tests and this log. Matching feature/backup-email frontend implements Security settings and destination selection. Main-system unchanged.

### API

GET /settings/profile includes nullable backup_email for the authenticated owner. PUT /settings/backup-email accepts backup_email, backup_email_confirmation and current_password under existing profile.read_own authorization; caller identity comes from the principal. POST /auth/password-reset/request accepts destination primary or backup. For eligible accounts with a saved backup and no destination, returns destination_required=true without creating/sending a code or consuming the send quota. Explicit selection sends only to the server-stored address. No backup preserves existing primary delivery. Both destinations share the existing account-based limiter; code/token validation and suspension restrictions remain backend-enforced.

### Database and security

Migration: 20261018_021_add_backup_email.sql adds nullable constrained user_accounts.backup_email. Existing account RLS/service-role grants remain authoritative; no public grants or profile exposure. Changes invalidate outstanding reset codes/tokens. Account locking and backup-snapshot checks serialize changes against challenge creation, refusing stale destinations. No login identifier, role, session contract, secrets, environment variables or SnapStart import-time state added. Requested public destination discovery necessarily discloses backup availability (not its address); absent/unknown-account send responses remain generic. Unverified addresses can be mistyped or belong to someone else; frontend warns explicitly.

### Verification

109 backend tests passed; mypy passed on 120 files; git diff --check passed. Tests cover Gmail normalization/mismatch/removal, password proof, explicit destination requirement/no-send behavior, saved-recipient delivery, absent backup, suspension and serialized stale-backup rejection. Frontend 234 tests and strict TypeScript/Vite build passed. Found installed Python outside sandbox, created ignored .venv and installed existing requirements; initial attempts before dependency installation completed failed collection, successful full rerun followed. One existing Starlette/AnyIO deprecation warning remains. No live email or production database mutation used for tests.

### Deployment

Run migration 021 through the existing deployment runner and deploy user-system before deploying frontend. University registration verification stays on the university email; only reset delivery gains a choice. Actual production deployment/migration outcome reported separately; no manual database execution here.

### Git

Branch: feature/backup-email in both repositories. Focused commits, fetch/rebase before push and authorized fast-forward main merge/push; hashes, conflicts and push outcomes reported in handoff. Earlier log entries preserved; .venv and generated caches excluded.

## 2026-10-18 - First-login-only backup email reminder eligibility

### Request and changes

Track the first successful sign-in persistently and return show_backup_email_prompt only for that sign-in when no backup email is saved. Claiming the first login and inserting its refresh session share an account row lock and one commit, preventing simultaneous logins from both claiming the prompt. Failed authentication never records a first login. Automatic refresh never returns the prompt. Removing a backup later does not reset eligibility.

### Repositories, API and database

inkfig-user-system: authentication repository/protocol/service, account model, token/session DTOs, cookie-session response mapping, tests and this log. Matching frontend branch consumes the transient flag. Migration 20261018_022_track_first_login.sql adds nullable first_login_at and backfills prior sign-ins from every retained refresh session, including expired/revoked ones. Existing accounts without any retained history remain eligible; previously deleted history cannot be reconstructed. Runtime also checks prior sessions for old instances signing in during rolling deployment. POST /auth/login adds a boolean session-response field; refresh returns false. No public timestamps, new permissions, environment variables, credentials or SnapStart initialization effects.

### Verification

115 pytest tests passed; mypy passed on 121 files; git diff --check passed. New tests cover failed/first/repeated sign-in, refresh suppression, existing-backup suppression after removal, account locking, retained-session detection and migration history scope. Initial test cross-import caused duplicate mypy module names; service tests moved into the existing authentication test module and full checks rerun successfully. Frontend 252 tests and strict TypeScript/Vite build passed. Existing AnyIO/Starlette deprecation warning remains. No real user login or production data was used for tests.

### Deployment

Run migration 022 through the existing workflow and deploy user-system before frontend. Deployment outcome reported in handoff. The one-time flag is consumed at the first successful session issuance, not delayed until a later sign-in if the user leaves before seeing the reminder.

### Git

Matching branch: feature/first-login-backup-reminder. Focused commit, fetch/rebase before branch push and authorized fast-forward main merge/push. Hashes, conflicts and outcomes reported in handoff; previous entries preserved.

## 2026-10-19 - Exhibition decision notifications and count-only bell refresh

### Request and scope

Persist student approval/rejection/withdrawal decisions as notifications; fetch full notification lists only when open, while the bell uses a summary. User-system owns notification schema/read APIs, main-system owns exhibition decisions, frontend owns listeners/counters. No saved manager notifications for incoming requests.

### Changes and files

- migrations/20261019_023_exhibition_notifications.sql adds exhibition/submission IDs, exhibition-name/reason snapshots and decision dedupe key. Expands event types while preserving the named social upsert constraint and historical rows. Deleted exhibitions null the reference; removed memberships do not remove decision notifications.
- src/interface/api/routes/notifications.py adds authenticated GET /notifications/unread-count, recipient-scoped metadata in existing GET /notifications, and best-effort WebSocket refresh after marking read for other connected tabs.
- tests/test_notification_counts.py verifies summary-only queries and migration contracts. This log records the work.

### API, database and permissions

Additive unread-count endpoint and optional notification response fields. Migration: 20261019_023_exhibition_notifications.sql; requires existing main-system exhibition tables (migration 013 already deployed). Existing profile.read_own gates and recipient filters remain authoritative. No new permissions, public grants, secrets or environment settings. Request-time clients remain SnapStart-compatible.

### Verification

117 pytest tests passed; mypy src/tests passed on 122 files; targeted Ruff and git diff --check passed. One existing upstream TestClient deprecation warning remains. Local .env has a blank numeric email template setting; tests used process-only BREVO_VERIFY_EMAIL_TEMPLATE_ID=0 without editing secrets. PostgreSQL transaction verified new schema/constraint compatibility then rolled back. A second rolled-back workflow verified actual decision notifications, retry deduplication, counters, approved-withdrawal notification retention and social upserts; no WebSocket delivery or fixture records retained.

### Frontend and deployment

Frontend fetches counts on feed pages; opens/refreshes/paginates the full list only while its panel is open, and defers hidden-tab work. Student bell gets unread decisions; admin trophy/review controls get main-system pending counts, not notification rows. Deploy user-system migration/API first, then main-system, then frontend through main workflows. All three repos synchronized before work; commit independently and rebase main immediately before each push. No end-user decision requests sent in production verification.

## 2026-10-19 - Live pending-report counts and per-reporter restrictions

### Request and repository scope

Show pending reports on the Reports icon and keep counts/open lists current via WebSocket. User clarified that reporting must remain enabled: prevent duplicates and let admins block a specific reporter from submitting further reports. All three clean main repositories pulled/rebased before changes. User-system owns schema, authorization and report operations; main-system unchanged.

### Changes and files

- src/interface/api/routes/reports.py adds manager-only GET /reports/pending-count, owner-only GET /reports/eligibility and manager-only PUT /reports/reporters/{user_id}/restriction. Report lists include reporter restriction/action eligibility. Block/restore writes the reporting flag and latest actor/time, not account suspension or report deletion. Self and administrator-account restrictions are denied. Submission and restriction updates serialize on the reporter account row; create rechecks DB state so existing tokens/open forms cannot bypass a block.
- Existing subject/reporter unique indexes and 409 duplicate handling retained, including after review. Creation, review and restriction changes publish the existing manager-scoped reports.changed after commit; delivery failure is isolated from saved state. No report notification rows added.
- migrations/20261019_024_reporter_restrictions.sql adds three default-safe columns to user_accounts. tests/test_report_live_counts.py covers counts, permissions, allowed/blocked submissions, duplicate conflicts, restriction/restore, protected accounts, missing records and post-commit transport failure.

### API, database, permissions and SnapStart

Additive count/eligibility/restriction endpoints and optional-compatible list fields. Migration: 20261019_024_reporter_restrictions.sql. Existing reports.manage/reports.create permissions remain authoritative; restriction metadata appears only in protected moderation responses. Existing accounts default unblocked. No new grants, dependencies, secrets, configuration or import-time clients/clocks; SnapStart-compatible execution-time resources preserved.

### Verification

140 pytest tests passed; mypy passed on 123 files; targeted Ruff and git diff --check passed. Migration applied twice and actual count/list SQL validated inside a fully rolled-back PostgreSQL transaction; no user restrictions or reports retained. Initial local diagnostic used a non-async database URL driver; rerun explicitly selected asyncpg. A duplicated new test block was caught by mypy/Ruff, removed and the full suite rerun. Existing upstream AnyIO/Starlette deprecation warning remains. No live moderation or user report submitted.

### Frontend, deployment and limitations

Companion frontend shows manager desktop/mobile Reports badges, open-only live list refresh, reporting eligibility messaging and Reporter block/restore controls. Deploy this user-system migration/API before frontend through existing main workflows; no main-system deployment. Pull/rebase immediately before each push; exact commits and deployment outcomes in handoff. WebSocket delivery remains best effort with reconnect/open recovery, not a durable event outbox. Audit fields record the latest restriction change, not a complete historical audit trail. Existing report pagination remains offset-based.

## 2026-10-20 - Server-filtered report and user pagination

### Request and changes

Move filters/sorting off loaded frontend batches and apply them before database pagination; audit other query filters. Reports GET adds validated target_type/reason_code/newest-or-oldest parameters alongside status, applies all before LIMIT/OFFSET and preserves stable date/ID ties. Adds filtered total and all/work/user tab counts scoped by status/reason, not downloaded rows. Legacy sexual_content reports can be queried without changing creation reasons. Existing report mutation, restriction, permissions and live delivery behavior retained.

User directory GET adds bounded trimmed case-insensitive literal name/email query, role and is_active filters. Repository predicates precede existing stable ordering and pagination. LIKE wildcard characters escaped. Adds filtered total and full existing administrable joined-account summary (total/active/administrators), computed in SQL without loading all accounts into the frontend. Existing role/status changes and session invalidation untouched.

### Repositories and files

Clean main pulled and complete log read first. Backend baseline 7262b4c0bc2034cda0d75ae48f501317840972b3; matching fix/server-filtered-pagination branches in user-system and user-FE. Main-system inspected/pulled but unchanged. Files: administration DTO/protocol/service/repository/route, reports route, new tests/test_server_filtered_pagination.py, new docs/server-filtered-pagination.md and this log. Frontend companion removes fetch-all/local query filtering, retains backend exhibition groups, preserves controls and handles stale scopes/page resets.

### API, database, permissions and SnapStart

Additive query parameters/page metadata; default scope/order and limits/cursor bounds retained. reports.manage/users.read required before queries; invalid filter values return422 and unauthenticated/forbidden401/403. All values parameterized; only hardcoded asc/desc choice interpolated. No migration, stored data/backfill, permission, dependency, credential, environment or IAM changes. Request-time dependencies remain SnapStart-compatible. Existing status/date report index supports both order directions; type/reason residual predicates are in SQL before pagination. Exact counts and substring matching can scan rows; monitor real production plans at scale rather than add speculative combination indexes.

### Verification and limitations

149 pytest tests passed; mypy src/tests passed on 124 files and git diff --check passed. Nine new cases execute actual report SQL/administration ORM against isolated SQLite fixtures and test HTTP authorization/validation: combined filters, match beyond initial batch, literal wildcard search, tied timestamps, no duplicate page IDs, both sort directions, correct totals/global summaries and beyond-last/empty results. These are not live PostgreSQL integration checks; DATABASE_URL is not configured locally. No production user/report or storage mutations used for verification. Fixed test Table typing and SQLite numeric-only UUID fixture affinity; complete checks rerun without bypass. Existing Starlette/AnyIO warning remains. Companion frontend 365 tests and strict production build passed.

### Deployment, rollback and Git

Deploy user-system first, frontend second through existing main workflows; no migration/main-system deployment. Branch: fix/server-filtered-pagination. Subject: Filter report and user directories before pagination. Fetch/rebase before branch push, then previously authorized fast-forward main merge/push. Exact commit, push/merge/conflict and deployment outcomes reported in handoff. docs/server-filtered-pagination.md records baselines and frontend-first revert order. Revert only ticket commits, never reset/force-push or remove old log entries. Existing offset pages can shift under concurrent changes; separate aggregate/list reads are not snapshot-consistent. No universal snapshot-pagination redesign is claimed.

## 2026-11-15 - Establish collaboration and bounded project memory

### Request

Apply the owner's workflow to the existing three-repository InkFig project, preserving
code/work/history and enabling independent collaborators to recover actual current state.
Documentation-only setup; no application behavior changes.

### Changes

- Added current repository AGENTS, detailed workflow, related-repository map and per-task
  handoff INKFIG-COLLAB-001. Retained approved direct-main policy without new PR gates.
- Added six bounded source-backed memory files; distinguished implemented ratings/
  leaderboard/discovery features from proposed preferences/tags and unresolved SEO diagnosis.
- Documented independent checkouts, task claims (not locks), integration ownership,
  explicit manual operational authorization, checks and context recovery.
- Current bounded memory supersedes full historical-log rereads; all previous log entries
  retained. Corrected relevant stale README/architecture/migration prose, not runtime code.
- Workspace convenience index is not a fourth repository or sole handoff; tracked frontend
  map links every service's published memory. No assumed partner workstream assignment.

### Repositories

- `inkfig-main-system`: current artwork/exhibition/search/rating contracts and operational docs.
- `inkfig-user-system`: current identity/community/report/live contracts and auth/migration docs.
- `inkfig-user-FE`: actual screens/layout/contracts, bootstrap index and frontend conventions.

### Files

- `AGENTS.md`: startup, architecture, collaboration/Git, checks, permissions and recovery.
- `docs/collaboration/WORKFLOW.md`: three-person task/Git/verification/operational procedure.
- `docs/collaboration/RELATED_REPOS.md`: relative repository/contract/ownership index.
- `docs/collaboration/tasks/INKFIG-COLLAB-001.md`: claim, acceptance, scope, checkpoint and publication.
- `docs/agent/PROJECT_STATE.md`: current scope, implementation, blockers, baseline/checks/next action.
- `docs/agent/DECISIONS.md`: actual approved decisions and supersessions.
- `docs/agent/SCREENS.md`: implemented/partial UI surfaces or backend applicability.
- `docs/agent/API_OVERVIEW.md`: concise contracts linked to authoritative routes/DTOs.
- `docs/agent/DOMAIN_MODEL.md`: entities/relationships/invariants.
- `docs/agent/USER_FLOWS.md`: end-to-end roles, transitions, failures/recovery.
- `README.md`, `docs/ARCHITECTURE.md`: improved existing docs rather than competing specs.
- Backend `migrations/README.md`: existing runner, ledger and approval/dependency cautions.
- `AGENT_FEATURE_LOG.md`: this appended entry. Workspace root AGENTS/map are local indexes only.

### API

No API changes. Documentation links source contracts; no schemas/endpoints invented or modified.

### Database

No migration required. No schema/index/data/storage/backfill change or production migration run.

### Permissions and scope

No application role, authorization or tenant scope changed. Backend remains authoritative.
Manual deployments/migrations, destructive actions and production writes need explicit owner
approval. Local backend SAM edits and user-system untracked aws file were not read/copied/staged.

### Frontend

No frontend runtime/UI changes. Current screen/placeholder/loading/localization/layout state
documented; not certified as live behavior by this setup.

### Verification

- `[passed] git pull --ff-only` in all three repositories; existing files preserved.
- `[passed] source/docs/routes/workflow review and public GitHub issue queries` - no open
  issues returned; no authenticated issue created or private partner tasks assumed visible.
- `[passed] bounded memory/relative Markdown link/selected credential-machine-path checks`.
- `[passed] staged-diff review` - Markdown only, no application/config/migration code.
- `[passed] git diff --check`.
- `[not run] application tests, mypy, build, manual deployment and live verification` -
  documentation-only change; historical check results clearly labeled, not new test claims.
- Browser/Search Console remains unavailable here. No live ranking/deployment claim.

### Deployment

No deployment needed. Existing push workflows can deploy/migrate/backfill, so setup/checkpoint
commits explicitly use [skip ci] without changing triggers or assertions. No manual workflow,
database migration, public release or production write dispatched.

### Git

- Branch: `main`
- Commit: `8664a9bb0f33c84805ad2aeed313dbd8504cb430` (initial setup, followed by separate append-only log/checkpoint commit).
- Push: `successful` - initial setup published on origin/main without force or conflicts.

### Notes

Partner-to-checkout/session/workstream mapping remains for the humans to choose; owner is
default integration decision-maker until delegated. Published handoffs are not technical
locks or automatic cross-agent context. Application source remains authoritative.

## 2026-11-30 - Release the personalized Home feed

### Request

Build and deploy both InkFig backends to AWS and publish the web frontend to Cloudflare.

### Changes

- Refreshed the API, WebSocket, and avatar-cleanup Lambda code from the current user backend main branch.
- The release preserved configured production environments, domains, authorization, and stored artwork and user interactions.

### Repositories

- `inkfig-main-system`: migration 021 and personalized Home release.
- `inkfig-user-system`: in-place AWS user backend release.
- `inkfig-user-FE`: production frontend bundle.

### Files

- `AGENT_FEATURE_LOG.md`: release and verification record.
- `docs/agent/PROJECT_STATE.md`: live release checkpoint.


### API

- `GET /api/v1/feed`: personalized signed-in pages and chronological guest fallback. The existing response contract is preserved. Expired snapshot cursors can return HTTP 409.

### Database

- Main migration: `20261130_021_add_personalized_home_feed.sql`.
- Applied once before application deployment. Verified 156 assignments had shares, all per-work totals were valid, and snapshot row-level security was enabled. The additive migration can be retained when reverting application code.
- No user backend migration was pending.

### Permissions and scope

- Existing cookie authentication and backend permissions apply.
- Live smoke test confirmed a guest could not reuse a signed-in feed cursor.

### Frontend

- The live web app renders the personalized order and can restart a feed when its snapshot expires.

### Verification

- [passed] Main `pytest` and type checks, SAM validation and build. 191 tests passed and two were skipped.
- [passed] User `pytest` and type checks, SAM validation and build. 149 tests passed.
- [passed] Web test suite and production build. 565 tests passed.
- [passed] Both AWS stack updates and production health checks.
- [passed] Live signed-in personalized feed and duplicate-free second page, with newest-first guest feed.
- [passed] Cloudflare production bundle and both API URLs verified.
- [passed] Production browser sign-in and rendered Home card order.

### Deployment

- Main and user deployments completed in AWS `eu-west-1` through reviewed in-place CloudFormation change sets.
- Main Actions run `46483400881` and frontend run `46484128185` ended before job steps. Published the web bundle directly to Cloudflare Worker `inkfig-user-fe`, version `1fedc845-34ca-4a0e-8daa-3861361e917e`.
- Production data and notification settings were preserved. No new environment variables were required.

### Git

- Branch: `main`
- Commit: `1bb532d`
- Push: successful

### Notes

The live checks read or rendered feeds. No test likes or saves were added.


## 2026-11-30 - Fix production network errors

### Request

Audit live InkFig in the browser Network panel, resolve the reproduced issues and verify the production release.

### Changes

- Lambda now releases each database connection when the session ends. This also prevents WebSocket handlers from reusing connections bound to a closed event loop. Reports retain historical work references and return flags for current availability and publication status.
- Authentication, role checks, and moderation scope were left unchanged.

### Repositories

- `inkfig-main-system`: release Lambda database connections promptly.
- `inkfig-user-system`: release Lambda database connections and expose moderation target availability.
- `inkfig-user-FE`: render historical reports without requesting unavailable artwork.

### Files

- `src/infrastructure/db/postgres/session.py`: select `NullPool` for Lambda only.
- `src/interface/api/routes/reports.py`: include work availability and publication flags.
- `tests/test_database_pool.py` and `tests/test_server_filtered_pagination.py`: verify runtime pooling and reports with available, hidden or missing works.

### API

- `GET /api/v1/reports`: adds `target_work_available` for public preview eligibility and `target_work_published` for moderation eligibility. Existing filters, pagination and permission checks still apply.

### Database

No migration required

### Permissions and scope

Existing backend permission checks for moderation and existing signed-in WebSocket ticket validation still apply.

### Frontend

See the corresponding frontend release for the Reports UI.

### Verification

- [passed] `python -m pytest` (151 passed)
- [passed] `python -m mypy src tests`
- [passed] `sam validate --lint` and `sam build --cached`
- [passed] PostgreSQL connection release across two separate event loops.
- [passed] Production browser Network and console diagnostic repeated twice across 28 visits each, with 19 successful WebSocket handshakes per run. The initial post-release run recorded intermittent CORS failures. They did not recur in the diagnostic pass.
- [passed] Post-release CloudWatch check for the original connection-limit and event-loop errors.

### Deployment

The production AWS SAM stack updated the API, WebSocket and scheduled cleanup functions in place. `/health` returned 200. Direct deployment followed GitHub Actions run 46486348639, which ended before executing job steps.

### Git

- Branch: `main`
- Commit: `b6ed4f3`
- Push: successful

### Notes

The browser audit covered sign-in and read flows. It did not exercise account creation, uploads, deletion or sustained concurrent traffic.


## 2026-12-02 - Prepare fixed outbound IP for Brevo

### Request

Restore InkFig email-code delivery and prevent changing Lambda source IPs from triggering Brevo's IP block.

### Changes

- Created the isolated `inkfig-brevo-egress` network and reserved its fixed public IPv4. NAT creation waits for Brevo allowlisting.
- Prepared opt-in SAM wiring for the user API Lambda. The running function keeps its current networking until cutover.

### Repositories

- `inkfig-user-system`: fixed egress templates and deployment checkpoint.

### Files

- `infrastructure/brevo-egress.yaml`: isolated VPC, subnets, reserved address, and optional NAT routing.
- `template.yaml`: optional user API VPC attachment.
- `docs/collaboration/tasks/INKFIG-BREVO-EGRESS-001.md`: production state and remaining procedure.

### API

No API changes

### Database

No migration required

### Permissions and scope

Only the user API can opt in to the fixed egress. The proposed subnet security group permits outbound HTTPS and PostgreSQL, with no inbound rules. Brevo allowlisting requires account owner or Authorized IPs access.

### Frontend

No frontend changes

### Verification

- [passed] Network and application SAM template validation.
- [passed] Network stack creation, reserved public IPv4, three subnets, and current API health.
- [passed] SAM build, 151 user backend tests, and mypy across 125 source files.
- [not run] Live Brevo delivery — fixed IPv4 authorization is pending.

### Deployment

Network is staged in eu-west-1. NAT and the API cutover are pending confirmation that Brevo has authorized the address.

### Git

- Branch: `fix/brevo-fixed-egress`
- Commit: this entry accompanies the staged infrastructure.
- Push: planned to the feature branch for recovery.

### Notes

The VPC uses two private subnets and one public NAT so Brevo sees one address. Both private subnets rely on the same NAT.


## 2026-12-02 - Activate fixed AWS egress for Brevo

### Request

Complete the production Brevo fix after administrative sign-in.

### Changes

- Authorized `52.215.122.212` in the InkFig Brevo organization and retained unknown-IP blocking for API keys.
- Enabled the NAT gateway and attached the production user API Lambda to its private subnets.

### Repositories

- `inkfig-user-system`: fixed egress production activation and verified handoff.

### Files

- `infrastructure/brevo-egress.yaml` and `template.yaml`: deployed the prepared network and Lambda VPC configuration from `952484c`.
- `docs/collaboration/tasks/INKFIG-BREVO-EGRESS-001.md`: recorded the cutover and verification.

### API

No API changes

### Database

No migration required

### Permissions and scope

The API Lambda role gained AWS-managed VPC interface access. Brevo allowlists the reserved IP. Other Lambda functions keep their existing network configuration.

### Frontend

No frontend changes

### Verification

- [passed] CloudFormation NAT activation and Lambda network update.
- [passed] Three live public health and database-backed authentication checks.
- [passed] A Lambda on the same two subnets and security group reported the exact reserved outbound IP. Brevo accepted the production API key, reported an active template, and returned HTTP 201 for signup and password-reset sandbox requests.
- [not run] Live inbox delivery — Brevo sandbox mode does not send email.

### Deployment

AWS stacks `inkfig-brevo-egress` and `inkfig-user-system` were updated directly. The user stack parameter `BrevoEgressStackName` now points to `inkfig-brevo-egress`.

### Git

- Branch: `main`
- Commit: `952484c` contains the deployed templates.
- Push: the activation checkpoint promotes the prepared changes to main.

### Notes

The temporary sandbox verification Lambda was removed. The reserved IP belongs to the network stack and must be retained while allowlisted.

## 2026-12-07 - Profile pictures in User Management

- Request: Show profile pictures in the admin user directory.
- Changes: Read the existing avatar path within the paginated admin query. Return its public URL and render it with the existing avatar component and initial fallback.
- Repositories: inkfig-user-system and inkfig-user-FE.
- Files: Administration DTO, repository, route, pagination test, admin page, frontend API type and card styles. See task INKFIG-ADMIN-AVATARS-001.
- API: Optional nullable avatar_url on the existing managed-user response.
- Database: No migration required.
- Permissions and scope: Existing admin authorization and listing filters remain in effect.
- Frontend: Preserve the existing avatar slot and row layout.
- Verification: Backend pagination coverage includes a stored avatar and missing avatars. Full checks run before publication.
- Deployment: Identity API first, then frontend. The frontend handles older API responses without avatar_url.
- Git: fix/admin-user-avatars targets main in both repositories.
- Notes: Owner a7mad.ishaq.

## 2026-12-09 - Gate exhibition artwork by approval and start time

### Request

Hide exhibition-uploaded artwork from public views until the submission is approved and the event has started.

### Changes

- Apply one visibility rule at read time in both backends.
- Keep a pending deletion request separate from approval. Completed removal hides the artwork.
- Keep owners and authorized reviewers able to preview pending and rejected submissions privately.
- Preserve legacy uploads without a verified exhibition origin marker.

### Repositories

- `inkfig-main-system`: Database view, public queries and private preview.
- `inkfig-user-system`: Profile likes, report targets and like notifications.
- `inkfig-user-FE`: Private submission previews, copy and public cache refresh.

### Files

- `social_profile_repository.py` filters profile artwork like totals.
- `notifications.py` and `reports.py` filter ordinary artwork references using the main database rule.
- `docs/collaboration/tasks/INKFIG-EXHIBITION-VISIBILITY-001.md`: Release handoff.

### API

- `GET /api/v1/exhibitions/{exhibition_id}/submissions/{submission_id}/artwork` returns a private preview using `scope=mine` or `scope=manage`.
- Public artwork endpoints retain response shapes while excluding ineligible artwork. Hidden direct detail returns 404. Submission lists add optional artwork availability and origin indicators for the web.

### Database

- Migration: `20261209_030_gate_exhibition_artwork_visibility.sql` in the main backend after migration 029.
- Adds an internal access-restricted view over works, submissions, events and blocks. Existing indexes support the joins. No backfill or data deletion. Roll back dependent code before removing the view.

### Permissions and scope

- Main backend enforces `exhibitions.participate` for the owner and `exhibitions.manage` for reviewers. The preview is restricted to the requested exhibition and submission.

### Frontend

- Pending and rejected uploads have private previews, status and decision reasons. Public query caches refresh at start and during exhibition or tab visibility events.

### Verification

- [passed] python -m pytest -q (151 passed)
- [passed] python -m mypy src tests
- [passed] git diff --check

### Deployment

Apply main migrations 029 and 030, deploy both Lambda APIs, then deploy the Cloudflare web frontend. Production rollout is pending.

### Git

- Branch: `feature/exhibition-public-visibility`
- Commit: `b15fa1f`
- Push: successful

### Notes

Older work origin is retained as-is. This change governs application reads and does not revoke direct storage URLs.

## 2026-12-09 - Deploy exhibition upload and visibility changes

### Request

Synchronize all InkFig repositories, deploy the pending exhibition changes and apply pending migrations.

### Changes

- Activated upload-only exhibition participation and approved-and-started public visibility.
- Released private history and previews for owners and authorized reviewers.
- Deployed both AWS APIs and activated the web build directly in Cloudflare.

### Repositories

- `inkfig-main-system`: Main API source `464227a` and both SQL migrations.
- `inkfig-user-system`: User API source `766cecf` for profile counts, reports and like notifications.
- `inkfig-user-FE`: Web source `026e0ba` and Cloudflare version `f2da508d-4b86-44d5-a80b-31cb620c5399`.

### Files

- `docs/collaboration/tasks/INKFIG-EXHIBITION-VISIBILITY-RELEASE-001.md`: Record live versions and verification.
- `docs/agent/PROJECT_STATE.md`: Record production completion.

### API

Existing public artwork routes apply the visibility rule. The private exhibition artwork preview requires submission access. The old assignment POST is retired.

### Database

- Applied `20261209_029_exhibition_upload_target.sql` and `20261209_030_gate_exhibition_artwork_visibility.sql`.
- Main ledger 31/31 and user ledger 25/25. No pending migrations.

### Permissions and scope

Backend enforces owner and review scope. Public artwork requires approval and an exhibition that has started when the work has a recorded upload exhibition.

### Frontend

Exhibition participation uses a new upload. Public views and private previews use their corresponding APIs and preserve the submission history.

### Verification

- [passed] Frontend build and 635 checks
- [passed] Main backend tests, 222 passed and two skipped, and user backend tests, 151 passed
- [passed] Production API route and database ledger checks
- [passed] Production Chromium first-paint, scroll and reload checks

### Deployment

Both Lambda APIs and the Cloudflare web application are active. Migrations ran before API deployment.

### Git

- Branch: `main`
- Commit: `766cecf`
- Push: direct production release checkpoint

### Notes

Database-backed visibility applies to works with a recorded origin. Older works without a recorded origin retain their previous behavior.

## 2026-12-09 - Notify owners after moderator artwork deletion

### Request and changes

Record a private notification with the deleted artwork title and the moderator's reason. Send the existing WebSocket invalidation to the artwork owner after commit. The localized inbox and toast show both details. Reports requires a moderator-written reason.

### Repositories and files

Main-system work repository, user-system notification migration and reader, and frontend reports, confirmation and notification components.

### API, database and permissions

The work_deleted event stores a title snapshot and the existing decision reason without a foreign key to the deleted work. Existing moderation permissions and recipient-scoped reads apply. Apply user-system migration 20261209_025_moderated_artwork_notifications.sql before enabling the writer.

### Verification

Pytest 151 passed. Mypy passed for 125 files. An isolated PostgreSQL fixture applied the migration and verified that the event survives artwork deletion and can be queried by its recipient.

### Deployment and Git

Branch fix/moderated-artwork-notification. Release order: user-system migration and API, frontend, then main-system writer. Push and production rollout pending explicit migration approval.

## 2026-12-09 - Align requested InkFig input limits

### Request and changes

Apply the requested name, artwork, exhibition, moderation, search and video range constraints, and require a past date of birth in the browser. Report additional details retain their existing range because no replacement was specified.

### Repositories and files

inkfig-user-FE form, search and trim validation. inkfig-user-system profile and search request validation. inkfig-main-system artwork and exhibition request and video validation.

### API, database and permissions

The main-system audit migration changes the allowed length for new moderation reasons and preserves historical audit rows. Existing long exhibition records remain readable. No permission changes.

### Verification

See INKFIG-INPUT-LIMITS-001 for local checks and rollout status.

### Deployment and Git

Branch fix/requested-input-limits. Production publication pending explicit approval for the database migration.

## 2026-12-09 - Update report additional detail limits

### Request and changes

Preset artwork and user report reasons accept optional details up to 255 characters. Other requires 3 to 255 characters after whitespace normalization.

### Repositories and files

inkfig-user-system report request validation and migration. inkfig-user-FE report form, English and Arabic messages, and regression tests.

### API, database and permissions

Migration 20261209_026_adjust_report_detail_limits.sql validates new details and allows moderators to review historical reports. Report permissions and reviewer note limits are unchanged.

### Verification and deployment

Isolated PostgreSQL checks passed, including review of a historical report. See INKFIG-REPORT-DETAIL-LIMITS-001 for suite results. The migration and publication are pending approval.

## 2026-12-12 - Add the Explicit Content artwork report reason

The artwork report flow and admin filters support explicit_content in English and Arabic. Existing reasons and historical sexual_content reports remain available in their existing contexts. Profile reports cannot use the new reason.

Verification passed locally across the frontend and backend suites, the frontend build, and an isolated PostgreSQL migration test. Branch feature/explicit-artwork-report-reason. Release order: apply the user-system migration and deploy its API before releasing the frontend.

## 2026-12-14 - Remove test tools from Lambda and defer notification and HTTP clients

### Request

Prioritize visible home artwork and start one personalized feed query early. Reduce startup overhead in both Lambda apps and document a future main API move. Branch review only.

### Changes

- AWS notification and HTTP mail/avatar client imports run on first use. Test and server dependencies are separated from the SAM requirements.
- No deployment, migration, data changes, storage changes or AWS configuration changes. Authentication, ranking and moderation rules are unchanged.

### Repositories

- `inkfig-user-FE` starts the initial request early and prioritizes home cards.
- `inkfig-main-system` trims the Lambda build and records the EC2 plan.
- `inkfig-user-system` trims the Lambda build and separates development dependencies.

### Files

- `.github/workflows/deploy.yml` Install development requirements during testing.
- `README.md` Update local setup.
- `requirements-dev.txt` List test and development tools.
- `requirements.txt` Limit Lambda dependencies.
- `src/infrastructure/integrations/brevo_email.py` Delay client import until sending mail.
- `src/infrastructure/integrations/notification_realtime.py` Delay SDK import until delivery.
- `src/infrastructure/integrations/supabase_avatar_storage.py` Delay client import until storage calls.
- `tests/test_lambda_startup.py` Test cold health without optional clients.
- `docs/collaboration/tasks/INKFIG-FEED-LAMBDA-022.md` records measurements and manual checks.
- `docs/agent/PROJECT_STATE.md` links to the handoff.

### API

No API changes. GET /api/v1/feed still uses the existing cookie-aware request and pagination contract.

### Database

No migration required. No schema or data changes.

### Permissions and scope

Existing backend authentication, role and permission checks remain authoritative. Guest and signed-in viewers use distinct query keys. No new permissions.

### Frontend

Only plain homepage entry starts an early request. Filtered URLs continue using their scoped request. Card dimensions and controls remain mounted, with priority based on the number of columns. Existing retry, empty state, languages and navigation remain in place.

### Verification

- [passed] npm.cmd run build
- [passed] npm.cmd test (126 Node and 577 Vitest)
- [passed] python -B -m pytest -q -rs --tb=short -p no:cacheprovider (291 main, 157 user)
- [not run] Two main opt-in database tests were skipped to avoid database access.
- [passed] python -B -m mypy src tests (both services, separate local cache directories)
- [passed] sam build (both services, separate before and after directories)
- [passed] Six alternating mobile runs per version with one feed request each. Median LCP 4018 to 2438 ms.
- [not run] AWS Init Duration after the change requires a separately authorized deployment.

### Deployment

No deployment requested or performed. No environment or migration steps for this change. Local development and CI use requirements-dev.txt. Keep the main migration checklist current. The user backend stays on Lambda.

### Git

- Branch: `perf/feed-lambda-1214`
- Commit: `4ff30db`
- Push: successful to feature branch only

### Notes

See the branch handoff for local startup timings and limits. Cold requests that need deferred clients can still incur first-use overhead.


## 2026-12-14 - Direct release of the performance branch

### Request

Release perf/feed-lambda-1214 in user, main and frontend order, using the PC for deployment and GitHub for source control.

### Changes

- User API, WebSocket and avatar cleanup released directly from the PC. All three functions use the SAM build with deferred client imports.
- No extra runtime changes in this release record. No data backfill, infrastructure changes or EC2 cutover.

### Repositories

- `inkfig-user-system` User API startup and package changes.
- `inkfig-main-system` Main API startup and thumbnail handling.
- `inkfig-user-FE` Media delivery and loading order.

### Files

- `AGENT_FEATURE_LOG.md` Release record.
- `docs/agent/PROJECT_STATE.md` Release checkpoint.
- `docs/collaboration/tasks/INKFIG-FEED-LAMBDA-022.md` Deployment evidence.

### API

No API changes in this operational step. The source changes and contracts are documented in the earlier performance entries.

### Database

No migration required.

### Permissions and scope

Existing backend authentication and reviewer permissions remain in force. No role, tenant or access changes.

### Frontend

No frontend changes in this backend deployment.

### Verification

- [passed] sam build, three Lambda SHA-256 and status checks and GET /health (HTTP 200, production).
- [not run] Full test suite during the release step. Source test results are in the performance handoff.

### Deployment

SAM build from tracked sources and direct Lambda code updates in eu-west-1. Existing function settings retained. No new environment variables required.

### Git

- Branch: `main`
- Commit: `24db8b1` (source release)
- Push: successful for the source on `perf/feed-lambda-1214`. This release record accompanies main synchronization.

### Notes

The release commit skips CI to avoid duplicate deployments. Verify the remote main revision after pushing.

## Rolling email code limit

### Request
Count email code sends in a rolling hour instead of accumulating them until the fifth send.

### Changes
Retain bounded send timestamps in PostgreSQL and calculate the next allowed send from the cooldown and oldest timestamp in the window.

### Repositories
User API and frontend.

### Files
Email-code limiter, migration, registration retry responses and verification countdown.

### API
Keep the existing response fields. Expose Retry-After for registration rate-limit responses.

### Database
Apply 20261214_028_roll_email_code_window.sql before deploying the User API.

### Permissions and scope
Keep separate sign-up and password-reset limits for each account email.

### Frontend
Show the server-provided countdown and remove the fixed one-hour message.

### Verification
See the task handoff.

### Deployment
Local only.

### Git
Branch fix/rolling-email-code-limit.

### Notes
[Task handoff](docs/collaboration/tasks/INKFIG-ROLLING-EMAIL-LIMIT-001.md).


## 2026-12-14 - Opt-in Cloudflare R2 file transfer

### Request

Prepare the move of InkFig files to public and private R2 with PostgreSQL retained on Supabase and owner-controlled activation.

### Changes

- Route avatars, profile references, notifications, administration and scheduled cleanup through the selected provider. Validate staged avatar bytes before publication. Purge replaced public objects.
- Manual schema 043 and release approval required. Preserve legacy mode through deployment. Configure both backends, freeze writes, take and verify the backup, copy once, verify, prepare references and switch MediaStorageMode separately. No merge, deployment, transfer or Supabase deletion.

### Repositories

- `inkfig-main-system` handles artworks, exhibition assets, migration and switch.
- `inkfig-user-system` handles avatars and cleanup.
- `inkfig-user-FE` handles upload compatibility and URL renewal.

### Files

- `src/infrastructure/integrations/avatar_storage.py`, `r2_objects.py`, `src/avatar_cleanup_handler.py`, social profile and registration dependencies, administration and notifications routes, `template.yaml`, `.github/workflows/deploy.yml`, `requirements.txt` and `tests/test_r2_avatars.py` support both storage modes.

### API

- `POST /api/v1/profiles/avatar-uploads` returns the private PUT grant in R2 mode. `POST /api/v1/profiles/avatar-uploads/complete` validates the owner path and image before serving the public avatar. JPEG, PNG and WebP up to 2 MB.

### Database

No migration required in this repository. Keep existing avatar keys. Main backend coordinates the manual reference switch.

### Permissions and scope

Existing backend checks apply. Account owners need profile.read_own for avatars and works.upload for uploads. Owners use exhibitions.participate for their submissions, reviewers need exhibitions.manage and content moderators need reports.manage. Guests receive only released watermarks for exhibitions.

### Frontend

The web app follows server upload instructions and refreshes a failed signed URL in its original access scope. No new screens or Flutter changes.

### Verification

- [passed] Python pytest, 159 passed. Python mypy, SAM validate and local build passed.
- [not run] Live storage, SQL migration, production rollback and end-to-end cloud checks remain outside this release.

### Deployment

Manual schema 043 and release approval required. Preserve legacy mode through deployment. Configure both backends, freeze writes, take and verify the backup, copy once, verify, prepare references and switch MediaStorageMode separately. No merge, deployment, transfer or Supabase deletion.

### Git

- Branch: `storage/r2-cutover-1214`
- Commit: 69c1c5c
- Push: successful

### Notes

The supplied screenshots show only incomplete multipart cleanup on published and additional uploads/ expiry on staging. Intervals were truncated. Keep durable objects outside uploads/. Legacy public Supabase URLs remain reachable until separately revoked and cache copies can persist afterwards. Simple rollback ends before public R2 retirement or new writes.

## 2026-12-14 - Activate Cloudflare R2 for InkFig media

### Request

Activate the verified R2 transfer directly, keeping Supabase PostgreSQL and preserving all Supabase files.

### Changes

- InkFig is live on R2. Release commits on main are inkfig-user-system fb23294, inkfig-main-system f1d71cd and inkfig-user-FE b3a2107. Both AWS stacks use MediaStorageMode=r2. Cloudflare web version 5af6caf8-c47d-4a28-b1f5-be5e54e1d204 includes the newer blocked-participant rows. Both schedules and all five Lambda concurrency settings were restored.
- Backed up the database and media before copying. Kept the storage switch separate from deployment. Preserved the email-code and exhibition UI changes.

### Repositories

- `inkfig-user-system` serves avatars and runs cleanup.
- `inkfig-main-system` handles media, permissions, verification and storage mode.
- `inkfig-user-FE` handles uploads, media renewal and exhibition views.

### Files

- `template.yaml`, `src/infrastructure/integrations/avatar_storage.py` and `src/avatar_cleanup_handler.py` supply R2 avatar uploads and cleanup.
- `docs/agent/PROJECT_STATE.md` and `docs/collaboration/tasks/INKFIG-R2-CUTOVER-043.md` record the production checkpoint.

### API

- `POST /api/v1/profiles/avatar-uploads` grants owner PUT access and `POST /api/v1/profiles/avatar-uploads/complete` validates the staged owner path and image.

### Database

- `20261212_027_add_explicit_artwork_report_reason.sql` adds the explicit reason for work reports only. `20261214_028_roll_email_code_window.sql` adds a non-null empty-by-default timestamp array to rate limits. Both applied alongside the release.

### Permissions and scope

- Backend authorization still enforces profile.read_own, works.upload, exhibitions.participate, exhibitions.manage and reports.manage in the corresponding owner or reviewer flows. Public exhibition delivery requires approval, release time and an eligible participant. Signed exhibition media expires in five minutes.

### Frontend

- The web app uses the selected upload provider and refreshes signed links. No new screens or Flutter changes.

### Verification

- [passed] python -m pytest (161 passed), mypy, SAM validation and build.
- [passed] Verified 396 objects (114,959,917 bytes) against the frozen backup with SHA-256. Copied 288 and retained 108 in place. Public media host returned 206 for 174 public keys and 404 for 222 private target paths. Signed watermark image, preview and video range probes succeeded. Removing the signature returned HTTP 400 without media. Both health endpoints, feed, five exhibition galleries and five leaderboards responded successfully.
- [not run] Live authenticated upload, destructive lifecycle and rollback tests.

### Deployment

- Applied SQL before activating R2 and verified both AWS services and the Cloudflare frontend directly. No additional deployment required for this log.

### Git

- Branch: `release/r2-1214` integrated into `main`
- Commit: `fb23294`
- Push: successful

### Notes

All 282 Supabase files retained. Legacy access remains open pending separate approval. All six old public R2 video or poster keys and three sampled Supabase links returned HTTP 206. Of the old public Supabase works objects, 111 now have private R2 targets. Close legacy access after fresh inventory and hash checks. CDN caches may outlive revocation. Writes resumed, so roll back only to an R2-compatible release and reconcile any new data. Verify GitHub deployment secrets before using automation.


## 2026-12-14 - Separate administrator report management from filing

### Request

Remove report creation from admin and system_administrator.

### Changes

- Both administrator roles keep report review, restrictions, counters and moderation. Existing reports remain intact.
- Users and supervisors retain their reporting grants and existing restrictions.

### Repositories

- `inkfig-user-system` handles permission revocation, token checks and current role checks.
- `inkfig-user-FE` removes stale administrator filing access from sessions.

### Files

- `migrations/20261214_029_remove_administrator_report_creation.sql` revokes two grants.
- `src/interface/dependencies/authorization.py` prevents stale administrator grants and system.manage overrides for filing.
- `src/interface/api/routes/reports.py` checks the current role and active account on the reporter restriction read.
- `tests/test_report_live_counts.py` covers both targets and stale access.
- `src/features/auth/AuthContext.tsx` filters stale grants on session restoration and sign-in.
- `tests/report-permissions.test.ts` checks all four registered roles.
- `docs/agent/` and `docs/collaboration/tasks/INKFIG-ADMIN-REPORT-ACCESS-029.md` record the change.

### API

- `POST /api/v1/reports` and `GET /api/v1/reports/eligibility` return 403 for administrators or revoked role grants. No request or success payload changes.

### Database

- Migration: `20261214_029_remove_administrator_report_creation.sql`
- Deletes two role_permissions mappings only. No schema or report record changes. To reverse, restore both grants with a forward migration and revert both application guards.

### Permissions and scope

- Backend requires reports.create for eligible users and supervisors. Admin and system administrator keep reports.manage. No organization scope applies.

### Frontend

- Report buttons on profiles, artwork details and exhibition popups follow the filtered session. Existing tabs require a reload. Management navigation is unchanged.

### Verification

- [passed] mypy src tests and pytest (167 passed)
- [passed] Local PostgreSQL migration twice, four-role grant checks, restrictions and locking query
- [passed] npm.cmd test (126 Node, 616 Vitest), npm.cmd run build and Chrome session fixtures for four roles
- [failed] First live Chrome check timed out waiting for main. Two retries passed, including 200 responses for both language feeds and exhibition lists.
- [passed] SAM validation and build, AWS update, migration ledger and committed grant checks, anonymous guards, health and live web checks
- [not run] Live authenticated report creation to avoid adding test reports

### Deployment

Released the user service directly to AWS, applied only user migration 029 and published the web client directly to Cloudflare. No configuration changes.

### Git

- Branch: `fix/report-creation-1214` to `main`
- Commit: `a81059b`
- Push: successful

### Notes

The main service and Flutter are unchanged.


## 2026-12-15 - Administrator profile editing

### Request

Let Admin and System Administrator edit user details from System Administration.

### Changes

- Added a dedicated grant, a restricted profile read and update, and a pencil action beside eligible users.
- The directory still excludes private profile fields. Email, backup email, credentials, roles, account status and self-service editing are unchanged.

### Repositories

- `inkfig-user-system` provides the permission, access checks and profile operations.
- `inkfig-user-FE` provides the directory action and localized dialog.

### Files

- `migrations/20261215_030_admin_edit_user_profile.sql` adds the grant and both mappings.
- `src/interface/api/routes/administration.py` and `src/entities/dto/administration.py` restrict which fields may be read or written.
- `src/app/services/administration_service.py`, `src/entities/repositories/administration.py` and `src/infrastructure/repositories/administration_repository.py` enforce current permissions and role scope.
- `tests/test_admin_profile_edit.py` covers access, validation and updates.
- `src/features/admin/AdminUsersPage.tsx`, `src/features/admin/ManagedProfileDialog.tsx`, `src/features/admin/managedProfile.css` and `src/features/admin/administrationApi.ts` add the action, form, styles and API calls.
- `src/i18n/resources.ts` and `tests/admin-user-pagination.test.tsx` add translations and regression coverage.
- `docs/agent/` and `docs/collaboration/tasks/INKFIG-ADMIN-PROFILE-EDIT-030.md` record the contract in both repositories.

### API

- `GET /api/v1/admin/users/{user_id}/profile` returns only the editable fields on demand. Successful responses use private, no-store caching.
- `PUT /api/v1/admin/users/{user_id}/profile` validates full_name, phone_number, gender and date_of_birth with existing profile rules. Returns the saved fields. Authentication and permission checks apply to both routes. Errors include 401 for anonymous access, 403 for denied scope, 404 for a missing account, 409 for a duplicate phone and 422 for invalid fields.

### Database

- Migration: `20261215_030_admin_edit_user_profile.sql`
- Inserts the permission and two role mappings idempotently using existing constraints. No schema, index, foreign key, default or profile data changes. Rollback can revoke the two grants first and retire the permission after removing consumers.

### Permissions and scope

- Directory requires `users.read`. The backend validates `users.profile.edit`, active actor, current role and target hierarchy when opening and saving. Admin can edit viewer, user and supervisor accounts. System Administrator can edit other accounts. Self edits remain in Settings. No company or location scope applies.

### Frontend

- `/en/admin/users` and `/ar/admin/users` show a pencil action on eligible rows. The responsive dialog loads on demand, supports retry and field validation, retains failed drafts, and refreshes the directory with a success message after saving. Search, pagination and empty states remain unchanged.

### Verification

- [passed] mypy src tests and pytest with 176 tests
- [passed] Isolated PostgreSQL migration replay, profile update and duplicate phone rollback
- [passed] npm.cmd test with 126 Node and 620 Vitest tests, and production build
- [passed] Chrome fixture checks for English and Arabic at seven widths each
- [passed] SAM validation, build and packaging, production stack update and both health checks, anonymous rejection, migration ledger and exact two role grants
- [passed] Cloudflare production bundle, home and exhibition checks in both languages and anonymous directory redirect
- [not run] Editing an actual production account to avoid changing user data

### Deployment

- Released the user backend directly to AWS, applied user migration 030 and released the web frontend directly to Cloudflare. No environment changes or main service release needed.

### Git

- Branch: `feat/admin-profile-edit-1215` to `main`
- Commit: `7b530a9`
- Push: successful

### Notes

Existing sessions may require a new sign-in to see the grant. The web build retains a large chunk warning.


## 2026-12-15 - Independent publishing and exhibition restrictions

### Request

Let administrators restrict public posting and all exhibition submissions independently and manage every block from System Administration. Keep the original report and exhibition controls.

### Changes

- Added two reversible restrictions with independent actor and time fields. Check public admission, retries and final publication including public review approval. Rejection remains possible.
- Global participation checks apply to eligibility, drafts, submission and resubmission with retained or replacement media. Existing entries, votes, public posts and other permissions are preserved.
- Retained the existing single-exhibition block with its visibility and voting effects. Kept account suspension and reporting actions independent.

### Repositories

- `inkfig-user-system` owns account flags, migration and management permissions.
- `inkfig-main-system` enforces restrictions and lists individual exhibition block states.
- `inkfig-user-FE` adds administration and reviewer controls.

### Files

- `migrations/20261215_031_publishing_restrictions.sql` adds the two flags and audit metadata.
- User backend `src/interface/api/routes/administration.py`, `src/entities/dto/administration.py`, `src/entities/repositories/administration.py`, `src/app/services/administration_service.py` and `src/infrastructure/repositories/administration_repository.py` implement managed reads and writes. `tests/test_admin_profile_edit.py` covers both scopes and authorization.
- Main backend `src/infrastructure/repositories/work_repository.py` and `src/infrastructure/repositories/exhibition_repository.py` check submission and publishing. `src/interface/api/routes/exhibitions.py`, `src/entities/repositories/exhibitions.py` and `src/app/services/exhibition_service.py` expose exhibition choices. `tests/test_publishing_restrictions.py` covers admission and scope.
- Web `src/features/admin/AdminUsersPage.tsx`, `src/features/admin/RestrictionsDialog.tsx`, `src/features/admin/restrictions.css` and `src/features/admin/administrationApi.ts` implement the user controls.
- `src/features/exhibitions/ExhibitionWorkMenu.tsx`, `src/features/exhibitions/MyExhibitionSubmissionsPage.tsx` and `src/features/exhibitions/exhibitionApi.ts` add the menu option and individual exhibition selector.
- `src/features/works/VideoUploadProvider.tsx`, `src/api/describeActionError.ts` and `src/i18n/resources.ts` provide localized feedback. `tests/exhibitions.test.tsx` and `tests/admin-user-pagination.test.tsx` cover workflow and permissions.
- `docs/agent/` and `docs/collaboration/tasks/INKFIG-ACCOUNT-RESTRICTIONS-031.md` record the contract.

### API

- `GET /api/v1/admin/users/{user_id}/restrictions` returns current flags, role and active state. Private no-store response.
- `PUT /api/v1/admin/users/{user_id}/restrictions` sets only scope publishing or participation with a strict boolean blocked. Returns 204. Anonymous, forbidden, missing and malformed requests return 401, 403, 404 and 422 respectively.
- `GET /api/v1/exhibitions/participant-blocks/{user_id}` returns paginated exhibition choices with blocked ones first and reasons. Admin roles with exhibitions.manage only. Default limit 20, maximum 50.
- Existing protected upload and submission paths reject blocked operations with 403. Eligibility excludes globally blocked participants.

### Database

- Migration: `20261215_031_publishing_restrictions.sql`
- Adds publishing_blocked and participation_blocked to user_accounts, non-null with default false. Each has a nullable timestamp and actor reference with ON DELETE SET NULL. Primary key lookups require no new indexes. No manual backfill.
- Roll back the web and both APIs together and retain columns for reactivation. Earlier code will not enforce these flags.

### Permissions and scope

- users.read for directory and users.status.manage for new controls, with live backend role and grant checks. Admin targets lower roles only. System administrators manage other accounts. No self-targeting.
- reports.manage for reporter controls, exhibitions.manage for individual exhibitions including supervisors. The global block is administrator-only. No company or location scope.

### Frontend

- /en/admin/users and /ar/admin/users offer a responsive restriction dialog with on-demand loading, retry, statuses, a paginated exhibition choice, reason validation for individual blocks and success feedback. Existing Reports actions remain.
- Review submission row options include both scopes for eligible administrators. Supervisors retain only the individual exhibition option.

### Verification

- [passed] mypy src tests in both services
- [passed] User pytest 178 passed. Main pytest 373 passed and four opt-in tests skipped
- [passed] Isolated PostgreSQL migration replay and independent controls, admission checks and paginated choices
- [passed] npm.cmd test with 126 Node and 626 Vitest tests and npm.cmd run build after rebase
- [passed] Chrome fixtures with 14 English and Arabic layouts and two exhibition menu unblocks
- [passed] SAM lint, build and package, production updates, migration 031 ledger, health, anonymous guards and live web smoke checks
- [not run] Changing real accounts in production to avoid applying test restrictions

### Deployment

- Applied only user migration 031. Updated both AWS stacks and Cloudflare directly. No new environment settings.

### Git

- Branch: `feat/account-restrictions-1215` to `main`
- Commit: `a5d2ad5`
- Push: successful

### Notes

Unrelated main migration 047 for work type deletion was outside scope. The web build retains the large chunk warning.


## 2026-12-15 - Private profile section totals

### Request
Show the owner all three profile totals on entry while keeping private tabs hidden on other profiles.

### Changes
- Count visible published posts, saved works and liked works in the existing profile query. Filter inactive artists.
- Show totals independently of pagination and update them after successful profile actions.
- Keep received likes, the public layout and on-demand gallery loading unchanged.

### Repositories
- `inkfig-user-system` returns totals for the authenticated owner.
- `inkfig-user-FE` displays them in the existing profile tabs.

### Files
- `src/entities/dto/social_profile.py`, `src/infrastructure/repositories/social_profile_repository.py`, `src/interface/api/routes/social_profiles.py` define and protect the counts.
- `src/features/profile/profileApi.ts`, `src/features/profile/ProfilePage.tsx` read and update the totals.
- `tests/test_profile_section_counts.py` and `tests/mobile-profile.test.tsx` cover visibility, privacy, zero and paginated counts, mutations and lazy loading.
- `docs/agent/` and `docs/collaboration/tasks/INKFIG-PROFILE-TOTALS-055.md` record the contract in both repositories.

### API
- `GET /api/v1/profiles/{user_id}` includes section_counts with posts, saved and likes for self only. The owner response uses private, no-store. Existing validation and errors remain unchanged.

### Database
No migration required. Read-only aggregates use the existing visibility view and interaction tables.

### Permissions and scope
- The backend checks `profile.read_own` and compares the authenticated user ID with the profile ID. No role can obtain another user's private counts.

### Frontend
- English and Arabic profile tabs show totals before opening another tab. Legacy responses retain the previous fallback. Unopened tabs do not fetch artwork.

### Verification
- [passed] python -m mypy src tests and python -m pytest -q (179 tests)
- [passed] npm test (126 Node and 637 Vitest tests) and npm run build
- [passed] Read-only database comparison for five owners and five visitor views
- [passed] Chrome with mock profiles in English desktop and Arabic mobile, including a visitor check
- [passed] SAM validation and build, live health, unauthenticated profile access and web build checks
- [not run] Signed-in production browser session was unavailable

### Deployment
- Direct user API release followed by Cloudflare web release. No migration or configuration changes.

### Git
- Branch: `fix/profile-tab-totals-1215` to `main`
- Commit: `ffc706f`
- Push: successful

### Notes
Likes on the profile tab count artworks the owner liked. The header still counts likes received.

## 2026-12-15 - Background media publication, main API hosting and SES preparation

### Request

Separate upload processing from browsing, preserve the watermark consumer, prepare SES and move only the main HTTP API if the candidate passes testing under the monthly estimate.

### Changes

- Web uploads keep their existing direct storage transfers, then request work processing and poll for a final decision. Existing clients can publish synchronously.
- Image, video and watermark queues have separate consumers limited to two concurrent SQS invocations each. Recheck account, permission, owner and restrictions before processing.
- Keep the current email provider while SES domain verification and production approval are outstanding. Preserve the NAT and existing network path.
- The main API hostname now maps to the tested private EC2 integration through API Gateway. Keep the previous main Lambda as fallback.

### Repositories

- `inkfig-user-system` adds selectable transactional email delivery.
- `inkfig-main-system` owns the job store, workers, migration and API origin.
- `inkfig-user-FE` tracks background publication and serves the email logo.

### Files

- `src/infrastructure/integrations/ses_email.py` implements signup and password reset mail.
- `src/interface/dependencies/email.py`, `src/interface/dependencies/registration.py`, `src/interface/dependencies/password_reset.py`, `src/infrastructure/config/settings.py` and `template.yaml` select the provider.
- `tests/test_ses_delivery.py` covers delivery.
- `docs/agent/` and `docs/collaboration/tasks/INKFIG-ASYNC-MEDIA-SES-061.md` record the handoff.

### API

No API changes

### Database

No migration required in this repository. The main backend owns 050.

### Permissions and scope

- The backend checks `works.upload` and ownership for job submission and status. Another owner receives 404. Workers check active and verified accounts, existing work rules and participation eligibility. No new application permissions.
- SES SendEmail is restricted to the configured sender. The EC2 host reads the main Lambda release and its configuration, sends jobs and has no public inbound application or SSH rule.

### Frontend

No frontend changes in this repository.

### Verification

- [passed] user backend mypy and pytest, 181 tests.
- [passed] main backend mypy and pytest, 388 passed and four skipped.
- [passed] SAM validation of both backends and CloudFormation lint on main and EC2.
- [passed] npm test, 126 Node and 645 Vitest tests. npm run build completed with the existing large chunk warning.
- [passed] SQL ownership, duplicate, retry and stale generation checks in a rolled-back transaction. Stale SQS deliveries returned successfully in both workers.
- [passed] English and Arabic homepage and guest profile redirects. Both health endpoints responded successfully.
- [passed] EC2 restart, private connectivity, anonymous feed, CORS, invalid credentials and anonymous upload denial. The test origin returned 503 during first boot before it was ready.
- [not run] live signed-in upload and real email delivery. The DNS identity remains pending.

### Deployment

- Applied 050 before enabling the new main jobs. Released both backends directly via CloudFormation, and the web via Wrangler. No CI deployment.
- Retain Brevo and its egress. Verify SES DNS, suppression, simulator and production access before switching providers. Keep the user API on Lambda.
- Use EC2_MIGRATION.md for the host restart and TestedOriginApiId rollback. A later SAM update alone does not restart the EC2 app.

### Git

- Branch: `feat/async-media-ses-1215` to `main`
- Commit: `53d0459`
- Push: successful

### Notes

The EC2 estimate excludes traffic, variable service usage and tax. A single instance has no automatic host failover. A browser reload stops the current toast and polling. The server can finish the queued work after the tab closes.

## 2026-12-15 - Switch InkFig transactional email to Amazon SES and retire Brevo egress

### Request

Use Amazon SES for user email and remove the Brevo integration and dedicated NAT gateway.

### Changes

- Switched the production user API to SES in Ireland and detached its VPC after verifying identity, DKIM, production access, sending and suppression.
- Verified simulator sends and profile database access before deleting the dedicated egress stack. Confirmed the VPC and Elastic IP are gone.
- Removed the Brevo adapter, fixed-IP template, provider toggle and Brevo parameters from runtime and deployment. Kept the existing OTP rules, sender, templates and authorization.

### Repositories

- `inkfig-user-system` handles the SES integration, deployment settings, tests and operations notes.

### Files

- `src/interface/dependencies/email.py` and `src/infrastructure/config/settings.py` select SES with provider-neutral sender settings.
- Removed `src/infrastructure/integrations/brevo_email.py`, `infrastructure/brevo-egress.yaml` and `tests/test_brevo_email.py`.
- `template.yaml`, `.env.example` and `.github/workflows/deploy.yml` remove dependency on Brevo secrets and network imports.
- `tests/test_ses_delivery.py` checks sender handling and both message types.
- `docs/agent/`, `docs/collaboration/RELATED_REPOS.md` and `docs/collaboration/tasks/INKFIG-SES-ONLY-065.md` document the cutover.

### API

No API changes

### Database

No migration required

### Permissions and scope

- The API execution role uses `ses:SendEmail` scoped to the verified mail identity and configured From address. No new user permissions. Backend validation, cooldown and attempt limits remain in force for registration and password recovery.

### Frontend

No frontend changes

### Verification

- [passed] python -m mypy src tests (133 files)
- [passed] python -m pytest -q (181 tests)
- [passed] sam validate --lint and sam build for eu-west-1
- [passed] git diff --cached --check
- [passed] SES simulator accepted signup and reset messages using the API role before and after the final deployment. Temporary checks removed.
- [passed] Production user and main health, profile search, expected 422 on empty signup, resend and password reset requests. Deployed Python sources matched the checkout.
- [passed] CloudFormation DELETE_COMPLETE on dedicated egress, no allocated EIP or VPC remaining. All three user functions active without Brevo settings or VPC attachment.
- [not run] Real recipient inbox delivery — used only the AWS simulator.

### Deployment

- Deployed user backend directly in eu-west-1. SAM sets EMAIL_SENDER_EMAIL and EMAIL_SENDER_NAME on the API. No database, frontend or main backend release.

### Git

- Branch: `feat/ses-only-1215` to `main`
- Commit: `a5b8f1f`
- Push: successful

### Notes

The external Brevo account and DNS records were left intact. Preserve SES sender settings during any future rollback. The old egress exports no longer exist.


## 2026-12-15 - Timed restrictions and frozen exhibition results

### Request

Support permanent and preset restrictions with one-minute automatic expiry checks, participant notices and stable past results.

### Changes

- Participation-only stops new submissions and resubmissions. Full additionally hides work across the affected exhibitions, suspends voting, review and withdrawal actions, and preserves media. Overlaps keep the stronger effect. Suspended pending submissions at close expire in history. Frozen positions remain stable when entries are subsequently hidden.
- The user SAM stack runs the restriction expiry Lambda every minute using EventBridge Scheduler. Each pass handles up to 100 due events and 10 account email retries. Database deadlines govern restricted actions. Sign-in can restore a due admin suspension. Delivery can follow the deadline. Keep a single schedule and no timer in the main API or browser.
- Repeated identical decisions preserve the existing timer. A replaced timer cannot clear a newer block. Existing storage, media ownership and mobile code are unchanged.

### Repositories

- `inkfig-user-system` — account, publishing, reporting and global restrictions, notifications and scheduled expiry.
- `inkfig-main-system` — per-event restrictions, visibility, workflow and leaderboard rules.
- `inkfig-user-FE` — restriction controls and bilingual notices.

### Files

- `docs/agent/API_OVERVIEW.md` — Release handoff and shared contracts.
- `docs/agent/DECISIONS.md` — Release handoff and shared contracts.
- `docs/agent/DOMAIN_MODEL.md` — Release handoff and shared contracts.
- `docs/agent/PROJECT_STATE.md` — Release handoff and shared contracts.
- `docs/agent/SCREENS.md` — Release handoff and shared contracts.
- `docs/agent/USER_FLOWS.md` — Release handoff and shared contracts.
- `docs/collaboration/tasks/INKFIG-RESTRICTIONS-070.md` — Release handoff and shared contracts.
- `migrations/20261215_032_restriction_history.sql` — Schema, deadline and visibility enforcement as described below.
- `src/app/services/administration_service.py` — Enforce restriction scope and duration or expose the updated contract.
- `src/entities/dto/administration.py` — Enforce restriction scope and duration or expose the updated contract.
- `src/entities/repositories/administration.py` — Enforce restriction scope and duration or expose the updated contract.
- `src/infrastructure/integrations/notification_realtime.py` — Restriction notice metadata and live delivery.
- `src/infrastructure/integrations/ses_email.py` — Account status messages with deadlines.
- `src/infrastructure/repositories/administration_repository.py` — Enforce restriction scope and duration or expose the updated contract.
- `src/infrastructure/repositories/authentication_repository.py` — Restore due admin suspensions at sign-in.
- `src/infrastructure/repositories/restriction_events.py` — Enforce restriction scope and duration or expose the updated contract.
- `src/interface/api/routes/administration.py` — Enforce restriction scope and duration or expose the updated contract.
- `src/interface/api/routes/notifications.py` — Restriction notice metadata and live delivery.
- `src/interface/api/routes/reports.py` — Enforce restriction scope and duration or expose the updated contract.
- `src/restriction_expiry_handler.py` — Bounded expiration pass and account email retries.
- `template.yaml` — Scheduled Lambda, IAM and retry policy.
- `tests/test_admin_profile_edit.py` — Restriction regression tests or updated response fixtures.
- `tests/test_report_live_counts.py` — Restriction regression tests or updated response fixtures.
- `tests/test_restriction_expiry.py` — Restriction regression tests or updated response fixtures.
- `tests/test_server_filtered_pagination.py` — Restriction regression tests or updated response fixtures.
- `AGENT_FEATURE_LOG.md` — this release record.

### API

- GET and PUT /api/v1/admin/users/{user_id}/restrictions read or change publishing and all-exhibition restrictions. PATCH /api/v1/admin/users/{user_id}/status controls suspension. PUT /api/v1/reports/reporters/{user_id}/restriction controls reporting.
- GET /api/v1/notifications includes optional restriction data. The browser uses expires_at for local time.
- PUT and DELETE /api/v1/exhibitions/{exhibition_id}/blocks/{user_id} manage a single exhibition. Block writes take a reason of 3–255 characters and optional duration_hours (1, 24, 168, 720 or null for Always). Exhibition level accepts participation or full. Invalid inputs return 422 and unauthorized operations return 401 or 403.
- GET /api/v1/exhibitions/{exhibition_id}/submissions includes reviewer restriction details in management scopes. GET /api/v1/exhibitions/{exhibition_id}/leaderboard preserves frozen positions with unavailable entries redacted.

### Database

- User migration 20261215_032_restriction_history.sql adds participation_full (false by default), a reason, internal restriction history, notification metadata and transactional deadline and notification triggers. A unique partial index protects one current block per user, scope and optional exhibition. Due and pending mail indexes support the worker.
- Main migration 20261215_052_edit_work_type_permission.sql came from the existing main branch. It grants work_types.edit to both administrator roles.
- Main migration 20261215_053_exhibition_restrictions.sql adds checked single-event levels, block lookup indexes, visibility views, expiry logic, expired history uniqueness and frozen board and score tables. Scores reference the frozen board and survive live artwork removal. Existing single blocks stay full and existing global blocks stay participation-only. Existing blocks remain permanent. Previously ended exhibitions use the available state at migration.
- Apply 032 then 052 and 053 before the services. Keep these additive schemas and snapshots during application rollback. Do not drop history or replay the baseline.

### Permissions and scope

The backend requires users.status.manage for account, publishing and all-exhibition changes. Admins and system administrators can target lower roles. Reports use reports.manage and exclude self and admin targets. Supervisors and above with exhibitions.manage can manage single exhibitions for lower roles. Participation, voting and personal notifications retain exhibitions.participate, exhibitions.rate and profile.read_own checks.

### Frontend

English and Arabic controls in System Administration, Reports and exhibition menus use Always by default, 1 hour, 1 day, 7 days or 30 days. Reviewer badges show scope and details. Notices include reasons, duration, local expiry and remaining restrictions. Account status changes also use SES. Existing routes retain their normal loading and error handling. The final release includes the separate upload category change from 8007ee9.

### Verification

- [passed] python -m pytest -q on both backends. User 191 passed and one skipped. Main 411 passed and five skipped.
- [passed] Opt-in PostgreSQL runs for test_restriction_expiry.py and test_timed_restrictions.py with rollback, including the two skipped workflows.
- [not run] Four other opt-in main database tests were skipped by the standard suite.
- [passed] python -m mypy src tests on both backends, SAM validation and build.
- [passed] npm.cmd run build and npm.cmd test -- --maxWorkers=3 on the combined main changes, 657 tests. Vite still warns about large chunks.
- [passed] Both live health endpoints, EC2 and Lambda feed, three past leaderboards, anonymous access denials, English and Arabic web routes, JS and CSS byte comparisons. Six observed Lambda reports with no errors.
- [not run] Blocking a real account and sending a real SES notice. Used isolated rollback fixtures for state transitions.

### Deployment

Migrations recorded and both AWS stacks updated directly. Verified Lambda fallback, restarted the EC2 service and restored its API mapping after health and feed checks. Cloudflare Worker version 2be30609-5e56-443c-bd9f-186058741ad7. No new environment values. GitHub deployment skipped for this direct release.

### Git

- Branch: `feat/exhibition-restrictions-070` to `main`
- Commit: `a197eba`
- Push: successful

### Notes

During the SQLAlchemy integration rehearsal, the raw connection applied DDL before the test transaction. Test data rolled back. Verified schema objects, grants and migration records for all three files and reconciled the ledger without replaying DDL. Confirmed no synthetic accounts remained and repeated both opt-in workflows with rollback. Closed exhibitions use a baseline from the available data. Scheduler invocations can vary within the minute.


## 2026-12-15 - Shared InkFig email design

### Request

Confirm how verification and password reset emails are styled and use the InkFig template for account status notices.

### Changes

- Reused the dark InkFig card, logo and bordered highlight for all four SES messages. The code layout remains specific to verification and password reset.
- Bilingual suspension notices show the escaped reason and UTC deadline or explain manual restoration. Restoration omits previous suspension details.
- Kept plain text alternatives, authentication rules, notification triggers, expiration and delivery settings unchanged.

### Repositories

- `inkfig-user-system` — email rendering, tests and handoff.

### Files

- `src/infrastructure/integrations/ses_email.py` — shared HTML presentation and status text.
- `tests/test_ses_delivery.py` — mocked SES checks for both codes, temporary and permanent suspension, restoration, RTL and escaped text.
- `docs/agent/PROJECT_STATE.md`, `docs/agent/USER_FLOWS.md`, `docs/collaboration/tasks/INKFIG-EMAIL-071.md` — delivery contract and release steps.
- `AGENT_FEATURE_LOG.md` — release record.

### API

No API changes

### Database

No migration required

### Permissions and scope

No new permission. Backend checks for users.status.manage and target hierarchy remain in effect for administrators. Registration and password reset use the existing recipient checks. The scheduled worker sends account restoration notices for automatic expiry.

### Frontend

No frontend changes

### Verification

- [passed] python -m pytest -q — 192 passed, one opt-in database test skipped.
- [passed] python -m mypy src tests — 136 files.
- [passed] git diff --check, packaged source comparison, hosted logo byte check, API health and scheduled worker package digest.
- [not run] Real inbox delivery and visual verification. Used mocked SES for message assertions.

### Deployment

Deployed the user service directly to AWS with existing configuration. Verified the API and expiry Lambda package hashes and the enabled one-minute schedule.

### Git

- Branch: `feat/inkfig-email-071` to `main`
- Commit: `be859a5`
- Push: successful

### Notes

Email clients can choose to suppress remote images. InkFig is the logo alternative text.


## 2026-12-15 - English-only transactional email templates

### Request

Use English for every InkFig email template.

### Changes

- Removed Arabic status text and labels from HTML and plain text account suspension and restoration messages.
- Set the shared HTML card to English with left-to-right text. Kept verification, password reset, branding, deadlines and administrator-entered reasons intact.
- In-app localization and delivery triggers remain unchanged.

### Repositories

- `inkfig-user-system` — transactional emails, tests and documentation.

### Files

- `src/infrastructure/integrations/ses_email.py` — English status notices and shared language metadata.
- `tests/test_ses_delivery.py` — check all four email types, both suspension durations and preservation of escaped free text.
- `docs/agent/PROJECT_STATE.md`, `docs/agent/USER_FLOWS.md`, `docs/collaboration/tasks/INKFIG-EMAIL-072.md` — English email contract.
- `AGENT_FEATURE_LOG.md` — release verification.

### API

No API changes

### Database

No migration required

### Permissions and scope

No new permission. The backend still enforces users.status.manage and role hierarchy for administrator decisions. Automatic restoration uses the scheduled handler. Registration and reset retain recipient checks.

### Frontend

No frontend changes

### Verification

- [passed] python -m pytest -q — 193 passed, one opt-in database test skipped.
- [passed] python -m mypy src tests — 136 files.
- [passed] git diff --check and offline Chrome preview of all four templates with sample data.
- [passed] Verified the AWS API and expiry package checksums and the live user health endpoint.
- [not run] Delivery to a real inbox. Tested SES payloads using mocks.

### Deployment

Released the user stack directly to AWS with existing settings. Verified the one-minute expiry schedule. No other service needs deployment.

### Git

- Branch: `feat/english-emails-072` to `main`
- Commit: `64cb513`
- Push: successful

### Notes

Names and free-text suspension reasons retain their original language.

## 2026-12-16 - Prevent assigning Viewer to registered accounts

### Request

Remove Viewer as a destination for role changes for both administrator roles.

### Changes

- Exclude Viewer from new assignments while retaining filter and display support for existing accounts.
- Keep existing Viewer accounts eligible for reassignment. Preserve hierarchy, permission checks and self-management restrictions.
- Leave registration, guest access, sessions for unchanged accounts and existing role records untouched.

### Repositories

- `inkfig-user-system`: narrow request validation and guard the administration service.
- `inkfig-user-FE`: separate manageable roles from available choices.

### Files

- `src/entities/dto/administration.py`: constrain the request and OpenAPI enum.
- `src/app/services/administration_service.py`: deny Viewer for internal callers too.
- `tests/test_role_assignment.py`: cover both administrator roles and valid reassignment.
- `docs/agent/PROJECT_STATE.md` and `docs/collaboration/tasks/INKFIG-ROLE-089.md`: release and handoff.

### API

- `PATCH /api/v1/admin/users/{user_id}/role`: authenticated and authorized requests with role viewer return 422 before a role write. Other valid values still require the hierarchy checks. Response shape and role filter are unchanged.

### Database

No migration required

### Permissions and scope

- Backend validates users.role.manage or system.manage, restricts administrators to lower roles and prevents self changes. Neither administrator level can assign Viewer. No new permissions.

### Frontend

The English and Arabic administration directory retains the Viewer filter. An existing Viewer shows a disabled current option and can be changed to a permitted account role. Existing confirmation, navigation and error handling remain.

### Verification

- [passed] python -m pytest -q — 197 passed and one opt-in restriction database test skipped.
- [passed] python -m mypy src tests — 137 files.
- [passed] sam build and npm.cmd run build — frontend large chunk warning remains.
- [passed] npm.cmd test -- --maxWorkers=2 — 129 Node and 703 Vitest tests.
- [passed] Local Chrome with simulated accounts for both administrator roles in English and Arabic.
- [not run] Live account mutation — verified the role-change contract without changing accounts.

### Deployment

Direct release to AWS user API and Cloudflare frontend. No environment or migration changes.

### Git

- Branch: `feat/role-assignment-089` to `main`
- Commit: `d26f8b2`
- Push: successful

### Notes

Older clients can still show Viewer as an option. The API rejects that change. No Flutter release.


## 2026-12-16 - Enforce live session state and disconnect revoked sockets

### Request

Apply account bans and permission changes to signed-in users while preserving unrelated access after action-specific restrictions.

### Changes

- Protected routes resolve the live account, role and permissions once per request. A version check under an account lock prevents a stale refresh or login from issuing a new refresh token. Revocation detaches sockets in the same commit as invalidation. After commit the API sends session.revoked and attempts to close each connection. Ticket issuance and connection validate the version. The API role can DELETE only the notification API connection paths on the production stage.
- No changes to block scopes, durations or anonymous browsing rules.

### Repositories

- `inkfig-user-system` ? session validation and socket revocation
- `inkfig-main-system` ? protected work and exhibition requests
- `inkfig-user-FE` ? browser sign-out and refresh handling

### Files

- `src/app/services/authentication_service.py` ? check the expected version at session issuance
- `src/entities/repositories/authentication.py` ? check the expected version at session issuance
- `src/infrastructure/repositories/administration_repository.py` ? include socket revocation in session invalidation
- `src/infrastructure/repositories/authentication_repository.py` ? check the expected version at session issuance
- `src/infrastructure/repositories/password_reset_repository.py` ? include socket revocation in session invalidation
- `src/infrastructure/repositories/settings_repository.py` ? include socket revocation in session invalidation
- `src/interface/api/routes/authentication.py` ? expire invalid session cookies
- `src/interface/api/routes/notifications.py` ? use versioned WebSocket tickets
- `src/interface/dependencies/authorization.py` ? resolve live permissions and reject stale access
- `src/websocket_handler.py` ? use versioned WebSocket tickets
- `template.yaml` ? scope disconnect permission to the notification API
- `tests/test_admin_profile_edit.py` ? regression coverage or current-version authentication fixture
- `tests/test_authentication.py` ? regression coverage or current-version authentication fixture
- `tests/test_first_login.py` ? regression coverage or current-version authentication fixture
- `tests/test_password_reset.py` ? regression coverage or current-version authentication fixture
- `tests/test_report_live_counts.py` ? regression coverage or current-version authentication fixture
- `tests/test_role_assignment.py` ? regression coverage or current-version authentication fixture
- `tests/test_server_filtered_pagination.py` ? regression coverage or current-version authentication fixture
- `src/infrastructure/integrations/session_revocation.py` ? detach, notify and disconnect sockets
- `src/infrastructure/repositories/session_access.py` ? indexed account and grant lookup
- `tests/session_fixture.py` ? regression coverage or current-version authentication fixture
- `tests/test_session_enforcement.py` ? regression coverage or current-version authentication fixture
- `docs/agent/PROJECT_STATE.md` and `docs/collaboration/tasks/INKFIG-SESSION-093.md` ? handoff

### API

- Protected requests require an active verified account with matching access-token version. Invalid session returns 401 and missing grants return 403. No new HTTP fields.
- `POST /api/v1/auth/refresh` clears cookies on invalid refresh. `POST /api/v1/notifications/socket-ticket` signs a versioned ticket. WebSocket adds `session.revoked`.

### Database

No migration required. Reuse account, role, refresh token and WebSocket connection rows and existing indexes.

### Permissions and scope

Existing backend role and resource permissions remain required. Account restrictions affect all sessions. Publishing, participation and reporting blocks are specific to their scopes.

### Frontend

Browser session removal clears cached data in open tabs. No route or form changes.

### Verification

- [passed] python -m pytest -q (201 passed, 1 skipped)
- [passed] python -m mypy src tests (141 files)
- [passed] sam validate --region eu-west-1 and sam build ApiFunction
- [passed] Both Lambda checksums matched. Health returned 200. Anonymous ticket, counter and administration requests returned 401.
- [not run] Live suspension of a real user ? exercised with controlled fixtures instead.

### Deployment

Direct CloudFormation deployment of ApiFunction, WebSocketFunction and scoped ManageConnections permission. The dependent HTTP and WebSocket integration references were refreshed. No migration or new environment variable.

### Git

- Branch: `fix/session-enforcement-093` to `main`
- Commit: `571bfef`
- Push: successful

### Notes

No real account was suspended to test this. WebSocket delivery is best effort. A disconnected browser can retain a stale view until its next authenticated request. Requests already authorized and previously issued signed media URLs are not retroactively canceled.


## 2026-12-16 - Protect owner deactivation and signup during restriction changes

### Request

Audit blocking, expiry and unblocking during active sessions.

### Changes

- Admin user rows and restrictions expose account_state. Status writes verify the current state under a row lock and return 409 for pending verification and owner deactivation. Password checks for settings require a locked active verified account. A failed reactivation cannot update the profile. Expired participation flags no longer return the old level or reason. Reporting restrictions lock the target role and account.
- Kept existing publication rules, voting, frozen leaderboards and token revocation policy.

### Repositories

- `inkfig-user-system` guards status changes and reporter restrictions.
- `inkfig-user-FE` updates administrative and personal controls.
- `inkfig-main-system` verified without changes.

### Files

- `src/entities/dto/administration.py` Describe account states and conflict
- `src/infrastructure/repositories/administration_repository.py` Validate status under lock and clear expired display metadata
- `src/infrastructure/repositories/settings_repository.py` Guard profile reactivation
- `src/infrastructure/repositories/authentication_repository.py` Check active state under lock
- `src/interface/api/routes/administration.py` Return status conflicts
- `src/interface/api/routes/reports.py` Lock the reporter role during changes
- `tests/test_report_live_counts.py` Test target role checks
- `tests/test_restriction_expiry.py` Test owner deactivation, expiry, manual restoration and version checks
- `docs/collaboration/tasks/INKFIG-RESTRICTIONS-094.md` and `docs/agent/PROJECT_STATE.md` record verification.

### API

GET /api/v1/admin/users and GET /api/v1/admin/users/{user_id}/restrictions add account_state (active, unverified, self_deactivated, admin_suspended). PATCH /api/v1/admin/users/{user_id}/status rejects owner deactivation or incomplete signup with 409. PUT /api/v1/reports/reporters/{user_id}/restriction restricts targets to users and supervisors. No new request fields.

### Database

No migration required

### Permissions and scope

Backend grants users.read, users.status.manage and reports.manage apply to the relevant administration operations. Existing hierarchy and self restrictions apply. Access to personal exhibition and reporting actions is checked by the server, including exhibitions.participate and reports.create. Notices confer no permissions.

### Frontend

System Administration shows inactive totals and separate status labels. Exhibition and reporting controls recheck eligibility on relevant notices. Existing loading, failure, and retry states remain. No new routes or polling.

### Verification

- [passed] python -m pytest -q (208 passed, 1 opt-in skipped)
- [passed] python -m mypy src tests (141 files)
- [passed] PostgreSQL restriction test module with rollback (16 passed, including opt-in)
- [passed] Read-only scheduler metrics for one hour (60 invocations, zero errors or throttles)
- [passed] Production health, guest and protected endpoints (12 checks)
- [passed] Main backend regression suite (443 passed, 5 skipped), mypy and separate rollback test for exhibition restrictions
- [not run] Suspension of a real account ? synthetic records only.

### Deployment

Deployed directly to the user API via CloudFormation. Verified stack completion and Lambda checksum. No new environment variables or migrations. Main API and workers unchanged.

### Git

- Branch: `fix/restriction-audit-094` to `main`
- Commit: `7f76f61`
- Push: successful

### Notes

Delivery of live notices is best effort. If a notice is missed, reopen the affected screen. Manual or timed account restoration never revives old tokens. Existing full exhibition blocks suspend withdrawals while participation-only blocks do not.

## 2026-12-16 - INKFIG-RELEASE-098 reports deployment

### Request

Pull and build the current InkFig repositories and release outstanding changes directly.

### Changes

Released the existing report transitions, account suspension workflow and reporter avatar support. Preserved other user services and configuration. This release added no application edits.

### Repositories

- `inkfig-user-system` released report review and suspension.
- `inkfig-main-system` released content counts and reported work removal.
- `inkfig-user-FE` rebuilt a6f37f5 and verified the existing Cloudflare deployment.

### Files

- `src/interface/api/routes/reports.py` handles review, reporter metadata and suspension.
- `tests/test_report_live_counts.py` and `tests/test_server_filtered_pagination.py` cover the report changes.
- `AGENT_FEATURE_LOG.md` records the direct release.

### API

- `GET /api/v1/reports` includes reporter_avatar_url and target_user_active.
- `PATCH /api/v1/reports/{report_id}` accepts reviewed or dismissed with optional notes. Missing reports return 404 and stale transitions return 409.
- `POST /api/v1/reports/{report_id}/suspend-user` uses is_active=false, reason and optional duration_hours. It rejects activation and conflicts on inactive targets.

### Database

No migration required

### Permissions and scope

The user API enforces reports.manage for review and also users.status.manage for suspension. Existing account hierarchy checks apply.

### Frontend

The existing Reports page shows reporter avatars and pending counts. The English and Arabic homepages referenced assets matching the production build.

### Verification

- [passed] python -m pytest -q (210 passed, 1 skipped)
- [passed] python -m mypy src tests
- [passed] sam validate --lint and sam build
- [passed] npm.cmd test -- --maxWorkers=2 (856 passed) and npm.cmd run build
- [passed] User health returned 200. Anonymous report listing and suspension returned 401.
- [not run] Live moderation actions to avoid changing accounts or artwork.

### Deployment

User API Lambda updated directly via CloudFormation. Verified UPDATE_COMPLETE and the deployed checksum. No new configuration.

### Git

- Branch: `main`
- Commit: `4b3914d`
- Push: successful (application code already on main)

### Notes

Codex verified the user API first, then the main API and the already matching Cloudflare build. No frontend redeploy needed.

## 2026-12-16 - Audit manual signup verification

### Request
Implement the reviewed verification shield and dialog in User Management.

### Changes
- Display how and when an email was verified. For manual verification show reviewer and reason.
- Require explicit proof confirmation and a trimmed reason. The backend activates both account and profile, invalidates codes and records the decision together. A late resend cannot restore a completed challenge.
- Send an English SES notice after commit. Show delivery failure separately. No role, suspension, owner deactivation, artwork or mobile changes.

### Repositories
- `inkfig-user-system` handles verification, audit and email.
- `inkfig-user-FE` adds the dialog and directory refresh.

### Files
- `src/app/services/administration_service.py` — managed verification
- `src/entities/dto/administration.py` — managed verification
- `src/entities/repositories/administration.py` — managed verification
- `src/infrastructure/integrations/ses_email.py` — English verification notice
- `src/infrastructure/repositories/administration_repository.py` — managed verification
- `src/infrastructure/repositories/user_profile_repository.py` — guard code use and resend
- `src/interface/api/routes/administration.py` — managed verification
- `src/interface/api/routes/registration.py` — stale signup conflict
- `migrations/20261216_033_manual_email_verification.sql` — permission and private audit schema
- `tests/test_manual_verification.py` — regression tests
- `docs/collaboration/tasks/INKFIG-VERIFY-099.md` and agent memory record scope and release.

### API
- GET /api/v1/admin/users/{user_id}/verification returns no-store method, timestamp, reviewer, reason and manual eligibility for manageable targets.
- POST /api/v1/admin/users/{user_id}/verification requires current email, reason (3–255), and ownership_confirmed=true. Returns updated details and notification_sent. 401/403 for unauthorized, 404 missing, 409 stale, 422 invalid.
- POST /api/v1/auth/resend-verification reuses existing cooldown and hourly limits.

### Database
- Migration: `20261216_033_manual_email_verification.sql` in user backend. Adds users.verify and private RLS audit table with target PK (cascade), reviewer FK/index, no self, timestamp and reason. No backfill. Keep audit data on rollback.

### Permissions and scope
- Directory requires users.read. Details require users.status.manage, administrator hierarchy and no self. Manual action requires system_administrator and users.verify. Backend checks live grants. No tenant scope.

### Frontend
- /:language/admin/users loads details on demand. English/Arabic responsive dialog has loading, retry, cooldown, proof, conflict and email failure feedback. No new page.

### Verification
- [passed] python -m pytest -q (219 passed, 1 skipped), python -m mypy src tests (142 files)
- [passed] npm test (130 Node + 732 Vitest), npm run build
- [passed] Temporary PostgreSQL concurrency, suspension, invalidation, ordinary email verification and legacy method. Chrome mock API at 6 sizes from 320 to 1366 px.
- [not run] Live account activation or real email delivery to a student to avoid altering a signup.

### Deployment
- User migration 033 applied and verified. Direct AWS user API 30f0abe passed checksum, health and anonymous GET/POST denial (401). Cloudflare web 05f3cf2, version def80935-e4ad-467d-8b60-2e81fe92ada5 passed English and Arabic route checks and bundle SHA256. No new environment settings.

### Git
- Branch: `feat/admin-verification-099` to main
- Commit: `30f0abe`
- Push: successful

### Notes
Legacy method displays as unknown without a matching consumed code or audit entry. Failed SES notices do not undo activation.

## 2026-12-16 - Report queues and decision history

### Request
Separate pending account and post reports, retire Mark reviewed, show the total and retain past decisions without sending outcomes to reporters.

### Changes
- A reviewer dismisses a pending report or takes action. Suspension and content removal can each happen once. Later complementary actions appear on the same timeline. Reporter restrictions remain independent.
- Use exhibition removal for exhibition entries and the existing moderated deletion for regular posts. Close related pending reports on removal. Preserve normal owner notices, Review Content and the mobile app.

### Repositories
- `inkfig-user-system` owns report state, audit data, counters and account decisions.
- `inkfig-main-system` handles content actions.
- `inkfig-user-FE` presents both pending lists and History.

### Files
- `src/interface/api/routes/reports.py` — validate, count, list and decide reports.
- `migrations/20261216_034_report_action_history.sql` — migrate decisions, indexes and closure triggers.
- `tests/test_report_live_counts.py` — exercise eligibility, dismissal and cooldown.
- `tests/test_server_filtered_pagination.py` — verify filters, totals and stable pages.

### API
- GET /api/v1/reports supports status=history, action, target_type, reason_code, sort and pagination. Returns queue counts, decision events, regular work eligibility and started approved exhibition entries. GET /api/v1/reports/pending-count adds user and work counts.
- POST /api/v1/reports rejects duplicate pending targets (409) and repeats within 24 hours after a decision (429). PATCH /api/v1/reports/{id} only accepts dismissed. POST /api/v1/reports/{id}/suspend-user records reason and optional duration_hours.
- POST /api/v1/works/reports/{id}/delete-artwork and /remove-exhibition-work use a reason. The latter requires exhibition_id. Missing or conflicting decisions return 404 or 409. All routes enforce backend permissions.

### Database
- Migration: `20261216_034_report_action_history.sql` in inkfig-user-system. Shared dependency for both APIs.
- Adds a title snapshot, three allowed report states and an internal RLS-protected event table with report and source foreign keys, generated IDs, timestamp default and unique action per report. Partial unique indexes for open cases, cooldown indexes and event filters. Locks decisions and closes missing work cases via triggers.
- Retained all 18 reports and four earlier review events. Reopened three reviewed cases. Closed three missing targets and one removed exhibition entry. Keep audit rows on rollback. Restoring the earlier uniqueness constraints would require reconciling repeated closed cases first.

### Permissions and scope
- reports.create for eligible users and supervisors. reports.manage for admins and system administrators. Additional live grants users.status.manage, works.delete_any or exhibitions.remove_work as applicable. Existing hierarchy and exhibition checks apply. No tenant scope.

### Frontend
- /:language/admin/reports shows User Reports, Post Reports and History next to the independent content review queue. English and Arabic filters, responsive action timeline, loading, empty states, retry and 25-row pagination. WebSocket events refresh summaries only.

### Verification
- [passed] python -m pytest -q in user (221 passed, 1 skipped) and main (459 passed, 5 skipped). python -m mypy src tests in both.
- [passed] npm test (130 Node, 733 Vitest) and npm run build. Chrome with simulated reports at six viewport sizes from 320 to 1366 px.
- [passed] Disposable PostgreSQL migration, competing submissions and decisions, transaction rollback, cooldown and both removal triggers. Read-only production queries matched both queue counts and History.
- [not run] Destructive production moderation actions against real accounts or artworks.

### Deployment
- Applied user migration 034, deployed the user Lambda and main Lambda package, verified EC2 digest c1df5dc8f5f1 and restored EC2 routing. Cloudflare version 49631c7b-5919-4572-bcfd-9d68c10fb5ac. Both health checks returned 200 and anonymous report probes returned 401. English and Arabic routes returned 200 and the web entry bundle matched SHA-256. No new settings.

### Git
- Branch: `feat/report-history-100` to main
- Commit: `7e84159`
- Push: successful

### Notes
Old actions are identified as deletions only when an audit matches. Unknown historical decisions remain labelled as earlier actions.


## 2026-12-17 - INKFIG-REJECTION-1217

### Request

Require an explicit resubmission decision on exhibition rejection.

### Changes

Keep the decision per attempt. Check the stored choice for reuse and replacement, including final publication. Replayed decisions cannot flip the choice.

### Repositories

inkfig-main-system, inkfig-user-system, inkfig-user-FE

### Files

src/interface/api/routes/notifications.py, tests/test_notification_counts.py, docs/agent, docs/collaboration/tasks/INKFIG-REJECTION-1217.md

### API

PATCH /api/v1/exhibitions/{id}/submissions/{sid} requires boolean allow_resubmission for rejection, alongside the reason. Private history, attempts and rejection notifications carry the decision.

### Database

No migration required in this repository. Main migration 059 adds exhibition_submissions.allow_resubmission, default false. Previously rejected entries retain permission. Only a rejected attempt can be retried.

### Permissions and scope

Existing exhibitions.manage and participation checks. A decision applies to one attempt. No new permission.

### Frontend

Review submissions resets the required choice on each rejection. Personal History, details and notifications explain the decision. A locked entry has no retry link.

### Verification

223 passed, 1 skipped. mypy passed on 142 files.

### Deployment

Pending explicit release approval. No production migration or release.

### Git

feat/rejection-choice-1217

### Notes

The live preflight found nine rejected submissions. Migration 058 is independent. See the task handoff for release order and rollback.


## 2026-12-17 - INKFIG-ACCESS-1217

### Request

Release the approved rejection choice with partner updates and fix access regressions.

### Changes

Integrate rejection choice with migrations 058–060. Admin upload removed. Ownership and staff edit rights remain separate. Account and mention search now start at one character.

### Repositories

inkfig-main-system, inkfig-user-system, inkfig-user-FE

### Files

social_profiles route, social_profile_repository, notifications, test_social_profiles and docs

### API

Uploads, publication and status require works.upload explicitly. PATCH uses edit grants and checks the target. Owner DELETE requires works.delete_own. Profile search accepts 1–60 nonblank characters and treats wildcards literally. PATCH /api/v1/exhibitions/{id}/submissions/{sid} requires boolean allow_resubmission for rejection, alongside the reason. Private history, attempts and rejection notifications carry the decision.

### Database

No migration required in this repository. Migration 060 assigns works.edit_own and works.delete_own to user, supervisor, admin and system_administrator. 058 removes works.upload for the last two. 059 preserves resubmission for previous rejections.

### Permissions and scope

Never infer owner edit or delete from works.upload on the API. Require an explicit upload grant even for system.manage. Keep the existing distinction between regular and exhibition staff grants.

### Frontend

Mobile and desktop hide upload for admins. Artwork management respects owner and staff grants. Staff removal of exhibition work remains in the exhibition flow. Rejection notifications show the retry decision.

### Verification

229 passed, 1 skipped. mypy passed on 142 files.

### Deployment

Owner approved direct release. Applied 058–060 in one transaction with all nine prior rejections eligible. No pending migrations at verification. Both AWS APIs updated and healthy, EC2 primary restored. Cloudflare version 2580dbe8-d0cd-4a52-b5a8-f0980c42181b verified against built JS and CSS. Public reads and signed-out access guards passed. Authenticated mutations tested in isolation only.

### Git

feat/rejection-choice-1217 integrated with origin/main for direct release.

### Notes

Existing rejected entries keep retry eligibility. No live moderation decision or file deletion was performed.

## 2026-12-18 - INKFIG-VERIFY-1218

### Request

Help users finish verification after leaving signup without weakening password-first sign in.

### Changes

Standalone email verification is available from sign in and password reset. Existing signup still enters the code step directly.

### Repositories

inkfig-user-system, inkfig-user-FE

### Files

RegistrationService, PasswordResetService, registration and password reset tests, agent notes and task handoff.

### API

POST /auth/resend-verification returns the normal cooldown response when no pending challenge exists, with no delivery. Missing challenges at code entry follow the invalid-code path. Reset requests before verification use a separate throttling identifier.

### Database

No migration required. Reuse pending verification records and email rate limits. No new account is created during recovery. Throttling keys are hashed and separated from actual signup/reset delivery for ineligible attempts.

### Permissions and scope

Keep password checks first. Use neutral wording for unknown addresses. Never store a password, code or reset token in navigation state. Only pending registrations receive verification codes and only verified accounts receive reset codes.

### Frontend

English and Arabic recovery links, university email entry, edit-address and existing-code options, resend timer and explicit continuation to sign in or password reset. A correct password plus a verification-required response opens a prominent action.

### Verification

231 tests passed, one skipped. mypy clean on 142 files.

### Deployment

Direct release to the user API on AWS and Cloudflare version 4f2c02f7-c39d-4d9b-80fb-1fcb69b3cfab. Verified API health and checksum. Initial mixed HTML responses cleared during propagation. Two consecutive checks of all six English and Arabic auth routes returned the new build. JS and CSS SHA-256 matched.

### Git

feat/verify-recovery-1218 to main, direct release.

### Notes

No production email sent or live account modified for testing. Existing recovery destination selection and suspension handling are unchanged.

## 2026-12-18 - INKFIG-RECOVERY-1218

### Request

Use combined messages for missing or ineligible email recovery requests.

### Changes

Forgot Password and Verify Email now return to an editable email field with combined guidance if the requested code is unavailable. This supersedes the previous neutral request behavior.

### Repositories

inkfig-user-system, inkfig-user-FE

### Files

RegistrationService, PasswordResetService, reset route, authentication DTO and exception, registration and reset tests, agent notes and task handoff.

### API

POST /auth/password-reset/request returns 409 if there is no eligible destination. POST /auth/resend-verification returns 404 when no pending challenge exists. Both endpoints report throttling with 429 and Retry-After. No new response fields.

### Database

No migration. Existing separate hashed quotas continue to prevent an ineligible attempt from delaying the first eligible code. Verification and reset challenges retain their existing lifetimes.

### Permissions and scope

The owner requested combined errors to avoid suggesting successful delivery. A single error groups multiple causes. Comparing success and error across endpoints still permits account enumeration. Revert to uniform responses for stronger privacy.

### Frontend

Localized inline alert below the email field with two recovery links. Editing the email clears the notice. Settings respects reset retry timing when the API provides it.

### Verification

232 tests passed, one skipped. mypy clean on 142 files.

### Deployment

Released directly to the AWS user API and Cloudflare Worker version 378f97f8-667a-4bda-bb9c-faf803d041bc. API checksum and health passed. All six localized auth page URLs returned 200. Live JavaScript and CSS hashes matched the build. Recovery flows used mocked responses in Chrome and unit tests.

### Git

feat/recovery-feedback-1218 to main, direct release.

### Notes

No production email sent or live account modified for testing. Existing recovery destination selection and suspension handling are unchanged.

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

## 2026-12-18 - Allow one-character User Management search

### Request

Allow InkFig search fields to respond from one non-space character.

### Changes

The admin user directory accepts single-character queries through the existing authorized and paginated name and email filter.

### Verification

232 tests passed and 1 skipped in the full suite. The updated permission and query regression also passed.

### Deployment and Git

fix/single-character-search. No migration required. Deploy inkfig-main-system and inkfig-user-system before inkfig-user-FE.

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

## INKFIG-PARTICIPATION-OTP-1219 · 2026-12-19
### Request
Eligible students confirm access to their primary university email once per exhibition before uploading or resubmitting. Owner and Codex coordinate this release.
### Changes
Check eligibility before access to verification, sending or confirming. Use the identity SES gateway with a separate per-student quota across exhibitions. Code delivery does not alter account verification.
### Repositories
inkfig-main-system, inkfig-user-system, inkfig-user-FE.
### Files
src/app/services/participation.py, src/entities/dto/participation.py, src/infrastructure/repositories/participation.py, src/interface/api/routes/participation.py, src/interface/dependencies/participation.py, tests/test_participation.py, src/infrastructure/integrations/ses_email.py, src/main.py
### API
Identity POST /settings/exhibitions/{exhibition_id}/participation accepts status, send or verify and optional source_id. Only verify accepts a six-digit code. The destination always comes from the account.
### Database
Main migration 067 adds private challenge and proof tables scoped by student and exhibition, bound to the current primary email and its confirmation time. The main API checks proof on writes. No migration required in the identity or web repository.
### Permissions and scope
Recheck blocks, college, submission window, permissions, capacity and resubmission source. An existing proof cannot override eligibility. Public upload, viewing, ratings and withdrawals retain prior rules.
### Frontend
On exhibition upload URLs, wait for the private status response before rendering the form. Show eligible students a masked email and code prompt, or show the reason for denial without the prompt. English and Arabic. Restore photo draft fields before paint on retry.
### Verification
Main 513 passed and 7 skipped. Identity 279 passed and 1 skipped. Both mypy runs passed. Web 131 Node tests and 826 Vitest tests passed. Production build passed. Seven Chrome sample views. PostgreSQL rollback test included wrong college, block before and after send, denial on missing proof, event and primary binding, successful verification and timer restoration. Email delivery simulated.
### Deployment
Apply main migration 067 first. Release identity, web and main API directly. Check API health, anonymous rejection, static assets and the EC2 digest. Use compatible releases together.
### Git
Dedicated worktrees. Base 7ddca8e. Direct release with duplicate CI rollout skipped.
### Notes
Use the existing registration TTL, attempt cap, resend cooldown and hourly budget configuration. No signup or recovery codes accepted. Never mail arbitrary destinations. No production test messages.

## INKFIG-UNLIMITED-ENTRIES-1219 · 2026-12-19
### Request
Eligible students may submit any number of works to an exhibition while submissions are open. Owner and Codex coordinate this release.
### Changes
Remove count checks at preflight, listing, draft creation and publication. Retain the event lock and all participation safeguards.
### Repositories
inkfig-main-system, inkfig-user-system (tests and notes only), inkfig-user-FE.
### Files
tests/test_participation.py
### API
Existing eligible listing, identity status, send and verify calls and upload endpoints no longer exclude students based on entry count. Pagination is unchanged.
### Database
Main migration 068 replaces inkfig_internal.submission_denial and preserves access restrictions. Existing works and proofs are unchanged. No migration required in the identity or web repository.
### Permissions and scope
An 11th or later work follows the same student, permission, college, block, deadline, email and review checks as the first. Resubmissions still require an eligible source.
### Frontend
Exhibition upload explains one work per request and no total cap in English and Arabic.
### Verification
Main 513 passed and 7 skipped. Identity 277 passed and 1 skipped. Both mypy runs passed. Web 131 Node tests and 825 Vitest tests passed. Production build passed. Rollback test checked ten active entries, a new 11th work, a 12th resubmission, idempotent retries, single verification, stale source, college and block enforcement.
### Deployment
Apply main migration 068, then release the main API and frontend directly. Verify Lambda, EC2, live API health, guest denial and localized web assets.
### Git
Independent checkout at 62fc147. Direct release with duplicate CI rollout skipped.
### Notes
Existing per-file media validation, email code quotas and per-submission review remain unchanged. No media written during the rehearsal.

## INKFIG-ROLE-EDITOR-1219 · 2026-12-19
### Request
Let the System Administrator grant and revoke role permissions and create assignable custom roles with zero grants.
### Changes
Manage protected role grants, custom roles and audit history. Separate exhibition review from creation/editing and admin-only deletion. Keep existing assignments and invalidate sessions on reassignment.
### Repositories
inkfig-user-system, inkfig-main-system, inkfig-user-FE. Owner and Codex coordinate.
### Files
src/app/services/administration_service.py src/entities/dto/administration.py src/entities/enums/role.py src/infrastructure/repositories/administration_repository.py src/main.py tests/test_participation.py migrations/20261219_036_role_permissions.sql src/app/services/role_policy.py src/interface/api/routes/roles.py tests/test_role_catalog.py
### API
User API /api/v1/admin/roles GET, POST, PUT /{code}/permissions, GET /options, /history and /access. Assignment uses PATCH /admin/users/{id}/role. WebSocket access.changed refreshes current rights.
### Database
20261219_036_role_permissions.sql adds two permissions, a unique name index and private role_changes audit table.
### Permissions and scope
System Administrator and Viewer are protected. Default User is limited to personal actions. Admin can only assign regular built-in roles below its level. Custom roles have unique codes and ranks 41 through 79. Account eligibility and other business rules remain independent of grants.
### Frontend
System administration, Roles & Permissions, User Management assignment. Show dependent permission changes and affected account counts before saving.
### Verification
293 passed, one skipped, mypy clean. Local PostgreSQL with synthetic accounts exercised migration twice, assignment, session revocation, access updates, stale conflicts, protected permissions and audit history.
### Deployment
Release migration 036, user API, main API and web in that order. Direct release. Verify health and protected routes.
### Git
Independent checkout from 0804fbf, main with duplicate CI deployment skipped.
### Notes
Audit history starts with this feature. Never remove the new permissions while their APIs are active.

## INKFIG-ROLE-UNLOCK-1220 · 2026-12-20
### Request
Remove every role editor permission lock for the System Administrator.
### Changes
Allow the System Administrator to change all role permissions. Use explicit grants for actions. Show all dependent changes before save. Keep existing assignments and permission rows unchanged.
### Repositories
inkfig-user-system, inkfig-main-system, inkfig-user-FE. Owner and Codex coordinate.
### Files
src/app/services/administration_service.py src/app/services/role_policy.py src/entities/enums/role.py src/infrastructure/repositories/administration_repository.py src/interface/api/routes/administration.py src/interface/api/routes/roles.py src/interface/dependencies/authorization.py src/websocket_handler.py tests/test_admin_profile_edit.py tests/test_manual_verification.py tests/test_report_live_counts.py tests/test_role_assignment.py tests/test_role_catalog.py
### API
User API /api/v1/admin/roles GET, POST, PUT /{code}/permissions, GET /options, /history and /access. Assignment uses PATCH /admin/users/{id}/role. WebSocket access.changed refreshes current rights.
### Database
No migration required. Uses the existing role catalog and audit ledger.
### Permissions and scope
All 28 grants are editable, including on Viewer and the default signup role. The active System Administrator retains editor access by role. No other role gains the editor through system.manage. Target hierarchy, account verification, exhibition eligibility and block checks still apply.
### Frontend
System administration, Roles & Permissions, User Management assignment. Show dependent permission changes and affected account counts before saving.
### Verification
293 passed, 1 skipped, mypy clean. Isolated PostgreSQL test granted, cleared and restored every permission on all five built-ins and a new custom role. The owner retained editor access after clearing all grants.
### Deployment
Release APIs before the frontend. Verify role controls, health, anonymous denial and deployed assets.
### Git
Independent checkout from 98d2c73, main with duplicate CI deployment skipped.
### Notes
New signups inherit User permissions. Treat changes to this role as affecting future signups too.

## INKFIG-ROLE-SYNC-1220 · 2026-12-20
### Request
Verify grants, revocations, and custom roles across protected actions and active sessions.
### Changes
Resolve reporting and participation restrictions from current grants and seed suggestion management. Use explicit grants for actions. Show all dependent changes before save. Preserve existing assignments. Restriction responses include can_report and can_participate. Shared suggestion management uses suggestions.manage.
### Repositories
inkfig-user-system, inkfig-main-system, inkfig-user-FE. Owner and Codex coordinate.
### Files
src/app/services/administration_service.py src/app/services/role_policy.py src/entities/dto/administration.py src/infrastructure/repositories/administration_repository.py src/interface/api/routes/reports.py tests/test_admin_profile_edit.py tests/test_report_live_counts.py tests/test_server_filtered_pagination.py migrations/20261220_037_suggestion_permission.sql
### API
User API /api/v1/admin/roles GET, POST, PUT /{code}/permissions, GET /options, /history and /access. Assignment uses PATCH /admin/users/{id}/role. WebSocket access.changed refreshes current rights.
### Database
User migration 20261220_037_suggestion_permission.sql seeds Admin and System Administrator only on first installation. Apply before backend updates.
### Permissions and scope
All 29 grants are editable, including on Viewer and the default signup role. The active System Administrator retains editor access by role. No other role gains the editor through system.manage. Target hierarchy, account verification, exhibition eligibility and block checks still apply.
### Frontend
System administration, Roles & Permissions, User Management assignment. Refresh grants on access.changed and check visible tabs every minute. Reset cached and mounted views on real access changes.
### Verification
294 tests passed, 1 skipped. mypy passed. Isolated PostgreSQL ran 037 twice with intervening revocation, custom role creation, assignment, session invalidation, 29 permission guard probes and full / empty / restore on six roles.
### Deployment
Apply 037 then release APIs before the frontend. Verify role controls, health, anonymous denial and deployed assets.
### Git
Independent checkout from fecc939, main with duplicate CI deployment skipped.
### Notes
New signups inherit User permissions. Treat changes to this role as affecting future signups too.

## INKFIG-VIEWER-LOCK-1220 · 2026-12-20
### Request
Make Viewer permissions read-only, including for the System Administrator.
### Changes
Reject any Viewer permission update and expose its read-only status. No role assignments or grants change.
### Repositories
inkfig-user-system and inkfig-user-FE. Owner and Codex coordinate.
### Files
src/app/services/role_policy.py src/interface/api/routes/roles.py tests/test_role_catalog.py
### API
GET /api/v1/admin/roles returns read_only and the existing locked list. PUT /api/v1/admin/roles/viewer/permissions returns 403 before any write.
### Database
No migration.
### Permissions and scope
Only Viewer is locked. Role management stays exclusive to System Administrator.
### Frontend
Keep Viewer selectable with a lock icon and localized read-only label. Disable its switches, hide the review changes action and keep role creation and history available.
### Verification
296 passed, 1 skipped. mypy clean. Local PostgreSQL and API integration rejected all Viewer requests without audit writes, with grants and revocations passing on the other roles.
### Deployment
Release user API then web and verify health and deployed assets.
### Git
Independent checkout from 130648d with duplicate CI deployment skipped.
### Notes
The frontend also locks Viewer with older catalog responses.

## 2026-12-20 - INKFIG-ROLE-DELETE-1220 - Custom role deletion
### Request
Allow deletion only for created roles and move all assigned accounts to User.
### Changes
Custom role deletion shares the assignment lock. Check current authority, verify the expected account count, move every member to User, record individual assignments and the named deletion, then commit and send access.changed. The dialog captures the name and account count for confirmation.
### Repositories
Codex integrates inkfig-user-system and inkfig-user-FE. No main API change.
### Files
src/entities/enums/role.py src/interface/api/routes/roles.py src/infrastructure/repositories/role_deletion.py tests/test_role_catalog.py migrations/20261220_038_custom_role_deletion.sql
src/features/admin/roleCatalog.ts src/features/admin/RolesPage.tsx src/features/admin/roleEditor.css tests/role-editor.test.ts tests/role-deletion.test.tsx
### API
DELETE /api/v1/admin/roles/{code}?affected=N. The role catalog includes deletable. History includes role_name and previous_role_name for deleted roles. Return 409 if membership count changed.
### Database
User migration 20261220_038_custom_role_deletion.sql extends the audit log. It changes no assignments.
### Permissions and scope
Only System Administrator can manage roles. Require a generated custom code. Preserve all five built-ins. Live account permissions follow the new role on the next request. A missed socket signal is covered by the visible-tab access refresh.
### Frontend
System Administration, Roles & Permissions. Review the number of affected accounts, cancel or confirm. History preserves role names through deletion and name reuse.
### Verification
307 backend tests passed, 1 skipped. mypy clean across 154 files. Local isolated PostgreSQL and HTTP tests passed for stale counts, protected roles, zero and two members, same-session permissions, audit names and socket delivery invocation. Web tests 132 Node and 877 Vitest passed. Production build passed.
### Deployment
Apply the audit migration before the user API and frontend. No production role used for destructive testing.
### Git
Independent main-based worktrees, direct release and push with duplicate deployments skipped.
### Notes
Deletion is permanent. Recreating the same display name creates a new role identifier. The current permissions of User apply to all reassigned accounts.
