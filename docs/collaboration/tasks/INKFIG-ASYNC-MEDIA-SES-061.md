# INKFIG-ASYNC-MEDIA-SES-061

Codex integrates the two APIs and inkfig-user-FE for the owner. No Flutter changes.

The user API can send signup and password reset codes via SES. The production switch is conditional on verified DNS and production access.

No API changes. The email provider is chosen by EMAIL_PROVIDER and the sender is unchanged.

Keep Brevo and its existing egress until the Ireland SES identity, sandbox exit, suppression and simulator checks pass. No automatic fallback on a send timeout.

Code generation, validation, expiry, throttles and account status are unchanged.

The SES email includes the InkFig logo and escaped user name, the code, purpose and lifetime in HTML and plain text.

To switch, explicitly set EmailProvider to ses. Verify sending before detaching the VPC or retiring Brevo egress. Revert the parameter while the previous egress exists.

Release the user backend, main backend and web directly. Keep the Lambda origin for rollback and verify the email provider before removing any egress.
