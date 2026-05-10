import unittest

from verilog_codegen.core import VerilogError
from verilog_codegen.spec import parse_spec


class SpecTests(unittest.TestCase):
    def test_parse_spec_accepts_minimal_valid_spec(self):
        spec = parse_spec({"kind": "adder", "name": "add8"})

        self.assertEqual(spec.kind, "adder")
        self.assertEqual(spec.name, "add8")
        self.assertEqual(spec.options, {})

    def test_parse_spec_requires_options_to_be_object(self):
        with self.assertRaises(VerilogError):
            parse_spec({"kind": "adder", "name": "add8", "options": []})
