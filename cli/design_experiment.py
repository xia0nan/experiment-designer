import argparse
import sys
from pathlib import Path
from typing import Any, Dict, Optional

import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(REPO_ROOT))

from agents import (
    AgentContext,
    ContextCollector,
    HypothesisBuilder,
    MetricDesigner,
    PopulationSplitter,
    RiskChecker,
    PowerEstimator,
    DesignSynthesizer,
    experiment_template,
)
from db import create_store, seed_metric_history
from schemas import (
    REQUIRED_ANALYSIS_FIELDS,
    REQUIRED_CONTEXT_FIELDS,
    REQUIRED_DESIGN_FIELDS,
    REQUIRED_HYPOTHESIS_FIELDS,
    REQUIRED_METRICS_FIELDS,
    REQUIRED_POPULATION_FIELDS,
    REQUIRED_POWER_FIELDS,
    find_missing_fields,
)
from skills import normalize_guardrails, suggest_test


def _ask(prompt: str, default: Optional[str]) -> str:
    if default is not None and default != "":
        raw = input(f"{prompt} [{default}]: ").strip()
        return raw if raw else str(default)
    return input(f"{prompt}: ").strip()


def _info(message: str) -> None:
    print(message)


def _warn(message: str) -> None:
    print(f"WARNING: {message}", file=sys.stderr)


def load_yaml(path: Path) -> Dict[str, Any]:
    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle)
    return data or {}


def save_yaml(path: Path, data: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        yaml.safe_dump(data, handle, sort_keys=False, allow_unicode=False)


def ensure_design(state: Dict[str, Any], ctx: AgentContext) -> None:
    design = state.setdefault("design", {})
    if not design.get("experiment_type"):
        design["experiment_type"] = ctx.ask("Experiment type (ab, multivariate, holdout)", "ab")
    if not design.get("blinding"):
        design["blinding"] = ctx.ask("Blinding (none, partial)", "none")
    if not design.get("logging_requirements"):
        raw = ctx.ask("Logging requirements (comma-separated, blank if none)", "")
        design["logging_requirements"] = normalize_guardrails(raw)


def ensure_analysis(state: Dict[str, Any], ctx: AgentContext) -> None:
    analysis = state.setdefault("analysis_plan", {})
    metrics = state.get("metrics", {})
    metric_type = metrics.get("primary", {}).get("type", "binary")
    if not analysis.get("statistical_test"):
        suggested = suggest_test(metric_type)
        analysis["statistical_test"] = ctx.ask("Statistical test", suggested)
    if not analysis.get("stopping_rule"):
        analysis["stopping_rule"] = ctx.ask(
            "Stopping rule (e.g. duration complete or power met)",
            "duration_complete_or_power_met",
        )
    if not analysis.get("segmentation_plan"):
        raw = ctx.ask("Segmentation plan (comma-separated, blank if none)", "")
        analysis["segmentation_plan"] = normalize_guardrails(raw)


def warn_on_missing(state: Dict[str, Any]) -> None:
    required_sets = [
        REQUIRED_CONTEXT_FIELDS,
        REQUIRED_HYPOTHESIS_FIELDS,
        REQUIRED_METRICS_FIELDS,
        REQUIRED_POPULATION_FIELDS,
        REQUIRED_DESIGN_FIELDS,
        REQUIRED_POWER_FIELDS,
        REQUIRED_ANALYSIS_FIELDS,
    ]
    for required in required_sets:
        missing = find_missing_fields(state, required)
        if missing:
            _warn(f"Missing required fields: {', '.join(missing)}")


def run_agents(state: Dict[str, Any], ctx: AgentContext, store) -> Dict[str, Any]:
    agents = [
        ContextCollector(),
        HypothesisBuilder(),
        MetricDesigner(),
        PopulationSplitter(),
        RiskChecker(),
        PowerEstimator(),
    ]
    for agent in agents:
        _info(f"\n--- Running {agent.name} ---")
        state = agent.run(state, ctx)
        store.save_experiment(state)
        store.record_agent_event(state["experiment_id"], agent.name, {"snapshot": state})
    ensure_design(state, ctx)
    ensure_analysis(state, ctx)
    store.save_experiment(state)
    store.record_agent_event(
        state["experiment_id"], "design_analysis", {"snapshot": state}
    )
    warn_on_missing(state)
    return state


def render_plan(state: Dict[str, Any], ctx: AgentContext, store) -> Dict[str, Any]:
    synthesizer = DesignSynthesizer()
    state = synthesizer.run(state, ctx)
    store.save_experiment(state)
    store.record_agent_event(state["experiment_id"], synthesizer.name, {"snapshot": state})
    return state


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Design an experiment end-to-end.")
    parser.add_argument("--resume", type=str, help="Path to an existing experiment YAML")
    parser.add_argument(
        "--output-dir",
        type=str,
        default=str(REPO_ROOT / "data" / "experiments"),
        help="Directory to store experiment YAML files",
    )
    parser.add_argument(
        "--plan-path",
        type=str,
        default=str(REPO_ROOT / "docs" / "experiment_plan.md"),
        help="Path for the generated experiment plan",
    )
    parser.add_argument(
        "--seed-metrics",
        action="store_true",
        help="Seed the database with example metric history",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    ctx = AgentContext(ask=_ask, info=_info, warn=_warn)

    store = create_store()
    if args.seed_metrics:
        seed_metric_history(store)

    if args.resume:
        experiment_path = Path(args.resume)
        state = load_yaml(experiment_path)
        if not state:
            _warn("Resume path was empty, starting new experiment.")
            state = experiment_template()
    else:
        state = experiment_template()
        output_dir = Path(args.output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        experiment_path = output_dir / f"{state['experiment_id']}.yaml"

    _info(f"Experiment ID: {state['experiment_id']}")
    state = run_agents(state, ctx, store)
    save_yaml(experiment_path, state)

    state = render_plan(state, ctx, store)
    plan_path = Path(args.plan_path)
    plan_path.parent.mkdir(parents=True, exist_ok=True)
    plan_path.write_text(state.get("artifacts", {}).get("plan_markdown", ""), encoding="utf-8")

    _info(f"\nSaved experiment YAML to {experiment_path}")
    _info(f"Saved plan to {plan_path}")


if __name__ == "__main__":
    main()
