from typing import Dict, Any

from .base import AgentContext, BaseAgent, parse_bool


class HypothesisBuilder(BaseAgent):
    name = "hypothesis_builder"

    def run(self, state: Dict[str, Any], ctx: AgentContext) -> Dict[str, Any]:
        hypothesis = state.setdefault("hypothesis", {})
        if not hypothesis.get("statement"):
            statement = ctx.ask(
                "Hypothesis statement (If <change>, then <outcome>, because <mechanism>)",
                None,
            ).strip()
            hypothesis["statement"] = statement
        if not hypothesis.get("mechanism"):
            hypothesis["mechanism"] = ctx.ask("Causal mechanism", None).strip()
        if "directional" not in hypothesis:
            directional_raw = ctx.ask("Is the hypothesis directional? (yes/no)", "yes")
            hypothesis["directional"] = parse_bool(directional_raw, True)
        return state
