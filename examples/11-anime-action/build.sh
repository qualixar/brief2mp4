#!/usr/bin/env bash
# Build, render, and verify Example 11 (Rooftop Strike, 6 s @ 24 fps) using zero GPU.
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO="$(cd "$HERE/../.." && pwd)"
SKILL="$REPO/plugin/skills/brief2mp4"
OUT="${1:-$REPO/.tmp/ex11-anime-action}"

mkdir -p "$OUT"
cp "$HERE/index.html" "$OUT/index.html"
cp "$SKILL/anime/sakuga.js" "$OUT/sakuga.js"
bash "$SKILL/scripts/vendor_libs.sh" "$OUT"

# Synthesize deterministic SFX with a 4-frame pre-hit silence gap before frame 57 (2.375 s).
python3 "$SKILL/scripts/sfx_synth.py" make whoosh --out "$OUT/sfx-whoosh.wav" --seed 11
python3 "$SKILL/scripts/sfx_synth.py" make hit --out "$OUT/sfx-hit.wav" --seed 57
python3 "$SKILL/scripts/sfx_synth.py" make thud --out "$OUT/sfx-thud.wav" --seed 65

# Layer rain ambience + whoosh (1.95 s) -> 4-frame silence gap (2.20-2.37 s) -> bronze hit + thud (2.375 s).
ffmpeg -nostdin -y -v error \
  -f lavfi -i "anoisesrc=color=pink:duration=6:amplitude=0.05:seed=11" \
  -i "$OUT/sfx-whoosh.wav" \
  -i "$OUT/sfx-hit.wav" \
  -i "$OUT/sfx-thud.wav" \
  -filter_complex "\
    [0:a]highpass=f=900,lowpass=f=4500,volume='if(between(t,2.20,2.37),0.0,0.6)':eval=frame[rain]; \
    [1:a]adelay=1920|1920,volume=0.8[w]; \
    [2:a]adelay=2375|2375,volume=1.3[h]; \
    [3:a]adelay=2460|2460,volume=1.0[t]; \
    [rain][w][h][t]amix=inputs=4:normalize=0,aresample=48000,aformat=channel_layouts=stereo[mix]" \
  -map "[mix]" -t 6 "$OUT/audio.wav"

(cd "$OUT" && npx --yes hyperframes render . -o raw.mp4 --quality delivery --fps 24 --workers 4)

bash "$SKILL/scripts/finish.sh" \
  --in "$OUT/raw.mp4" --out "$OUT/final.mp4" --seconds 6 --size 1920x1080 --fps 24 --audio "$OUT/audio.wav"

python3 "$SKILL/scripts/anime_check.py" "$OUT/final.mp4" \
  --expected-dps 12 --start 0 --duration 2.0 \
  --hit-frame 57 --silhouette-at 1.0,2.2,4.8 --color-script --out-dir "$OUT/anime-checks"

bash "$SKILL/scripts/check_delivery.sh" "$OUT/final.mp4" --seconds 6 --size 1920x1080 --fps 24 --flash-ok 2.38,2.42
echo "Built and verified: $OUT/final.mp4"
