"""Entry point: `uv run feed`."""

import tomllib
from pathlib import Path

from feed.grouping import group
from feed.llm import Claude
from feed.reading import read_all
from feed.stackexchange import fetch

CONFIG = Path(__file__).parents[2] / "config"


def _prompt(*names: str) -> str:  # *names: varargs, like String... in Java
    return "\n\n".join((CONFIG / n).read_text(encoding="utf-8") for n in names)


def main() -> None:
    with open(CONFIG / "tags.toml", "rb") as f:
        cfg = tomllib.load(f)

    result = fetch(cfg["tracked"], excluded=set(cfg["excluded"]), delivered=set(),
                   all_time_per_tag=cfg["all_time_per_tag"],
                   this_week_per_tag=cfg["this_week_per_tag"],
                   this_week_min_score=cfg["this_week_min_score"])
    questions = result.questions[:cfg["max_questions"]]
    by_id = {q.id: q for q in questions}
    claude = Claude()

    print(f"Reading {len(questions)} posts")
    readings = read_all(claude, questions, _prompt("reading.md", "muscles.md"))
    print("Grouping")
    picks = group(claude, readings, earlier=[], prompt=_prompt("grouping.md", "muscles.md"))

    for p in picks:
        print(f"\n## {p.concept}  ({p.muscle})\n{p.why}")
        for pid in p.post_ids:
            q = by_id[pid]
            print(f"  - [{q.score}] {q.title}\n    {q.link}")
            if q.answer_id:
                tick = "accepted" if q.answer_is_accepted else "top"
                print(f"    {tick} answer [{q.answer_score}]: https://stackoverflow.com/a/{q.answer_id}")

    print("\nUntracked tags:", result.untracked_tags.most_common(cfg["hint_count"]))
    print(claude.cost_line())
