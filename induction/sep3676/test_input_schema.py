"""The filesystem fixture uses only a portable subset of draft-07."""

import unittest
from copy import deepcopy
from types import SimpleNamespace

from jsonschema import Draft202012Validator
from smoke import sep

DIALECT = "http://json-schema.org/draft-07/schema#"


class FilesystemInputs(unittest.TestCase):
    def test_compatible_subset_keeps_the_argument_contract(self):
        source = {
            "$schema": DIALECT,
            "type": "object",
            "properties": {
                "paths": {"type": "array", "items": {"type": "string"}},
            },
            "required": ["paths"],
            "additionalProperties": False,
        }
        saved = deepcopy(source)
        tool = SimpleNamespace(server_name="filesystem", input_schema=source)
        translated = sep.input_schema(tool)
        self.assertEqual(source, saved)
        self.assertEqual(
            translated,
            {**saved, "$schema": "https://json-schema.org/draft/2020-12/schema"},
        )
        check = Draft202012Validator(translated).is_valid
        self.assertTrue(check({"paths": ["sample"]}))
        for invalid in ({}, {"paths": [3]}, {"paths": [], "extra": 0}):
            self.assertFalse(check(invalid))

    def test_other_sources_are_unchanged(self):
        source = {"$schema": DIALECT, "type": "object"}
        memory = SimpleNamespace(server_name="memory", input_schema=source)
        self.assertIs(sep.input_schema(memory), source)
        current = {"$schema": "https://json-schema.org/draft/2020-12/schema"}
        fs = SimpleNamespace(server_name="filesystem", input_schema=current)
        self.assertIs(sep.input_schema(fs), current)

    def test_refuses_unknown_or_incompatible_vocabulary_at_any_depth(self):
        for fragment in (
            {"dependencies": {"a": ["b"]}},
            {"properties": {"paths": {"items": [{"type": "string"}]}}},
            {"additionalProperties": {"$ref": "#/definitions/item"}},
            {"if": {"properties": {"value": {"const": 1}}}},
        ):
            with self.subTest(fragment=fragment), self.assertRaises(ValueError):
                sep.input_schema(
                    SimpleNamespace(
                        server_name="filesystem",
                        input_schema={"$schema": DIALECT, "type": "object", **fragment},
                    )
                )


if __name__ == "__main__":
    unittest.main()
