# Gear

Shoes and bikes are fully manageable from the MCP.

| What | Tool | Fields |
|------|------|--------|
| List | `tp_get_equipment` | id, name, type, brand, model, distance, starting distance, max distance, retired, default, purchase date, notes. Bikes also wheels and crank length |
| Add | `tp_create_equipment` | name, type (`bike` or `shoe`), brand, model, notes, purchase date (defaults to today; must not be in the future), starting distance, max distance, default. Bikes: wheels, crank length. Returns `equipment_id` |
| Edit | `tp_update_equipment` | the same fields, plus retire |
| Remove | `tp_delete_equipment` | `full` profile only |
| Assign | `tp_log_workout_feedback`, `tp_update_workout`, `tp_create_workout` | `equipment_shoe_id`, `equipment_bike_id`. `0` clears. `tp_get_workout` shows both |

TrainingPeaks adds the distance of every workout that has the item assigned to the item's total.

## Premium

Equipment may need a Premium account. On a free account TrainingPeaks accepts the request and stores
nothing. The server reads the list back after creating and returns `NOT_SAVED` instead of reporting
success.

## What was wrong upstream

The upstream project reported that `tp_create_equipment` "succeeds but never appears in the list".
The cause was the payload. The API expects the field `type`, not `equipmentType`, and a purchase date.
The fork sends what the TrainingPeaks web app sends. The field names were read from the web app's
public JavaScript and confirmed with a create, read, edit, assign and delete cycle on a live account.
See [API notes](API.md).
