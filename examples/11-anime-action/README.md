# Example 11: Rooftop Strike (anime sakuga action, 6 s)

A 6-second, 24 fps anime action shot built entirely with `brief2mp4`'s zero-GPU built-in anime kit (`anime/sakuga.js`, HyperFrames, `sfx_synth.py`, `finish.sh`), then verified with `anime_check.py` and `check_delivery.sh`.

It demonstrates the canonical 34-frame sakuga hit cadence: sprint on twos (12 drawings/s) -> 8-frame anticipation wind-up with converging speed lines -> 1-frame tapered smear arc -> 2-frame stark two-value black-and-white impact flash -> 6-frame hitstop freeze with camera shake on ones (preceded by a 4-frame audio drop) -> ground-slam smoke, angular debris, and settling scarf.

## What is in this folder

| File | What it is |
|---|---|
| [BRIEF.md](BRIEF.md) | The original frame-counted brief and 6-line character model sheet |
| [index.html](index.html) | Self-contained HyperFrames composition driven purely by `t` and `anime/sakuga.js` |
| [build.sh](build.sh) | Vendors GSAP, synthesizes layered SFX with a pre-hit silence gap, renders at 24 fps, finishes, and runs both `anime_check.py` and `check_delivery.sh` |

## Make it (macOS, Linux, Windows Git Bash)

```bash
bash examples/11-anime-action/build.sh
```

Outputs land in `.tmp/ex11-anime-action/`:

- `final.mp4` — finished 1920x1080 24 fps H.264/AAC (-14 LUFS) delivery
- `anime-checks/hit-strip-01-f57.png` — 16-frame sequential strip around frame 57 showing wind-up, smear, both B&W impact frames, hitstop shake, and debris
- `anime-checks/silhouette-01.png`..`03.png` — 160 px greyscale silhouette readability checks
- `anime-checks/color-script.png` — 8-panel colour-script progression strip
