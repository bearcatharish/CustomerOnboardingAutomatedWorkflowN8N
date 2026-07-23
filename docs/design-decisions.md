# Design Decisions

## Deterministic orchestration

Customer setup changes are executed through explicit API calls. The workflow does not use an LLM to decide what infrastructure or access should be created.

## External state

The mock service stores request, step, audit, and created-resource records in SQLite. This allows a workflow to be inspected or resumed without relying only on n8n execution history.

## Idempotency

The request service derives an idempotency key from the organization identifier, environment, region, and selected services. Repeating the same request returns the existing record.

## Sub-workflows

Workspace creation, service activation, resource configuration, and initial-user creation are separate workflows. This keeps the orchestration readable and makes each capability reusable.

## Approval path

Requests can set `approvalRequired` to true. The approval callback updates the request before orchestration continues.

## Error handling

The error workflow classifies validation, authorization, conflict, rate-limit, timeout, and dependency failures. It also calculates retry metadata for transient failures.
