"""JSON file I/O with atomic replacement."""

from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from typing import Any

from .errors import FlowError


def read_json_object(path: Path, description: str) -> dict[str, Any]:
    """Read a JSON object, reporting failures as user-facing errors."""
    path = Path(path)
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as error:
        raise FlowError(f"Missing {description}: {path}") from error
    except (OSError, json.JSONDecodeError) as error:
        raise FlowError(f"Could not read {description}: {path}") from error
    if not isinstance(raw, dict):
        raise FlowError(f"Could not read {description}: {path}")
    return raw


def write_json(path: Path, data: Any) -> None:
    """Write ``data`` to ``path`` as JSON, replacing it atomically."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(
        prefix=f".{path.name}.", suffix=".tmp", dir=path.parent
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(data, handle, indent=2, ensure_ascii=False)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    except BaseException:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass
        raise
