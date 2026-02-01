from typing import List

METRIC_TYPES: List[str] = [
    "binary",
    "continuous",
    "count",
    "ratio",
    "time_to_event",
]


def is_valid_metric_type(metric_type: str) -> bool:
    return metric_type in METRIC_TYPES


def normalize_metric_type(metric_type: str) -> str:
    if not metric_type:
        return metric_type
    metric_type = metric_type.strip().lower().replace(" ", "_")
    return metric_type
