"""Check where a detail schema could describe existing item values. Offline, no grader."""

import sys
from collections import Counter
from json import loads

from defaults import PANELS
from jsonschema import Draft202012Validator
from records import LISTS
from run import plan


def fields(output):
    # In these tool definitions the arrays occur at the root or directly under it.
    if output.get("items") == {"type": "object"}:
        yield ""
    for key, schema in output.get("properties", {}).items():
        if schema.get("items") == {"type": "object"}:
            yield key


def check(labels):
    definitions = {}
    sessions = []
    for label in labels:
        for _, task, m, _, view, arm, directory in plan(label):
            if view != "search":
                continue
            run = directory / "expanded/runs" / f"{task}-{m}-{arm}.private"
            with run.open() as f:
                for t in loads(f.readline())["catalog"]:
                    assert definitions.setdefault(t["name"], t) == t
                sessions.append(f.readlines())
    schemas = {k: v["outputSchema"] for k, v in definitions.items()}
    candidates = {
        (name, field): {
            detail: Draft202012Validator(shape)
            for detail, shape in schemas.items()
            if detail.split("-")[0] == name.split("-")[0]
            and name != detail
            and shape.get("properties")
        }
        for name, out in schemas.items()
        for field in fields(out)
    }
    print(
        len(schemas),
        "distinct tools,",
        len(candidates),
        "arrays with unnamed record fields",
    )
    counts = Counter()
    items = Counter()
    for session in sessions:
        used = False
        for raw in session:
            name, _, result = loads(raw)
            counts["values"] += 1
            fields_seen = list(fields(schemas[name]))
            if fields_seen:
                used = True
                counts["list_values"] += 1
            for field in fields_seen:
                choices = candidates[name, field]
                for item in result[field] if field else result:
                    items[name, field] += 1
                    # The schema supports optional fields. For this diagnostic
                    # also require that the observed keys are exactly the declared keys.
                    for detail, validator in list(choices.items()):
                        if item.keys() != schemas[detail][
                            "properties"
                        ].keys() or not validator.is_valid(item):
                            del choices[detail]
        counts["sessions_using_lists"] += used
    print(len(sessions), "sessions,", dict(counts))
    expected = {
        (f"{service}-{method}", field): f"{service}-{detail}"
        for service, field, detail, methods in LISTS
        for method in methods
    }
    for key, count in sorted(items.items()):
        if candidates[key]:
            print(*key, count, "observed records matching", *sorted(candidates[key]))
    for key, detail in expected.items():
        if items[key]:
            assert detail in candidates[key], (key, detail)
    print(
        sum(items[key] for key in expected), "records in the six source-defined arrays"
    )


if __name__ == "__main__":
    assert sys.argv[1:] in ([], ["--initial"])
    check(PANELS[:-1] if sys.argv[1:] else PANELS)
