# Tools and approvals

By default the server lists **every tool**: reading, planning, zones, FTP, nutrition targets, training
plans, libraries, groups and workout files. Nothing is hidden, and you do not have to use any of it.

## Control what the AI may do: Claude's tool approvals

Approvals belong to the client, not to this server. In Claude (Desktop, Code or claude.ai) open the
connector's tool list and set the permission per tool: **Always allow** for reads, **Needs approval**
for anything that changes data (`tp_create_*`, `tp_update_*`, `tp_delete_*`, `tp_apply_training_plan`,
`tp_upload_workout_file`, and so on). Each tool also carries the standard MCP annotations
(`readOnlyHint`, `destructiveHint`), so a client can group them without a list from you.

The bundled Claude skill also asks you before it writes anything and again before it deletes.

## Optional: a restricted server

If you prefer the restriction in the server itself (a shared or public deployment, a client without
per-tool approvals), set `TP_MCP_PROFILE=feedback`:

| Profile | What the AI can do |
|---------|--------------------|
| `full` (default) | Every tool |
| `feedback` | Read everything. Write only `tp_log_workout_feedback`, `tp_add_workout_comment`, `tp_update_workout_comment`, `tp_set_workout_note`, `tp_log_metrics`, `tp_create_equipment`, `tp_update_equipment`, `tp_refresh_auth` |

`feedback` also leaves out `tp_download_workout_file`, which writes to a path chosen by the caller. Tools
outside the profile are not listed and answer `UNKNOWN_TOOL`. An unrecognised value (a typo, or the
retired `planner`) falls back to `feedback`, never to `full`.

`tp_log_workout_feedback` exists because `tp_update_workout` can rewrite a whole planned workout. It
sends only RPE, feeling, the athlete comment and the shoe or bike, so a mistaken call cannot touch what
a coach planned.
