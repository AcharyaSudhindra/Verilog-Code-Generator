"""Built-in Verilog templates."""

from __future__ import annotations

from collections.abc import Callable

from .core import Module, Parameter, Port, VerilogError, validate_identifier

TemplateFactory = Callable[[str, dict[str, object]], Module]


def _positive_int(options: dict[str, object], key: str, default: int) -> int:
    raw_value = options.get(key, default)
    if not isinstance(raw_value, int) or raw_value < 1:
        raise VerilogError(f"Option {key!r} must be a positive integer")
    return raw_value


def _nonnegative_int(options: dict[str, object], key: str, default: int) -> int:
    raw_value = options.get(key, default)
    if not isinstance(raw_value, int) or raw_value < 0:
        raise VerilogError(f"Option {key!r} must be a non-negative integer")
    return raw_value


def counter(name: str, options: dict[str, object]) -> Module:
    validate_identifier(name, "module name")
    width = _positive_int(options, "width", 8)
    reset_value = _nonnegative_int(options, "reset_value", 0)

    return Module(
        name=name,
        parameters=[Parameter("WIDTH", width), Parameter("RESET_VALUE", reset_value)],
        ports=[
            Port("input", "clk"),
            Port("input", "rst_n"),
            Port("input", "enable"),
            Port("output", "count", "WIDTH", "reg"),
        ],
        body=[
            "always @(posedge clk or negedge rst_n) begin",
            "  if (!rst_n) begin",
            "    count <= RESET_VALUE;",
            "  end else if (enable) begin",
            "    count <= count + 1'b1;",
            "  end",
            "end",
        ],
    )


def adder(name: str, options: dict[str, object]) -> Module:
    validate_identifier(name, "module name")
    width = _positive_int(options, "width", 8)

    return Module(
        name=name,
        parameters=[Parameter("WIDTH", width)],
        ports=[
            Port("input", "a", "WIDTH"),
            Port("input", "b", "WIDTH"),
            Port("input", "cin"),
            Port("output", "sum", "WIDTH"),
            Port("output", "cout"),
        ],
        declarations=["wire [WIDTH:0] result;"],
        body=[
            "assign result = {1'b0, a} + {1'b0, b} + cin;",
            "assign sum = result[WIDTH-1:0];",
            "assign cout = result[WIDTH];",
        ],
    )


def mux(name: str, options: dict[str, object]) -> Module:
    validate_identifier(name, "module name")
    width = _positive_int(options, "width", 8)
    inputs = _positive_int(options, "inputs", 4)
    if inputs < 2:
        raise VerilogError("Option 'inputs' must be at least 2")
    select_width = max(1, (inputs - 1).bit_length())

    ports = [Port("input", f"in{i}", "WIDTH") for i in range(inputs)]
    ports.extend(
        [
            Port("input", "sel", "SEL_WIDTH"),
            Port("output", "out", "WIDTH", "reg"),
        ]
    )
    body = ["always @* begin", "  case (sel)"]
    body.extend([f"    {select_width}'d{i}: out = in{i};" for i in range(inputs)])
    body.extend(["    default: out = {WIDTH{1'b0}};", "  endcase", "end"])

    return Module(
        name=name,
        parameters=[Parameter("WIDTH", width), Parameter("SEL_WIDTH", select_width)],
        ports=ports,
        body=body,
    )


def register(name: str, options: dict[str, object]) -> Module:
    validate_identifier(name, "module name")
    width = _positive_int(options, "width", 8)
    reset_value = _nonnegative_int(options, "reset_value", 0)

    return Module(
        name=name,
        parameters=[Parameter("WIDTH", width), Parameter("RESET_VALUE", reset_value)],
        ports=[
            Port("input", "clk"),
            Port("input", "rst_n"),
            Port("input", "enable"),
            Port("input", "d", "WIDTH"),
            Port("output", "q", "WIDTH", "reg"),
        ],
        body=[
            "always @(posedge clk or negedge rst_n) begin",
            "  if (!rst_n) begin",
            "    q <= RESET_VALUE;",
            "  end else if (enable) begin",
            "    q <= d;",
            "  end",
            "end",
        ],
    )


def alu(name: str, options: dict[str, object]) -> Module:
    validate_identifier(name, "module name")
    width = _positive_int(options, "width", 8)

    return Module(
        name=name,
        parameters=[Parameter("WIDTH", width)],
        ports=[
            Port("input", "a", "WIDTH"),
            Port("input", "b", "WIDTH"),
            Port("input", "op", 3),
            Port("output", "result", "WIDTH", "reg"),
            Port("output", "zero"),
        ],
        body=[
            "always @* begin",
            "  case (op)",
            "    3'd0: result = a + b;",
            "    3'd1: result = a - b;",
            "    3'd2: result = a & b;",
            "    3'd3: result = a | b;",
            "    3'd4: result = a ^ b;",
            "    3'd5: result = a << 1;",
            "    3'd6: result = a >> 1;",
            "    default: result = a;",
            "  endcase",
            "end",
            "assign zero = result == {WIDTH{1'b0}};",
        ],
    )


TEMPLATE_REGISTRY: dict[str, TemplateFactory] = {
    "counter": counter,
    "adder": adder,
    "mux": mux,
    "register": register,
    "alu": alu,
}


def generate_template(kind: str, name: str, options: dict[str, object] | None = None) -> Module:
    if kind not in TEMPLATE_REGISTRY:
        available = ", ".join(sorted(TEMPLATE_REGISTRY))
        raise VerilogError(f"Unknown template {kind!r}. Available templates: {available}")
    return TEMPLATE_REGISTRY[kind](name, options or {})
