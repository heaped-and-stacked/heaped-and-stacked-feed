"""Entry point: `uv run feed`."""

import tomllib
from pathlib import Path

from feed.scoring import score_all
from feed.stackexchange import fetch

CONFIG = Path(__file__).parents[2] / "config"


def main() -> None:
    with open(CONFIG / "tags.toml", "rb") as f:
        cfg = tomllib.load(f)
    criteria = (CONFIG / "criteria.md").read_text(encoding="utf-8")

    result = fetch(cfg["tracked"], excluded=set(cfg["excluded"]), delivered=set(),
                   all_time_per_tag=cfg["all_time_per_tag"],
                   this_week_per_tag=cfg["this_week_per_tag"],
                   this_week_min_score=cfg["this_week_min_score"])
    questions = result.questions[:cfg["max_questions"]]
    print(f"Scoring {len(questions)} questions")
    scores = score_all(questions, criteria)

    def rank(q):  # failed scores sort last
        s = scores.get(q.id)
        return (s.score if s else 0, q.score)

    for q in sorted(questions, key=rank, reverse=True):
        s = scores.get(q.id)
        head = f"{s.score} {s.muscle:<18}" if s else "- (failed)          "
        print(f"{head} {q.title}\n    {s.why if s else ''}\n    {s.exercise_angle if s else ''}")
    print("\nUntracked tags:", result.untracked_tags.most_common(cfg["hint_count"]))
