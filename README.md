# Verilog Code Generator

A Python toolkit for generating clean, synthesizable Verilog modules from reusable templates.

It supports:
- CLI generation with direct flags
- JSON-driven generation for repeatable workflows
- A local browser UI for quick interactive generation
- A small core library you can import in Python scripts

## Features

- Built-in templates:
  - `counter`: Synchronous up-counter with active-low reset and enable
  - `adder`: Combinational adder with carry in/out
  - `mux`: Parameterized N-input combinational multiplexer
  - `register`: D register with active-low reset and enable
  - `alu`: Compact combinational ALU (add/sub/and/or/xor/shift/pass-through)
- Strong input validation for names and numeric options
- Deterministic code rendering suitable for testing and CI checks
- Unit tests for spec parsing and template behavior

## Project Structure

```text
src/verilog_codegen/
  core.py         Verilog model + renderer primitives
  templates.py    Built-in module generators
  spec.py         JSON spec parsing/validation
  cli.py          Command-line interface
  web.py          Local web app + JSON API
web/              Static frontend assets
examples/         Example generation specs
scripts/          Helper scripts
tests/            Unit tests
```

## Requirements

- Python 3.9+

## Installation

### 1) Clone and install in editable mode

```powershell
git clone <your-repo-url>
cd "Verilog Testbench Generator"
pip install -e .
```

### 2) Verify installation

```powershell
verilog-gen list
```

Expected output includes: `adder`, `alu`, `counter`, `mux`, `register`.

## Quick Start (CLI)

### List available templates

```powershell
verilog-gen list
```

### Generate from template options

```powershell
verilog-gen generate counter --name tick_counter --width 16 --out build/tick_counter.v
```

### Generate from JSON spec

```powershell
verilog-gen generate-spec examples/counter.json --out build/counter_from_spec.v
```

If `--out` is omitted, Verilog is printed to stdout.

## JSON Spec Format

```json
{
  "kind": "counter",
  "name": "sample_counter",
  "options": {
    "width": 8,
    "reset_value": 0
  }
}
```

Field guide:
- `kind`: Template name (`counter`, `adder`, `mux`, `register`, `alu`)
- `name`: Verilog module identifier
- `options`: Template-specific settings

## Web App

Run the local web interface:

```powershell
$env:PYTHONPATH="src"
python -m verilog_codegen.web --host 127.0.0.1 --port 8000
```

Then open: [http://127.0.0.1:8000](http://127.0.0.1:8000)

Installed-script alternative:

```powershell
verilog-gen-web --port 8000
```

### Web API Endpoints

- `GET /api/templates`: Returns available templates and option metadata
- `POST /api/generate`: Generates Verilog from payload:

```json
{
  "kind": "adder",
  "name": "my_adder",
  "options": {
    "width": 8
  }
}
```

## Python Library Usage

```python
from verilog_codegen.templates import generate_template

module = generate_template("adder", "add8", {"width": 8})
print(module.render())
```

## Development

### Run tests

```powershell
$env:PYTHONPATH="src"
python -m unittest discover -s tests
```

### Generate all example outputs

```powershell
python scripts/generate_examples.py
```

## Code Quality Notes

Current status:
- Clean separation between rendering core, template logic, interfaces, and specs
- Good baseline validation and error handling (`VerilogError`)
- Passing tests for key behaviors

Potential future improvements:
- Add CLI and web API integration tests
- Add template snapshots/golden-file tests for regression safety
- Add linting and formatting gates (for example, Ruff/Black)
- Add CI workflow for test automation

## License

MIT
