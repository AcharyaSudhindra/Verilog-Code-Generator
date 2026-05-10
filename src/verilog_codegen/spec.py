"""Load and validate JSON specs for Verilog generation."""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
from typing import Any

from .core import VerilogError, validate_identifier


@dataclass(frozen=True)
class GenerationSpec:
    kind: str
    name: str
    options: dict[str, object]


def load_spec(path: str | Path) -> GenerationSpec:
    spec_path = Path(path)
    try:
        data = json.loads(spec_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise VerilogError(f"Invalid JSON in {spec_path}: {exc}") from exc
    except OSError as exc:
        raise VerilogError(f"Could not read {spec_path}: {exc}") from exc
    return parse_spec(data)


def parse_spec(data: Any) -> GenerationSpec:
    if not isinstance(data, dict):
        raise VerilogError("Spec must be a JSON object")

    kind = data.get("kind")
    name = data.get("name")
    options = data.get("options", {})

    if not isinstance(kind, str) or not kind:
        raise VerilogError("Spec field 'kind' must be a non-empty string")
    if not isinstance(name, str) or not name:
        raise VerilogError("Spec field 'name' must be a non-empty string")
    if not isinstance(options, dict):
        raise VerilogError("Spec field 'options' must be an object")

    validate_identifier(name, "module name")
    return GenerationSpec(kind=kind, name=name, options=options)
