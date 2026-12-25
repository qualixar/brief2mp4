# Anime Mode: Anime Movies, Sakuga Action, and Cel-Shaded Shorts

![How brief2mp4 Anime Mode works](../assets/anime-pipeline.png)

This guide explains how `brief2mp4` builds anime clips, fight scenes, openings, and cel-shaded 3D character videos on **macOS, Windows, and Linux**—including how your AI agent checks your computer first and asks before downloading any optional tool.

![Example 11: 34-frame Sakuga Hit Breakdown](../assets/anime-sakuga-strip.png)

## You do not need a gaming PC to start

Ask Claude Code, Codex, or Antigravity for an anime video in plain words:

> Use brief2mp4 to make a 6-second 24 fps anime action scene: a rooftop courier swings a wooden staff into a giant bronze bell, held on twos, with a two-frame black-and-white impact flash and camera shake.

The first thing the skill does is run the built-in machine probe:

```bash
python3 plugin/skills/brief2mp4/scripts/anime_probe.py
```

You never have to guess what CUDA, VRAM, or Apple Silicon MPS means. The probe checks your operating system, memory, and graphics card, then has your agent give you a plain-English choice:

1. **Start immediately with zero extra installs (works on every Mac, Windows, and Linux laptop):**
   - `anime/sakuga.js` — deterministic 24 fps timing (`onTwos`, `onThrees`), 34-frame hit choreography, stark 2-value impact frames, tapered smears, converging focus lines, hitstop camera shake, ground-slam smoke & debris, wind ribbons, and blade slashes.
   - **Character Kit (`cel-shaded` skin)** — walking, talking, blinking, and lip-synced anime characters in plain JavaScript.
   - **82 art forms** — including `cel-shaded`, `retro-anime`, `manga`, `chibi`, and `toon-3d`.
   - **3D cel-shaded anime avatars (`templates/threejs/vrm-stage.html`)** — loads any licensed `.vrm` character via `@pixiv/three-vrm` with lip-sync and mood expressions, no GPU needed.
   - **Blender** — 3D sets, camera blocking, and Freestyle/toon lighting.
2. **Or add optional open-source anime tools matched to your exact computer:**
   The agent tells you which optional tools fit your system, their approximate disk size, license, and whether anything costs money, and **asks before downloading anything**.

## Optional tools by computer (macOS, Windows, Linux)

| What you want to add | Tool | macOS | Windows | Linux | Licence |
|---|---|---|---|---|---|
| 3D anime avatar in the browser | [three-vrm](https://github.com/pixiv/three-vrm) | Yes (no GPU) | Yes (no GPU) | Yes (no GPU) | MIT (per-`.vrm` terms apply) |
| Voice acting / consented voice clone | [GPT-SoVITS](https://github.com/bilibili/GPT-SoVITS) | Yes (CPU) | Yes (CPU or NVIDIA) | Yes (CPU or NVIDIA) | MIT |
| Anime opening song / BPM-locked BGM | [ACE-Step 1.5](https://github.com/ACE-Music/ACE-Step-1.5) | Yes (Apple Silicon / CPU) | Yes (CPU or >=6 GB GPU) | Yes (CPU or >=6 GB GPU) | MIT |
| Visual AI model canvas | [ComfyUI](https://github.com/Comfy-Org/ComfyUI) | Yes (Apple Silicon MPS) | Yes (NVIDIA >=4 GB) | Yes (NVIDIA >=4 GB) | GPL-3.0 |
| Pose-locked / lineart-locked keyframes | [ControlNet](https://github.com/lllyasviel/ControlNet) | Via ComfyUI (>=16 GB RAM) | Yes (NVIDIA >=8 GB) | Yes (NVIDIA >=8 GB) | Apache-2.0 (base model separate) |
| Crisp anime line upscaling | [Video2X](https://github.com/k4yt3x/video2x) | Use ffmpeg / ComfyUI | Yes (Vulkan or AVX2 CPU) | Yes (Vulkan or AVX2 CPU) | AGPL-3.0 |
| Smooth pans / machines / smoke only | [Practical-RIFE](https://github.com/hzwer/Practical-RIFE) | Native 24/30 fps | Yes (NVIDIA advised, Py <=3.11) | Yes (NVIDIA advised, Py <=3.11) | MIT |
| Split 1 anime drawing into <=23 PSD layers | [See-through](https://github.com/shitagaki-lab/see-through) | No (CUDA only) | Yes (NVIDIA 8-16 GB) | Yes (NVIDIA 8-16 GB) | Apache-2.0 |
| Acting transfer & anime image-to-video | [Wan2.2](https://github.com/Wan-Video/Wan2.2) | No (CUDA only) | Yes (8 GB ComfyUI / 24-80 GB CLI) | Yes (8 GB ComfyUI / 24-80 GB CLI) | Apache-2.0 |
| Fight / action still-to-video (~5 s) | [AniSora](https://github.com/bilibili/Index-anisora) | No (CUDA only) | Yes (NVIDIA 12 GB V3.1+) | Yes (NVIDIA 12 GB V3.1+) | Apache-2.0 |
| Hint-dot line colouring desktop GUI | [style2paints](https://github.com/lllyasviel/style2paints) | No | Yes (Windows GUI v4.5) | No | Apache-2.0 code; app/models all rights reserved |
| Optional planning / storyboard skills | `DirectorSKILL`, `Shuohao Skills`, `Claude Animation Base`, `AI Anime Series` | Yes | Yes | Yes | MIT / Apache-2.0 (`AI Anime Series` prompts CC BY-NC 4.0) |

Run `python3 plugin/skills/brief2mp4/scripts/anime_probe.py --tool <id>` to print the exact install command and license note for your current OS, or read [references/anime-tools.md](../plugin/skills/brief2mp4/references/anime-tools.md).

## How a shot is built and checked

Anime Mode follows nine stages with **three cheap approval stops** (after the shot list & 6-line character model sheet, after line-only key poses, and after the colour-script strip) so you never waste time animating the wrong pose or palette.

Every rendered shot is verified mechanically before delivery:

```bash
# 1. Measure real drawing cadence (on twos vs smooth sliding), build a 16-frame hit strip,
#    render 160 px greyscale silhouette checks, and generate an 8-panel colour-script strip:
python3 plugin/skills/brief2mp4/scripts/anime_check.py final.mp4 \
  --expected-dps 12 --hit-frame 57 --silhouette-at 1.0,2.2,4.8 --color-script

# 2. Run the full delivery gate (exact duration, 24 fps, codecs, -14 LUFS loudness, seams):
bash plugin/skills/brief2mp4/scripts/check_delivery.sh final.mp4 --seconds 6 --fps 24 --flash-ok 2.38,2.42
```

Before running optional upscalers (`Video2X`) or mechanical-shot smoothing (`RIFE`), use `scripts/anime_prep.py` to split at cuts (`split-shots`) and extract unique held drawings (`extract-drawings --drawings-fps 12`) so cuts never smear and doubled frames never stutter.

## Try the worked example

See [examples/11-anime-action/](../examples/11-anime-action/) for a complete 6-second, 24 fps sakuga action shot (`Rooftop Strike`) that builds and passes every check on CPU with zero GPU:

```bash
bash examples/11-anime-action/build.sh
```
