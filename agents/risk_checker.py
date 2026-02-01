from typing import Any, Dict, List

from .base import AgentContext, BaseAgent


def _split_list(raw: str) -> List[str]:
    if not raw:
        return []
    return [item.strip() for item in raw.split(",") if item.strip()]


class RiskChecker(BaseAgent):
    name = "risk_checker"

    def run(self, state: Dict[str, Any], ctx: AgentContext) -> Dict[str, Any]:
        risks = state.get("risks") or []
        if not risks:
            raw_risks = ctx.ask(
                "Risks (comma-separated descriptions, blank for none)", ""
            )
            descriptions = _split_list(raw_risks)
            for description in descriptions:
                category = ctx.ask(
                    f"Risk category for '{description}' (novelty, interference, ethics, data_quality)",
                    "novelty",
                ).strip()
                severity = ctx.ask(
                    f"Risk severity for '{description}' (low, medium, high)", "medium"
                ).strip()
                risks.append(
                    {
                        "category": category,
                        "description": description,
                        "severity": severity,
                    }
                )
        state["risks"] = risks
        return state
