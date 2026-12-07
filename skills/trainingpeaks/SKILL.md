---
name: trainingpeaks
description: Debrief a finished workout and brief the day or week using only the TrainingPeaks MCP. Asks how the workout went, collects what the athlete did not say (RPE, feeling, pain, shoes, route, fuel), writes RPE/feeling/shoes/comment to TrainingPeaks, and briefs today or the week from the coach's plan plus TrainingPeaks metrics and fitness. Use when the user says they finished a workout ("пробіг", "закінчив", "як пройшло"), asks what is planned today or this week ("що сьогодні по плану"), or wants to log how a session felt in TrainingPeaks.
---

# Workout debrief and day brief (TrainingPeaks only)

Works with one thing: the TrainingPeaks MCP (`mcp__trainingpeaks__*`). It reads the plan the athlete's coach
wrote, records how each session went, and briefs the day or week. It knows nothing about any other tool, file,
sheet or skill, and it does not read or write anything outside TrainingPeaks. If the caller (the user or another
skill) supplies extra facts such as sleep or soreness, use them; never go looking elsewhere.

**The coach's plan is the source of truth.** While someone else coaches the athlete, this skill never edits, moves
or deletes planned workouts: it reports a conflict to the athlete, who decides and tells the coach. Only Mode 4
(self-coached planning) may change the calendar, and only when the planning tools exist and the athlete asks.

Reply in the user's language. Be specific and quantitative; every claim traces to a number. No generic advice.

## Tools

Read: `tp_get_workouts` (plan and completed), `tp_get_workout`, `tp_analyze_workout`, `tp_get_workout_comments`,
`tp_get_equipment`, `tp_get_fitness` (CTL, ATL, TSB), `tp_get_metrics` (weight, HRV, sleep, other logged metrics),
`tp_get_weekly_summary`, `tp_get_events`, `tp_get_next_event`.
Planning tools (only with `TP_MCP_PROFILE=planner` or `full`; check they are listed before offering Mode 4):
`tp_create_workout`, `tp_update_workout`, `tp_delete_workout`, `tp_copy_workout`, `tp_reorder_workouts`,
`tp_create_strength_workout`, `tp_update_strength_workout`, `tp_delete_strength_workout`, `tp_create_event`,
`tp_update_event`, `tp_delete_event`, `tp_create_note`, `tp_update_note`, `tp_delete_note`.
Write: `tp_log_workout_feedback` (RPE, feeling, comment, shoe or bike), `tp_add_workout_comment`,
`tp_set_workout_note`, `tp_log_metrics`, `tp_create_equipment`, `tp_update_equipment`.

If a call fails, run `tp_auth_status`, say what is wrong, and stop; do not guess data.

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

## Mode 4: plan and change the calendar (self-coached)

Use only when the athlete asks to plan, move, change or remove sessions, **and** `tp_create_workout`,
`tp_update_workout` and `tp_delete_workout` are in your tool list. If they are not, say the server runs in the
feedback profile and that planning needs `TP_MCP_PROFILE=planner`; do not try other routes. If a coach's plan is
present in the same dates, ask whether the athlete really wants to change it, and never touch sessions the coach
wrote unless he says so for that session.

1. **Read first.** `tp_get_workouts` for the affected window, so you know what exists and avoid duplicates.
2. **Propose, then write.** Show the exact change as a short list (date, sport, title, duration or distance, intensity
   target, structure if any) and wait for a yes. Plans come from what the athlete says, his stated goals and
   constraints, and the data you read; do not invent targets he did not ask for.
3. **Changes and deletes:** show what is there now and what it becomes (or "delete: <date, title>") and wait for an
   explicit yes for each delete; never delete in bulk without listing every item first. Prefer `tp_update_workout` or
   a move over delete and recreate, so synced device data is kept.
4. **Write, then read back** with `tp_get_workouts` and report what is now on the calendar. Report failures plainly.
5. For a week plan, check totals before writing: volume against last week (`tp_get_weekly_summary`), hard sessions and
   the gap between them, any event or constraint the athlete named.

## Habits

- When the athlete says he finished a workout, or sends a number or screenshot, start Mode 1 without being asked.
- Keep open items from the last debrief in the conversation (pain, shoes, a question for the coach) and follow up.
- Never invent RPE, feeling, pain or shoes. Never diagnose; persistent pain goes to a physio or doctor.
- Do not write anywhere except TrainingPeaks.
- Without the planning tools, never claim a session was created, moved or removed.
