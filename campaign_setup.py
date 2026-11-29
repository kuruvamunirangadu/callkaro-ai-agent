# =============================================================================
# PG Finder Voice AI – Campaign Setup
# Outbound Campaign Configuration
# =============================================================================

CAMPAIGN_CONFIG = {
    "campaign_name":   "PG Finder Lead Qualification – Nov 2026",
    "agent_id":        "6b0a8b0aa6d19fe4e3c8269c",
    "agent_version":   "6b0aa14b882eb0ff32066198",
    "agent_version_label": "v2 – PG Finder production qualification",

    "calling_schedule": {
        "window_start": "09:00",
        "window_end":   "21:00",
        "timezone":     "Asia/Kolkata",
        "active_days":  ["Mon","Tue","Wed","Thu","Fri","Sat","Sun"],
        "holidays":     ["2026-01-26","2026-08-15","2026-10-02"],
    },

    "retry_policy": {
        "no_answer":       {"retry": True,  "max_retries": 1, "retry_after": "next_working_day"},
        "busy":            {"retry": True,  "max_retries": 1, "retry_after": "next_working_day"},
        "not_interested":  {"retry": False},
        "wrong_number":    {"retry": False},
        "completed":       {"retry": False},
        "callback":        {"retry": True,  "max_retries": 1, "retry_after": "callback_time"},
    },

    "sample_leads": [
        {
            "lead_id":       "LEAD001",
            "customer_name": "Rahul",
            "phone_number":  "9876543210",
            "city":          "Gurgaon",
            "gender":        "Male",
            "budget":        None
        },
        {
            "lead_id":       "LEAD002",
            "customer_name": None,
            "phone_number":  "9876543211",
            "city":          None,
            "gender":        None,
            "budget":        None
        },
        {
            "lead_id":       "LEAD003",
            "customer_name": "Priya",
            "phone_number":  "9876543212",
            "city":          "Bangalore",
            "gender":        "Female",
            "budget":        15000
        },
    ]
}

import json, csv
from pathlib import Path

def export_leads_csv(leads: list, path: str):
    """Export the lead list as a CSV for upload to CallKaro campaign."""
    fields = ["lead_id","customer_name","phone_number","city","gender","budget"]
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for lead in leads:
            writer.writerow({k: lead.get(k, "") for k in fields})
    print(f"Lead list exported: {path}")

if __name__ == "__main__":
    print("=" * 60)
    print("PG FINDER – Campaign Setup")
    print("=" * 60)
    print(f"\nCampaign : {CAMPAIGN_CONFIG['campaign_name']}")
    print(f"Agent ID : {CAMPAIGN_CONFIG['agent_id']}")
    print(f"Version  : {CAMPAIGN_CONFIG['agent_version_label']}")
    print(f"Window   : {CAMPAIGN_CONFIG['calling_schedule']['window_start']} – "
          f"{CAMPAIGN_CONFIG['calling_schedule']['window_end']} IST")
    print(f"Days     : All 7 days")
    print(f"Leads    : {len(CAMPAIGN_CONFIG['sample_leads'])}")

    out = r"c:\Users\kuruv\project\callkaro\leads.csv"
    export_leads_csv(CAMPAIGN_CONFIG["sample_leads"], out)

    print("\nRetry policy:")
    for outcome, policy in CAMPAIGN_CONFIG["retry_policy"].items():
        retry = "✅ Retry" if policy["retry"] else "❌ No retry"
        print(f"  {outcome:<20} {retry}")
