import copy
import json
import sys
from pathlib import Path

sys.path.insert(0, "I-PTC")
from experiments.run_eval import (
    _dispatch_api_call,
    _make_executor_and_tools,
    _serialize_api_state,
)
from jsonschema import Draft202012Validator
from ptc_bench.eval_checker.verifiers import verify

data = Path("I-PTC/ptc_bench/data")


def fetch(t, path):
    return next(q for q in map(json.loads, (data / path).open()) if q["id"] == t)


def schema(d, key=None):
    typ = d["type"]
    typ = {"dict": "object", "list": "array", "float": "number"}.get(typ, typ)
    if key in ("rating", "estimated_wait_minutes"):
        typ = [typ, "null"]
    s = {"type": typ}
    if d.get("properties"):
        s["properties"] = {k: schema(v, k) for k, v in d["properties"].items()}
    if d.get("items"):
        s["items"] = schema(d["items"])
    return s


class PTC:
    def __init__(self, t):
        self.t = t
        self.task = fetch(t, "main.jsonl")
        self.prompt = self.task["question"][0][0]["content"]
        self.ex, defs, *_ = _make_executor_and_tools(
            copy.deepcopy(self.task), "tool_only"
        )
        self.tools = {}
        self.mapping = {}
        self.invalid = []
        for d in defs:
            n = d.name.replace(".", "-")
            desc, raw = d.description.split("\n\nResponse schema: ")
            out = schema(json.loads(raw))
            self.tools[n] = dict(
                name=n, description=desc, inputSchema=d.parameters, outputSchema=out
            )
            self.mapping[n] = d.name

    async def setup(self):
        pass

    async def call(self, name, args):
        v = _dispatch_api_call(self.ex, self.mapping[name], args)
        if isinstance(v, dict) and ("error" in v or v.get("error_code")):
            raise ValueError(json.dumps(v))
        error = next(
            Draft202012Validator(self.tools[name]["outputSchema"]).iter_errors(v), None
        )
        if error:
            self.invalid.append((name, error.message[:140]))
            print("SCHEMA FAILURE", name, error.message[:140], flush=True)
        return v, [dict(type="text", text=json.dumps(v, ensure_ascii=False))]

    def grade(self, text):
        assert not self.invalid, self.invalid[:2]
        v = verify(
            self.t,
            text,
            _serialize_api_state(self.ex),
            self.task["initial_config"],
            fetch(self.t, "possible_answer/main.jsonl")["ground_truth"],
        )
        return dict(
            passed=v.passed,
            score=v.score,
            reason=",".join(k for k, x in v.checks.items() if not x),
            detail=str(v.errors)[:400],
        )
