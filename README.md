# heaped-and-stacked-feed

Weekly feed of Stack Overflow questions, read for concepts worth practising in
Heaped & Stacked curation sittings.

## What a run does

1. Fetches top-voted questions, all-time and from the past week, for the tags
   in `config/tags.toml`, with each question's accepted or top answer. Posts
   delivered by earlier runs are skipped.
2. Claude Haiku reads each post and lists the concepts it gives evidence for
   (`config/reading.md`).
3. Claude Sonnet merges the concepts across posts and earlier weeks and picks
   about five (`config/grouping.md`).
4. Opens one issue per pick, with its Stack Overflow references, and a weekly
   digest of every post read.

The issues are the feed's memory: each ends with a hidden marker listing the
question ids it delivered. Closing an issue doesn't change that.

Stack Overflow content is CC BY-SA 4.0. The issues link to it; they don't copy it.

## Working through the feed

- **Pick issue:** decide whether it's worth an exercise.
  - Used (a new exercise, or an existing one improved): close as **completed**.
  - Not worth it: close as **not planned**, ideally with a one-line comment
    on why (for example "already in the gym").

  The next runs read these verdicts and lean towards concepts like the used
  ones and away from the skipped ones.
- **Digest:** a menu of the week. Tick the posts you used, close it when done.
  If a tag keeps showing up under "Tags worth tracking?", add it to
  `config/tags.toml`.
- **Never delete feed issues.** They are the memory: a deleted issue's posts
  come back.

## Configuration

- `config/tags.toml`: tracked and excluded tags, posts per tag, the cost cap.
- `config/reading.md`, `config/grouping.md`, `config/muscles.md`: the prompts.

## Running

The workflow runs every Monday at 06:23 UTC and from **Actions → Weekly feed → Run workflow**.
It authenticates to Claude with workload identity federation (a GitHub OIDC
token exchanged for a short-lived Anthropic token), so no API key is stored.

Locally, with [uv](https://docs.astral.sh/uv/):

```powershell
$env:ANTHROPIC_API_KEY = Read-Host -MaskInput "Key"
uv run feed --dry-run   # writes the issues to out/ instead of opening them
```

With `$env:GITHUB_TOKEN = gh auth token` set, a dry run also reads past issues.
