"""Keeps a fresh GitHub OIDC token in the file the Anthropic SDK exchanges.

In GitHub Actions the SDK authenticates with workload identity federation: it
exchanges the GitHub token in ANTHROPIC_IDENTITY_TOKEN_FILE for a short-lived
Anthropic access token. A GitHub token expires after about 5 minutes and can be
exchanged only once, so when the SDK re-exchanges later in a long run, the file
must hold a new one. Outside Actions this does nothing.
"""

import os
import time
from pathlib import Path

import requests

AUDIENCE = "https://api.anthropic.com"
MAX_AGE_SECONDS = 240


def refresh_if_stale() -> None:
    url = os.environ.get("ACTIONS_ID_TOKEN_REQUEST_URL")  # set only with id-token: write
    path = os.environ.get("ANTHROPIC_IDENTITY_TOKEN_FILE")
    if not url or not path:
        return
    file = Path(path)
    if file.exists() and time.time() - file.stat().st_mtime < MAX_AGE_SECONDS:
        return
    response = requests.get(url, params={"audience": AUDIENCE}, timeout=30, headers={
        "Authorization": f"Bearer {os.environ['ACTIONS_ID_TOKEN_REQUEST_TOKEN']}"})
    response.raise_for_status()
    file.write_text(response.json()["value"])  # never printed: it is a credential
