"""Local web app for the Verilog code generator."""

from __future__ import annotations

from http import HTTPStatus
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
import argparse
import json
from pathlib import Path
from typing import Any
from urllib.parse import unquote

from .core import VerilogError
from .templates import TEMPLATE_REGISTRY, generate_template


ROOT = Path(__file__).resolve().parents[2]
WEB_ROOT = ROOT / "web"

TEMPLATE_METADATA: dict[str, dict[str, Any]] = {
    "counter": {
        "description": "Synchronous up-counter with active-low reset and enable.",
        "fields": [
            {"name": "width", "label": "Width", "type": "number", "min": 1, "default": 8},
            {"name": "reset_value", "label": "Reset value", "type": "number", "min": 0, "default": 0},
        ],
    },
    "adder": {
        "description": "Combinational adder with carry input and carry output.",
        "fields": [
            {"name": "width", "label": "Width", "type": "number", "min": 1, "default": 8},
        ],
    },
    "mux": {
        "description": "Parameterized combinational N-input multiplexer.",
        "fields": [
            {"name": "width", "label": "Width", "type": "number", "min": 1, "default": 8},
            {"name": "inputs", "label": "Inputs", "type": "number", "min": 2, "default": 4},
        ],
    },
    "register": {
        "description": "D register with active-low reset and enable.",
        "fields": [
            {"name": "width", "label": "Width", "type": "number", "min": 1, "default": 8},
            {"name": "reset_value", "label": "Reset value", "type": "number", "min": 0, "default": 0},
        ],
    },
    "alu": {
        "description": "Small combinational ALU with arithmetic, logic, and shift operations.",
        "fields": [
            {"name": "width", "label": "Width", "type": "number", "min": 1, "default": 8},
        ],
    },
    "comparator": {
        "description": "Combinational comparator with eq/gt/lt outputs.",
        "fields": [
            {"name": "width", "label": "Width", "type": "number", "min": 1, "default": 8},
        ],
    },
    "decoder": {
        "description": "Binary-to-one-hot decoder.",
        "fields": [
            {"name": "select_bits", "label": "Select bits", "type": "number", "min": 1, "default": 2},
        ],
    },
    "counter_tb": {
        "description": "Testbench for counter with clock/reset/enable stimulus.",
        "fields": [
            {"name": "width", "label": "Width", "type": "number", "min": 1, "default": 8},
            {"name": "dut_module", "label": "DUT module", "type": "text", "default": "counter"},
            {"name": "dut_name", "label": "DUT instance", "type": "text", "default": "dut"},
        ],
    },
    "adder_tb": {
        "description": "Testbench for adder with vector stimulus patterns.",
        "fields": [
            {"name": "width", "label": "Width", "type": "number", "min": 1, "default": 8},
            {"name": "dut_module", "label": "DUT module", "type": "text", "default": "adder"},
            {"name": "dut_name", "label": "DUT instance", "type": "text", "default": "dut"},
        ],
    },
    "mux_tb": {
        "description": "Testbench for mux sweeping select line across all inputs.",
        "fields": [
            {"name": "width", "label": "Width", "type": "number", "min": 1, "default": 8},
            {"name": "inputs", "label": "Inputs", "type": "number", "min": 2, "default": 4},
            {"name": "dut_module", "label": "DUT module", "type": "text", "default": "mux"},
            {"name": "dut_name", "label": "DUT instance", "type": "text", "default": "dut"},
        ],
    },
    "register_tb": {
        "description": "Testbench for register with reset and enable activity.",
        "fields": [
            {"name": "width", "label": "Width", "type": "number", "min": 1, "default": 8},
            {"name": "dut_module", "label": "DUT module", "type": "text", "default": "register"},
            {"name": "dut_name", "label": "DUT instance", "type": "text", "default": "dut"},
        ],
    },
    "alu_tb": {
        "description": "Testbench for ALU cycling across opcode operations.",
        "fields": [
            {"name": "width", "label": "Width", "type": "number", "min": 1, "default": 8},
            {"name": "dut_module", "label": "DUT module", "type": "text", "default": "alu"},
            {"name": "dut_name", "label": "DUT instance", "type": "text", "default": "dut"},
        ],
    },
    "comparator_tb": {
        "description": "Testbench for comparator across equal/greater/less cases.",
        "fields": [
            {"name": "width", "label": "Width", "type": "number", "min": 1, "default": 8},
            {"name": "dut_module", "label": "DUT module", "type": "text", "default": "comparator"},
            {"name": "dut_name", "label": "DUT instance", "type": "text", "default": "dut"},
        ],
    },
    "decoder_tb": {
        "description": "Testbench for decoder sweeping all select values.",
        "fields": [
            {"name": "select_bits", "label": "Select bits", "type": "number", "min": 1, "default": 2},
            {"name": "dut_module", "label": "DUT module", "type": "text", "default": "decoder"},
            {"name": "dut_name", "label": "DUT instance", "type": "text", "default": "dut"},
        ],
    },
}


class VerilogWebHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args: object, **kwargs: object) -> None:
        super().__init__(*args, directory=str(WEB_ROOT), **kwargs)

    def do_GET(self) -> None:
        if self.path == "/api/templates":
            self._send_json(
                {
                    "templates": [
                        {
                            "kind": kind,
                            **TEMPLATE_METADATA.get(
                                kind,
                                {
                                    "description": f"{kind} template",
                                    "fields": [],
                                },
                            ),
                        }
                        for kind in sorted(TEMPLATE_REGISTRY)
                    ]
                }
            )
            return
        if self.path == "/":
            self.path = "/index.html"
        super().do_GET()

    def end_headers(self) -> None:
        # Keep frontend assets fresh during local development.
        self.send_header("Cache-Control", "no-store, max-age=0")
        super().end_headers()

    def do_POST(self) -> None:
        if self.path == "/api/generate":
            self._handle_generate()
            return
        self.send_error(HTTPStatus.NOT_FOUND, "Unknown endpoint")

    def _handle_generate(self) -> None:
        try:
            payload = self._read_json()
            kind = _required_string(payload, "kind")
            name = _required_string(payload, "name")
            options = payload.get("options", {})
            if not isinstance(options, dict):
                raise VerilogError("Field 'options' must be an object")
            verilog = generate_template(kind, name, options).render()
        except VerilogError as exc:
            self._send_json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)
            return
        except json.JSONDecodeError:
            self._send_json({"error": "Request body must be valid JSON"}, HTTPStatus.BAD_REQUEST)
            return

        self._send_json({"verilog": verilog, "filename": f"{name}.v"})

    def _read_json(self) -> dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length).decode("utf-8")
        data = json.loads(body)
        if not isinstance(data, dict):
            raise VerilogError("Request body must be a JSON object")
        return data

    def _send_json(self, data: dict[str, Any], status: HTTPStatus = HTTPStatus.OK) -> None:
        encoded = json.dumps(data, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def translate_path(self, path: str) -> str:
        clean_path = unquote(path.split("?", 1)[0].split("#", 1)[0])
        if clean_path == "/":
            clean_path = "/index.html"
        return super().translate_path(clean_path)


def _required_string(payload: dict[str, Any], key: str) -> str:
    value = payload.get(key)
    if not isinstance(value, str) or not value.strip():
        raise VerilogError(f"Field {key!r} must be a non-empty string")
    return value.strip()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run the local Verilog generator web app.")
    parser.add_argument("--host", default="127.0.0.1", help="Host address to bind.")
    parser.add_argument("--port", type=int, default=8000, help="Port to listen on.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    server = ThreadingHTTPServer((args.host, args.port), VerilogWebHandler)
    print(f"Verilog generator app running at http://{args.host}:{args.port}")
    print("Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping server.")
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
