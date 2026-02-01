from typing import Dict, List


def normalize_guardrails(raw: str) -> List[str]:
    if not raw:
        return []
    parts = [item.strip() for item in raw.split(",")]
    return [item for item in parts if item]


def validate_allocation(allocation: Dict[str, float]) -> List[str]:
    errors = []
    control = allocation.get("control")
    treatment = allocation.get("treatment")
    if control is None or treatment is None:
        errors.append("Allocation must include control and treatment.")
        return errors
    try:
        total = float(control) + float(treatment)
    except (TypeError, ValueError):
        errors.append("Allocation must be numeric values.")
        return errors
    if abs(total - 1.0) > 0.001:
        errors.append("Allocation must sum to 1.0.")
    return errors


def enforce_guardrail_limit(guardrails: List[str], limit: int = 3) -> List[str]:
    return guardrails[:limit]
