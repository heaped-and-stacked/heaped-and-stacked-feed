"""Stage 2: one call that merges this run's concepts and picks about five."""

import json

from pydantic import BaseModel

from feed.llm import GROUP_MODEL, Claude, Muscle
from feed.reading import Reading


class Pick(BaseModel):
    concept: str
    muscle: Muscle
    why: str
    post_ids: list[int]


class Grouping(BaseModel):
    picks: list[Pick]


def group(claude: Claude, readings: dict[int, Reading | None], earlier: list[str],
          prompt: str) -> list[Pick]:
    """earlier: concepts picked in earlier weeks (from past issues)."""
    notes = [{"post_id": pid, **c.model_dump()}  # ** spreads a dict into another
             for pid, r in readings.items() if r for c in r.concepts]
    if not notes:
        return []
    user = (f"This week's concepts, one per post they came from:\n"
            f"{json.dumps(notes, indent=1)}\n\n"
            f"Concepts picked in earlier weeks:\n"
            f"{json.dumps(earlier) if earlier else '(none yet)'}")
    grouping = claude.ask(GROUP_MODEL, prompt, user, Grouping, effort="medium", max_tokens=16000)
    if not grouping:
        return []
    # The model only names ids; links come from our own data, so it can't invent one.
    for p in grouping.picks:
        # dict.fromkeys drops repeats and keeps order, like a LinkedHashSet
        p.post_ids = [pid for pid in dict.fromkeys(p.post_ids) if pid in readings]
    return [p for p in grouping.picks if p.post_ids]
