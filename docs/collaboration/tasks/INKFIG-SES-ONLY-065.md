# INKFIG-SES-ONLY-065

Owner requested the SES cutover and removal of the Brevo NAT. Codex owns the user backend integration on feat/ses-only-1215. Supersedes the provider switch in INKFIG-ASYNC-MEDIA-SES-061.

Amazon SES in eu-west-1 is the sole sender for InkFig email codes. The user API runs outside the dedicated Brevo VPC. No migration required.

Use the user API execution role for ses:SendEmail on the verified mail identity with a sender condition. Preserve account suppression for hard bounces and complaints. Do not retry an ambiguous send through another provider.

No API changes. The API uses EMAIL_SENDER_EMAIL and EMAIL_SENDER_NAME with SES. Signup, resend and password reset keep the existing validation and failure responses.

Only the user API sends verification and password reset codes. Test both templates with the SES mailbox simulator in Ireland, then check the live profile search for database access. No fixed IP is required.

No UI changes. Signup and password reset email templates include the InkFig logo, escaped name, purpose, code and expiry, with a plain text alternative.

No schema change. The user service still owns code generation, hashing, expiry, attempt limits and cooldowns.

## Operations

The API gets EmailSenderEmail and EmailSenderName from SAM. Local operators need the corresponding EMAIL_SENDER_EMAIL, EMAIL_SENDER_NAME, AWS_DEFAULT_REGION and a permitted AWS identity. Do not put AWS credentials in the repository. Keep the verified sender in the mail.inkfig-hu.com identity.

Checked production access, sending, DKIM and suppression in eu-west-1. Enabled SES and removed VPC attachment first. Confirmed simulator acceptance with the API execution role and tested database access. The dedicated stack had no imports, EC2 instances or network interfaces apart from its NAT. Removed the stack and verified the Elastic IP release. Deployed SES-only code directly to AWS. No frontend, main API or database release.

For recovery keep SES and the current SAM settings. Do not restore the retired egress imports or the old provider default. Check the identity, sending status, sender IAM condition and suppression before retrying a failed delivery.
