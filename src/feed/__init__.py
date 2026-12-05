"""Entry point: `uv run feed` (opens issues) or `uv run feed --dry-run` (writes out/)."""

import argparse
import os
import tomllib
from datetime import date
from pathlib import Path

from feed import render
from feed.github import FEED_LABEL, PICK_LABEL, GitHub, History
from feed.grouping import group
from feed.llm import Claude
from feed.reading import read_all
from feed.stackexchange import fetch

ROOT = Path(__file__).parents[2]
CONFIG = ROOT / "config"
DEFAULT_REPO = "heaped-and-stacked/heaped-and-stacked-feed"


def _prompt(*names: str) -> str:  # *names: varargs, like String... in Java
    return "\n\n".join((CONFIG / n).read_text(encoding="utf-8") for n in names)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true",
                        help="write the issues to out/ instead of opening them")
    args = parser.parse_args()

    with open(CONFIG / "tags.toml", "rb") as f:
        cfg = tomllib.load(f)

    # GITHUB_TOKEN and GITHUB_REPOSITORY are set by GitHub Actions.
    # Locally: $env:GITHUB_TOKEN = gh auth token
    token = os.environ.get("GITHUB_TOKEN")
    github = GitHub(os.environ.get("GITHUB_REPOSITORY", DEFAULT_REPO), token) if token else None
    if not github and not args.dry_run:
        raise SystemExit("GITHUB_TOKEN is not set (use --dry-run to write files instead)")
    history = github.history() if github else History(set(), [])
    print(f"History: {len(history.delivered)} delivered posts, {len(history.earlier_picks)} picks")

    result = fetch(cfg["tracked"], excluded=set(cfg["excluded"]), delivered=history.delivered,
                   all_time_per_tag=cfg["all_time_per_tag"],
                   this_week_per_tag=cfg["this_week_per_tag"],
                   this_week_min_score=cfg["this_week_min_score"])
    questions = result.questions[:cfg["max_questions"]]
    by_id = {q.id: q for q in questions}
    claude = Claude()

    print(f"Reading {len(questions)} posts")
    readings = read_all(claude, questions, _prompt("reading.md", "muscles.md"))
    print("Grouping")
    picks = group(claude, readings, earlier=history.earlier_picks,
                  prompt=_prompt("grouping.md", "muscles.md"))
    print(claude.cost_line())

    week = date.today().isoformat()
    out = ROOT / "out" / week
    if args.dry_run:
        out.mkdir(parents=True, exist_ok=True)

    numbered = []
    for i, p in enumerate(picks, start=1):
        title, body = render.pick_issue(p, by_id)
        labels = [FEED_LABEL, PICK_LABEL, f"muscle:{p.muscle}"]
        if args.dry_run:
            (out / f"pick-{i}.md").write_text(f"# {title}\n\n{body}", encoding="utf-8")
            number = i  # placeholder: real issue numbers exist only on GitHub
        else:
            number = github.create_issue(title, body, labels)
        numbered.append((number, p))
        print(f"Pick #{number}: {title}")

    title, body = render.digest(week, questions, readings, numbered, result.untracked_tags,
                                cfg["hint_count"], claude.cost_line())
    if args.dry_run:
        (out / "digest.md").write_text(f"# {title}\n\n{body}", encoding="utf-8")
        print(f"Wrote {out}")
    else:
        print(f"Digest #{github.create_issue(title, body, [FEED_LABEL, 'digest'])}")
