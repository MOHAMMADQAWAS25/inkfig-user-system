# INKFIG-EMAIL-071

Codex owns this user service change on feat/inkfig-email-071.

All four SES messages use the InkFig email card. Verification and password reset keep the existing code format. Suspension and restoration use a bilingual status panel. Reasons are escaped, timed suspensions show the UTC deadline and permanent suspensions explain manual unblocking.

No API, database, permission or configuration changes. Delivery still uses SES with a plain text alternative. Release the user service package including the scheduled expiry handler. Verify the logo URL and the five delivery cases with tests/test_ses_delivery.py. Never suspend a real account for testing.
