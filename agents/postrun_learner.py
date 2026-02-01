from typing import Any, Dict

from .base import AgentContext, BaseAgent


class PostrunLearner(BaseAgent):
    name = "postrun_learner"

    def run(self, state: Dict[str, Any], ctx: AgentContext) -> Dict[str, Any]:
        postrun = state.setdefault("postrun", {})
        if not postrun.get("outcome"):
            postrun["outcome"] = ctx.ask(
                "Post-run outcome (ship, rollback, iterate, learn_only, blank to skip)",
                "",
            ).strip()
        if not postrun.get("observed_effect"):
            postrun["observed_effect"] = ctx.ask(
                "Observed effect (optional, e.g. +2.1% conversion)", ""
            ).strip()
        if not postrun.get("notes"):
            postrun["notes"] = ctx.ask("Post-run notes (optional)", "").strip()
        return state
