import json
import sqlite3
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[1]


def default_db_path() -> Path:
    return _repo_root() / "db" / "experiments.db"


def _connect(db_path: Path) -> sqlite3.Connection:
    connection = sqlite3.connect(str(db_path))
    connection.row_factory = sqlite3.Row
    return connection


def apply_migrations(db_path: Path) -> None:
    migrations_dir = _repo_root() / "db" / "migrations"
    migration_files = sorted(migrations_dir.glob("*.sql"))
    db_path.parent.mkdir(parents=True, exist_ok=True)

    with _connect(db_path) as connection:
        connection.execute(
            "CREATE TABLE IF NOT EXISTS schema_migrations (version TEXT PRIMARY KEY, applied_at TEXT NOT NULL)"
        )
        applied = {
            row["version"]
            for row in connection.execute("SELECT version FROM schema_migrations").fetchall()
        }
        for migration in migration_files:
            if migration.name in applied:
                continue
            sql = migration.read_text(encoding="utf-8")
            connection.executescript(sql)
            connection.execute(
                "INSERT INTO schema_migrations (version, applied_at) VALUES (?, ?)",
                (migration.name, _utc_now()),
            )


@dataclass
class ExperimentStore:
    db_path: Path

    def initialize(self) -> None:
        apply_migrations(self.db_path)

    def save_experiment(self, data: Dict[str, Any]) -> None:
        experiment_id = data.get("experiment_id")
        if not experiment_id:
            raise ValueError("experiment_id is required to save experiment")
        payload = json.dumps(data, ensure_ascii=True, indent=2)
        title = data.get("title")
        status = data.get("status")
        now = _utc_now()

        with _connect(self.db_path) as connection:
            existing = connection.execute(
                "SELECT experiment_id FROM experiments WHERE experiment_id = ?",
                (experiment_id,),
            ).fetchone()
            if existing:
                connection.execute(
                    """
                    UPDATE experiments
                    SET title = ?, status = ?, data_json = ?, updated_at = ?
                    WHERE experiment_id = ?
                    """,
                    (title, status, payload, now, experiment_id),
                )
            else:
                connection.execute(
                    """
                    INSERT INTO experiments (experiment_id, title, status, data_json, created_at, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (experiment_id, title, status, payload, now, now),
                )

    def load_experiment(self, experiment_id: str) -> Optional[Dict[str, Any]]:
        with _connect(self.db_path) as connection:
            row = connection.execute(
                "SELECT data_json FROM experiments WHERE experiment_id = ?",
                (experiment_id,),
            ).fetchone()
            if not row:
                return None
            return json.loads(row["data_json"])

    def list_experiments(self) -> List[Dict[str, Any]]:
        with _connect(self.db_path) as connection:
            rows = connection.execute(
                "SELECT experiment_id, title, status, created_at, updated_at FROM experiments ORDER BY created_at DESC"
            ).fetchall()
            return [dict(row) for row in rows]

    def record_agent_event(self, experiment_id: str, agent_name: str, output: Dict[str, Any]) -> None:
        payload = json.dumps(output, ensure_ascii=True, indent=2)
        with _connect(self.db_path) as connection:
            connection.execute(
                """
                INSERT INTO agent_events (experiment_id, agent_name, output_json, created_at)
                VALUES (?, ?, ?, ?)
                """,
                (experiment_id, agent_name, payload, _utc_now()),
            )

    def add_metric_history(self, entries: Iterable[Dict[str, Any]]) -> None:
        with _connect(self.db_path) as connection:
            for entry in entries:
                connection.execute(
                    """
                    INSERT INTO metric_history (
                        metric_name, population, randomization_unit, start, end,
                        mean, variance, p50, p90, sample_size, data_source, notes
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        entry.get("metric_name"),
                        entry.get("population"),
                        entry.get("randomization_unit"),
                        entry.get("time_window", {}).get("start"),
                        entry.get("time_window", {}).get("end"),
                        entry.get("distribution", {}).get("mean"),
                        entry.get("distribution", {}).get("variance"),
                        entry.get("distribution", {}).get("p50"),
                        entry.get("distribution", {}).get("p90"),
                        entry.get("sample_size"),
                        entry.get("data_source"),
                        entry.get("notes"),
                    ),
                )


def create_store(db_path: Optional[Path] = None) -> ExperimentStore:
    path = db_path or default_db_path()
    store = ExperimentStore(path)
    store.initialize()
    return store
