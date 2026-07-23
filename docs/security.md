# Security Checklist

This repository is a demonstration. Complete a security review before adapting it to a real environment.

## Request protection

- Validate the source and authenticity of Google Chat requests.
- Require HTTPS.
- Use separate callback URLs for development and production.
- Apply rate limits.
- Reject unexpected event types.

## Authorization

- Map the Google Chat user to an approved identity.
- Allow only approved roles to start or approve onboarding.
- Require stronger approval for production environments.
- Record the actor for every decision.

## Secrets

- Store API credentials in n8n credentials or a secret manager.
- Never place secrets in Code nodes, workflow JSON, screenshots, or Git history.
- Rotate credentials after accidental exposure.

## Input controls

- Allowlist environments, regions, services, and resource names.
- Validate email addresses and organization identifiers.
- Enforce payload-size limits.
- Escape or reject unexpected input.

## Logging and privacy

- Avoid storing full message bodies when they contain personal information.
- Mask email addresses in operational logs when practical.
- Set retention rules for request and audit data.
- Restrict who can read execution history.

## Operational controls

- Make operations idempotent.
- Support safe retry behavior.
- Separate read and write credentials.
- Add backups and recovery testing.
- Use manual escalation for unclear failures.
