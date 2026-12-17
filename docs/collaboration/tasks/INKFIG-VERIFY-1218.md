# INKFIG-VERIFY-1218

Codex integrates inkfig-user-system and inkfig-user-FE on feat/verify-recovery-1218 from main. No main API change.

Standalone email verification is available from sign in and password reset. Existing signup still enters the code step directly.

POST /auth/resend-verification returns the normal cooldown response when no pending challenge exists, with no delivery. Missing challenges at code entry follow the invalid-code path. Reset requests before verification use a separate throttling identifier.

Sign in or reset password → Verify now → request verification or enter an existing code → confirm → return to the original page. Verification never signs in or starts a reset automatically.

English and Arabic recovery links, university email entry, edit-address and existing-code options, resend timer and explicit continuation to sign in or password reset. A correct password plus a verification-required response opens a prominent action.

No migration required. Reuse pending verification records and email rate limits. No new account is created during recovery. Throttling keys are hashed and separated from actual signup/reset delivery for ineligible attempts.

Keep password checks first. Use neutral wording for unknown addresses. Never store a password, code or reset token in navigation state. Only pending registrations receive verification codes and only verified accounts receive reset codes.

231 tests passed, one skipped. mypy clean on 142 files.

Direct release to the user API on AWS and Cloudflare version 4f2c02f7-c39d-4d9b-80fb-1fcb69b3cfab. Verified API health and checksum. Initial mixed HTML responses cleared during propagation. Two consecutive checks of all six English and Arabic auth routes returned the new build. JS and CSS SHA-256 matched.

Use a controlled pending account to check delivery. Confirm already-issued codes, incorrect codes, address correction, signup, rate limits and return navigation. Restore the previous web build first if rolling back, then the former user API package. No schema changes.
