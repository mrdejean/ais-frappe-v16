# Copyright (c) 2026, Frappe Technologies and Contributors
# License: MIT. See LICENSE

import json
from datetime import date

import frappe
from frappe.tests import UnitTestCase
from frappe.utils import orjson_dumps, parse_json
from frappe.utils.response import json_handler
from frappe.utils.safe_exec import SAFE_ORJSON


class TestJsonCompatibility(UnitTestCase):
	def test_response_and_request_preserve_values(self):
		fields = {"customer": "Port-au-Prince / Cap-Haïtien", "minor_units": 1005, "due": date(2026, 12, 14)}
		payload = orjson_dumps({7: fields}, default=json_handler, decode=False)
		self.assertIsInstance(payload, bytes)
		expected = {"7": {**fields, "due": "2026-12-14"}}
		self.assertEqual(json.loads(payload), expected)
		self.assertEqual(parse_json(payload.decode()), expected)
		self.assertEqual(orjson_dumps({7: fields}, default=json_handler), payload.decode())

	def test_invalid_json_and_script_namespace(self):
		with self.assertRaises(frappe.ValidationError):
			frappe.utils.validate_json_string('{"missing":}')
		message = {"value": 2**63 + 1}
		self.assertEqual(SAFE_ORJSON.loads(SAFE_ORJSON.dumps(message)), message)
		self.assertNotIn("__builtins__", SAFE_ORJSON)
		self.assertNotIn("Fragment", SAFE_ORJSON)
