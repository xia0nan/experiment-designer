import math
from typing import Any, Dict

from .base import AgentContext, BaseAgent
from skills import DEFAULT_ALPHA, DEFAULT_MDE, DEFAULT_POWER


def _z_for_alpha(alpha: float) -> float:
    if alpha <= 0.01:
        return 2.58
    if alpha <= 0.05:
        return 1.96
    if alpha <= 0.1:
        return 1.64
    return 1.96


def _z_for_power(power: float) -> float:
    if power >= 0.9:
        return 1.28
    if power >= 0.8:
        return 0.84
    if power >= 0.7:
        return 0.52
    return 0.84


class PowerEstimator(BaseAgent):
    name = "power_estimator"

    def run(self, state: Dict[str, Any], ctx: AgentContext) -> Dict[str, Any]:
        power_plan = state.setdefault("power_plan", {})
        metrics = state.get("metrics", {})
        metric_type = metrics.get("primary", {}).get("type", "binary")

        if power_plan.get("baseline_rate") is None:
            raw = ctx.ask(
                "Baseline rate (e.g. 0.42 for 42%)", "0.4"
            ).strip()
            try:
                power_plan["baseline_rate"] = float(raw)
            except ValueError:
                power_plan["baseline_rate"] = None

        if power_plan.get("minimum_detectable_effect") is None:
            raw = ctx.ask(
                "Minimum detectable effect (absolute, e.g. 0.02)", str(DEFAULT_MDE)
            ).strip()
            try:
                power_plan["minimum_detectable_effect"] = float(raw)
            except ValueError:
                power_plan["minimum_detectable_effect"] = None

        if power_plan.get("alpha") is None:
            raw = ctx.ask("Alpha (e.g. 0.05)", str(DEFAULT_ALPHA)).strip()
            try:
                power_plan["alpha"] = float(raw)
            except ValueError:
                power_plan["alpha"] = DEFAULT_ALPHA

        if power_plan.get("power") is None:
            raw = ctx.ask("Power (e.g. 0.8)", str(DEFAULT_POWER)).strip()
            try:
                power_plan["power"] = float(raw)
            except ValueError:
                power_plan["power"] = DEFAULT_POWER

        if metric_type == "binary":
            baseline = power_plan.get("baseline_rate")
            mde = power_plan.get("minimum_detectable_effect")
            if baseline is not None and mde:
                z_alpha = _z_for_alpha(power_plan["alpha"])
                z_beta = _z_for_power(power_plan["power"])
                n_per_group = (
                    2 * (z_alpha + z_beta) ** 2 * baseline * (1 - baseline) / (mde ** 2)
                )
                power_plan["required_sample_size"] = int(math.ceil(n_per_group * 2))
            else:
                ctx.warn("Missing baseline or MDE; required sample size not computed.")
        else:
            if power_plan.get("required_sample_size") is None:
                raw = ctx.ask(
                    "Required sample size (enter estimate for non-binary metrics)", ""
                ).strip()
                try:
                    power_plan["required_sample_size"] = int(raw)
                except ValueError:
                    power_plan["required_sample_size"] = None

        if power_plan.get("planned_duration_days") is None:
            raw = ctx.ask(
                "Estimated duration in days (blank to skip)", ""
            ).strip()
            if raw:
                try:
                    power_plan["planned_duration_days"] = int(raw)
                except ValueError:
                    power_plan["planned_duration_days"] = None

        return state
