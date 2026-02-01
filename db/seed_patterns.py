from typing import Iterable, Dict

from .models import ExperimentStore


def default_metric_history() -> Iterable[Dict]:
    return [
        {
            "metric_name": "checkout_completion_rate",
            "population": "logged_in_users",
            "randomization_unit": "user",
            "time_window": {"start": "2025-10-01", "end": "2025-12-31"},
            "distribution": {
                "mean": 0.418,
                "variance": 0.0021,
                "p50": 0.41,
                "p90": 0.47,
            },
            "sample_size": 230000,
            "data_source": "historical_experiments",
            "notes": "Seeded example for MVP.",
        }
    ]


def seed_metric_history(store: ExperimentStore) -> None:
    store.add_metric_history(default_metric_history())
