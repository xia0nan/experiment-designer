# Experiment Designer

Experiment Designer is a guided, agent-first workflow for turning messy product intent
into a statistically sound experiment plan. It runs as a CLI and persists structured
metadata, with prompts and schemas you can evolve over time.

## What it does
- Collects context and hypotheses step-by-step
- Enforces metric guardrails and population definitions
- Estimates power and surfaces feasibility signals
- Produces a shareable experiment plan artifact
- Stores experiments and agent outputs in SQLite

## Repository layout
- `agents/` orchestration modules for each step
- `skills/` reusable reasoning helpers (taxonomy, guardrails, tests)
- `schemas/` YAML contracts for experiments and history
- `prompts/` agent prompt templates
- `db/` SQLite models and migrations
- `cli/` command-line entrypoint
- `examples/` sample experiment output

## Setup
```bash
pip install -r requirements.txt
```

## Run the CLI
```bash
python cli/design_experiment.py
```

Optional flags:
- `--resume <path>` resume from an existing experiment YAML
- `--seed-metrics` seed example metric history into SQLite
- `--output-dir <path>` choose where experiment YAML is saved
- `--plan-path <path>` choose where the plan markdown is saved

## Outputs
- `data/experiments/<experiment_id>.yaml` experiment draft
- `docs/experiment_plan.md` human-readable plan
- `db/experiments.db` SQLite storage for experiments and agent events

## Extending the workflow
- Update schema contracts in `schemas/`
- Tune or add prompts in `prompts/`
- Add new agent steps in `agents/`
- Seed historical run rates in SQLite for better power estimates
