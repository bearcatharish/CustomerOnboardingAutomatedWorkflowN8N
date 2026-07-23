# 60-Second Demo Script

## 0–6 seconds

Show the title slide.

Voiceover:

> I built a generic customer onboarding workflow using Google Chat and n8n.

## 6–18 seconds

Enter the onboarding command in Google Chat.

Voiceover:

> An operations user starts a request, and the workflow validates the organization, environment, region, services, resources, and administrator.

## 18–32 seconds

Show the n8n request intake and approval nodes.

Voiceover:

> Sensitive requests can pause for approval, while standard requests continue automatically.

## 32–47 seconds

Show the orchestrator executing the workspace, services, resources, and user steps.

Voiceover:

> Each action is deterministic, independently tracked, and designed to be safely retried.

## 47–56 seconds

Show a simulated transient error and successful retry.

Voiceover:

> The workflow classifies failures, retries transient issues, and routes unresolved cases for manual action.

## 56–60 seconds

Show the completion message and architecture image.

Voiceover:

> The complete sample, workflow files, mock API, and architecture are available in the project repository.
