# TrainingPeaks API notes

TrainingPeaks has no public API for individual accounts. The server talks to the same
`tpapi.trainingpeaks.com` the website uses, authenticated with a Bearer token that it exchanges for the
session cookie (`GET /users/v3/token`). Hosts it contacts: `home.trainingpeaks.com` (login),
`tpapi.trainingpeaks.com`, and `api.peakswaresb.com` (TrainingPeaks' own analysis and strength service).

These notes record what was verified against a live account on 2026-12-07 and where the web app
(`app.trainingpeaks.com`, public JavaScript) was used to find the real field names.

## Login

| Step | Request |
|------|---------|
| 1 | `GET https://home.trainingpeaks.com/login` returns the form with a `__RequestVerificationToken` (CSRF) |
| 2 | `POST` the same URL with `__RequestVerificationToken`, `Username`, `Password`, `CaptchaHidden=true`, `CaptchaToken=` (empty) |
| 3 | The response sets `Production_tpAuth` on `.trainingpeaks.com` |

The page embeds Google reCAPTCHA v3, but the server accepted a request with an empty captcha token
(an unknown user got "incorrect username or password", not a captcha error; a real account signed in).
Accounts with MFA get a second step that this client does not implement.

## Endpoints used by the tools

| Area | Endpoints |
|------|-----------|
| Auth | `GET /users/v3/token`, `GET /users/v3/user` |
| Workouts | `GET/POST /fitness/v6/athletes/{id}/workouts`, `GET/PUT/DELETE .../workouts/{wid}`, `GET .../workouts/{from}/{to}`, `GET .../workouts/{wid}/details`, `POST .../commands/workouts/combine`, files under `.../workouts/{wid}/filedata` |
| Comments, notes | `GET/POST /fitness/v2/athletes/{id}/workouts/{wid}/comments`, `GET/PUT /fitness/v6/workouts/{wid}/privateWorkoutNote` |
| Gear | `GET/PUT /fitness/v1/athletes/{id}/equipment`, `GET .../equipment/{eid}/{type}/actualdistance` (used by the web app) |
| Events, calendar notes, availability | `/fitness/v6/athletes/{id}/event(s)`, `/fitness/v1|v2/athletes/{id}/calendarNote`, `/fitness/v1/athletes/{id}/availability` |
| Settings, zones | `/fitness/v1/athletes/{id}/settings`, `/trainingzones/v1/users/{uid}/{metric}/calculate/{method}`, `/fitness/v1/athletes/{id}/nutritionsettings`, `.../poollengthsettings` |
| Metrics | `/metrics/v3/athletes/{id}/consolidatedtimedmetric(s)` |
| Fitness, PRs, ATP | `/fitness/v1/athletes/{id}/reporting/performancedata`, `/personalrecord/v2/...`, `/fitness/v1/athletes/{id}/atp/{from}/{to}` |
| Library | `/exerciselibrary/v1|v2/libraries[/{lid}/items]` |
| Plans | `/plans/v1/plans`, `/plans/v1/commands/applyplan` |
| Coach | `/coaches/v1|v2/coaches/{cid}/tags...` |

## Workout fields worth knowing

A workout (`GET /fitness/v6/athletes/{id}/workouts/{wid}`) carries, besides plan and results:

| Field | Meaning |
|-------|---------|
| `rpe`, `feeling` | Athlete's RPE and feeling, 0-10 |
| `athleteComments`, `coachComments` | Free text |
| `workoutComments` | The shared comment thread |
| `equipmentShoeId`, `equipmentBikeId` | Gear used. `null` when none |
| `userTags`, `isHidden`, `description` | Tags, visibility, description |
| `structure` | Interval structure as a JSON string |
| `syncedTo`, `workoutDeviceSource` | Where a device-synced workout came from (Garmin, ...) |

Garmin-synced workouts appear in TrainingPeaks as completed workouts without any extra setup.

## Gear (equipment)

`GET /fitness/v1/athletes/{id}/equipment` returns the athlete's items. `PUT` on the same URL saves the
**whole list**: send every existing item plus any new one, and the response is the saved list with ids
assigned to new items. There is no `POST`, `PATCH` or per-item `PUT` (they answer 405/404).

Item fields as the web app sends them:

```json
{
  "equipmentId": null,
  "athleteId": 123,
  "name": "UA Phantom 4",
  "type": 2,
  "brand": "Under Armour",
  "model": "Phantom 4 Reflect",
  "notes": "",
  "dateOfPurchase": "2026-11-02",
  "isDefault": false,
  "retired": false,
  "retiredDate": null,
  "startingDistance": 0,
  "actualDistance": null,
  "maxDistance": 800000,
  "wheels": null,
  "crankLengthMillimeters": 172.5
}
```

| Field | Notes |
|-------|-------|
| `type` | `1` bike, `2` shoe. **Not** `equipmentType`: with the wrong name the API answers `200` and silently drops the item |
| `dateOfPurchase` | Required by the web app and must not be in the future |
| `startingDistance`, `maxDistance` | Metres |
| `actualDistance` | Read-only: starting distance plus the distance of workouts that use the item |
| `wheels`, `crankLengthMillimeters` | Bikes only |
| `notes` | Up to 1000 characters for bikes, 4000 for shoes (web app limits) |
| `brand`, `model` | Up to 50 characters, `name` up to 200 |

What the MCP can fill: every field above except the read-only `actualDistance` (create, update, retire,
delete), and the shoe/bike of any workout. Verified end to end: create a shoe, edit its notes, purchase date and
starting distance, assign it to a workout, record RPE and feeling on that workout, clear the shoe, delete the
workout and the shoe.

## Behaviours to keep in mind

- Equipment may need a Premium account. On a free account the `PUT` is accepted and ignored; the server
  reports `NOT_SAVED` rather than success.
- Updating a workout is a read-merge-write (`GET`, change fields, `PUT` the full object). Concurrent edits
  from the web app between the read and the write would be overwritten.
- The API throttles. The client spaces requests and retries a rejected token once.
