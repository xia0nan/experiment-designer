from typing import Any, Iterable, List

REQUIRED_CONTEXT_FIELDS = [
    "decision_type",
    "context.product_area",
    "context.feature_surface",
    "context.motivation",
]

REQUIRED_HYPOTHESIS_FIELDS = [
    "hypothesis.statement",
    "hypothesis.mechanism",
    "hypothesis.directional",
]

REQUIRED_METRICS_FIELDS = [
    "metrics.primary.name",
    "metrics.primary.type",
    "metrics.primary.unit",
]

REQUIRED_POPULATION_FIELDS = [
    "population.eligibility",
    "population.randomization_unit",
    "population.allocation.control",
    "population.allocation.treatment",
]

REQUIRED_DESIGN_FIELDS = [
    "design.experiment_type",
    "design.blinding",
]

REQUIRED_POWER_FIELDS = [
    "power_plan.baseline_rate",
    "power_plan.minimum_detectable_effect",
    "power_plan.alpha",
    "power_plan.power",
    "power_plan.required_sample_size",
]

REQUIRED_ANALYSIS_FIELDS = [
    "analysis_plan.statistical_test",
    "analysis_plan.stopping_rule",
]


def _get_path(data: dict, path: str) -> Any:
    current = data
    for part in path.split("."):
        if not isinstance(current, dict):
            return None
        if part not in current:
            return None
        current = current[part]
    return current


def _is_missing(value: Any) -> bool:
    if value is None:
        return True
    if isinstance(value, str) and not value.strip():
        return True
    if isinstance(value, list) and len(value) == 0:
        return True
    return False


def find_missing_fields(data: dict, required_paths: Iterable[str]) -> List[str]:
    missing = []
    for path in required_paths:
        value = _get_path(data, path)
        if _is_missing(value):
            missing.append(path)
    return missing
