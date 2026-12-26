"""Price OpenCode session counters in whole billionths of a US dollar.

OpenCode's session counters split visible output and reasoning. Provider-level
output totals include reasoning, so do not feed those totals into this module.
"""

from typing import NamedTuple


class Price(NamedTuple):
    input: int
    read: int
    write: int
    output: int


HAIKU = "github-copilot/claude-haiku-5.5"
TERRA = "github-copilot/gpt-6.1-terra"
# Direct-provider text rates in packages/core/src/models-dev/snapshot.txt.
# 1 USD/M = 1000 nUSD/token. Shortest listed cache lifetime per API.
PRICES = {
    HAIKU: (100_000, Price(100, 10, 125, 500), Price(500, 50, 625, 2500)),
    TERRA: (272_000, Price(1000, 50, 1250, 5000), Price(2000, 100, 2500, 7500)),
}


def price(model: str, context: int) -> Price:
    threshold, normal, long = PRICES[model]
    return long if context > threshold else normal


def charge(p: Price, tokens, mode="observed") -> int:
    read = int(tokens["cache_read"])
    write = int(tokens["cache_write"])
    fresh = int(tokens["input_uncached"])
    generated = int(tokens["output"]) + int(tokens["reasoning"])
    if mode == "uncached":
        return (fresh + read + write) * p.input + generated * p.output
    if mode == "auto":
        return (fresh + write) * p.input + read * p.read + generated * p.output
    assert mode == "observed"
    return fresh * p.input + read * p.read + write * p.write + generated * p.output


def check_snapshot(path):
    import json

    data = json.loads(path.read_text())
    for model, source, name, ttl in (
        (HAIKU, "anthropic", "claude-haiku-5-5", "5m"),
        (TERRA, "openai", "gpt-6.1-terra", "30m"),
    ):
        rate = data[source]["models"][name]["cost"]["text"]
        threshold, normal, long = PRICES[model]
        for tier, p in enumerate((normal, long)):
            x, y = rate["input"], rate["output"]
            if tier:
                x, y = x["overrides"][0], y["overrides"][0]
                assert (
                    x["when"]["context"]["gt"]
                    == y["when"]["context"]["gt"]
                    == threshold
                )
            assert (
                price(model, threshold + tier)
                == p
                == Price(
                    x["price"] * 1000,
                    x["cache"]["read"] * 1000,
                    x["cache"]["write"][ttl] * 1000,
                    y["price"] * 1000,
                )
            )
