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
