from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Callable, Dict, List, Optional


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def generate_experiment_id() -> str:
    stamp = datetime.now(timezone.utc).strftime("%Y_%m_%d_%H%M%S")
    return f"exp_{stamp}"


def experiment_template() -> Dict[str, Any]:
    return {
        "experiment_id": generate_experiment_id(),
        "title": "",
        "status": "draft",
        "decision_type": "",
        "owner": {"team": "", "contact": ""},
        "context": {
            "product_area": "",
            "feature_surface": "",
            "motivation": "",
            "constraints": [],
        },
        "hypothesis": {"statement": "", "mechanism": "", "directional": True},
        "metrics": {
            "primary": {"name": "", "type": "", "unit": ""},
            "guardrails": [],
        },
        "population": {
            "eligibility": "",
            "randomization_unit": "",
            "allocation": {"control": 0.5, "treatment": 0.5},
            "exclusions": [],
        },
        "design": {
            "experiment_type": "ab",
            "blinding": "none",
            "logging_requirements": [],
        },
        "power_plan": {
            "baseline_rate": None,
            "minimum_detectable_effect": None,
            "alpha": None,
            "power": None,
            "required_sample_size": None,
            "planned_duration_days": None,
        },
        "risks": [],
        "analysis_plan": {
            "statistical_test": "",
            "stopping_rule": "",
            "segmentation_plan": [],
        },
        "timestamps": {
            "created_at": _utc_now(),
            "start_date": None,
            "planned_end_date": None,
        },
    }


def set_path(data: Dict[str, Any], path: str, value: Any) -> None:
    parts = path.split(".")
    current = data
    for part in parts[:-1]:
        if part not in current or not isinstance(current[part], dict):
            current[part] = {}
        current = current[part]
    current[parts[-1]] = value


def parse_bool(raw: str, default: bool = True) -> bool:
    if raw is None:
        return default
    normalized = raw.strip().lower()
    if normalized in {"y", "yes", "true", "1"}:
        return True
    if normalized in {"n", "no", "false", "0"}:
        return False
    return default


@dataclass
class AgentContext:
    ask: Callable[[str, Optional[str]], str]
    info: Callable[[str], None]
    warn: Callable[[str], None]


class BaseAgent:
    name: str = "base"

    def run(self, state: Dict[str, Any], ctx: AgentContext) -> Dict[str, Any]:
        raise NotImplementedError
