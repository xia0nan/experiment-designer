from typing import Any, Dict, List

from .base import AgentContext, BaseAgent
from skills import (
    METRIC_TYPES,
    enforce_guardrail_limit,
    is_valid_metric_type,
    normalize_guardrails,
    normalize_metric_type,
)


class MetricDesigner(BaseAgent):
    name = "metric_designer"

    def run(self, state: Dict[str, Any], ctx: AgentContext) -> Dict[str, Any]:
        metrics = state.setdefault("metrics", {})
        primary = metrics.setdefault("primary", {})

        if not primary.get("name"):
            primary["name"] = ctx.ask("Primary metric name", None).strip()
        if not primary.get("type"):
            metric_type = ctx.ask(
                f"Primary metric type {METRIC_TYPES}", "binary"
            ).strip()
            metric_type = normalize_metric_type(metric_type)
            if not is_valid_metric_type(metric_type):
                ctx.warn(f"Unknown metric type '{metric_type}', defaulting to binary.")
                metric_type = "binary"
            primary["type"] = metric_type
        if not primary.get("unit"):
            primary["unit"] = ctx.ask("Primary metric unit", "rate").strip()

        guardrails = metrics.get("guardrails")
        if not guardrails:
            raw_guardrails = ctx.ask(
                "Guardrail metrics (comma-separated, max 3, blank for none)", ""
            )
            guardrail_names = enforce_guardrail_limit(normalize_guardrails(raw_guardrails))
            guardrails_list: List[Dict[str, Any]] = []
            for name in guardrail_names:
                metric_type = ctx.ask(
                    f"Guardrail '{name}' type {METRIC_TYPES} (blank to skip)", ""
                ).strip()
                metric_type = normalize_metric_type(metric_type)
                if metric_type and not is_valid_metric_type(metric_type):
                    ctx.warn(f"Unknown metric type '{metric_type}', leaving blank.")
                    metric_type = ""
                guardrails_list.append({"name": name, "type": metric_type})
            metrics["guardrails"] = guardrails_list

        return state
