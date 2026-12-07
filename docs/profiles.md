# Tool profiles

`TP_MCP_PROFILE` (environment or `.env`) chooses which tools the server lists.

| Profile | What the AI can do |
|---------|--------------------|
| `full` (default) | Everything: create, update and delete workouts, events, plans, zones, gear |
| `feedback` | Read everything. Write only the tools below |

## The `feedback` profile

Meant for an athlete whose coach writes the plan. The AI reads the calendar and the completed
workouts, then records how the session went. It cannot delete a workout, move a session, change zones
or apply a plan.

| Write tool | What it changes |
|------------|-----------------|
| `tp_log_workout_feedback` | RPE (0-10), feeling (0-10), the athlete comment, shoe and bike. Nothing else on the workout, no date, no structure, no planned values |
| `tp_add_workout_comment` | Adds a comment to the shared thread with the coach |
| `tp_set_workout_note` | Private note on the workout |
| `tp_log_metrics` | Weight, HRV, sleep and similar daily metrics |
| `tp_create_equipment`, `tp_update_equipment` | Shoes and bikes |
| `tp_refresh_auth` | Sign in again |

`tp_download_workout_file` is also left out of this profile: it writes to a path chosen by the caller, which a read-only profile must not allow. Tools outside the profile are not listed. If a client calls one anyway, the server answers
`UNKNOWN_TOOL`. Deleting equipment is also out of the profile.

`tp_log_workout_feedback` exists because `tp_update_workout` can rewrite a whole planned workout. The
feedback tool sends only the three fields and the equipment ids, so a mistaken call cannot touch what
the trainer planned.

## Choosing

| You are | Profile |
|---------|---------|
| Coached by someone else, using the AI as an assistant | `feedback` |
| Public or shared deployment | `feedback`, always |
| Your own coach, building and moving sessions by chat | `full` |
