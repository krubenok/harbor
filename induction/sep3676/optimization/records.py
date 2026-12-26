"""Reuse a server's existing detail schema when the implementation returns those same records."""

import csv
import json
import sys
from copy import deepcopy
from pathlib import Path

# These methods read the same self.events / self.tracks entries as the detail method.
# get_user_playlists and search_playlists return track IDs and must stay unchanged.
LISTS = (
    (
        "personal_calendar_api",
        "events",
        "get_event_details",
        ("get_events", "get_events_range"),
    ),
    (
        "spotify_api",
        "tracks",
        "get_track_details",
        ("search_tracks", "get_playlist", "get_recently_played", "get_recommendations"),
    ),
)


def describe_items(tools):
    changed = 0
    for service, field, detail, methods in LISTS:
        source = f"{service}-{detail}"
        if source not in tools:
            continue
        shape = tools[source]["outputSchema"]
        assert shape["type"] == "object" and shape["properties"]
        for method in methods:
            target = tools[f"{service}-{method}"]["outputSchema"]["properties"][field]
            assert target == {"type": "array", "items": {"type": "object"}}
            target["items"] = deepcopy(shape)
            changed += 1
    assert changed in (2, 4, 6)
    return changed


def select():
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["suite", "commit", "split", "id", "APIs", "role"])
    selected = set()
    for line in Path("replay/I-PTC/ptc_bench/data/main.jsonl").read_text().splitlines():
        task = json.loads(line)
        services = task["involved_classes"]
        if {"PersonalCalendarAPI", "SpotifyAPI"}.isdisjoint(services):
            continue
        assert task["id"] not in selected
        selected.add(task["id"])
        writer.writerow(
            [
                "PTC-Bench",
                "fa4462e5ad1ea3cde2011aaf6396de5d76da4489",
                "main",
                task["id"],
                "+".join(services),
                "records",
            ]
        )
    assert len(selected) == 29


if __name__ == "__main__":
    select()
