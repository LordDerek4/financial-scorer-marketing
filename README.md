# BusinessReport Pro

Landing page for selling one-time professional financial PDF reports.

## Offer

- Complete Financial PDF Report
- $99 one-time payment
- Lead form sends report requests to `DMFreelance2026@outlook.com`

## Local development

```bash
python3 app.py
# open http://localhost:8090
```

## Vercel deployment

This project includes a Vercel serverless function at `api/lead.py` and a rewrite from `/lead` to `/api/lead`.

Set these Vercel environment variables to enable Outlook email notifications:

```text
SMTP_HOST=smtp.office365.com
SMTP_PORT=587
SMTP_USER=DMFreelance2026@outlook.com
SMTP_PASS=<Outlook app password>
```

Without SMTP variables, the form will submit but email delivery is not enabled.
