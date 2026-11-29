# =============================================================================
# PG Finder Voice AI – Analytics & Extraction Evaluation
# Extraction Accuracy & Call Performance Metrics
# =============================================================================


def compare_extraction(expected: dict, actual: dict) -> dict:
    """Compare expected customer fields against post-call extracted output."""
    results = {}
    for field, expected_value in expected.items():
        actual_value = actual.get(field)
        results[field] = {
            "expected": expected_value,
            "actual": actual_value,
            "passed": expected_value == actual_value,
        }
    passed = sum(1 for r in results.values() if r["passed"])
    total = len(results)
    return {
        "results": results,
        "passed": passed,
        "total": total,
        "accuracy_pct": round(passed / total * 100, 2) if total else 0.0,
    }


def compute_call_metrics(calls: list) -> dict:
    """Compute core operational KPIs across a batch of call records."""
    total = len(calls)
    if total == 0:
        return {
            "total_calls": 0,
            "answer_rate_pct": 0.0,
            "completion_rate_pct": 0.0,
            "field_completeness_pct": 0.0,
            "callback_rate_pct": 0.0,
            "wrong_number_rate_pct": 0.0,
            "avg_duration_sec": 0.0,
        }

    answered = sum(1 for c in calls if c.get("answered"))
    completed = sum(1 for c in calls if c.get("completed"))
    callbacks = sum(1 for c in calls if c.get("callback_requested"))
    wrong_numbers = sum(1 for c in calls if c.get("wrong_number"))
    possible_fields = sum(c.get("fields_required", 0) for c in calls)
    collected_fields = sum(c.get("fields_collected", 0) for c in calls)
    total_duration = sum(c.get("duration_sec", 0) for c in calls if c.get("answered"))

    return {
        "total_calls": total,
        "answered_calls": answered,
        "completed_calls": completed,
        "answer_rate_pct": round(answered / total * 100, 2),
        "completion_rate_pct": round(completed / answered * 100, 2) if answered else 0.0,
        "field_completeness_pct": round(collected_fields / possible_fields * 100, 2) if possible_fields else 0.0,
        "callback_rate_pct": round(callbacks / answered * 100, 2) if answered else 0.0,
        "wrong_number_rate_pct": round(wrong_numbers / answered * 100, 2) if answered else 0.0,
        "avg_duration_sec": round(total_duration / answered, 2) if answered else 0.0,
    }


if __name__ == "__main__":
    print("=" * 60)
    print("PG FINDER – Analytics & Extraction Check")
    print("=" * 60)

    expected_sample = {
        "customer_name": "Rahul",
        "preferred_city": "Gurgaon",
        "monthly_budget_inr": 12000,
        "stay_duration": "6 months",
    }
    actual_sample = {
        "customer_name": "Rahul",
        "preferred_city": "Gurgaon",
        "monthly_budget_inr": 12000,
        "stay_duration": "6 months",
    }
    eval_res = compare_extraction(expected_sample, actual_sample)
    print(f"\nExtraction Accuracy : {eval_res['accuracy_pct']}% ({eval_res['passed']}/{eval_res['total']})")

    # Illustrative batch including our actual 152s connected test call
    sample_calls = [
        {
            "answered": True,
            "completed": True,
            "fields_collected": 7,
            "fields_required": 7,
            "callback_requested": False,
            "wrong_number": False,
            "duration_sec": 152,
        }
    ]
    kpis = compute_call_metrics(sample_calls)
    print("\nLive Test Call KPIs:")
    for k, v in kpis.items():
        print(f"  {k:<24}: {v}")
