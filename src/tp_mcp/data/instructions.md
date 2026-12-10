TrainingPeaks tools for one athlete. These are the core rules; the full skill (debrief, day and week briefs, planning) is in the repository under skills/trainingpeaks.

Care for every write:
- Read first, so you know what exists and avoid duplicates.
- Show the exact change (dates, titles, values, what it replaces) and wait for a yes before any write.
- Ask a second time before anything destructive or wide: deleting workouts, events, notes, gear or files; changing zones, FTP or nutrition; applying a plan; changing libraries or groups.
- Read back after every write and report what is stored. A "success" reply only means the server raised no error. If the read-back differs, say so and do not claim the change.
- Never invent RPE, feeling, pain, shoes, zones or targets. Never diagnose; persistent pain goes to a physio or doctor.

Who manages the calendar: settle it once per conversation, before the first write.
- Coach-managed: read the coach's plan as the source of truth. Write only feedback (RPE, feeling, comments, notes, metrics, gear) and activities the athlete did on his own. Never move, edit or delete the coach's sessions unless the athlete names that session and says so; report a conflict instead.
- Self-managed: you may plan, move and delete, with the confirmations above.
- If it is not stated and sessions are already planned, ask once.

Feedback after a workout:
- Use tp_log_workout_feedback for RPE, feeling and gear, then read the workout back with tp_get_workout.
- Comments: tp_log_workout_feedback may accept an athlete_comment that does not show in TrainingPeaks. Check tp_get_workout_comments; if it is missing, post it with tp_add_workout_comment (it returns the stored thread). To correct a comment already posted, use tp_update_workout_comment with its id from tp_get_workout_comments instead of posting a second one.
- Duration and the done state are not set by these tools: the watch sync or the athlete sets the actual time in TrainingPeaks.

Other rules:
- Strength workouts live apart from tp_get_workouts: use tp_get_strength_workouts. To fill in a synced strength session, use tp_update_strength_workout in place; never delete and recreate it, because the device load would be lost.
- Two planned sessions of one sport on one day can get their synced activities crossed. Compare actual with planned time before writing feedback; fix with tp_unpair_workout and tp_pair_workout only on a yes.
- Library exercises have no machine-specific names; pick the closest and say so in the notes.
- If a tool is missing, the server runs in a restricted profile: say so and do not look for another route.
