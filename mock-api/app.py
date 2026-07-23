from __future__ import annotations

import hashlib
import json
import os
import re
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, EmailStr, Field, field_validator


DATABASE_PATH = os.getenv("DATABASE_PATH", "/data/onboardflow.db")
ALLOWED_ENVIRONMENTS = {"sandbox", "test", "production"}
ALLOWED_REGIONS = {"us-central", "us-east", "eu-west", "ap-south"}
ALLOWED_SERVICES = {"Service A", "Service B", "Service C", "Service D"}

app = FastAPI(
    title="OnboardFlow Mock API",
    version="1.0.0",
    description="Generic service endpoints for the OnboardFlow n8n demo.",
)


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def make_id(prefix: str) -> str:
    return f"{prefix}-{uuid.uuid4().hex[:10]}"


@contextmanager
def db():
    path = Path(DATABASE_PATH)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db() -> None:
    with db() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS onboarding_requests (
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

            CREATE TABLE IF NOT EXISTS onboarding_steps (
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

            CREATE TABLE IF NOT EXISTS audit_logs (
                audit_id TEXT PRIMARY KEY,
                request_id TEXT NOT NULL,
                event_type TEXT NOT NULL,
                actor TEXT,
                payload_json TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (request_id) REFERENCES onboarding_requests(request_id)
            );

            CREATE TABLE IF NOT EXISTS created_resources (
                resource_id TEXT PRIMARY KEY,
                request_id TEXT NOT NULL,
                resource_type TEXT NOT NULL,
                resource_name TEXT NOT NULL,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (request_id) REFERENCES onboarding_requests(request_id)
            );
            """
        )


@app.on_event("startup")
def startup() -> None:
    init_db()


class OnboardingRequest(BaseModel):
    organizationName: str = Field(min_length=2, max_length=120)
    organizationId: str = Field(min_length=3, max_length=50)
    environment: str
    region: str
    services: list[str] = Field(default_factory=list, max_length=10)
    resources: list[str] = Field(default_factory=list, max_length=10)
    administratorEmail: EmailStr
    requestedBy: EmailStr
    approvalRequired: bool = False

    @field_validator("organizationId")
    @classmethod
    def validate_organization_id(cls, value: str) -> str:
        if not re.fullmatch(r"[a-z0-9-]+", value):
            raise ValueError("organizationId must use lowercase letters, numbers, and hyphens")
        return value

    @field_validator("environment")
    @classmethod
    def validate_environment(cls, value: str) -> str:
        if value not in ALLOWED_ENVIRONMENTS:
            raise ValueError(f"environment must be one of {sorted(ALLOWED_ENVIRONMENTS)}")
        return value

    @field_validator("region")
    @classmethod
    def validate_region(cls, value: str) -> str:
        if value not in ALLOWED_REGIONS:
            raise ValueError(f"region must be one of {sorted(ALLOWED_REGIONS)}")
        return value

    @field_validator("services")
    @classmethod
    def validate_services(cls, value: list[str]) -> list[str]:
        invalid = [item for item in value if item not in ALLOWED_SERVICES]
        if invalid:
            raise ValueError(f"unsupported services: {invalid}")
        return value


class StepUpdate(BaseModel):
    stepName: str
    status: str
    attemptNumber: int = 1
    errorCode: str | None = None
    errorMessage: str | None = None
    externalReference: str | None = None


class ApprovalUpdate(BaseModel):
    decision: str
    actor: EmailStr
    reason: str | None = None


def request_row_to_dict(row: sqlite3.Row) -> dict[str, Any]:
    return {
        "requestId": row["request_id"],
        "organizationName": row["organization_name"],
        "organizationId": row["organization_id"],
        "environment": row["environment"],
        "region": row["region"],
        "services": json.loads(row["services_json"]),
        "resources": json.loads(row["resources_json"]),
        "administratorEmail": row["administrator_email"],
        "requestedBy": row["requested_by"],
        "overallStatus": row["overall_status"],
        "currentStep": row["current_step"],
        "approvalStatus": row["approval_status"],
        "createdAt": row["created_at"],
        "updatedAt": row["updated_at"],
        "completedAt": row["completed_at"],
    }


def add_audit(
    conn: sqlite3.Connection,
    request_id: str,
    event_type: str,
    actor: str | None,
    payload: dict[str, Any],
) -> None:
    conn.execute(
        """
        INSERT INTO audit_logs (
            audit_id, request_id, event_type, actor, payload_json, created_at
        ) VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            make_id("AUD"),
            request_id,
            event_type,
            actor,
            json.dumps(payload),
            utc_now(),
        ),
    )


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "onboardflow-mock-api"}


@app.post("/api/requests")
def create_request(payload: OnboardingRequest) -> dict[str, Any]:
    source = (
        f"{payload.organizationId}:{payload.environment}:"
        f"{payload.region}:{','.join(sorted(payload.services))}"
    )
    idempotency_key = hashlib.sha256(source.encode("utf-8")).hexdigest()
    now = utc_now()

    with db() as conn:
        existing = conn.execute(
            "SELECT * FROM onboarding_requests WHERE idempotency_key = ?",
            (idempotency_key,),
        ).fetchone()
        if existing:
            response = request_row_to_dict(existing)
            response["duplicate"] = True
            return response

        request_id = make_id("ONB")
        approval_status = "PENDING" if payload.approvalRequired else "NOT_REQUIRED"
        overall_status = "PENDING_APPROVAL" if payload.approvalRequired else "RECEIVED"

        conn.execute(
            """
            INSERT INTO onboarding_requests (
                request_id, idempotency_key, organization_name, organization_id,
                environment, region, services_json, resources_json,
                administrator_email, requested_by, overall_status, current_step,
                approval_status, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                request_id,
                idempotency_key,
                payload.organizationName,
                payload.organizationId,
                payload.environment,
                payload.region,
                json.dumps(payload.services),
                json.dumps(payload.resources),
                str(payload.administratorEmail),
                str(payload.requestedBy),
                overall_status,
                "request-created",
                approval_status,
                now,
                now,
            ),
        )
        add_audit(
            conn,
            request_id,
            "REQUEST_CREATED",
            str(payload.requestedBy),
            payload.model_dump(mode="json"),
        )

        created = conn.execute(
            "SELECT * FROM onboarding_requests WHERE request_id = ?",
            (request_id,),
        ).fetchone()
        response = request_row_to_dict(created)
        response["duplicate"] = False
        return response


@app.get("/api/requests/{request_id}")
def get_request(request_id: str) -> dict[str, Any]:
    with db() as conn:
        row = conn.execute(
            "SELECT * FROM onboarding_requests WHERE request_id = ?",
            (request_id,),
        ).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="request not found")

        steps = conn.execute(
            """
            SELECT step_name, step_status, attempt_number, started_at, completed_at,
                   error_code, error_message, external_reference
            FROM onboarding_steps
            WHERE request_id = ?
            ORDER BY started_at
            """,
            (request_id,),
        ).fetchall()

        resources = conn.execute(
            """
            SELECT resource_id, resource_type, resource_name, status, created_at
            FROM created_resources
            WHERE request_id = ?
            ORDER BY created_at
            """,
            (request_id,),
        ).fetchall()

        result = request_row_to_dict(row)
        result["steps"] = [dict(item) for item in steps]
        result["createdResources"] = [dict(item) for item in resources]
        return result


@app.post("/api/requests/{request_id}/approval")
def update_approval(request_id: str, payload: ApprovalUpdate) -> dict[str, Any]:
    decision = payload.decision.upper()
    if decision not in {"APPROVED", "REJECTED"}:
        raise HTTPException(status_code=400, detail="decision must be APPROVED or REJECTED")

    with db() as conn:
        row = conn.execute(
            "SELECT request_id FROM onboarding_requests WHERE request_id = ?",
            (request_id,),
        ).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="request not found")

        overall = "APPROVED" if decision == "APPROVED" else "REJECTED"
        conn.execute(
            """
            UPDATE onboarding_requests
            SET approval_status = ?, overall_status = ?, current_step = ?,
                updated_at = ?
            WHERE request_id = ?
            """,
            (decision, overall, "approval", utc_now(), request_id),
        )
        add_audit(
            conn,
            request_id,
            f"REQUEST_{decision}",
            str(payload.actor),
            payload.model_dump(mode="json"),
        )
        return {"requestId": request_id, "approvalStatus": decision, "overallStatus": overall}


@app.post("/api/requests/{request_id}/steps")
def update_step(request_id: str, payload: StepUpdate) -> dict[str, Any]:
    now = utc_now()
    with db() as conn:
        request_row = conn.execute(
            "SELECT request_id FROM onboarding_requests WHERE request_id = ?",
            (request_id,),
        ).fetchone()
        if not request_row:
            raise HTTPException(status_code=404, detail="request not found")

        conn.execute(
            """
            INSERT INTO onboarding_steps (
                step_id, request_id, step_name, step_status, attempt_number,
                started_at, completed_at, error_code, error_message, external_reference
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                make_id("STEP"),
                request_id,
                payload.stepName,
                payload.status,
                payload.attemptNumber,
                now,
                now if payload.status in {"COMPLETED", "FAILED"} else None,
                payload.errorCode,
                payload.errorMessage,
                payload.externalReference,
            ),
        )

        overall_status = "FAILED" if payload.status == "FAILED" else "IN_PROGRESS"
        completed_at = None
        if payload.stepName == "complete-onboarding" and payload.status == "COMPLETED":
            overall_status = "COMPLETED"
            completed_at = now

        conn.execute(
            """
            UPDATE onboarding_requests
            SET overall_status = ?, current_step = ?, updated_at = ?,
                completed_at = COALESCE(?, completed_at)
            WHERE request_id = ?
            """,
            (overall_status, payload.stepName, now, completed_at, request_id),
        )
        add_audit(
            conn,
            request_id,
            "STEP_UPDATED",
            None,
            payload.model_dump(mode="json"),
        )
        return {
            "requestId": request_id,
            "stepName": payload.stepName,
            "status": payload.status,
            "overallStatus": overall_status,
        }


def create_generic_resource(
    request_id: str,
    resource_type: str,
    resource_name: str,
) -> dict[str, Any]:
    with db() as conn:
        request_row = conn.execute(
            "SELECT request_id FROM onboarding_requests WHERE request_id = ?",
            (request_id,),
        ).fetchone()
        if not request_row:
            raise HTTPException(status_code=404, detail="request not found")

        resource_id = make_id(resource_type.upper()[:4])
        now = utc_now()
        conn.execute(
            """
            INSERT INTO created_resources (
                resource_id, request_id, resource_type, resource_name, status, created_at
            ) VALUES (?, ?, ?, ?, ?, ?)
            """,
            (resource_id, request_id, resource_type, resource_name, "ACTIVE", now),
        )
        add_audit(
            conn,
            request_id,
            "RESOURCE_CREATED",
            None,
            {
                "resourceId": resource_id,
                "resourceType": resource_type,
                "resourceName": resource_name,
            },
        )
        return {
            "requestId": request_id,
            "resourceId": resource_id,
            "resourceType": resource_type,
            "resourceName": resource_name,
            "status": "ACTIVE",
            "createdAt": now,
        }


@app.post("/api/requests/{request_id}/workspace")
def create_workspace(request_id: str) -> dict[str, Any]:
    return create_generic_resource(request_id, "workspace", "Customer Workspace")


@app.post("/api/requests/{request_id}/services/{service_name}")
def activate_service(request_id: str, service_name: str) -> dict[str, Any]:
    if service_name not in ALLOWED_SERVICES:
        raise HTTPException(status_code=400, detail="unsupported service")
    return create_generic_resource(request_id, "service", service_name)


@app.post("/api/requests/{request_id}/resources")
def configure_resource(
    request_id: str,
    name: str = Query(min_length=1, max_length=100),
) -> dict[str, Any]:
    return create_generic_resource(request_id, "configuration", name)


@app.post("/api/requests/{request_id}/users")
def create_initial_user(
    request_id: str,
    email: EmailStr = Query(),
) -> dict[str, Any]:
    return create_generic_resource(request_id, "user", str(email))
