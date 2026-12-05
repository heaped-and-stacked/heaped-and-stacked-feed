"""The feed's memory and output: issues in this repository.

Every issue the feed opens ends with a hidden marker listing the Stack Overflow
question ids it delivered, so a later run can skip them, open or closed.
"""

import re
from dataclasses import dataclass

import requests

API = "https://api.github.com"
FEED_LABEL = "feed"
PICK_LABEL = "pick"
MARKER = re.compile(r"<!-- feed-ids: ([\d,]*) -->")


def marker(ids: list[int]) -> str:
    return f"<!-- feed-ids: {','.join(map(str, ids))} -->"


@dataclass
class History:
    delivered: set[int]
    earlier_picks: list[str]  # "title (verdict)" for every past pick, newest first


def _verdict(issue: dict) -> str:
    """How the curator closed the pick: GitHub's state_reason, in plain words."""
    if issue["state"] == "open":
        return "not reviewed yet"
    return {"completed": "used", "not_planned": "skipped by the curator"}.get(
        issue.get("state_reason"), "closed")


class GitHub:
    def __init__(self, repo: str, token: str) -> None:
        self.repo = repo
        self.session = requests.Session()  # reuses the connection and headers
        self.session.headers.update({
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        })

    def history(self) -> History:
        delivered: set[int] = set()
        picks: list[str] = []
        url = f"{API}/repos/{self.repo}/issues"
        params = {"labels": FEED_LABEL, "state": "all", "per_page": 100,
                  "sort": "created", "direction": "desc"}
        while url:  # GitHub pages with a Link header; requests parses it into .links
            response = self.session.get(url, params=params, timeout=30)
            response.raise_for_status()
            for issue in response.json():
                if m := MARKER.search(issue.get("body") or ""):
                    delivered.update(int(i) for i in m.group(1).split(",") if i)
                if any(label["name"] == PICK_LABEL for label in issue["labels"]):
                    picks.append(f"{issue['title']} ({_verdict(issue)})")
            url = response.links.get("next", {}).get("url")
            params = None  # the next URL already carries them
        return History(delivered, picks)

    def create_issue(self, title: str, body: str, labels: list[str]) -> int:
        """Returns the new issue's number. Labels that don't exist yet are created."""
        response = self.session.post(f"{API}/repos/{self.repo}/issues", timeout=30,
                                     json={"title": title, "body": body, "labels": labels})
        response.raise_for_status()
        return response.json()["number"]
