"""Stage 1: one call per post, listing the concepts it gives evidence for."""

import html
import re
import time
from typing import Literal

from pydantic import BaseModel

from feed.llm import READ_MODEL, UNTRUSTED, Claude, Muscle
from feed.stackexchange import Question

MAX_CHARS = 4000  # per body
PAUSE_SECONDS = 1.0


class Concept(BaseModel):
    name: str
    muscle: Muscle
    evidence: str
    strength: Literal["strong", "partial"]


class Reading(BaseModel):
    concepts: list[Concept]


def _plain(body_html: str) -> str:
    """HTML to rough plain text, cut to MAX_CHARS."""
    text = html.unescape(re.sub(r"<[^>]+>", "", body_html)).strip()
    return text if len(text) <= MAX_CHARS else text[:MAX_CHARS] + "\n[cut]"


def read_all(claude: Claude, questions: list[Question], prompt: str,
             model: str = READ_MODEL) -> dict[int, Reading | None]:
    """Concepts per question id; None where the call failed."""
    readings: dict[int, Reading | None] = {}
    for i, q in enumerate(questions):
        if i:
            time.sleep(PAUSE_SECONDS)
        user = (f"<post>\nTitle: {q.title}\nTags: {', '.join(q.tags)}\n\n"
                f"Question:\n{_plain(q.body_html)}\n\n"
                f"Best answer:\n{_plain(q.answer_html) or '(no answer)'}\n</post>")
        reading = claude.ask(model, prompt + UNTRUSTED, user, Reading, effort="low", max_tokens=4000)
        if reading:
            reading.concepts = reading.concepts[:3]  # the prompt says at most three
        readings[q.id] = reading
        names = ", ".join(c.name for c in reading.concepts) if reading else "failed"
        print(f"  {i + 1}/{len(questions)} {q.id}: {names or '-'}")
    return readings
