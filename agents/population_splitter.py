from typing import Any, Dict, List

from .base import AgentContext, BaseAgent
from skills import validate_allocation


def _split_list(raw: str) -> List[str]:
    if not raw:
        return []
    return [item.strip() for item in raw.split(",") if item.strip()]


class PopulationSplitter(BaseAgent):
    name = "population_splitter"

    def run(self, state: Dict[str, Any], ctx: AgentContext) -> Dict[str, Any]:
        population = state.setdefault("population", {})
        if not population.get("eligibility"):
            population["eligibility"] = ctx.ask("Eligibility criteria", None).strip()
        if not population.get("randomization_unit"):
            population["randomization_unit"] = ctx.ask(
                "Randomization unit (user, session, account)", "user"
            ).strip()

        allocation = population.setdefault("allocation", {})
        if "control" not in allocation or "treatment" not in allocation:
            control = ctx.ask("Control allocation (0-1)", "0.5").strip()
            treatment = ctx.ask("Treatment allocation (0-1)", "0.5").strip()
            try:
                allocation["control"] = float(control)
                allocation["treatment"] = float(treatment)
            except ValueError:
                ctx.warn("Allocation values must be numeric; defaulting to 0.5/0.5.")
                allocation["control"] = 0.5
                allocation["treatment"] = 0.5

        errors = validate_allocation(allocation)
        if errors:
            ctx.warn(" ".join(errors))

        if not population.get("exclusions"):
            raw_exclusions = ctx.ask(
                "Exclusions (comma-separated, leave blank if none)", ""
            )
            population["exclusions"] = _split_list(raw_exclusions)

        return state
