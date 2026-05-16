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

    def test_counter_testbench_contains_clock_and_dut_instance(self):
        rendered = generate_template("counter_tb", "counter_tb_smoke", {"width": 16}).render()

        self.assertIn("module counter_tb_smoke", rendered)
        self.assertIn("always #5 clk = ~clk;", rendered)
        self.assertIn("counter #(.WIDTH(16)) dut (", rendered)

    def test_mux_testbench_sweeps_select(self):
        rendered = generate_template("mux_tb", "mux_tb_smoke", {"width": 4, "inputs": 4}).render()

        self.assertIn("for (i = 0; i < 4; i = i + 1)", rendered)
        self.assertIn("mux #(.WIDTH(4), .SEL_WIDTH(2)) dut (", rendered)

    def test_testbench_accepts_custom_dut_module_and_instance_name(self):
        rendered = generate_template(
            "counter_tb",
            "counter_tb_custom",
            {"width": 8, "dut_module": "my_counter", "dut_name": "u_dut"},
        ).render()
        self.assertIn("my_counter #(.WIDTH(8)) u_dut (", rendered)

    def test_comparator_template_renders_expected_outputs(self):
        rendered = generate_template("comparator", "cmp8", {"width": 8}).render()
        self.assertIn("output eq", rendered)
        self.assertIn("assign gt = (a > b);", rendered)

    def test_decoder_testbench_sweeps_all_select_values(self):
        rendered = generate_template("decoder_tb", "decoder_tb_smoke", {"select_bits": 3}).render()
        self.assertIn("for (i = 0; i < 8; i = i + 1)", rendered)
        self.assertIn("decoder #(.SELECT_BITS(3)) dut (", rendered)
