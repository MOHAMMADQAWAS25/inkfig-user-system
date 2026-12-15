# INKFIG-EMAIL-072

Codex owns the user-service template update on feat/english-emails-072. This supersedes the bilingual email panel from INKFIG-EMAIL-071.

All four InkFig SES templates use English in their subjects, HTML and plain text. Names and moderator-entered reasons retain their original language. In-app notifications still support Arabic and English.

Keep the existing logo, styling, UTC deadlines and permanent suspension guidance. Verify using tests/test_ses_delivery.py. The same package serves the user API and the scheduled expiry function. No API, database, permissions, settings or frontend changes.
