"""Command-line interface for the Verilog code generator."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

from .core import VerilogError
from .spec import load_spec
from .templates import TEMPLATE_REGISTRY, generate_template


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="verilog-gen",
        description="Generate common Verilog modules from Python templates.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("list", help="List available templates.")

    generate = subparsers.add_parser("generate", help="Generate a module from CLI options.")
    generate.add_argument("kind", choices=sorted(TEMPLATE_REGISTRY), help="Template to generate.")
    generate.add_argument("--name", required=True, help="Generated module name.")
    generate.add_argument("--width", type=int, help="Data width for templates that support it.")
    generate.add_argument("--inputs", type=int, help="Input count for mux templates.")
    generate.add_argument("--select-bits", type=int, help="Select bit count for decoder templates.")
    generate.add_argument("--reset-value", type=int, help="Reset value for sequential templates.")
    generate.add_argument("--dut-name", help="DUT instance name for testbench templates.")
    generate.add_argument("--dut-module", help="DUT module name for testbench templates.")
    generate.add_argument("--out", help="Output Verilog file. Defaults to stdout.")

    generate_spec = subparsers.add_parser("generate-spec", help="Generate a module from a JSON spec.")
    generate_spec.add_argument("spec", help="Path to JSON generation spec.")
    generate_spec.add_argument("--out", help="Output Verilog file. Defaults to stdout.")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        if args.command == "list":
            for name in sorted(TEMPLATE_REGISTRY):
                print(name)
            return 0

        if args.command == "generate":
            options = _options_from_args(args)
            verilog = generate_template(args.kind, args.name, options).render()
            _write_output(verilog, args.out)
            return 0

        if args.command == "generate-spec":
            spec = load_spec(args.spec)
            verilog = generate_template(spec.kind, spec.name, spec.options).render()
            _write_output(verilog, args.out)
            return 0
    except VerilogError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    parser.error(f"Unhandled command: {args.command}")
    return 2


def _options_from_args(args: argparse.Namespace) -> dict[str, object]:
    options: dict[str, object] = {}
    if args.width is not None:
        options["width"] = args.width
    if args.inputs is not None:
        options["inputs"] = args.inputs
    if args.select_bits is not None:
        options["select_bits"] = args.select_bits
    if args.reset_value is not None:
        options["reset_value"] = args.reset_value
    if args.dut_name is not None:
        options["dut_name"] = args.dut_name
    if args.dut_module is not None:
        options["dut_module"] = args.dut_module
    return options


def _write_output(verilog: str, out_path: str | None) -> None:
    if not out_path:
        print(verilog, end="")
        return
    path = Path(out_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(verilog, encoding="utf-8")


if __name__ == "__main__":
    raise SystemExit(main())
