"""Offline check of the unmodified food and boba scenario. Does not change scores."""

import itertools
import json
import sys
from pathlib import Path

sys.path.insert(0, "I-PTC")
from experiments.run_eval import _make_executor_and_tools
from ptc_bench.eval_checker.verifiers.core import extract_json_from_text

task = next(
    r
    for r in map(json.loads, open("I-PTC/ptc_bench/data/main.jsonl"))
    if r["id"] == "ptc_yelp_uber_food_boba_route_0"
)
ex, *_ = _make_executor_and_tools(task, "tool_only")
y = ex.yelp_api
h = y.profile["location"]


def fare(a, b):
    return ex.uber_api.get_ride_estimate(
        a["latitude"], a["longitude"], b["latitude"], b["longitude"]
    )["estimated_cost_dollars"]


def options(cat):
    return [
        b
        for k, b in y.businesses.items()
        if any(cat in s.lower() for s in b["categories"])
        and y.get_distance_to_business(k)["distance_miles"] <= 5
    ]


trips = {}
for a, b in itertools.product(options("chinese"), options("boba")):
    trips[a["name"], b["name"]] = round(fare(h, a) + fare(a, b) + fare(b, h), 2)
print(len(trips), "pairs", min(trips.values()), "minimum")
print([k for k, v in trips.items() if v == min(trips.values())])
for p in sorted(Path("expanded/runs").glob("*boba*.log")):
    text = [
        e["part"]["text"] for e in map(json.loads, p.open()) if e["type"] == "text"
    ][-1]
    a = extract_json_from_text(text)
    if isinstance(a, dict):
        k = a["chinese_restaurant"]["name"], a["boba_shop"]["name"]
        print(p.stem, k, a["total_uber_cost"], trips.get(k))
