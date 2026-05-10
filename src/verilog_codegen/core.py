"""Small Verilog rendering primitives used by the template generators."""

from __future__ import annotations

from dataclasses import dataclass, field
import re
from typing import Iterable


IDENTIFIER_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_$]*$")


class VerilogError(ValueError):
    """Raised when a generator receives invalid Verilog metadata."""


def validate_identifier(name: str, label: str = "identifier") -> str:
    if not IDENTIFIER_RE.match(name):
        raise VerilogError(f"Invalid Verilog {label}: {name!r}")
    return name


def indent(lines: Iterable[str], spaces: int = 2) -> list[str]:
    prefix = " " * spaces
    return [f"{prefix}{line}" if line else "" for line in lines]


@dataclass(frozen=True)
class Parameter:
    name: str
    value: str | int

    def __post_init__(self) -> None:
        validate_identifier(self.name, "parameter name")

    def render(self) -> str:
        return f"parameter {self.name} = {self.value}"


@dataclass(frozen=True)
class Port:
    direction: str
    name: str
    width: str | int | None = None
    kind: str = "wire"

    def __post_init__(self) -> None:
        if self.direction not in {"input", "output", "inout"}:
            raise VerilogError(f"Invalid port direction: {self.direction!r}")
        if self.kind not in {"wire", "reg"}:
            raise VerilogError(f"Invalid port kind: {self.kind!r}")
        validate_identifier(self.name, "port name")

    def width_decl(self) -> str:
        if self.width is None or self.width == 1:
            return ""
        if isinstance(self.width, int):
            if self.width < 1:
                raise VerilogError(f"Port {self.name!r} width must be positive")
            return f"[{self.width - 1}:0] "
        return f"[{self.width}-1:0] "

    def render(self) -> str:
        kind = f"{self.kind} " if self.direction == "output" and self.kind == "reg" else ""
        return f"{self.direction} {kind}{self.width_decl()}{self.name}"


@dataclass
class Module:
    name: str
    parameters: list[Parameter] = field(default_factory=list)
    ports: list[Port] = field(default_factory=list)
    declarations: list[str] = field(default_factory=list)
    body: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        validate_identifier(self.name, "module name")
        seen_ports: set[str] = set()
        for port in self.ports:
            if port.name in seen_ports:
                raise VerilogError(f"Duplicate port name: {port.name!r}")
            seen_ports.add(port.name)

    def render(self) -> str:
        lines: list[str] = [f"module {self.name}"]

        if self.parameters:
            lines.append("#(")
            rendered_params = [f"  {param.render()}" for param in self.parameters]
            lines.extend(_comma_terminate(rendered_params))
            lines.append(")")

        lines.append("(")
        rendered_ports = [f"  {port.render()}" for port in self.ports]
        lines.extend(_comma_terminate(rendered_ports))
        lines.append(");")
        lines.append("")

        if self.declarations:
            lines.extend(self.declarations)
            lines.append("")

        if self.body:
            lines.extend(self.body)
            lines.append("")

        lines.append("endmodule")
        lines.append("")
        return "\n".join(lines)


def _comma_terminate(lines: list[str]) -> list[str]:
    return [f"{line}," if index < len(lines) - 1 else line for index, line in enumerate(lines)]
