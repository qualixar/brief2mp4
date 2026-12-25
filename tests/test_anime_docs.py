"""Anime Mode docs, runtime, templates, and scripts: present, linked from SKILL.md, public-safe, small, LF-only."""
from __future__ import annotations

import os
import re
import subprocess
import sys

import pytest

from craft_common import REFS, SCRIPTS, SKILL

REPO = SKILL.parents[2]
ANIME_PY = ["anime_probe.py", "anime_check.py", "anime_prep.py"]
ANIME_REFS = ["anime.md", "anime-tools.md"]
ANIME_FILES = (
    [SKILL / "anime" / "sakuga.js", SKILL / "anime" / "tools.json", SKILL / "anime" / "README-ANIME.md",
     SKILL / "templates" / "threejs" / "vrm-stage.html"]
    + [REFS / n for n in ANIME_REFS]
    + [SCRIPTS / n for n in ANIME_PY]
    + [REPO / "docs" / "anime-mode.md",
       REPO / "examples" / "11-anime-action" / "BRIEF.md",
       REPO / "examples" / "11-anime-action" / "index.html",
       REPO / "examples" / "11-anime-action" / "build.sh",
       REPO / "examples" / "11-anime-action" / "README.md"]
)
SKILL_TEXT = (SKILL / "SKILL.md").read_text(encoding="utf-8")
BANNED = ["ideas from", "inspired by"] + [t.strip().lower() for t in os.environ.get("B2M_BANNED", "").split(",") if t.strip()]
HOME_PATH = re.compile(r"(/us" r"ers/|/home/|[a-z]:\\us" r"ers\\)[a-z0-9]")


@pytest.mark.parametrize("path", ANIME_FILES, ids=lambda p: p.name)
def test_anime_files_exist_are_public_safe_small_and_lf(path):
    assert path.is_file(), f"missing {path}"
    raw = path.read_bytes()
    assert b"\r\n" not in raw, f"CRLF found in {path.name}"
    assert len(raw.splitlines()) <= 400, f"{path.name} exceeds 400 lines"
    text = raw.decode("utf-8").lower().replace("github.com/qualixar/brief2mp4", "")
    for word in BANNED:
        assert word not in text, f"{path.name} mentions {word!r}"
    assert not HOME_PATH.search(text), f"{path.name} names a home folder"


@pytest.mark.parametrize("name", ANIME_REFS + ANIME_PY + ["anime/sakuga.js", "anime/README-ANIME.md", "templates/threejs/vrm-stage.html"])
def test_skill_md_points_at_every_anime_file(name):
    assert name in SKILL_TEXT, f"SKILL.md missing reference to {name}"


def test_every_anime_reference_in_skill_md_resolves():
    for rel in re.findall(r"`(references/[A-Za-z0-9_./-]+\.md)`", SKILL_TEXT):
        assert (SKILL / rel).is_file(), rel


@pytest.mark.parametrize("name", ANIME_PY)
def test_anime_scripts_print_help(name):
    proc = subprocess.run([sys.executable, str(SCRIPTS / name), "--help"], capture_output=True, text=True, encoding="utf-8")
    assert proc.returncode == 0 and "usage" in proc.stdout.lower()


def test_anime_tools_are_listed_with_licences_in_ecosystem_md():
    eco = (REFS / "ecosystem.md").read_text(encoding="utf-8")
    for tool, lic in [
        ("three-vrm", "MIT"),
        ("GPT-SoVITS", "MIT"),
        ("ACE-Step 1.5", "MIT"),
        ("ComfyUI", "GPL-3.0"),
        ("ControlNet", "Apache-2.0"),
        ("See-through", "Apache-2.0"),
        ("Wan2.2", "Apache-2.0"),
        ("AniSora", "Apache-2.0"),
        ("Video2X", "AGPL-3.0"),
        ("RIFE", "MIT"),
    ]:
        row = next((line for line in eco.splitlines() if tool in line and line.startswith("|")), None)
        assert row and lic in row and "github.com" in row, f"missing or incomplete ecosystem row for {tool}"


def test_readme_and_docs_have_dedicated_anime_section():
    readme = (REPO / "README.md").read_text(encoding="utf-8")
    assert "## Anime movies and sakuga" in readme
    assert "anime_probe.py" in readme
    assert "docs/anime-mode.md" in readme
    assert "assets/anime-pipeline.png" in readme
    assert "assets/anime-sakuga-strip.png" in readme
    docs_index = (REPO / "docs" / "README.md").read_text(encoding="utf-8")
    assert "anime-mode.md" in docs_index


def test_every_local_image_in_readme_and_anime_doc_exists():
    for md in (REPO / "README.md", REPO / "docs" / "anime-mode.md"):
        text = md.read_text(encoding="utf-8")
        for m in re.findall(r'src="([^"]+)"|!\[[^\]]*\]\(([^)]+)\)', text):
            ref = m[0] or m[1]
            if ref.startswith(("http://", "https://", "#")):
                continue
            target = (md.parent / ref).resolve()
            assert target.is_file() and target.stat().st_size > 0, f"broken image in {md.name}: {ref}"
