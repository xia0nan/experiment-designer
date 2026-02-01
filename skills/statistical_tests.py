from typing import Dict


METRIC_TEST_MAP: Dict[str, str] = {
    "binary": "two_proportion_z_test",
    "count": "poisson_rate_test",
    "ratio": "t_test_ratio",
    "continuous": "t_test",
    "time_to_event": "log_rank_test",
}


def suggest_test(metric_type: str) -> str:
    return METRIC_TEST_MAP.get(metric_type, "t_test")
