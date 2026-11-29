# =============================================================================
# PG Finder Voice AI – Integration Configuration
# CRM, Webhook & Post-Call Payload Mapping
# =============================================================================

import json
import os
from datetime import datetime
from urllib import error as urlerror
from urllib import request as urlrequest

# ---------------------------------------------------------------------------
# Integration registry — replace placeholders before production launch
# ---------------------------------------------------------------------------

INTEGRATIONS = {

    "crm": {
        "name": "CRM Lead Writer",
        "purpose": "Write completed customer records after every call",
        "endpoint": "https://your-crm.com/api/leads",   # REPLACE
        "method": "POST",
        "auth_type": "Bearer",
        "api_key": "YOUR_CRM_API_KEY",                  # REPLACE
        "status": "pending",
        "headers": {
            "Content-Type": "application/json",
            "Authorization": "Bearer YOUR_CRM_API_KEY"
        }
    },

    "notification": {
        "name": "Email Notifier",
        "purpose": "Send call summary to PG Finder team after every call",
        "provider": "SendGrid / SMTP",
        "from_email": "noreply@pgfinder.in",            # REPLACE
        "to_email": "team@pgfinder.in",                 # REPLACE (remove temp email)
        "temp_email": "kuruvamunirangadu.2005@gmail.com",
        "status": "pending"
    },

    "call_status_webhook": {
        "name": "Call Status Webhook",
        "purpose": "Receive real-time call events from CallKaro",
        "endpoint": "https://your-backend.com/webhooks/callkaro", # REPLACE
        "events": ["call.started", "call.completed", "call.failed"],
        "auth_type": "HMAC-SHA256",
        "secret": "YOUR_WEBHOOK_SECRET",                # REPLACE
        "status": "pending"
    },

    "lead_retrieval": {
        "name": "Lead Retrieval API",
        "purpose": "Pull pre-call metadata for each customer before dialing",
        "endpoint": "https://your-backend.com/api/leads/{lead_id}", # REPLACE
        "method": "GET",
        "api_key": "YOUR_LEAD_API_KEY",                 # REPLACE
        "status": "pending"
    },

    "outbound_campaign": {
        "name": "Outbound Campaign Trigger",
        "purpose": "Initiate outbound calls from PG Finder lead list",
        "agent_id": "6b0a8b0aa6d19fe4e3c8269c",
        "version_id": "6b0aa14b882eb0ff32066198",
        "calling_window": {"start": "09:00", "end": "21:00"},
        "timezone": "Asia/Kolkata",
        "days": ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"],
        "no_answer_policy": "retry_next_working_day",
        "max_retries": 1,
        "no_retry_outcomes": ["not_interested", "wrong_number"],
        "status": "pending"
    }
}

# ---------------------------------------------------------------------------
# Post-call payload builder
# Maps CallKaro extracted variables → customer_data.py schema
# ---------------------------------------------------------------------------

def build_post_call_payload(callkaro_variables: dict, call_metadata: dict) -> dict:
    """
    Transforms CallKaro's post-call variable output into our canonical
    customer record format (defined in customer_data.py).

    callkaro_variables: dict of extracted variables from CallKaro
    call_metadata:      dict with call_id, duration, recording_url, etc.
    """
    return {
        "customer_id": callkaro_variables.get("lead_id", "UNKNOWN"),
        "timestamp":   datetime.now().isoformat(),
        "recording_url": call_metadata.get("recording_url"),
        "call_duration_seconds": call_metadata.get("duration_seconds"),

        "requirements": {
            "customer_name":      callkaro_variables.get("customer_name"),
            "phone_number":       callkaro_variables.get("phone_number"),
            "preferred_city":     callkaro_variables.get("preferred_city"),
            "gender_preference":  callkaro_variables.get("gender_preference"),
            "monthly_budget_inr": callkaro_variables.get("monthly_budget_inr"),
            "move_in_date":       callkaro_variables.get("move_in_date"),
            "stay_duration":      callkaro_variables.get("stay_duration"),
        },

        "field_status": {
            "customer_name":      callkaro_variables.get("customer_name_status",      "pending"),
            "phone_number":       callkaro_variables.get("phone_number_status",       "pending"),
            "preferred_city":     callkaro_variables.get("preferred_city_status",     "pending"),
            "gender_preference":  callkaro_variables.get("gender_preference_status",  "pending"),
            "monthly_budget_inr": callkaro_variables.get("monthly_budget_inr_status", "pending"),
            "move_in_date":       callkaro_variables.get("move_in_date_status",       "pending"),
            "stay_duration":      callkaro_variables.get("stay_duration_status",      "pending"),
        },

        "call_details": {
            "customer_interest":  callkaro_variables.get("customer_interest",  "unknown"),
            "callback_requested": callkaro_variables.get("callback_requested", False),
            "callback_time":      callkaro_variables.get("callback_time",      None),
            "call_outcome":       call_metadata.get("outcome", "unknown"),
        }
    }

# ---------------------------------------------------------------------------
# CRM write (uses PG_FINDER_API_URL / PG_FINDER_API_TOKEN when configured)
# ---------------------------------------------------------------------------

def validate_api_response(status_code: int) -> str:
    """Map HTTP status codes from the CRM API to human-readable outcomes."""
    status_map = {
        200: "Success",
        201: "Customer created",
        400: "Invalid request data",
        401: "Authentication failed",
        403: "Permission denied",
        404: "Endpoint not found",
    }
    if status_code in status_map:
        return status_map[status_code]
    if status_code >= 500:
        return "Server error"
    return f"Unexpected status: {status_code}"


def post_to_crm(payload: dict) -> dict:
    """
    Send the post-call payload to the CRM if PG_FINDER_API_URL and
    PG_FINDER_API_TOKEN environment variables are set; otherwise run in stub mode.
    """
    api_url = os.environ.get("PG_FINDER_API_URL")
    api_token = os.environ.get("PG_FINDER_API_TOKEN")

    if not api_url or not api_token:
        crm = INTEGRATIONS["crm"]
        print(f"[CRM] STUB — would POST to {crm['endpoint']}")
        print(f"[CRM] Payload: {json.dumps(payload, indent=2)}")
        return {"status": "stub", "message": "Set PG_FINDER_API_URL and PG_FINDER_API_TOKEN to enable live writes"}

    body = json.dumps(payload).encode("utf-8")
    req = urlrequest.Request(
        api_url,
        data=body,
        headers={
            "Authorization": f"Bearer {api_token}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urlrequest.urlopen(req, timeout=15) as resp:
            status_msg = validate_api_response(resp.status)
            return {"status": "ok", "http_status": resp.status, "message": status_msg}
    except urlerror.HTTPError as exc:
        return {"status": "error", "http_status": exc.code, "message": validate_api_response(exc.code)}
    except Exception as exc:
        return {"status": "error", "message": str(exc)}

# ---------------------------------------------------------------------------
# Test the payload builder with the actual recording we captured
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("=" * 60)
    print("PG FINDER – Integration Config")
    print("=" * 60)

    # Simulated CallKaro post-call variables (from our test call)
    simulated_variables = {
        "lead_id":                "TEST001",
        "customer_name":          "Rahul",
        "customer_name_status":   "confirmed",
        "phone_number":           "9876543210",
        "phone_number_status":    "confirmed",
        "preferred_city":         "Hyderabad",
        "preferred_city_status":  "collected",
        "gender_preference":      "Male",
        "gender_preference_status": "confirmed",
        "monthly_budget_inr":     8000,
        "monthly_budget_inr_status": "collected",
        "move_in_date":           "2027-01-01",
        "move_in_date_status":    "collected",
        "stay_duration":          "6 months",
        "stay_duration_status":   "collected",
        "customer_interest":      "interested",
        "callback_requested":     False,
        "callback_time":          None,
    }

    # Actual call metadata from our recording
    actual_call_metadata = {
        "call_id":          "e3f31a3f-77c7-41a5-a535-f1dad9d2878d",
        "duration_seconds": 152,
        "recording_url":    "https://callcenterthink.blob.core.windows.net/data/e3f31a3f-77c7-41a5-a535-f1dad9d2878d.mp3",
        "outcome":          "completed",
    }

    payload = build_post_call_payload(simulated_variables, actual_call_metadata)
    print("\nPost-call payload (what gets sent to CRM):")
    print(json.dumps(payload, indent=2))

    print("\nIntegration status summary:")
    for key, cfg in INTEGRATIONS.items():
        status = "✅ Active" if cfg["status"] == "active" else "⏳ Pending"
        print(f"  {status}  {cfg['name']}")

    result = post_to_crm(payload)
    print(f"\nCRM write result: {result}")
