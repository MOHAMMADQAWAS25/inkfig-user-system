# INKFIG-ROLLING-EMAIL-LIMIT-001

- Human and integration owner: a7mad.ishaq.
- Five send reservations per account email and flow in a rolling 60-minute window, including the initial send. A 60-second cooldown remains.
- The advisory lock continues to serialize requests per flow and hashed email.
- Existing limiter rows contain only the most recent send timestamp. Honor that timestamp during rollout, and use the stored timestamp array for new reservations.
- Apply User API migration 20261214_028_roll_email_code_window.sql before releasing the User API and frontend. No Main API changes.
- The code lifetime, verification attempts, password reset token, and email provider call behavior are unchanged.
