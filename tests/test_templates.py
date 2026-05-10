import unittest

from verilog_codegen.core import VerilogError
from verilog_codegen.templates import generate_template


class TemplateTests(unittest.TestCase):
    def test_counter_render_contains_expected_ports_and_logic(self):
        rendered = generate_template("counter", "tick_counter", {"width": 16}).render()

        self.assertIn("module tick_counter", rendered)
        self.assertIn("parameter WIDTH = 16", rendered)
        self.assertIn("output reg [WIDTH-1:0] count", rendered)
        self.assertIn("always @(posedge clk or negedge rst_n)", rendered)

    def test_mux_select_width_tracks_input_count(self):
        rendered = generate_template("mux", "m", {"inputs": 8, "width": 4}).render()

        self.assertIn("parameter SEL_WIDTH = 3", rendered)
        self.assertIn("3'd7: out = in7;", rendered)

    def test_invalid_module_name_is_rejected(self):
        with self.assertRaises(VerilogError):
            generate_template("adder", "bad-name", {})

    def test_unknown_template_is_rejected(self):
        with self.assertRaises(VerilogError):
            generate_template("fifo", "my_fifo", {})
