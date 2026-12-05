"""Markdown for the pick issues and the weekly digest."""

from collections import Counter

from feed.github import marker
from feed.grouping import Pick
from feed.reading import Reading
from feed.stackexchange import Question

USAGE = ("https://github.com/heaped-and-stacked/heaped-and-stacked-feed"
         "#working-through-the-feed")
LICENCE = ("Stack Overflow content is CC BY-SA 4.0: link to it, don't copy it "
           "into exercises.")


def _reference(q: Question) -> str:
    accepted = "accepted" if q.accepted else "no accepted answer"
    line = f"- [{q.title}]({q.link}): {q.score} votes, {q.answer_count} answers, {accepted}"
    if q.answer_id:
        kind = "accepted" if q.answer_is_accepted else "top"
        line += (f"\n  - [{kind} answer](https://stackoverflow.com/a/{q.answer_id}): "
                 f"{q.answer_score} votes")
    return line


def pick_issue(p: Pick, by_id: dict[int, Question]) -> tuple[str, str]:
    """Returns (title, body)."""
    refs = "\n".join(_reference(by_id[i]) for i in p.post_ids)
    body = (f"**Muscle:** `{p.muscle}`\n\n{p.why}\n\n## References\n\n{refs}\n\n"
            f"---\n{LICENCE}\n\n{marker(p.post_ids)}")
    return p.concept, body


def digest(week: str, questions: list[Question], readings: dict[int, Reading | None],
           picks: list[tuple[int, Pick]], hints: Counter, hint_count: int,
           cost: str) -> tuple[str, str]:
    """picks: (issue number, pick). Returns (title, body)."""
    def strength(q: Question) -> int:  # 2 per strong concept, 1 per partial
        r = readings[q.id]
        return sum(2 if c.strength == "strong" else 1 for c in r.concepts) if r else 0

    def has(q: Question, level: str) -> bool:
        r = readings[q.id]
        return bool(r) and any(c.strength == level for c in r.concepts)

    strong = sorted((q for q in questions if has(q, "strong")),
                    key=lambda q: (strength(q), q.score), reverse=True)
    partial = sorted((q for q in questions if has(q, "partial") and not has(q, "strong")),
                     key=lambda q: q.score, reverse=True)
    without = [q for q in questions if readings[q.id] and not readings[q.id].concepts]
    failed = [q for q in questions if not readings[q.id]]

    def line(q: Question, box: str) -> str:
        concepts = "; ".join(f"{c.name} ({c.strength}, `{c.muscle}`)"
                             for c in readings[q.id].concepts)
        return f"- {box}[{q.title}]({q.link}) · {q.score} votes · {concepts}"

    out = [f"How to work through this: [Working through the feed]({USAGE}).\n", "## Picks\n"]
    out += [f"- #{n} {p.concept} (`{p.muscle}`)" for n, p in picks] or ["- none this week"]

    out.append("\n## Posts with strong evidence\n")
    out += [line(q, "[ ] ") for q in strong] or ["- none this week"]

    if partial:
        out.append(f"\n<details><summary>Partial evidence only: {len(partial)} posts</summary>\n")
        out += [line(q, "") for q in partial]
        out.append("\n</details>")

    if without:
        out.append(f"\n<details><summary>No concepts: {len(without)} posts</summary>\n")
        out += [f"- [{q.title}]({q.link}) · {q.score} votes" for q in without]
        out.append("\n</details>")
    if failed:  # not marked delivered: the next run tries them again
        out.append(f"\n**Failed to read, retried next run:** {len(failed)} posts")

    out.append("\n## Tags worth tracking?\n")
    out.append(", ".join(f"`{t}` ({n})" for t, n in hints.most_common(hint_count)) or "none")
    delivered = [q.id for q in questions if readings[q.id]]
    out.append(f"\n---\n{cost}\n\n{LICENCE}\n\n{marker(delivered)}")
    return f"Feed digest {week}", "\n".join(out)
