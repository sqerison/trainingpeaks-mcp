# Debrief workflow

How an athlete who is coached by someone else can use this server day to day. The trainer plans in
TrainingPeaks, the watch records the session and syncs to TrainingPeaks by itself, and the AI collects
the part only the athlete knows.

Use the [`feedback` profile](profiles.md). The AI can read the plan but cannot change it.

## After a workout

1. The AI reads today's workouts with `tp_get_workouts` and finds the completed one.
2. It shows the facts it already has: planned against actual distance and time, pace, heart rate,
   time in zones. It does not ask for anything the watch knows.
3. It asks only what is missing, in one short message:
    - **RPE** (0-10, how hard it was overall) and **feeling** (0-10, how the body felt)
    - **Pain or discomfort**: where, how much from 0 to 10, from which kilometre, new or familiar
    - **Shoes**: a pick from `tp_get_equipment`
    - One or two follow-ups that the data suggests: a heart rate drift, a stop, a slow pace, a cold
      morning, fuel
4. It drafts the entry and shows it: "RPE 6, feeling 5, shoes X, comment: ...". The comment uses your
   own words, first person, short.
5. When you confirm, `tp_log_workout_feedback` writes RPE, feeling, comment and shoes in one call. The
   AI reads the workout back and says what was stored.

The trainer sees the RPE, the feeling and the comment in TrainingPeaks without you messaging them.

## Before a workout

Ask "what is planned today and is it fine to do it". The AI reads the plan, then compares it with
whatever recovery data you give it (sleep, resting heart rate, HRV, soreness, calendar). It answers
with a verdict first: do it, do it with changes (shorter, lower heart rate cap, flat route), or skip.
The numbers behind the verdict follow.

The AI reports a conflict with the plan to you. You decide and tell the trainer. It does not edit the
plan.

## Weekly view

`tp_get_workouts` over seven days, laid against your own calendar and a weekly volume budget, shows
where the plan collides with travel, meetings or a deload week. If something has to move, the AI
drafts a short message for you to send to the trainer.

## A skill for Claude

The steps above are written as a Claude skill. Drop a `SKILL.md` like the outline below into
`.claude/skills/training-debrief/` of a project, or into a claude.ai custom skill, and adapt the
sources to whatever recovery data you have.

```markdown
---
name: training-debrief
description: Debrief a finished workout and brief the day or week using TrainingPeaks. Asks how it went,
  collects RPE, feeling, pain and shoes, writes them to TrainingPeaks, and checks recovery against today's plan.
---

# Rules
- The coach's plan is the source of truth. Never edit, move or delete it.
- Ask only for what the data does not already show. Never invent RPE, feeling, pain or shoes.
- Pain needs a number and a place.
- Show the draft before writing. Write once per workout; comments added twice appear twice.
- Read the workout back after writing.

# Mode 1: debrief   (tp_get_workouts, tp_get_workout, tp_get_equipment, tp_log_workout_feedback)
# Mode 2: today     (tp_get_workouts + your recovery data, verdict first)
# Mode 3: this week (tp_get_workouts for seven days, conflicts, a message for the coach)
```

## About the RPE and feeling scales

Both are stored as numbers from 0 to 10. TrainingPeaks shows them as sliders in the app. Check the
first entry you make in the app and confirm the number you meant is the number shown, because the
labels at each end of the feeling slider are set by TrainingPeaks and are not part of this server.
