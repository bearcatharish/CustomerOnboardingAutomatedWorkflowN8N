# OnboardFlow

A generic customer onboarding automation project built with **n8n**, **Google Chat**, a small **FastAPI mock service**, and **SQLite**.

The project demonstrates how an operations team can start onboarding from Google Chat, validate a request, request approval, create a customer workspace, activate services, configure resources, create an initial user, track progress, handle failures, and post a completion message.

> This repository uses fictional sample data and generic service names. Replace the mock service with your own approved APIs before using it in a real environment.

![Architecture](assets/slides/02-architecture.png)

## What is included

- Importable n8n workflow JSON files
- Google Chat request intake and response handling
- Approval callback workflow
- Customer workspace orchestration workflow
- Status lookup workflow
- Error classification workflow
- FastAPI mock service
- SQLite schema and seed data
- Docker Compose for local startup
- Sample request and Google Chat payloads
- Separate 16:9 project images for GitHub or a LinkedIn carousel
- A ready-to-edit LinkedIn project post

## Architecture

```mermaid
flowchart LR
    A[Google Chat] --> B[n8n Request Intake]
    B --> C[Validation]
    C --> D{Approval Required?}
    D -->|Yes| E[Approval Callback]
    D -->|No| F[Onboarding Orchestrator]
    E --> F
    F --> G[Create Customer Workspace]
    F --> H[Activate Services]
    F --> I[Configure Resources]
    F --> J[Create Initial User]
    G --> K[(Status and Audit Store)]
    H --> K
    I --> K
    J --> K
    K --> L[Google Chat Notification]
    F -. failure .-> M[Error Handler]
```

## Repository structure

```text
onboardflow-github/
├── workflows/                 Import these files into n8n
├── mock-api/                  FastAPI service used by the demo
├── database/                  SQLite schema and seed data
├── samples/                   Sample request and Chat payloads
├── assets/slides/             Separate 1600×900 project images
├── docs/                      Setup, design, security, and post copy
├── scripts/                   Local validation utility
├── docker-compose.yml
├── .env.example
└── README.md
```

## Local setup

### 1. Create the environment file

```bash
cp .env.example .env
```

Change the default passwords before sharing a public deployment.

### 2. Start n8n and the mock service

```bash
docker compose up --build
```

Open:

- n8n: `http://localhost:5678`
- Mock API health check: `http://localhost:8000/health`
- Mock API documentation: `http://localhost:8000/docs`

### 3. Import the workflows

In n8n:

1. Open **Workflows**.
2. Select **Import from file**.
3. Import the JSON files from `workflows/`.
4. Activate the request intake, approval, status, and error workflows.
5. Open the orchestrator and confirm that `MOCK_API_BASE_URL` resolves to `http://mock-api:8000`.
6. The four helper workflows are reusable examples; the supplied orchestrator uses direct HTTP calls so it can run without hard-coded n8n workflow IDs.

### 4. Configure Google Chat

Create a Google Chat app with an HTTP endpoint that targets the production webhook URL of:

```text
/webhook/onboardflow/chat
```

Create command identifiers that match the sample workflow:

```text
1 = onboard
2 = status
3 = help
```

For local testing, send `samples/google-chat-onboard-event.json` directly to the n8n webhook.

### 5. Test without Google Chat

```bash
curl -X POST http://localhost:5678/webhook/onboardflow/chat \
  -H "Content-Type: application/json" \
  --data @samples/google-chat-onboard-event.json
```

The request intake workflow returns a Google Chat-compatible JSON response and creates the onboarding request through the mock API.

## Demo workflow

1. A user enters `/onboard`.
2. n8n parses and validates the request.
3. The request is stored with a generated request ID.
4. Higher-risk requests can be routed for approval.
5. The orchestrator performs four deterministic steps:
   - Create customer workspace
   - Activate selected services
   - Configure required resources
   - Create the initial user
6. Every step updates the status store.
7. The completion payload is formatted for Google Chat.
8. Failures are classified as retryable or non-retryable.

## Generic request shape

```json
{
  "organizationName": "Example Organization",
  "organizationId": "example-organization",
  "environment": "sandbox",
  "region": "us-central",
  "services": ["Service A", "Service B"],
  "resources": ["Starter Configuration"],
  "administratorEmail": "admin@example.com",
  "requestedBy": "operator@example.com"
}
```

## Reliability controls

- Idempotency key for duplicate prevention
- Step-level state tracking
- Retry classification
- Exponential backoff metadata
- Manual escalation path
- Audit events
- Input validation
- Clear separation between orchestration and service APIs

## Security notes

This demo intentionally does not include real secrets or real customer information.

Before production use:

- Validate Google Chat requests.
- Store credentials only in n8n credentials or a secret manager.
- Use allowlists for services, regions, and environments.
- Require approval for sensitive operations.
- Apply least-privilege permissions to service accounts.
- Mask personal information in logs.
- Protect all webhook endpoints.
- Add database backups and retention policies.
- Review exported workflow JSON before publishing.

See [docs/security.md](docs/security.md) for more details.

## Project images

The following files are ready for a GitHub README or LinkedIn carousel:

1. `assets/slides/01-cover.png`
2. `assets/slides/02-architecture.png`
3. `assets/slides/03-user-journey.png`
4. `assets/slides/04-workflow-overview.png`
5. `assets/slides/05-quality-and-reliability.png`
6. `assets/slides/06-build-and-demo.png`

## LinkedIn post

Copy and customize [docs/linkedin-post.md](docs/linkedin-post.md).

## Validation

Run:

```bash
python scripts/validate_project.py
```

The script checks that workflow and sample JSON files are valid and that the mock API compiles.

## License

MIT
