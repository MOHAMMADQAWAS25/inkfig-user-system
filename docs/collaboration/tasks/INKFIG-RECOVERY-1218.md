# INKFIG-RECOVERY-1218

Codex integrates inkfig-user-system and inkfig-user-FE on feat/recovery-feedback-1218 from main. No main API change.

Forgot Password and Verify Email now return to an editable email field with combined guidance if the requested code is unavailable. This supersedes the previous neutral request behavior.

POST /auth/password-reset/request returns 409 if there is no eligible destination. POST /auth/resend-verification returns 404 when no pending challenge exists. Both endpoints report throttling with 429 and Retry-After. No new response fields.

After Send, correct the address or use Verify email or Sign up from reset, and Sign in or Sign up from verification. No code step or new timer on 409/404. An existing code can still be entered during a cooldown. Sign in still checks the password first.

Localized inline alert below the email field with two recovery links. Editing the email clears the notice. Settings respects reset retry timing when the API provides it.

No migration. Existing separate hashed quotas continue to prevent an ineligible attempt from delaying the first eligible code. Verification and reset challenges retain their existing lifetimes.

The owner requested combined errors to avoid suggesting successful delivery. A single error groups multiple causes. Comparing success and error across endpoints still permits account enumeration. Revert to uniform responses for stronger privacy.

232 tests passed, one skipped. mypy clean on 142 files.

Released directly to the AWS user API and Cloudflare Worker version 378f97f8-667a-4bda-bb9c-faf803d041bc. API checksum and health passed. All six localized auth page URLs returned 200. Live JavaScript and CSS hashes matched the build. Recovery flows used mocked responses in Chrome and unit tests.

Use a controlled pending account to check delivery. Confirm already-issued codes, incorrect codes, address correction, signup, rate limits and return navigation. Restore the previous web build first if rolling back, then the former user API package. No schema changes.
