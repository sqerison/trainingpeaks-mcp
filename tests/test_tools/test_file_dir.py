"""TP_MCP_FILE_DIR keeps the file tools inside one directory."""

import pytest

from tp_mcp.tools.workout_files import _confine, tp_download_workout_file, tp_upload_workout_file


@pytest.fixture
def root(tmp_path, monkeypatch):
    allowed = tmp_path / "allowed"
    allowed.mkdir()
    (tmp_path / "secret").write_text("secret")
    monkeypatch.setenv("TP_MCP_FILE_DIR", str(allowed))
    return allowed


@pytest.mark.parametrize("path", ["/proc/self/environ", "/etc/passwd", "../secret"])
async def test_upload_refuses_outside_paths(root, path):
    result = await tp_upload_workout_file(workout_id="1", file_path=path)
    assert result["isError"] and "TP_MCP_FILE_DIR" in result["message"]


async def test_download_refuses_outside_paths(root):
    result = await tp_download_workout_file(workout_id="1", file_id="2", output_path="/data/x")
    assert result["isError"] and "TP_MCP_FILE_DIR" in result["message"]


def test_symlink_out_is_refused(root):
    (root / "link").symlink_to(root.parent / "secret")
    assert _confine(root / "link") is None


def test_inside_and_unrestricted(root, monkeypatch):
    assert _confine(root / "a.fit") == (root / "a.fit").resolve()
    monkeypatch.delenv("TP_MCP_FILE_DIR")
    assert _confine(root.parent / "secret") == (root.parent / "secret").resolve()
