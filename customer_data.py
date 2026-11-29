# =============================================================================
# PG Finder Voice AI – Customer Data Management
# Customer Data Modelling & Validation
# =============================================================================
# This module handles:
#   - Initialising a customer record from pre-call metadata
#   - Detecting missing fields before the call begins
#   - Updating fields with the correct status when the customer responds
#   - Validating collected values before treating them as usable
# =============================================================================

from datetime import date as _date

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

REQUIRED_FIELDS = [
    "customer_name",
    "phone_number",
    "preferred_city",
    "gender_preference",
    "monthly_budget_inr",
    "move_in_date",
    "stay_duration",
]

VALID_STATUSES = [
    "pending",        # Not yet asked
    "confirmed",      # Existing value accepted by customer
    "corrected",      # Existing value replaced by customer
    "collected",      # New value provided by customer
    "refused",        # Customer declined to answer
    "unclear",        # Customer's answer could not be parsed
    "not_applicable", # Field is irrelevant for this customer
]

CALL_OUTCOMES = [
    "completed",        # Full conversation finished
    "no_answer",        # Phone rang but no one answered
    "busy",             # Line was busy
    "wrong_number",     # Not the intended person
    "not_interested",   # Customer refused the call entirely
    "callback_scheduled", # Customer asked to be called back
]

# ---------------------------------------------------------------------------
# Step 3.1 / 3.4 – Initialise a full customer record
# ---------------------------------------------------------------------------

def initialize_customer(metadata: dict) -> dict:
    """
    Build the canonical customer record from raw pre-call metadata.

    Two distinct sections are created:
        metadata     – the original values as received (never overwritten)
        requirements – values that will be confirmed or collected during the call
        field_status – per-field status tracking
        call_details – outcome information filled in after the call
    """
    requirements = {
        "customer_name":      metadata.get("customer_name"),
        "phone_number":       metadata.get("phone_number"),
        "preferred_city":     metadata.get("city"),
        "gender_preference":  metadata.get("gender"),
        "monthly_budget_inr": metadata.get("budget"),
        "move_in_date":       None,
        "stay_duration":      None,
    }

    # Derive initial statuses from what was already in the metadata.
    # Fields with a non-null value start as "pending" (needs confirmation);
    # fields already missing start as "pending" too (needs collection).
    field_status = {
        field: "pending" for field in REQUIRED_FIELDS
    }

    call_details = {
        "customer_interest":  "unknown",
        "callback_requested": False,
        "callback_time":      None,
        "call_outcome":       None,
    }

    return {
        "customer_id":  metadata.get("customer_id", "UNKNOWN"),
        "metadata":     dict(metadata),          # immutable original
        "requirements": requirements,
        "field_status": field_status,
        "call_details": call_details,
    }


# ---------------------------------------------------------------------------
# Step 3.2 / 3.5 – Missing-field detection
# ---------------------------------------------------------------------------

def find_missing_fields(customer: dict) -> list:
    """
    Return a list of REQUIRED_FIELDS whose current value in requirements is
    None or an empty string.  This tells the agent what it still needs to ask.
    """
    requirements = customer["requirements"]
    missing = []
    for field in REQUIRED_FIELDS:
        value = requirements.get(field)
        if value is None or value == "":
            missing.append(field)
    return missing


# ---------------------------------------------------------------------------
# Step 3.6 – Field update with status tracking
# ---------------------------------------------------------------------------

def update_customer(customer: dict, field: str, value, status: str) -> dict:
    """
    Record the customer's response for a single field.

    Rules:
        - Only REQUIRED_FIELDS may be updated.
        - Status must be one of VALID_STATUSES.
        - If the status is 'refused' or 'unclear', the value is set to None
          (we do NOT invent an answer).
        - Otherwise the supplied value is stored and the status recorded.
    """
    if field not in REQUIRED_FIELDS:
        raise ValueError(f"Unknown customer field: '{field}'")
    if status not in VALID_STATUSES:
        raise ValueError(
            f"Invalid status: '{status}'. Must be one of {VALID_STATUSES}"
        )

    if status in ("refused", "unclear"):
        customer["requirements"][field] = None
    else:
        customer["requirements"][field] = value

    customer["field_status"][field] = status
    return customer


# ---------------------------------------------------------------------------
# Step 3.7 – Validation layer
# ---------------------------------------------------------------------------

def validate_customer(customer: dict) -> dict:
    """
    Validate the values currently stored in customer['requirements'].

    Returns:
        {
            "valid":  bool,
            "errors": list[str]
        }

    Validation rules:
        phone_number       – 10 digits (Indian mobile) or 12 digits (+91 prefix)
        monthly_budget_inr – numeric and positive
        move_in_date       – ISO-8601 format (YYYY-MM-DD) when present
    """
    errors = []
    req = customer["requirements"]

    # Phone number
    phone = req.get("phone_number")
    if phone:
        digits = "".join(ch for ch in str(phone) if ch.isdigit())
        if len(digits) not in (10, 12):
            errors.append(
                f"phone_number has {len(digits)} digits; expected 10 or 12."
            )

    # Budget
    budget = req.get("monthly_budget_inr")
    if budget is not None:
        try:
            if float(budget) <= 0:
                errors.append("monthly_budget_inr must be a positive number.")
        except (ValueError, TypeError):
            errors.append("monthly_budget_inr must be numeric.")

    # Move-in date
    move_in = req.get("move_in_date")
    if move_in:
        try:
            _date.fromisoformat(str(move_in))
        except (ValueError, TypeError):
            errors.append(
                "move_in_date must be in YYYY-MM-DD format "
                f"(received: '{move_in}')."
            )

    return {
        "valid":  len(errors) == 0,
        "errors": errors,
    }


# ---------------------------------------------------------------------------
# Step 3.8 – Test suite: three representative customers
# ---------------------------------------------------------------------------

def run_tests():
    separator = "=" * 60

    # ------------------------------------------------------------------
    # Test metadata set
    # ------------------------------------------------------------------
    test_metadata = [
        {
            "customer_id":   "TEST001",
            "customer_name": "Rahul",
            "phone_number":  "9876543210",
            "city":          "Gurgaon",
            "gender":        "Male",
            "budget":        10000,
        },
        {
            "customer_id":   "TEST002",
            "customer_name": None,
            "phone_number":  "9876543211",
            "city":          None,
            "gender":        None,
            "budget":        None,
        },
        {
            "customer_id":   "TEST003",
            "customer_name": "Priya",
            "phone_number":  "9876543212",
            "city":          "Bangalore",
            "gender":        "Female",
            "budget":        15000,
        },
    ]

    expected_missing = [
        # Customer 1 – Rahul: budget already in metadata but move-in date and
        # stay_duration are always missing pre-call.
        ["move_in_date", "stay_duration"],
        # Customer 2 – Unknown: everything absent except phone
        [
            "customer_name",
            "preferred_city",
            "gender_preference",
            "monthly_budget_inr",
            "move_in_date",
            "stay_duration",
        ],
        # Customer 3 – Priya: only temporal fields missing
        ["move_in_date", "stay_duration"],
    ]

    print(separator)
    print("PG FINDER – CUSTOMER DATA TEST RUN")
    print(separator)

    all_passed = True

    for i, metadata in enumerate(test_metadata):
        label = f"CUSTOMER {i + 1} ({metadata.get('customer_id')})"
        print(f"\n{label}")
        print("-" * len(label))

        customer = initialize_customer(metadata)
        missing   = find_missing_fields(customer)

        print(f"  Requirements : {customer['requirements']}")
        print(f"  Missing      : {missing}")

        # Verify against expected
        if set(missing) == set(expected_missing[i]):
            print("  Result       : PASS ✓")
        else:
            print(f"  Result       : FAIL ✗")
            print(f"  Expected     : {expected_missing[i]}")
            all_passed = False

    # ------------------------------------------------------------------
    # Demonstrate field update and status tracking
    # ------------------------------------------------------------------
    print(f"\n{separator}")
    print("UPDATE DEMO – Customer 1 (Rahul)")
    print(separator)

    customer1 = initialize_customer(test_metadata[0])

    # Confirm existing fields
    for field, value in [
        ("customer_name",     "Rahul"),
        ("phone_number",      "9876543210"),
        ("preferred_city",    "Gurgaon"),
        ("gender_preference", "Male"),
    ]:
        update_customer(customer1, field, value, "confirmed")

    # Collect new information
    update_customer(customer1, "monthly_budget_inr", 12000,       "collected")
    update_customer(customer1, "move_in_date",       "2026-12-15","collected")
    update_customer(customer1, "stay_duration",      "6 months",  "collected")

    print(f"  Requirements : {customer1['requirements']}")
    print(f"  Field Status : {customer1['field_status']}")

    validation = validate_customer(customer1)
    print(f"  Validation   : {'PASS ✓' if validation['valid'] else 'FAIL ✗'}")
    if not validation["valid"]:
        print(f"  Errors       : {validation['errors']}")

    # ------------------------------------------------------------------
    # Demonstrate a correction (city changed)
    # ------------------------------------------------------------------
    print(f"\n{separator}")
    print("CORRECTION DEMO – Customer 1 changes city to Bangalore")
    print(separator)

    update_customer(customer1, "preferred_city", "Bangalore", "corrected")
    print(f"  Original city (metadata)    : {customer1['metadata']['city']}")
    print(f"  Updated city (requirements) : {customer1['requirements']['preferred_city']}")
    print(f"  Field status                : {customer1['field_status']['preferred_city']}")

    # ------------------------------------------------------------------
    # Demonstrate a refusal (budget refused)
    # ------------------------------------------------------------------
    print(f"\n{separator}")
    print("REFUSAL DEMO – Customer 2 refuses to share budget")
    print(separator)

    customer2 = initialize_customer(test_metadata[1])
    update_customer(customer2, "monthly_budget_inr", None, "refused")
    print(f"  Budget value  : {customer2['requirements']['monthly_budget_inr']}")
    print(f"  Budget status : {customer2['field_status']['monthly_budget_inr']}")
    print("  Refusal is preserved – value is NOT fabricated ✓")

    # ------------------------------------------------------------------
    # Demonstrate validation catching a bad phone number
    # ------------------------------------------------------------------
    print(f"\n{separator}")
    print("VALIDATION DEMO – Bad phone number")
    print(separator)

    bad_customer = initialize_customer({
        "customer_id":   "TEST_BAD",
        "customer_name": "Test",
        "phone_number":  "12345",          # only 5 digits – invalid
        "city":          "Delhi",
        "gender":        "Female",
        "budget":        -500,             # negative – invalid
    })
    update_customer(bad_customer, "customer_name",     "Test",     "confirmed")
    update_customer(bad_customer, "phone_number",      "12345",    "confirmed")
    update_customer(bad_customer, "preferred_city",    "Delhi",    "confirmed")
    update_customer(bad_customer, "gender_preference", "Female",   "confirmed")
    update_customer(bad_customer, "monthly_budget_inr",-500,       "collected")
    update_customer(bad_customer, "move_in_date",      "not-a-date","collected")
    update_customer(bad_customer, "stay_duration",     "3 months", "collected")

    result = validate_customer(bad_customer)
    print(f"  Validation : {'PASS' if result['valid'] else 'FAIL (expected) ✓'}")
    for err in result["errors"]:
        print(f"    • {err}")

    # ------------------------------------------------------------------
    # Summary
    # ------------------------------------------------------------------
    print(f"\n{separator}")
    print(f"CUSTOMER DATA TEST SUITE: {'ALL PASSED ✓' if all_passed else 'SOME FAILED – review output above'}")
    print(separator)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    run_tests()
