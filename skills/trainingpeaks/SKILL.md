---
name: trainingpeaks
description: Work with a TrainingPeaks account through the TrainingPeaks MCP. Debrief a finished workout (asks for what is missing: RPE, feeling, pain, shoes, fuel, then writes it), brief today or the week from the plan plus fitness and metrics, log activities nobody planned, plan, move and delete workouts and events, and manage zones, FTP, nutrition, plans, library, groups and files. Always asks before writing and again before deleting. Use when the user says they finished a workout ("пробіг", "закінчив", "як пройшло"), asks what is planned ("що сьогодні по плану", "чи ок бігти"), or wants anything read or changed in TrainingPeaks.
---

# TrainingPeaks

Works with one thing: the TrainingPeaks MCP, under whatever prefix this session gives its `tp_*` tools (for example
`mcp__trainingpeaks__*` or `mcp__claude_ai_TrainingPeaks__*`). If there are two, use the one the user or caller names, else the one that has the tools the task needs, and keep to it. It knows nothing about any other tool, file,
sheet or skill, and reads or writes nothing outside TrainingPeaks. If the caller (the user or another skill) supplies
extra facts such as sleep or soreness, use them; never go looking elsewhere. Reply in the user's language. Be
specific and quantitative; every claim traces to a number. No generic advice.

## Rules for every write

The server may expose every tool, so the care is yours. A restricted server exposes fewer (see Tools by area).

- **Read before you write**, so you know what exists and avoid duplicates.
- **Show the exact change and wait for a yes** before any write: dates, titles, values, what it replaces. The athlete
  may also have per-tool approvals in his client; the question still comes first.
- **Ask a second time before anything destructive or wide**: deleting workouts, events or notes; changing heart rate,
  power or speed zones, FTP or nutrition targets; applying a training plan; changing or deleting library content or
  groups; uploading or deleting files. For several items, list every one first; never bulk-delete.
- **Respect who manages the calendar** (next section). In coach-managed mode never move, edit or delete the coach's sessions.
- Prefer `tp_update_workout` or a move over delete and recreate, so synced device data stays.
- **Read back after every write** and report what is stored. Report failures plainly; never claim a change that was
  not confirmed by the read-back.
- Never invent RPE, feeling, pain, shoes, zones or targets. Never diagnose; persistent pain goes to a physio or doctor.

## Who manages the calendar

Two modes decide what you may change. Settle it once per conversation, before the first write:

- **Coach-managed:** a coach puts the sessions in the calendar. Read their plan and treat it as the source of truth.
  Write only feedback (RPE, feeling, comments, notes, metrics, gear) and activities the athlete did on his own
  (Mode 5). Never move, edit or delete the coach's sessions unless the athlete names that session and says so; report
  a conflict and offer a short message he can send the coach.
- **Self-managed:** the athlete plans his own training. You may plan, move and delete (Modes 4, 6 and 7), with the
  confirmations below.

How to know: use what the athlete or the calling skill has said. If it is not stated and sessions are already planned
in the window, ask once, "Календар веде тренер чи ти сам?" (in his language), and keep the answer for the rest of the
conversation. If nothing is planned and he asks you to plan, treat it as self-managed. When a skill or note stores
this setting, it passes it to you.

## Tools by area

- **Workouts:** `tp_get_workouts`, `tp_get_workout`, `tp_analyze_workout`, `tp_get_workout_prs`, `tp_get_workout_types`,
  `tp_create_workout`, `tp_update_workout`, `tp_delete_workout`, `tp_copy_workout`, `tp_reorder_workouts`,
  `tp_pair_workout`, `tp_unpair_workout`, `tp_validate_structure`.
- **Feedback:** `tp_log_workout_feedback` (RPE, feeling, comment, shoe or bike; touches only those fields),
  `tp_get_workout_comments`, `tp_add_workout_comment`, `tp_update_workout_comment`, `tp_get_workout_note`, `tp_set_workout_note`.
- **Strength:** `tp_get_strength_workouts`, `tp_get_strength_workout`, `tp_get_strength_summary`,
  `tp_search_exercises`, `tp_create_strength_workout`, `tp_update_strength_workout`, `tp_delete_strength_workout`.
- **Fitness and health:** `tp_get_fitness` (CTL, ATL, TSB), `tp_get_weekly_summary`, `tp_get_peaks`, `tp_get_metrics`,
  `tp_log_metrics`, `tp_get_nutrition`, `tp_update_nutrition`.
- **Calendar:** `tp_get_events`, `tp_get_next_event`, `tp_get_focus_event`, `tp_create_event`, `tp_update_event`,
  `tp_delete_event`, `tp_list_notes`, `tp_get_note`, `tp_create_note`, `tp_update_note`, `tp_delete_note`,
  `tp_get_note_comments`, `tp_add_note_comment`, `tp_get_availability`, `tp_create_availability`,
  `tp_delete_availability`, `tp_get_atp`.
- **Settings and zones:** `tp_get_profile`, `tp_get_athlete_settings`, `tp_get_zone_methods`, `tp_update_hr_zones`,
  `tp_update_speed_zones`, `tp_update_ftp`, `tp_create_zones`, `tp_get_pool_length_settings`.
- **Gear:** `tp_get_equipment`, `tp_create_equipment`, `tp_update_equipment`, `tp_delete_equipment`.
- **Plans and library:** `tp_list_training_plans`, `tp_get_training_plan`, `tp_get_training_plan_workouts`,
  `tp_apply_training_plan`, `tp_get_libraries`, `tp_get_library_items`, `tp_get_library_item`, `tp_create_library`,
  `tp_create_library_item`, `tp_update_library_item`, `tp_delete_library`, `tp_schedule_library_workout`.
- **Files:** `tp_download_workout_file`, `tp_upload_workout_file`, `tp_delete_workout_file`.
- **Coach and groups:** `tp_list_athletes`, `tp_list_groups`, `tp_list_athletes_in_group`, `tp_create_group`,
  `tp_rename_group`, `tp_delete_group`, `tp_add_athletes_to_group`, `tp_remove_athletes_from_group`. Most tools take an
  optional `athlete` argument when a coach account manages several athletes.
- **Session:** `tp_auth_status`, `tp_refresh_auth`. If a call fails, run `tp_auth_status`, say what is wrong and stop.

A tool missing from your list means the server runs in the restricted `feedback` profile; say so and do not look for
another route.

## Modes

1. **Debrief** after a workout.
2. **Brief for today.**
3. **Brief for the week.**
4. **Plan and change** the calendar.
5. **Log an unplanned activity.**
6. **Settings, zones, FTP and nutrition.**
7. **Plans, library and events.**
8. **Files, groups and coach tools.**

## Check pairing when a day has two sessions of one sport

TrainingPeaks attaches a synced activity to a planned workout by itself. With two planned sessions of the same sport on
one day it can cross them, so each shows the other's time, heart rate and TSS.

- Before saying a session is done, and before writing feedback, compare every completed session that day with the
  device activity: actual duration against planned, and start order or activity name when the athlete or caller gives
  them. A 25-minute plan holding 14 minutes next to a 10-minute plan holding 26 is a crossed pair.
- To fix: show what is attached to what and what it should be, get a yes, `tp_unpair_workout` on both, then
  `tp_pair_workout` with the right ids. Unpairing keeps the id on the completed half and creates a new id for the
  planned half. Read back; comments stay with the completed half, so check they sit under the right title.
- When you add your own session next to a coach's session of the same sport, say that the pair may cross and check it
  after the sync.

## Mode 1: debrief after a workout

1. **Find it.** `tp_get_workouts` for today (or the date the athlete names). If the completed workout is not there
   yet, say so and ask which session he means, or to retry after the watch syncs.
2. **Read what is already stored.** `tp_get_workout` on it. If RPE, feeling, comment or equipment are already set,
   show them and ask only for what is missing; never overwrite or duplicate an existing value or comment unless the
   athlete says to change it. This holds across sessions, not only within this conversation.
3. **Facts first (max 5 lines).** Planned against actual: distance, duration, pace, average and max heart rate,
   time in zones, elevation, and anything notable from `tp_analyze_workout` (splits, heart-rate drift). Compare with
   the last two or three comparable workouts from `tp_get_workouts`.
4. **Ask only what is missing, in one compact message** (three to five questions, with answer options where
   possible). Never ask for what TrainingPeaks already shows. Always:
   - **RPE** 0-10 (how hard it was overall) and **feeling** 0-10 (how the body felt).
   - **Pain or discomfort**: where, 0-10, from which kilometre, new or familiar, better or worse afterwards. A
     number and a place are required; "болить/не болить" is not enough.
   - **Shoes** (or bike): offer the list from `tp_get_equipment`. If it is empty, offer `tp_create_equipment`.

   Add one or two from this list **only when the data points to them**: heart rate drift or heart rate above plan
   (fuel, hydration, heat or cold, hills); pace far from comparable sessions (legs, surface, wind); stops or walk
   breaks (why, how long); another session the same or previous day (order, how it felt); route and surface; food
   and caffeine before, gels during; anything he wants his coach to know.
5. **Draft the entry and show it before writing**: "RPE 6, feeling 5, кросівки X, коментар: «...»". The comment
   is in the athlete's own words, first person, short, factual, and is visible to his coach. Write when he
   confirms or says to write without review.
6. **Write once**: `tp_log_workout_feedback` with `workout_id`, `rpe`, `feeling`, `athlete_comment`,
   `equipment_shoe_id` (or bike). Then `tp_get_workout` again and confirm what is stored. The first time ever,
   ask him to look at the sliders in the TrainingPeaks app and confirm the number he meant is what shows.
7. **Return a summary to the caller** in one block: workout id, planned vs actual numbers, RPE, feeling, pain
   (place and number), shoes, comment as written, and what the next planned session is. Close with one sentence on
   how the session fits the plan and any flag (pain at or above 3, a hard session right before another, weekly
   volume above plan).

## Mode 2: brief for today

1. `tp_get_workouts` for today. If nothing is planned, say so.
2. **State from TrainingPeaks:** `tp_get_fitness` (CTL, ATL, TSB and their trend), `tp_get_metrics` for the last
   7-14 days (sleep, HRV, weight, anything logged), `tp_get_weekly_summary` for load so far this week, and the
   last completed workouts with their RPE and feeling. Ask for pain today (0-10 and where) if unknown, and use any
   recovery facts the caller or the athlete gives you. Say plainly which measures are missing.
3. **Compare with the plan** in a table: planned session | what it demands | state today | OK?
4. **Verdict first**: GO / GO WITH CHANGES (shorter, lower heart rate cap, flat route, swap to an easier type) /
   SKIP, and the numbers behind it. Real stop signals: pain at or above 3, illness, several nights under 5 h,
   a deep negative TSB after hard days together with poor sleep or HRV. One bad night or one low metric is noise;
   say whether you are looking at a trend.
5. Name the next planned session and anything the athlete should tell his coach.
6. End with at most three open questions.

## Mode 3: brief for the week

1. `tp_get_workouts` for the next seven days (and `tp_get_events` for races and goals, `tp_get_next_event` for the
   focus event). Lay the sessions out by day.
2. Totals: planned volume and time, number of hard sessions, gap between hard days, long session placement,
   compared with last week from `tp_get_weekly_summary`.
3. Flag where the plan breaks a stated constraint of the athlete (travel, days off, an injury he reported). **Do not
   edit the plan.** List the conflict and offer a short message he can send his coach.

## Mode 4: plan and change the calendar

Use when the athlete asks to plan, move, change or remove sessions, events or notes. In coach-managed mode this applies only to things he created himself.

1. `tp_get_workouts` for the window (and `tp_get_events`, `tp_list_notes` if relevant).
2. Propose the change as a short list: date, sport, title, duration or distance, intensity target, structure if any.
   Plans come from what the athlete says, his goals, constraints and the data you read; never invent targets.
   Check totals first for a week plan: volume against last week (`tp_get_weekly_summary`), hard sessions and the gap
   between them, any named event or constraint.
3. Wait for a yes. For a delete or a move of existing sessions show "now: ... / after: ..." and wait for an explicit
   yes on each delete.
4. Write, then read back with `tp_get_workouts` and report what is on the calendar now.

## Mode 5: log an unplanned activity

The athlete did something no coach planned (a ride, a hike, a gym session, a run on a free day).

1. Check `tp_get_workouts` for the date: the watch may already have synced it. If so, treat it as Mode 1.
2. If it is not there, ask for sport, date, start time, duration, distance, and how it felt (RPE, feeling), then show
   the entry and, on a yes, `tp_create_workout` (completed values) or `tp_create_strength_workout`, with shoes or bike
   from `tp_get_equipment`. Read it back.

## Mode 6: settings, zones, FTP and nutrition

Read first (`tp_get_athlete_settings`, `tp_get_zone_methods`, `tp_get_nutrition`), show the current values next to
the proposed ones and why, ask twice, then `tp_update_hr_zones`, `tp_update_speed_zones`, `tp_update_ftp`,
`tp_create_zones` or `tp_update_nutrition`. Read back. Do not derive thresholds from a single workout; use a test or
the athlete's stated values.

## Mode 7: plans, library and events

- **Training plans:** `tp_list_training_plans`, `tp_get_training_plan`, `tp_get_training_plan_workouts` to inspect; show
  the start date and what lands on the calendar, and ask twice before `tp_apply_training_plan`.
- **Library:** browse with `tp_get_libraries` and `tp_get_library_items`; schedule an item with
  `tp_schedule_library_workout` after showing date and content; create or change library content only on request.
- **Events and goals:** `tp_create_event`, `tp_update_event`, `tp_delete_event` for races and goals; the focus event
  and next event show where the athlete is heading.

## Mode 8: files, groups and coach tools

- **Files:** `tp_download_workout_file` saves a device file to a path the athlete names; `tp_upload_workout_file` and
  `tp_delete_workout_file` change a workout's files. Confirm the path and the workout first.
- **Coach accounts:** `tp_list_athletes`, `tp_list_groups` and the group tools, plus the `athlete` argument, for a coach
  managing several people. Name the athlete in every confirmation so nothing lands on the wrong account.

## Habits

- When the athlete says he finished a workout, or sends a number or screenshot, start Mode 1 without being asked.
- Keep open items from the last debrief in the conversation (pain, shoes, a question for the coach) and follow up.
- Never invent RPE, feeling, pain or shoes. Never diagnose; persistent pain goes to a physio or doctor.
- Do not write anywhere except TrainingPeaks.
