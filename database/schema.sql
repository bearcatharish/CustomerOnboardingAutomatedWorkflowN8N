CREATE TABLE onboarding_requests (
    request_id TEXT PRIMARY KEY,
    idempotency_key TEXT UNIQUE NOT NULL,
    organization_name TEXT NOT NULL,
    organization_id TEXT NOT NULL,
    environment TEXT NOT NULL,
    region TEXT NOT NULL,
    services_json TEXT NOT NULL,
    resources_json TEXT NOT NULL,
    administrator_email TEXT NOT NULL,
    requested_by TEXT NOT NULL,
    overall_status TEXT NOT NULL,
    current_step TEXT,
    approval_status TEXT NOT NULL DEFAULT 'NOT_REQUIRED',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    completed_at TEXT
);

CREATE TABLE onboarding_steps (
    step_id TEXT PRIMARY KEY,
    request_id TEXT NOT NULL,
    step_name TEXT NOT NULL,
    step_status TEXT NOT NULL,
    attempt_number INTEGER NOT NULL DEFAULT 1,
    started_at TEXT,
    completed_at TEXT,
    error_code TEXT,
    error_message TEXT,
    external_reference TEXT,
    FOREIGN KEY (request_id) REFERENCES onboarding_requests(request_id)
);

CREATE TABLE audit_logs (
    audit_id TEXT PRIMARY KEY,
    request_id TEXT NOT NULL,
    event_type TEXT NOT NULL,
    actor TEXT,
    payload_json TEXT NOT NULL,
    created_at TEXT NOT NULL,
    FOREIGN KEY (request_id) REFERENCES onboarding_requests(request_id)
);

CREATE TABLE created_resources (
    resource_id TEXT PRIMARY KEY,
    request_id TEXT NOT NULL,
    resource_type TEXT NOT NULL,
    resource_name TEXT NOT NULL,
    status TEXT NOT NULL,
    created_at TEXT NOT NULL,
    FOREIGN KEY (request_id) REFERENCES onboarding_requests(request_id)
);
