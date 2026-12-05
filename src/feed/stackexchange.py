"""Fetches questions and their best answer from the Stack Exchange API.

API docs: https://api.stackexchange.com/docs. No key is needed: anonymous use
allows 300 requests a day per IP, and one run makes about 30.
"""

import html
import random
import time
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone

import requests

API = "https://api.stackexchange.com/2.3"
SITE = "stackoverflow"
LANGUAGES = {"java", "c#", "python", "javascript", "typescript", "go", "c++", "c",
             "node.js", "php", "ruby", "kotlin", "scala", "rust", ".net", "spring"}


# A dataclass is Python's record: fields plus generated __init__, __eq__, __repr__.
@dataclass
class Question:
    id: int
    title: str
    link: str
    score: int
    answer_count: int
    accepted: bool
    tags: list[str]
    body_html: str
    source: str  # "all-time" or "this-week", plus the tag that found it
    accepted_answer_id: int | None = None
    answer_id: int | None = None
    answer_html: str = ""
    answer_score: int = 0
    answer_is_accepted: bool = False


@dataclass
class FetchResult:
    questions: list[Question]
    untracked_tags: Counter = field(default_factory=Counter)


def _get(path: str, **params) -> list[dict]:
    """One API call. Returns the 'items' list and honours the API's 'backoff'."""
    params |= {"site": SITE}  # |= merges dicts, like Map.putAll
    response = requests.get(f"{API}{path}", params=params, timeout=30)
    response.raise_for_status()  # throws on 4xx/5xx
    data = response.json()
    if backoff := data.get("backoff"):  # := assigns and tests in one go
        time.sleep(backoff)
    return data["items"]


def _to_question(item: dict, source: str) -> Question:
    return Question(
        id=item["question_id"],
        title=html.unescape(item["title"]),
        link=item["link"],
        score=item["score"],
        answer_count=item["answer_count"],
        accepted="accepted_answer_id" in item,
        accepted_answer_id=item.get("accepted_answer_id"),
        tags=item["tags"],
        body_html=item.get("body", ""),
        source=source,
    )


def _top_questions(tag: str, pagesize: int, fromdate: int | None = None) -> list[dict]:
    params = {"tagged": tag, "sort": "votes", "order": "desc",
              "pagesize": pagesize, "filter": "withbody"}
    if fromdate:
        params["fromdate"] = fromdate
    return _get("/questions", **params)


def _attach_answers(questions: list[Question]) -> None:
    """Adds the accepted answer, or else the top-voted one, to each question."""
    by_id = {q.id: q for q in questions}  # dict comprehension

    def keep(a: dict) -> None:
        q = by_id[a["question_id"]]
        q.answer_id, q.answer_html = a["answer_id"], a["body"]
        q.answer_score, q.answer_is_accepted = a["score"], a["is_accepted"]

    # Accepted answers by their own ids: one call per 100 (the API's id limit).
    accepted_ids = [q.accepted_answer_id for q in questions if q.accepted_answer_id]
    for start in range(0, len(accepted_ids), 100):
        chunk = ";".join(str(i) for i in accepted_ids[start:start + 100])
        for a in _get(f"/answers/{chunk}", pagesize=100, filter="withbody"):
            keep(a)

    # No accepted answer: take the single top-voted one, one call per question.
    for q in questions:
        if not q.accepted_answer_id and q.answer_count:
            for a in _get(f"/questions/{q.id}/answers", sort="votes", order="desc",
                          pagesize=1, filter="withbody"):
                keep(a)


def fetch(tracked: list[str], excluded: set[str], delivered: set[int], all_time_per_tag: int,
          this_week_per_tag: int, this_week_min_score: int) -> FetchResult:
    week_ago = int((datetime.now(timezone.utc) - timedelta(days=7)).timestamp())
    picked: dict[int, Question] = {}
    seen_tags: Counter = Counter()

    for tag in random.sample(tracked, len(tracked)):  # shuffled copy
        # All-time top: page through the top 100 and keep the first undelivered ones.
        def wanted(item: dict) -> bool:  # a function defined inside a loop: fine in Python
            return (item["question_id"] not in delivered
                    and item["question_id"] not in picked
                    and not excluded.intersection(item["tags"]))

        all_time = _top_questions(tag, 100)
        for item in [i for i in all_time if wanted(i)][:all_time_per_tag]:
            picked[item["question_id"]] = _to_question(item, f"all-time · {tag}")

        week = [i for i in _top_questions(tag, 30, fromdate=week_ago)
                if i["score"] >= this_week_min_score]
        for item in [i for i in week if wanted(i)][:this_week_per_tag]:
            picked[item["question_id"]] = _to_question(item, f"this-week · {tag}")

        for item in all_time + week:
            if not excluded.intersection(item["tags"]):
                seen_tags.update(item["tags"])

    questions = list(picked.values())
    _attach_answers(questions)

    # "concurrency;java" tracks both tags, so neither is a hint.
    tracked_names = {name for t in tracked for name in t.split(";")}
    untracked = Counter({t: n for t, n in seen_tags.items() if t not in tracked_names})
    for generic in LANGUAGES:  # language tags are never a hint
        untracked.pop(generic, None)
    return FetchResult(questions, untracked)
