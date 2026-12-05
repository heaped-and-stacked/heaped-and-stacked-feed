"""Entry point: `uv run feed`."""

import tomllib
from pathlib import Path

from feed.stackexchange import fetch

CONFIG = Path(__file__).parents[2] / "config"


def main() -> None:
    with open(CONFIG / "tags.toml", "rb") as f:
        cfg = tomllib.load(f)

    result = fetch(cfg["tracked"], excluded=set(cfg["excluded"]), delivered=set(),
                   all_time_per_tag=cfg["all_time_per_tag"],
                   this_week_per_tag=cfg["this_week_per_tag"],
                   this_week_min_score=cfg["this_week_min_score"])

    for q in sorted(result.questions, key=lambda q: q.score, reverse=True):
        print(f"{q.score:>6}  {q.answer_count:>3} ans  {'✓' if q.accepted else ' '}  "
              f"[{q.source}] {q.title}")
    print("\nUntracked tags:", result.untracked_tags.most_common(cfg["hint_count"]))
