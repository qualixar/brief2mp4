# Brief 11: Rooftop Strike (anime sakuga action, 6 s)

Make a 6-second original anime action scene at 24 fps showing a night bell-courier sprinting across rain-slick rooftops and striking a giant bronze clocktower bell.

- Delivery: `final.mp4`, 1920x1080, 24 fps, exactly 6.0 s (144 frames), H.264 + AAC, -14 LUFS.
- Model sheet (6 lines, original hero):
  1. Compact athletic courier, dynamic leaning silhouette.
  2. Wind-swept dark navy hair (`#191b33`) with crisp amber rim highlights.
  3. Sharp amber eyes (`#ffb703`), bold slanted brows.
  4. Slate-indigo hooded coat (`#2a2448`), belted waist, dark boots, brass-capped wooden striker staff.
  5. Asymmetric detail: a long notched crimson scarf (`#e63946`) streaming behind.
  6. Palette: sky `#17142b`, slate `#2a2448`, warm lantern rim `#ff9d3b`, crimson `#e63946`, bone highlight `#f7f1e3`, tinted ink `#120e1c`.
- Look: anime cel shading with three line weights, two tones plus one warm amber rim light from upper-left, stepped on twos (12 drawings/s) for character acting, on ones for impact flash and camera shake.
- Exact on-screen text: `STRIKE.` (appears cleanly after the impact settle and holds for the last 1.8 s).
- Frame-counted beat sheet (24 fps):
  - Frames 0-47 (0.00-2.00 s): sprint on twos across rooftops toward the clocktower bell in light rain.
  - Frames 48-55 (2.00-2.33 s): anticipation wind-up — leap and coil overhead with converging speed lines.
  - Frame 56 (2.33 s): single-frame tapered motion smear arc bridging swing to bell.
  - Frames 57-58 (2.38-2.42 s): two-value black-and-white impact frames (frame 57 light ground, frame 58 inverted).
  - Frames 59-64 (2.46-2.67 s): 6-frame hitstop freeze; pose locked while only the camera shakes on ones.
  - Frames 65-143 (2.71-6.00 s): ground-slam smoke and angular debris, bronze bell shockwaves, scarf settles on twos, `STRIKE.` lands and holds for 1.8 s.
- Sound: rain ambience + footsteps, a 4-frame silence drop before frame 57, heavy bronze strike and low thud on frame 57, fading resonance.
- Done when: `final.mp4` is 6.0 s at 24 fps; `check_delivery.sh --fps 24 --flash-ok 2.38,2.42` prints `RESULT: PASS`; `anime_check.py --hit-frame 57` confirms held drawing cadence, shows wind-up -> smear -> B&W impact -> hitstop -> debris in the 16-frame strip, and passes the 160 px greyscale silhouette check; `STRIKE.` is fully inside the 5% safe margin and readable in the final 1.8 s.
