"""Tests for Anime Mode runtime (sakuga.js) and scripts (anime_probe.py, anime_check.py, anime_prep.py)."""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from craft_common import SCRIPTS, SKILL

ANIME_JS = SKILL / "anime" / "sakuga.js"
PROBE = SCRIPTS / "anime_probe.py"
CHECK = SCRIPTS / "anime_check.py"
PREP = SCRIPTS / "anime_prep.py"

needs_node = pytest.mark.skipif(not shutil.which("node"), reason="node not installed")
needs_ffmpeg = pytest.mark.skipif(not (shutil.which("ffmpeg") and shutil.which("ffprobe")), reason="ffmpeg not installed")


@needs_node
def test_sakuga_js_timing_and_determinism():
    code = f"""
    const A = require({json.dumps(str(ANIME_JS))});
    const r1 = [A.onTwos(0.5, 24), A.onThrees(1.0, 24), A.hitPhase(56, {{startFrame: 48}}),
                A.hitPhase(57, {{startFrame: 48}}), A.hitPhase(60, {{startFrame: 48}}),
                A.cameraShake(60/24, 59, 6, 10, 24, 7), A.hitTotalFrames()];
    const r2 = [A.onTwos(0.5, 24), A.onThrees(1.0, 24), A.hitPhase(56, {{startFrame: 48}}),
                A.hitPhase(57, {{startFrame: 48}}), A.hitPhase(60, {{startFrame: 48}}),
                A.cameraShake(60/24, 59, 6, 10, 24, 7), A.hitTotalFrames()];
    if (JSON.stringify(r1) !== JSON.stringify(r2)) process.exit(2);
    console.log(JSON.stringify(r1));
    """
    proc = subprocess.run(["node", "-e", code], capture_output=True, text=True)
    assert proc.returncode == 0, proc.stderr
    twos, threes, smear, impact, freeze, shake, total = json.loads(proc.stdout)
    assert twos["frame"] == 12 and twos["drawing"] == 6 and twos["hold"] == 2
    assert threes["frame"] == 24 and threes["drawing"] == 8 and threes["hold"] == 3
    assert smear["phase"] == "smear" and impact["phase"] == "impact" and freeze["phase"] == "freeze"
    assert isinstance(shake, list) and len(shake) == 2 and (shake[0] != 0 or shake[1] != 0)
    assert total == 34


@needs_node
def test_sakuga_js_draw_helpers_work_with_mock_canvas_and_stay_pure():
    code = f"""
    const A = require({json.dumps(str(ANIME_JS))});
    let calls = 0;
    const noop = () => {{ calls++; }};
    const ctx = {{
      save: noop, restore: noop, fillRect: noop, strokeRect: noop, beginPath: noop, closePath: noop,
      moveTo: noop, lineTo: noop, arc: noop, quadraticCurveTo: noop, fill: noop, stroke: noop,
      clip: noop, translate: noop, rotate: noop,
    }};
    A.drawImpactFrame(ctx, 1920, 1080, {{ seed: 5 }});
    A.drawSpeedLines(ctx, 960, 540, {{ seed: 3 }});
    A.drawSmearArc(ctx, 960, 540, {{ seed: 7 }});
    A.drawGroundSlam(ctx, 960, 760, 0.5, {{ seed: 11 }});
    A.drawWindRibbon(ctx, [[0, 0], [100, 50], [200, 40]], 0.4);
    A.drawSlash(ctx, 100, 100, 400, 300, 0.5);
    console.log(JSON.stringify({{ calls }}));
    """
    proc = subprocess.run(["node", "-e", code], capture_output=True, text=True)
    assert proc.returncode == 0, proc.stderr
    assert json.loads(proc.stdout)["calls"] > 50


@pytest.mark.parametrize(
    "flags,expected_lane,must_fit,must_skip",
    [
        (["--simulate-os", "windows"], "cpu", ["builtin-sakuga", "three-vrm", "gpt-sovits", "style2paints"], ["anisora", "wan22", "see-through"]),
        (["--simulate-os", "macos", "--simulate-apple-silicon", "--simulate-ram", "24"], "apple-silicon", ["builtin-sakuga", "ace-step", "comfyui", "controlnet"], ["anisora", "wan22", "video2x", "style2paints"]),
        (["--simulate-os", "windows", "--simulate-vram", "8"], "gpu-6-8gb", ["video2x", "rife", "see-through", "wan22"], ["anisora"]),
        (["--simulate-os", "linux", "--simulate-vram", "16"], "gpu-12-16gb", ["anisora", "see-through", "wan22", "video2x"], ["style2paints"]),
        (["--simulate-os", "linux", "--simulate-vram", "80"], "gpu-80gb", ["anisora", "wan22", "comfyui", "rife"], ["style2paints"]),
    ],
)
def test_anime_probe_lanes_across_platforms(flags, expected_lane, must_fit, must_skip):
    proc = subprocess.run([sys.executable, str(PROBE), "--json", *flags], capture_output=True, text=True)
    assert proc.returncode == 0, proc.stderr
    data = json.loads(proc.stdout)
    assert data["lane"] == expected_lane
    fit_ids = {t["id"] for t in data["compatible"]}
    skip_ids = {t["id"] for t in data["skip"]}
    for tid in must_fit:
        assert tid in fit_ids, f"{tid} should fit {expected_lane}"
    for tid in must_skip:
        assert tid in skip_ids, f"{tid} should be skipped on {expected_lane}"


def test_anime_probe_tool_lookup_and_unknown_error():
    ok = subprocess.run([sys.executable, str(PROBE), "--simulate-os", "windows", "--simulate-vram", "16", "--tool", "ace-step"],
                        capture_output=True, text=True)
    assert ok.returncode == 0 and "ACE-Step 1.5" in ok.stdout and "MIT" in ok.stdout
    bad = subprocess.run([sys.executable, str(PROBE), "--tool", "nonexistent"], capture_output=True, text=True)
    assert bad.returncode == 2


def _make_test_clip(path: Path, smooth: bool = True) -> None:
    # Draw a high-contrast moving white bar over a dark frame so mpdecimate distinguishes unique frames reliably.
    vf = "geq=r='if(between(X,mod(N*16,W-60),mod(N*16,W-60)+60),250,20)':g='if(between(X,mod(N*16,W-60),mod(N*16,W-60)+60),240,20)':b='if(between(X,mod(N*16,W-60),mod(N*16,W-60)+60),220,35)'"
    if not smooth:
        vf += ",fps=12,fps=24"
    cmd = ["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "lavfi", "-i", "color=c=#141423:s=320x180:r=24:d=2",
           "-vf", vf, "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", str(path)]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    assert proc.returncode == 0, proc.stderr


@needs_ffmpeg
def test_anime_prep_and_check_end_to_end(tmp_path):
    smooth = tmp_path / "smooth.mp4"
    _make_test_clip(smooth, smooth=True)

    # Hold on twos via anime_prep.py
    twos = tmp_path / "twos.mp4"
    p_hold = subprocess.run([sys.executable, str(PREP), "hold-twos", str(smooth), "--out", str(twos)], capture_output=True, text=True)
    assert p_hold.returncode == 0 and json.loads(p_hold.stdout)["ok"] is True

    # Extract unique drawings via anime_prep.py
    drawings = tmp_path / "drawings.mp4"
    p_ext = subprocess.run([sys.executable, str(PREP), "extract-drawings", str(twos), "--out", str(drawings)], capture_output=True, text=True)
    assert p_ext.returncode == 0 and drawings.is_file()

    # Split shots at 1.0 s via anime_prep.py
    shots_dir = tmp_path / "shots"
    p_split = subprocess.run([sys.executable, str(PREP), "split-shots", str(twos), "--cuts", "1.0", "--out-dir", str(shots_dir)],
                             capture_output=True, text=True)
    assert p_split.returncode == 0 and len(json.loads(p_split.stdout)["shots"]) == 2

    # Check the held-on-twos clip with anime_check.py (hit strip + silhouette + colour script)
    out_dir = tmp_path / "checks"
    p_chk = subprocess.run([
        sys.executable, str(CHECK), str(twos), "--expected-dps", "12", "--hit-frame", "20",
        "--silhouette-at", "0.5,1.5", "--color-script", "--out-dir", str(out_dir), "--json",
    ], capture_output=True, text=True)
    assert p_chk.returncode == 0, p_chk.stderr
    res = json.loads(p_chk.stdout)
    assert res["cadence"]["status"] == "PASS"
    assert res["cadence"]["drawings_per_second"] <= 15.0
    assert Path(res["hit_strips"][0]["path"]).is_file()
    assert len(res["silhouettes"]) == 2 and all(Path(s["path"]).is_file() for s in res["silhouettes"])
    assert Path(res["color_script"]["path"]).is_file()

    # Smooth 24 fps clip against expected 12 dps should WARN (catches accidental smooth sliding)
    p_smooth = subprocess.run([sys.executable, str(CHECK), str(smooth), "--expected-dps", "12", "--out-dir", str(tmp_path / "s"), "--json"],
                              capture_output=True, text=True)
    assert p_smooth.returncode == 0
    assert json.loads(p_smooth.stdout)["cadence"]["status"] == "WARN"
