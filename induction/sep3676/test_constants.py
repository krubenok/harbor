"""Exercise runtime schema selection without model calls."""

import json
import unittest
from types import SimpleNamespace

from smoke import sep


class RuntimeConstants(unittest.TestCase):
    def test_narrow_only_validated_plain_sheets(self):
        tool = SimpleNamespace(server_name="excel", backend_name="read_data_from_excel")
        cells = [
            dict(
                address=f"A{i}",
                row=i,
                column=1,
                value=None,
                validation={"has_validation": False},
            )
            for i in range(1, 4)
        ]
        value = dict(range="A1:A3", sheet_name="test", cells=cells)

        def read(enabled=True):
            raw = {"content": [{"type": "text", "text": json.dumps(value)}]}
            result = sep.complete(tool, raw, constants=enabled)
            self.assertEqual(result["result"], value)
            return result["resultSchema"]

        self.assertEqual(read(False), sep.SHEET)
        self.assertEqual(read(), sep.PLAIN_SHEET)
        self.assertEqual(sep.schema(tool), sep.EXCEL)
        for alternative in (True, 0, None):
            cells[1]["validation"] = {"has_validation": alternative}
            self.assertEqual(read(), sep.SHEET)
        del cells[1]["validation"]
        self.assertEqual(read(), sep.SHEET)
        self.assertEqual(
            sep.complete(
                tool,
                {"content": [{"type": "text", "text": sep.EMPTY["const"]}]},
                constants=True,
            )["resultSchema"],
            sep.EMPTY,
        )


if __name__ == "__main__":
    unittest.main()
