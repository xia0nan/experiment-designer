from typing import Dict, Any, List

from .base import AgentContext, BaseAgent


def _split_list(raw: str) -> List[str]:
    if not raw:
        return []
    return [item.strip() for item in raw.split(",") if item.strip()]


class ContextCollector(BaseAgent):
    name = "context_collector"

    def run(self, state: Dict[str, Any], ctx: AgentContext) -> Dict[str, Any]:
        if not state.get("title"):
            state["title"] = ctx.ask("Experiment title", None).strip()

        if not state.get("decision_type"):
            decision = ctx.ask(
                "Decision type (ship_or_kill, iterate, learn_only)", "ship_or_kill"
            ).strip()
            state["decision_type"] = decision

        owner = state.setdefault("owner", {"team": "", "contact": ""})
        if not owner.get("team"):
            owner["team"] = ctx.ask("Owning team", None).strip()
        if not owner.get("contact"):
            owner["contact"] = ctx.ask("Owner contact (email or handle)", None).strip()

        context = state.setdefault("context", {})
        if not context.get("product_area"):
            context["product_area"] = ctx.ask("Product area", None).strip()
        if not context.get("feature_surface"):
            context["feature_surface"] = ctx.ask("Feature surface", None).strip()
        if not context.get("motivation"):
            context["motivation"] = ctx.ask("Motivation / business goal", None).strip()
        if not context.get("constraints"):
            raw_constraints = ctx.ask(
                "Constraints (comma-separated, leave blank if none)", ""
            )
            context["constraints"] = _split_list(raw_constraints)

        return state
