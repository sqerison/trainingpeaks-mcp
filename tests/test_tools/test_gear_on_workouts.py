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
    @staticmethod
    def _patches(update=None, workout_reads=(), add=None):
        reads = list(workout_reads)
        return (
            patch("tp_mcp.tools.workouts.tp_update_workout", update or AsyncMock(return_value={"success": True})),
            patch("tp_mcp.tools.workouts.tp_get_workout", AsyncMock(side_effect=reads)),
            patch("tp_mcp.tools.workouts.tp_add_workout_comment", add or AsyncMock(return_value={"success": True})),
        )

    async def _call(self, args, **kw):
        update, get, add = self._patches(**kw)
        with update as u, get as g, add as a:
            out = await call_tool("tp_log_workout_feedback", args)
        return out[0].text, u, g, a

    async def test_shoe_alone_is_enough_and_is_read_back(self):
        stored = {"equipment_shoe_id": 77, "workout_comments": []}
        text, update, _, add = await self._call(
            {"workout_id": "42", "equipment_shoe_id": 77}, workout_reads=[stored],
        )

        assert "verified" in text
        assert update.call_args.kwargs["equipment_shoe_id"] == 77
        assert update.call_args.kwargs["rpe"] is None
        assert "athlete_comment" not in update.call_args.kwargs
        add.assert_not_called()

    async def test_needs_at_least_one_field(self):
        out = await call_tool("tp_log_workout_feedback", {"workout_id": "42"})
        assert "INVALID_ARGS" in out[0].text

    async def test_comment_goes_to_the_thread_not_the_legacy_field(self):
        before = {"workout_comments": []}
        after = {"rpe": 6, "feeling": 5, "workout_comments": [{"id": 1, "comment": "legs heavy"}]}
        text, update, _, add = await self._call(
            {"workout_id": "42", "rpe": 6, "feeling": 5, "athlete_comment": " legs heavy "},
            workout_reads=[before, after],
        )

        assert "verified" in text
        kwargs = update.call_args.kwargs
        assert (kwargs["rpe"], kwargs["feeling"]) == (6, 5)
        assert "athlete_comment" not in kwargs
        add.assert_awaited_once_with("42", "legs heavy")

    async def test_same_comment_is_not_posted_twice(self):
        thread = [{"id": 1, "comment": "legs heavy"}]
        text, _, _, add = await self._call(
            {"workout_id": "42", "athlete_comment": "legs heavy"},
            workout_reads=[{"workout_comments": thread}, {"workout_comments": thread}],
        )

        assert "verified" in text
        assert "not posted again" in text
        add.assert_not_called()

    async def test_rewrapped_comment_still_counts_as_the_same(self):
        thread = [{"id": 1, "comment": "legs heavy\r  after km 6"}]
        text, _, _, add = await self._call(
            {"workout_id": "42", "athlete_comment": "legs heavy after km 6"},
            workout_reads=[{"workout_comments": thread}, {"workout_comments": thread}],
        )

        assert "verified" in text
        add.assert_not_called()

    async def test_reports_when_a_value_is_not_stored(self):
        text, _, _, _ = await self._call(
            {"workout_id": "42", "rpe": 6}, workout_reads=[{"rpe": None, "workout_comments": []}],
        )

        assert "NOT_VERIFIED" in text
        assert "verified." not in text

    async def test_reports_when_the_comment_did_not_land(self):
        text, _, _, _ = await self._call(
            {"workout_id": "42", "athlete_comment": "legs heavy"},
            workout_reads=[{"workout_comments": []}, {"workout_comments": []}],
        )

        assert "NOT_VERIFIED" in text
        assert "comment" in text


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
