
"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules."""

    # FIN-001: Check meal limit
    grade = str(claim.get("grade", "")).strip()
    amount = float(claim["amount"])

    meal_limits = rules.get("meal_limit", {})
    limit = meal_limits.get(grade)

    meal_passed = limit is not None and amount <= limit

    meal_check = {
        "rule_id": "FIN-001",
        "name": "Meal limit",
        "checked": (
            f"₹{amount:.2f} <= ₹{limit:.2f} (Grade {grade})"
            if limit is not None
            else f"No meal limit available for grade {grade or 'unknown'}"
        ),
        "passed": meal_passed,
    }

    # FIN-003: Check submission deadline
    expense_date = date.fromisoformat(claim["expense_date"])
    age_days = (today - expense_date).days
    max_age_days = int(rules.get("max_age_days", 30))

    deadline_passed = 0 <= age_days <= max_age_days

    deadline_check = {
        "rule_id": "FIN-003",
        "name": "Submission deadline",
        "checked": f"{age_days} days old <= {max_age_days} days allowed",
        "passed": deadline_passed,
    }

    # FIN-008: Check duplicate claim
    def normalize_vendor(vendor: str) -> str:
        return " ".join(vendor.casefold().split())

    earlier_pairs = {
        (normalize_vendor(item["vendor"]), item["expense_date"])
        for item in earlier_claims
    }

    current_pair = (
        normalize_vendor(claim["vendor"]),
        claim["expense_date"],
    )

    duplicate = current_pair in earlier_pairs
    duplicate_passed = not duplicate

    duplicate_check = {
        "rule_id": "FIN-008",
        "name": "Duplicate claim",
        "checked": (
            f"{claim['vendor']} on {claim['expense_date']} "
            "compared with earlier claims"
        ),
        "passed": duplicate_passed,
    }

    checks = [meal_check, deadline_check, duplicate_check]

    # Final decision
       # Final decision
    if duplicate:
        decision = "refused"
        decided_by = "FIN-008"
    elif not deadline_passed:
        decision = "refused"
        decided_by = "FIN-003"
    elif meal_passed:
        decision = "approved"
        decided_by = "AUTO-001"
    else:
        decision = "manager_review"
        decided_by = ""

    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": checks,
    }
