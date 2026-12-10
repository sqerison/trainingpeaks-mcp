"""The bundled Claude skill must name only real tools and mention every tool."""

import re
from pathlib import Path

from tp_mcp.server import TOOLS

SKILL = Path(__file__).resolve().parents[1] / "skills" / "trainingpeaks" / "SKILL.md"


def _skill_tools() -> set[str]:
    return set(re.findall(r"`(tp_[a-z_]+)`", SKILL.read_text()))


def test_skill_names_only_existing_tools():
    assert _skill_tools() - {t.name for t in TOOLS} == set()


def test_skill_covers_every_tool():
    assert {t.name for t in TOOLS} - _skill_tools() == set()


def test_skill_has_frontmatter_name_matching_its_folder():
    head = SKILL.read_text().split("---")[1]
    assert f"name: {SKILL.parent.name}" in head


def test_server_sends_core_rules_as_instructions():
    from tp_mcp.server import INSTRUCTIONS, server

    assert INSTRUCTIONS.strip()
    assert server.create_initialization_options().instructions == INSTRUCTIONS
    # Short enough that a client keeps it in context for every session.
    assert len(INSTRUCTIONS) < 4000


def test_instructions_name_only_existing_tools():
    from tp_mcp.server import INSTRUCTIONS

    named = set(re.findall(r"\b(tp_[a-z_]+)\b", INSTRUCTIONS))
    assert named - {t.name for t in TOOLS} == set()


def test_instructions_keep_the_write_rules():
    from tp_mcp.server import INSTRUCTIONS

    low = INSTRUCTIONS.lower()
    for phrase in ("wait for a yes", "read back", "coach-managed", "never invent"):
        assert phrase in low
