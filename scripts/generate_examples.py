"""Generate Verilog files from every JSON spec in examples/."""

from __future__ import annotations

from pathlib import Path

from verilog_codegen.spec import load_spec
from verilog_codegen.templates import generate_template


ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"
OUT = ROOT / "build" / "examples"


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for spec_path in sorted(EXAMPLES.glob("*.json")):
        spec = load_spec(spec_path)
        verilog = generate_template(spec.kind, spec.name, spec.options).render()
        output_path = OUT / f"{spec.name}.v"
        output_path.write_text(verilog, encoding="utf-8")
        print(output_path)


if __name__ == "__main__":
    main()
