"""Fetches questions and their best answer from the Stack Exchange API.

API docs: https://api.stackexchange.com/docs. No key is needed: anonymous use
allows 300 requests a day per IP, and one run makes about 30.
"""

import html
import time
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone

import requests

API = "https://api.stackexchange.com/2.3"
SITE = "stackoverflow"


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
    ids = list(by_id)
    for start in range(0, len(ids), 100):  # the API takes up to 100 ids per call
        chunk = ";".join(str(i) for i in ids[start:start + 100])
        answers = _get(f"/questions/{chunk}/answers", sort="votes", order="desc",
                       pagesize=100, filter="withbody")
        for a in answers:
            q = by_id[a["question_id"]]
            better = a["is_accepted"] or (not q.answer_is_accepted and a["score"] > q.answer_score)
            if not q.answer_html or better:
                q.answer_html = a["body"]
                q.answer_score = a["score"]
                q.answer_is_accepted = a["is_accepted"]


def fetch(tracked: list[str], excluded: set[str], delivered: set[int], all_time_per_tag: int,
          this_week_per_tag: int, this_week_min_score: int) -> FetchResult:
    week_ago = int((datetime.now(timezone.utc) - timedelta(days=7)).timestamp())
    picked: dict[int, Question] = {}
    seen_tags: Counter = Counter()

    for tag in tracked:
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
    for generic in ("java", "spring"):  # always present, never a hint
        untracked.pop(generic, None)
    return FetchResult(questions, untracked)
