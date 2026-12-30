# Security Policy

## Supported versions

Security fixes are applied to the latest code on `main` and prepared on `dev`. Older commits and unofficial builds are not supported.

## Reporting a vulnerability

Do not open a public issue for a suspected vulnerability or exposed credential. Use GitHub's private vulnerability reporting feature when it is available, or contact the repository owner privately through the contact method on their GitHub profile.

Include the affected component, reproduction steps, impact, and any suggested mitigation. Please allow reasonable time for triage and remediation before public disclosure.

## Sensitive data

This application processes recordings, transcripts, names, and email addresses. Deployers are responsible for participant consent, access control, retention policies, secret management, and compliance with applicable privacy law. Never commit `.env` files, API keys, meeting databases, recordings, transcripts, generated PDFs, or signing keys.
