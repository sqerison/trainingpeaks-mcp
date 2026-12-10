# Claude skill

`skills/trainingpeaks/SKILL.md` teaches Claude how to use this server: debrief finished workouts, brief the day or
the week, plan and change the calendar, log unplanned activities, and manage zones, plans, libraries and files.
It works only with this MCP and writes only to TrainingPeaks.

The skill is in English. It tells Claude to answer in the language you write in, and its trigger phrases include
a few Ukrainian ones ("пробіг", "закінчив", "що сьогодні по плану"). Add your own to the `description` line if you
use another language.

## What ships with the server

The server sends a short set of core rules (`src/tp_mcp/data/instructions.md`, about 2.5 KB) to every client when it
connects, over the standard MCP `instructions` field. That works for the remote connector in claude.ai too, so the
safety rules travel with the MCP: read before write, show the change and wait for a yes, ask twice before anything
destructive, read back after every write, respect a coach-managed calendar, and how to verify comments.

A connector carries tools and these instructions only. It cannot carry a skill. The full workflows below (debrief, day
and week briefs, planning) still need the skill installed separately, as described under Install.

## What it does

| Mode | Ask | Result |
|------|-----|--------|
| 1. Debrief | "I just finished my run" | Planned against actual, asks only for what TrainingPeaks lacks (RPE, feeling, pain with a place and a number, shoes), shows a draft, writes it once, reads it back |
| 2. Today | "What is planned today? Is it OK?" | Today's plan against fitness (CTL, ATL, TSB), logged metrics and recent RPE, verdict: go, go with changes, skip |
| 3. Week | "How does this week look?" | Volume, hard sessions and spacing, conflicts with what you told it, a message for your coach |
| 4. Plan and change | "Plan next week", "move Thursday", "remove that session" | Reads the calendar, proposes, writes on a yes, reads back |
| 5. Unplanned activity | "I also rode 40 km yesterday" | Checks it has not synced, then logs it with how it felt and the gear |
| 6. Settings | "Update my zones", "set FTP to 250" | Shows current against proposed, asks twice, writes, reads back |
| 7. Plans and library | "Apply this plan", "schedule that workout" | Shows what lands on the calendar before applying |
| 8. Files, groups, coach | "Download the FIT file", "add an athlete to a group" | Confirms the path or the athlete first |

All 87 tools are available to it. It first settles who manages the calendar: **coach-managed** (it reads the coach's plan and writes only feedback and your own activities) or **self-managed** (it plans, moves and deletes with your confirmation). It asks once if it is not stated. The skill is the safety layer: it reads before writing, shows the exact
change and waits for a yes, asks again before anything destructive (deletes, zones, FTP, nutrition, applying
a plan, library and group changes, files), never touches a coach's sessions unless you name them, and reads
every write back. A test keeps the skill's tool list in step with the server.

When a day holds two planned sessions of the same sport, TrainingPeaks can attach the synced activities to the wrong
plans. The skill compares actual with planned time and, on your yes, unpairs and pairs them correctly.

Set per-tool approvals in your client as well, see [Tools and approvals](profiles.md).

## Install

Install the MCP server first, so the `tp_*` tools exist. Then pick one.

### Claude Code: as a plugin (updates with the repository)

```text
/plugin marketplace add sqerison/trainingpeaks-mcp
/plugin install trainingpeaks@trainingpeaks-mcp
```

Update later with `/plugin marketplace update trainingpeaks-mcp`.

### Claude Code: as a project skill

```bash
mkdir -p .claude/skills/trainingpeaks
curl -L -o .claude/skills/trainingpeaks/SKILL.md \
  https://raw.githubusercontent.com/sqerison/trainingpeaks-mcp/main/skills/trainingpeaks/SKILL.md
```

Use a release tag instead of `main` to pin a version.

### claude.ai and Claude Desktop

Download the zip from the latest release and upload it under Settings, Capabilities, Skills:

<https://github.com/sqerison/trainingpeaks-mcp/releases/latest/download/trainingpeaks.zip>

claude.ai has no "install from URL", so after a new release download the zip again and upload it over the old
one.

### Other agents

The file is plain Markdown with a YAML header. Paste the body into the agent's instructions, and keep the
tool names, which are the server's own.

## Releases

Pushing a tag such as `v0.2.0` runs two workflows:

- `release.yml` zips `skills/trainingpeaks/` and attaches `trainingpeaks.zip` to a GitHub Release. The
  `latest/download` link above always points at the newest one.
- `docker.yml` builds and pushes the multi-architecture image to `ghcr.io/sqerison/trainingpeaks-mcp` with the
  tags `latest`, `0.2.0`, `0.2` and `sha-...`.

Bump `version` in `.claude-plugin/plugin.json` in the same commit, so plugin users see the update.
