# Claude skill

`skills/training-debrief/SKILL.md` teaches Claude how to use this server for an athlete who is coached by
someone else: debrief a finished workout, log RPE, feeling, pain and shoes, and brief the day or the week from
the coach's plan. It works only with this MCP. It has no other dependencies and writes only to TrainingPeaks.

The skill is in English. It tells Claude to answer in the language you write in, and its trigger phrases include
a few Ukrainian ones ("пробіг", "закінчив", "що сьогодні по плану"). Add your own to the `description` line if you
use another language.

## What it does

| Mode | Trigger | Result |
|------|---------|--------|
| Debrief | "I just finished my run" | Shows planned against actual, asks only for what TrainingPeaks lacks (RPE, feeling, pain with a place and a number, shoes), shows a draft, writes it once, reads it back |
| Day brief | "What is planned today? Is it OK to do it?" | Today's plan against fitness (CTL, ATL, TSB), logged metrics and recent RPE, with a verdict: go, go with changes, skip |
| Week brief | "How does this week look?" | Volume, hard sessions and their spacing, conflicts with what you told it, a short message you can send your coach |

It never edits, moves or deletes the coach's plan, and it does not overwrite RPE, feeling or comments that are
already stored. Use it with the [`feedback` profile](profiles.md).

## Install

Install the MCP server first, so the `tp_*` tools exist. Then pick one.

### Claude Code: as a plugin (updates with the repository)

```text
/plugin marketplace add sqerison/trainingpeaks-mcp
/plugin install trainingpeaks-debrief@trainingpeaks-mcp
```

Update later with `/plugin marketplace update trainingpeaks-mcp`.

### Claude Code: as a project skill

```bash
mkdir -p .claude/skills/training-debrief
curl -L -o .claude/skills/training-debrief/SKILL.md \
  https://raw.githubusercontent.com/sqerison/trainingpeaks-mcp/main/skills/training-debrief/SKILL.md
```

Use a release tag instead of `main` to pin a version.

### claude.ai and Claude Desktop

Download the zip from the latest release and upload it under Settings, Capabilities, Skills:

<https://github.com/sqerison/trainingpeaks-mcp/releases/latest/download/training-debrief.zip>

claude.ai has no "install from URL", so after a new release download the zip again and upload it over the old
one.

### Other agents

The file is plain Markdown with a YAML header. Paste the body into the agent's instructions, and keep the
tool names, which are the server's own.

## Releases

Pushing a tag such as `v0.2.0` runs two workflows:

- `release.yml` zips `skills/training-debrief/` and attaches `training-debrief.zip` to a GitHub Release. The
  `latest/download` link above always points at the newest one.
- `docker.yml` builds and pushes the multi-architecture image to `ghcr.io/sqerison/trainingpeaks-mcp` with the
  tags `latest`, `0.2.0`, `0.2` and `sha-...`.

Bump `version` in `.claude-plugin/plugin.json` in the same commit, so plugin users see the update.
