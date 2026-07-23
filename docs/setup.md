# Setup Guide

## Prerequisites

- Docker Desktop or Docker Engine with Docker Compose
- An n8n instance
- A Google Cloud project for the Google Chat app
- A public HTTPS endpoint for Google Chat callbacks

## Local startup

```bash
cp .env.example .env
docker compose up --build
```

## Import order

Import the workflows in this order:

1. `05-create-workspace.json`
2. `06-activate-services.json`
3. `07-configure-resources.json`
4. `08-create-initial-user.json`
5. `02-onboarding-orchestrator.json`
6. `03-approval-handler.json`
7. `04-status-query.json`
8. `09-error-handler.json`
9. `01-google-chat-request-intake.json`

The helper workflows use **Execute Workflow Trigger** and are included as reusable examples. The supplied orchestrator calls the mock API directly so it works immediately after import. You can later replace those HTTP nodes with Execute Workflow nodes and select the helper workflows.

## Environment variables

n8n uses:

```text
MOCK_API_BASE_URL=http://mock-api:8000
GOOGLE_CHAT_OUTBOUND_WEBHOOK_URL=
```

The second value is optional. The demo can respond directly to the incoming Google Chat request without it.

## Request format

The request intake example accepts a pipe-separated command:

```text
/onboard Organization Name | organization-id | sandbox | us-central | Service A,Service B | Starter Configuration | admin@example.com
```

For a production interface, replace this compact command with a Google Chat dialog or card form.

## Testing

```bash
curl -X POST http://localhost:5678/webhook/onboardflow/chat \
  -H "Content-Type: application/json" \
  --data @samples/google-chat-onboard-event.json
```

Get status:

```bash
curl http://localhost:8000/api/requests/ONB-DEMO0001
```
