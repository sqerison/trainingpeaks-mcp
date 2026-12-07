"""Shoes and bikes can be attached to workouts, and gear can be filled in fully."""

from unittest.mock import AsyncMock, patch

import pytest

from tp_mcp.client.http import APIResponse
from tp_mcp.server import call_tool
from tp_mcp.tools.equipment import tp_get_equipment, tp_update_equipment
from tp_mcp.tools.workouts import tp_create_workout, tp_get_workout, tp_update_workout

EXISTING_WORKOUT = {
    "workoutId": 42,
    "athleteId": 123,
    "workoutDay": "2026-12-05T00:00:00",
    "title": "Running",
    "workoutTypeValueId": 3,
    "equipmentShoeId": None,
    "equipmentBikeId": None,
    "rpe": None,
    "feeling": None,
}


def _client(**methods):
    instance = AsyncMock()
    instance.ensure_athlete_id = AsyncMock(return_value=123)
    for name, response in methods.items():
        setattr(instance, name, AsyncMock(return_value=response))
    return instance


class TestUpdateWorkoutGear:
    async def test_sets_shoe_and_keeps_other_fields(self):
        client = _client(
            get=APIResponse(success=True, data=dict(EXISTING_WORKOUT)),
            put=APIResponse(success=True, data={}),
        )
        with patch("tp_mcp.tools.workouts.TPClient") as cls:
            cls.return_value.__aenter__.return_value = client
            result = await tp_update_workout(workout_id="42", equipment_shoe_id=77, rpe=4)

        assert result.get("isError") is not True
        sent = client.put.call_args.kwargs["json"]
        assert sent["equipmentShoeId"] == 77
        assert sent["rpe"] == 4
        assert sent["title"] == "Running"

    async def test_zero_clears_the_gear(self):
        existing = {**EXISTING_WORKOUT, "equipmentShoeId": 77, "equipmentBikeId": 5}
        client = _client(get=APIResponse(success=True, data=existing), put=APIResponse(success=True, data={}))
        with patch("tp_mcp.tools.workouts.TPClient") as cls:
            cls.return_value.__aenter__.return_value = client
            await tp_update_workout(workout_id="42", equipment_shoe_id=0, equipment_bike_id=0)

        sent = client.put.call_args.kwargs["json"]
        assert sent["equipmentShoeId"] is None
        assert sent["equipmentBikeId"] is None

    async def test_negative_id_is_rejected(self):
        result = await tp_update_workout(workout_id="42", equipment_shoe_id=-1)
        assert result["error_code"] == "VALIDATION_ERROR"


class TestCreateWorkoutGear:
    async def test_create_sends_gear_ids(self):
        client = _client(post=APIResponse(success=True, data={"workoutId": 9, "workoutDay": "2027-06-01T00:00:00"}))
        with patch("tp_mcp.tools.workouts.TPClient") as cls:
            cls.return_value.__aenter__.return_value = client
            await tp_create_workout(
                date_str="2027-06-01", sport="Run", title="t", duration_minutes=30,
                equipment_shoe_id=77, equipment_bike_id=5,
            )

        payload = client.post.call_args.kwargs["json"]
        assert payload["equipmentShoeId"] == 77
        assert payload["equipmentBikeId"] == 5


class TestGetWorkoutShowsGear:
    async def test_get_workout_returns_gear_ids(self):
        raw = {**EXISTING_WORKOUT, "equipmentShoeId": 77}
        client = _client(get=APIResponse(success=True, data=raw))
        with patch("tp_mcp.tools.workouts.TPClient") as cls:
            cls.return_value.__aenter__.return_value = client
            result = await tp_get_workout(workout_id="42")

        assert result["equipment_shoe_id"] == 77
        assert result["equipment_bike_id"] is None


class TestGetWorkoutShowsAthleteComment:
    async def test_get_workout_returns_the_stored_athlete_comment(self):
        raw = {**EXISTING_WORKOUT, "athleteComments": "legs heavy after km 6"}
        client = _client(get=APIResponse(success=True, data=raw))
        with patch("tp_mcp.tools.workouts.TPClient") as cls:
            cls.return_value.__aenter__.return_value = client
            result = await tp_get_workout(workout_id="42")

        assert result["athlete_comment"] == "legs heavy after km 6"


class TestFeedbackTool:
    async def test_shoe_alone_is_enough(self):
        with patch("tp_mcp.server.tp_update_workout", AsyncMock(return_value={"success": True})) as update:
            out = await call_tool("tp_log_workout_feedback", {"workout_id": "42", "equipment_shoe_id": 77})

        assert "success" in out[0].text
        assert update.call_args.kwargs["equipment_shoe_id"] == 77
        assert update.call_args.kwargs["rpe"] is None

    async def test_needs_at_least_one_field(self):
        out = await call_tool("tp_log_workout_feedback", {"workout_id": "42"})
        assert "INVALID_ARGS" in out[0].text

    async def test_passes_all_feedback_fields(self):
        with patch("tp_mcp.server.tp_update_workout", AsyncMock(return_value={"success": True})) as update:
            await call_tool(
                "tp_log_workout_feedback",
                {"workout_id": "42", "rpe": 6, "feeling": 5, "athlete_comment": "legs heavy"},
            )

        kwargs = update.call_args.kwargs
        assert (kwargs["rpe"], kwargs["feeling"], kwargs["athlete_comment"]) == (6, 5, "legs heavy")


class TestEquipmentFields:
    async def test_get_equipment_exposes_notes_and_bike_details(self):
        data = [
            {"equipmentId": 1, "name": "Gravel", "equipmentType": 1, "distance": 0, "startingDistance": 0,
             "notes": "GRX", "wheels": "700c", "crankLength": 172.5, "retiredDate": None},
            {"equipmentId": 2, "name": "Phantom", "equipmentType": 2, "distance": 0, "startingDistance": 0,
             "notes": ""},
        ]
        client = _client(get=APIResponse(success=True, data=data))
        with patch("tp_mcp.tools.equipment.TPClient") as cls:
            cls.return_value.__aenter__.return_value = client
            result = await tp_get_equipment()

        bike, shoe = result["equipment"]
        assert bike["notes"] == "GRX"
        assert bike["wheels"] == "700c"
        assert bike["crank_length_mm"] == 172.5
        assert shoe["notes"] is None
        assert "wheels" not in shoe

    async def test_update_equipment_sets_purchase_date_and_starting_distance(self):
        data = [{"equipmentId": 2, "name": "Phantom", "equipmentType": 2, "startingDistance": 0}]
        client = _client(get=APIResponse(success=True, data=data), put=APIResponse(success=True, data={}))
        with patch("tp_mcp.tools.equipment.TPClient") as cls:
            cls.return_value.__aenter__.return_value = client
            result = await tp_update_equipment(
                equipment_id="2", date_of_purchase="2026-11-02", starting_distance_km=120.5,
            )

        assert result["success"] is True
        sent = client.put.call_args.kwargs["json"][0]
        assert sent["dateOfPurchase"] == "2026-11-02"
        assert sent["startingDistance"] == 120500

    async def test_update_equipment_rejects_a_bad_date(self):
        result = await tp_update_equipment(equipment_id="2", date_of_purchase="not-a-date")
        assert result["error_code"] == "VALIDATION_ERROR"


@pytest.mark.parametrize("tool", ["tp_create_workout", "tp_update_workout", "tp_log_workout_feedback"])
async def test_schemas_advertise_gear_ids(tool):
    from tp_mcp.server import TOOLS

    schema = next(t for t in TOOLS if t.name == tool).input_schema["properties"]
    assert schema["equipment_shoe_id"]["type"] == "integer"
    assert schema["equipment_bike_id"]["type"] == "integer"
