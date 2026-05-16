# Verilog Testbench Generator

A Python-based generator for producing reusable Verilog RTL modules and ready-to-run Verilog testbenches.

## What It Generates

RTL templates:
- `counter`
- `adder`
- `mux`
- `register`
- `alu`
- `comparator`
- `decoder`

Testbench templates:
- `counter_tb`
- `adder_tb`
- `mux_tb`
- `register_tb`
- `alu_tb`
- `comparator_tb`
- `decoder_tb`

## Quick Start

```powershell
pip install -e .
verilog-gen list
```

Generate an RTL module:

```powershell
verilog-gen generate counter --name tick_counter --width 16 --out build/tick_counter.v
```

Generate a testbench:

```powershell
verilog-gen generate counter_tb --name tick_counter_tb --width 16 --out build/tick_counter_tb.v
```

Generate from JSON spec:

```powershell
verilog-gen generate-spec examples/counter_tb.json --out build/example_counter_tb.v
```

## JSON Spec

```json
{
  "kind": "counter_tb",
  "name": "example_counter_tb",
  "options": {
    "width": 12
  }
}
```

Optional testbench option:
- `dut_name`: override DUT instance name (default: `dut`)
- `dut_module`: override DUT module type (default depends on template, e.g. `counter`)

Common options:
- `width`: data width for supported templates
- `inputs`: mux input count
- `select_bits`: decoder select width

## Web App

```powershell
$env:PYTHONPATH="src"
python -m verilog_codegen.web --port 8000
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000)

## Development

Run tests:

```powershell
$env:PYTHONPATH="src"
python -m unittest discover -s tests
```

Generate all example outputs:

```powershell
python scripts/generate_examples.py
```

## Project Layout

```text
src/verilog_codegen/
  core.py
  templates.py
  spec.py
  cli.py
  web.py
examples/
tests/
web/
scripts/
```

## License

MIT
