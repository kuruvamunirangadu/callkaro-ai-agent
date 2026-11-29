# PG Finder Voice AI

Outbound voice AI solution for **PG Finder**, built on **CallKaro AI**, to verify existing visitor enquiry metadata, collect missing accommodation requirements, handle call exceptions, and output structured post-call records.

---

## CallKaro Agent

| Property | Value |
|---|---|
| **Agent Name** | `pg finder` |
| **Agent ID** | `6b0a8b0aa6d19fe4e3c8269c` |
| **Version** | `v2 - PG Finder production qualification` (`6b0aa14b882eb0ff32066198`) |
| **Languages** | Hindi-first with English & Hinglish adaptation |
| **Dashboard Link** | https://callkaro.ai/agent/6b0a8b0aa6d19fe4e3c8269c?version=6b0aa14b882eb0ff32066198 |

---

## Capabilities & Conversation Flow

1. **Recording Consent Gate**: Confirms consent before qualification; routes refusals to callback/opt-out handling.
2. **Sequential Qualification (One Question at a Time)**:
   - Customer name (confirm or collect)
   - Contact phone number (confirm or collect)
   - Preferred city (confirm or collect)
   - Gender preference (confirm or collect)
   - Monthly budget in INR (collect if missing)
   - Expected move-in date (collect if missing)
   - Stay duration (collect if missing)
3. **Exception Handling**:
   - Busy callers → callback time capture
   - Wrong number → polite close, no retry
   - Uninterested / opt-out → graceful close, no retry
   - Complaints & human escalation → transfer to `8639019597` with unanswered callback fallback
4. **Post-Call Data Extraction**: Maps call outcomes and requirements into a canonical JSON schema without fabricating refused or missing fields.

---

## Repository Structure

| File | Description |
|---|---|
| `customer_data.py` | Customer record initialization (`metadata` vs `requirements`), per-field status tracking (`confirmed`, `corrected`, `collected`, `refused`, `unclear`), missing-field detection, and validation. |
| `integration_config.py` | Integration registry, post-call payload builder (`build_post_call_payload`), HTTP status validator, and environment-variable-driven CRM writer (`PG_FINDER_API_URL`, `PG_FINDER_API_TOKEN`). |
| `campaign_setup.py` | Outbound campaign schedule (`09:00–21:00 IST`), holiday/retry rules, and CSV lead exporter. |
| `analytics_eval.py` | Post-call extraction accuracy evaluator (`compare_extraction`) and operational KPI calculator (`compute_call_metrics`). |
| `leads.csv` | Sample lead list generated for outbound campaign testing. |
| `test_call_recording.mp3` | Live connected test call recording (`2m 32s`, `0` function errors). |

---

## Quick Verification

Run the Python modules locally (Python 3.10+):

```bash
python customer_data.py
python integration_config.py
python campaign_setup.py
python analytics_eval.py
```

### Live CRM Write (Optional)
By default, `integration_config.py` runs in safe stub mode. To enable live CRM POST requests, set:

```bash
set PG_FINDER_API_URL=https://your-crm.com/api/leads
set PG_FINDER_API_TOKEN=your_bearer_token
```

---

## Test Call Evidence

- **Recording URL:** https://callcenterthink.blob.core.windows.net/data/e3f31a3f-77c7-41a5-a535-f1dad9d2878d.mp3
- **Duration:** 2 minutes 32 seconds (`152s`)
- **Analytics:** `1` connected call, `2` functions called, `0` functions failed
