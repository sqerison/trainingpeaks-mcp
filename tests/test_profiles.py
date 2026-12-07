"""TP_MCP_PROFILE=feedback exposes every read tool and only the feedback writes."""

import json
import subprocess
import sys
import textwrap


def _tool_names(profile: str | None) -> list[str]:
    code = textwrap.dedent(
        """
        import json
        from tp_mcp.server import TOOLS
        print(json.dumps(sorted(t.name for t in TOOLS)))
        """
    )
    import os

    env = {k: v for k, v in os.environ.items() if k != "TP_MCP_PROFILE"}
    if profile:
        env["TP_MCP_PROFILE"] = profile
    out = subprocess.run([sys.executable, "-c", code], env=env, capture_output=True, text=True, check=True)
    return json.loads(out.stdout.strip().splitlines()[-1])


def test_default_profile_exposes_everything():
    names = _tool_names(None)
    assert "tp_delete_workout" in names
    assert "tp_update_hr_zones" in names
    assert "tp_log_workout_feedback" in names


def test_feedback_profile_keeps_reads_and_feedback_writes():
    names = _tool_names("feedback")
    for expected in (
        "tp_get_workouts",
        "tp_get_workout",
        "tp_get_fitness",
        "tp_get_equipment",
        "tp_log_workout_feedback",
        "tp_add_workout_comment",
        "tp_set_workout_note",
        "tp_log_metrics",
        "tp_refresh_auth",
        "tp_create_equipment",
        "tp_update_equipment",
    ):
        assert expected in names


def test_feedback_profile_hides_destructive_and_plan_changing_tools():
    names = _tool_names("feedback")
    for hidden in (
        "tp_delete_workout",
        "tp_delete_equipment",
        "tp_update_workout",
        "tp_create_workout",
        "tp_update_hr_zones",
        "tp_apply_training_plan",
        "tp_delete_equipment",
    ):
        assert hidden not in names


def test_feedback_profile_has_no_write_tools_beyond_the_allowlist():
    names = _tool_names("feedback")
    reads = ("tp_get_", "tp_list_", "tp_analyze_", "tp_search_", "tp_validate_", "tp_download_")
    extras = {
        "tp_auth_status",
        "tp_log_workout_feedback",
        "tp_add_workout_comment",
        "tp_set_workout_note",
        "tp_log_metrics",
        "tp_refresh_auth",
        "tp_create_equipment",
        "tp_update_equipment",
    }
    unexpected = [n for n in names if not n.startswith(reads) and n not in extras]
    assert unexpected == []


def test_feedback_profile_cannot_write_files():
    names = _tool_names("feedback")
    assert "tp_download_workout_file" not in names
    assert "tp_download_workout_file" in _tool_names("full")


def test_blocked_tool_answers_unknown_tool():
    code = textwrap.dedent(
        """
        import asyncio, json
        from tp_mcp.server import call_tool
        out = asyncio.run(call_tool("tp_delete_workout", {"workout_id": "1"}))
        print(json.loads(out[0].text)["error_code"])
        """
    )
    import os

    env = {**os.environ, "TP_MCP_PROFILE": "feedback"}
    out = subprocess.run([sys.executable, "-c", code], env=env, capture_output=True, text=True, check=True)
    assert out.stdout.strip().splitlines()[-1] == "UNKNOWN_TOOL"


def test_planner_profile_manages_the_calendar_but_not_zones_or_plans():
    names = set(_tool_names("planner"))
    feedback = set(_tool_names("feedback"))
    assert feedback < names
    for visible in ("tp_create_workout", "tp_update_workout", "tp_delete_workout", "tp_copy_workout",
                    "tp_create_event", "tp_delete_event", "tp_create_note", "tp_delete_note",
                    "tp_create_strength_workout", "tp_delete_equipment"):
        assert visible in names
    for hidden in ("tp_update_hr_zones", "tp_update_ftp", "tp_update_speed_zones", "tp_create_zones",
                   "tp_apply_training_plan", "tp_delete_library", "tp_create_library",
                   "tp_delete_group", "tp_upload_workout_file", "tp_delete_workout_file",
                   "tp_download_workout_file", "tp_update_nutrition"):
        assert hidden not in names


def test_unknown_profile_fails_closed_to_feedback():
    assert _tool_names("feedbak") == _tool_names("feedback")
    assert "tp_delete_workout" not in _tool_names("feedbak")
