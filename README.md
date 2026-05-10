# Verilog Code Generator

A small Python project for generating clean, synthesizable Verilog modules from command-line options or JSON specs.

## Brainstormed Scope

The project is built around four ideas:

- A lightweight Python representation of Verilog modules, parameters, ports, signals, and statements.
- A template library for common RTL blocks.
- A CLI that works both with direct flags and reusable JSON specifications.
- Tests and examples so generated Verilog stays predictable as the project grows.

Current built-in generators:

- `counter`: parameterized up-counter with reset and enable.
- `adder`: combinational parameterized adder.
- `mux`: parameterized N-input mux.
- `register`: parameterized D flip-flop register with reset and enable.
- `alu`: simple combinational ALU with add, sub, and, or, xor, shift-left, shift-right, and pass-through operations.

## Quick Start

```powershell
python -m verilog_codegen.cli list
python -m verilog_codegen.cli generate counter --name tick_counter --width 16 --out build/tick_counter.v
python -m verilog_codegen.cli generate-spec examples/counter.json --out build/counter_from_spec.v
```

Run the local web app:

```powershell
$env:PYTHONPATH="src"
python -m verilog_codegen.web --port 8000
```

Then open `http://127.0.0.1:8000`.

After installing the package locally, you can also use:

```powershell
pip install -e .
verilog-gen generate alu --name tiny_alu --width 8 --out build/tiny_alu.v
verilog-gen-web --port 8000
```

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

Use `kind` to select a template, `name` for the module name, and `options` for template-specific settings.

## Development

Run tests:

```powershell
$env:PYTHONPATH="src"
python -m unittest discover -s tests
```

Generate every example:

```powershell
python scripts/generate_examples.py
```

## Project Layout

```text
src/verilog_codegen/
  cli.py          Command-line interface
  core.py         Verilog data model and renderer
  templates.py    Built-in RTL generators
  spec.py         JSON spec loading and validation
  web.py          Local frontend server and JSON API
web/              Browser UI assets
examples/         Example JSON specs
scripts/          Helper scripts
tests/            Unit tests
```
