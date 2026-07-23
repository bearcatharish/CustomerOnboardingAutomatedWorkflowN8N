-- Optional sample record for local exploration.
-- The FastAPI service creates the schema automatically.
INSERT OR IGNORE INTO onboarding_requests (
    request_id,
    idempotency_key,
    organization_name,
    organization_id,
    environment,
    region,
    services_json,
    resources_json,
    administrator_email,
    requested_by,
    overall_status,
    current_step,
    approval_status,
    created_at,
    updated_at
) VALUES (
    'ONB-DEMO0001',
    'sample-idempotency-key',
    'Example Organization',
    'example-organization',
    'sandbox',
    'us-central',
    '["Service A", "Service B"]',
    '["Starter Configuration"]',
    'admin@example.com',
    'operator@example.com',
    'RECEIVED',
    'request-created',
    'NOT_REQUIRED',
    '2026-07-23T12:00:00+00:00',
    '2026-07-23T12:00:00+00:00'
);
