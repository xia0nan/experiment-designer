from typing import Any, Dict, List

from .base import AgentContext, BaseAgent


def _bullet_list(items: List[str]) -> str:
    if not items:
        return "- None\n"
    return "\n".join([f"- {item}" for item in items]) + "\n"


class DesignSynthesizer(BaseAgent):
    name = "design_synthesizer"

    def run(self, state: Dict[str, Any], ctx: AgentContext) -> Dict[str, Any]:
        context = state.get("context", {})
        hypothesis = state.get("hypothesis", {})
        metrics = state.get("metrics", {})
        population = state.get("population", {})
        risks = state.get("risks", [])
        power = state.get("power_plan", {})
        analysis = state.get("analysis_plan", {})

        guardrails = [item.get("name") for item in metrics.get("guardrails", []) if item.get("name")]
        risk_lines = [
            f"{risk.get('category')}: {risk.get('description')} ({risk.get('severity')})"
            for risk in risks
        ]

        plan = (
            "# Experiment Plan\n\n"
            f"## Summary\n"
            f"- Title: {state.get('title')}\n"
            f"- Decision type: {state.get('decision_type')}\n"
            f"- Product area: {context.get('product_area')}\n"
            f"- Feature surface: {context.get('feature_surface')}\n"
            f"- Motivation: {context.get('motivation')}\n\n"
            f"## Hypothesis\n"
            f"{hypothesis.get('statement')}\n\n"
            f"## Metrics\n"
            f"- Primary: {metrics.get('primary', {}).get('name')} ({metrics.get('primary', {}).get('type')})\n"
            f"- Guardrails:\n{_bullet_list(guardrails)}\n"
            f"## Population and Randomization\n"
            f"- Eligibility: {population.get('eligibility')}\n"
            f"- Unit: {population.get('randomization_unit')}\n"
            f"- Allocation: control {population.get('allocation', {}).get('control')}, "
            f"treatment {population.get('allocation', {}).get('treatment')}\n\n"
            f"## Power Plan\n"
            f"- Baseline rate: {power.get('baseline_rate')}\n"
            f"- MDE: {power.get('minimum_detectable_effect')}\n"
            f"- Required sample size: {power.get('required_sample_size')}\n"
            f"- Planned duration (days): {power.get('planned_duration_days')}\n\n"
            f"## Risks\n"
            f"{_bullet_list(risk_lines)}\n"
            f"## Analysis Plan\n"
            f"- Statistical test: {analysis.get('statistical_test')}\n"
            f"- Stopping rule: {analysis.get('stopping_rule')}\n"
            f"- Segmentation plan:\n{_bullet_list(analysis.get('segmentation_plan', []))}\n"
        )

        state.setdefault("artifacts", {})["plan_markdown"] = plan
        return state
