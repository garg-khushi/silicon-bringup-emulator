from __future__ import annotations

import json
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Optional


@dataclass
class Event:
    ts: str
    host: str
    component: str
    stage: str
    level: str  # INFO/WARN/ERROR
    msg: str
    fields: Dict[str, Any]

    @staticmethod
    def now_iso() -> str:
        return datetime.now(timezone.utc).isoformat()

    @classmethod
    def make(
        cls,
        host: str,
        component: str,
        stage: str,
        level: str,
        msg: str,
        **fields: Any,
    ) -> "Event":
        return cls(
            ts=cls.now_iso(),
            host=host,
            component=component,
            stage=stage,
            level=level,
            msg=msg,
            fields=dict(fields),
        )


class JsonlLogger:
    def __init__(self, path: Path):
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def log(self, e: Event) -> None:
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(json.dumps(asdict(e)) + "\n")
