# GameDNA demo: the same brief, with and without

A 2:47 box-style demo video for [GameDNA](https://github.com/bala2006/game-dna) (Kiroween 2026, Skeleton Crew). It compares two 3D games built from one brief by ordinary Kiro and by Kiro with GameDNA installed. The final render is `gamedna-demo.mp4` (1920×1080, 30 fps, H.264/AAC, about −16 LUFS).

The visuals are rendered by this repository's Remotion pipeline. The narration comes from the local [youtube-voice-tts](https://github.com/bala2006/youtube-voice-tts) voice (Kokoro `am_michael` converted to the saved speaker profile). ElevenLabs and Sarvam are not used.

## The experiment behind it

`BRIEFS.md` holds the two briefs: a racing game and an on-foot exploration game. Each brief was sent unchanged to two builds in one Kiro session, one run each, with no retries:

| Build | Setup | Tests | Game code lines (outside `src/kit`) | Kit modules imported |
|---|---|---|---|---|
| Racer, plain | Empty Vite + three.js project | 21 pass | 2,609 | 0 |
| Racer, GameDNA | `install.mjs --kit --no-agents` | 28 pass | 1,795 | 15 |
| Walk, plain | Empty Vite + three.js project | 36 pass | 2,514 | 0 |
| Walk, GameDNA | `install.mjs --kit --no-agents` | 31 pass | 1,535 | 15 |

`tsc`, `vitest` and `vite build` were re-run on every build after the agents finished, and all passed.

The plain walk build never draws its walker. On the first frame `THREE.Clock` reports `dt = 0`, so `p.speed = Math.hypot(dx / dt, dz / dt)` becomes `0 / 0 = NaN`. That NaN sticks in the walk animation's `swing` accumulator, so every limb transform is NaN and three.js skips the mesh. The limb transforms were read from the live scene with `tools/probe-scene.mjs`. The build's tests pass because they step a fixed `dt`.

## Pipeline

1. **Gameplay footage.** `tools/capture3d.mjs` runs a built game in headless Chromium (SwiftShader) on a virtual clock. `performance.now`, `Date.now`, `requestAnimationFrame` and timers advance only when a frame is captured, so a software renderer at about 1 fps still yields smooth 30 fps footage at real game speed. Inputs are scheduled per frame. The job files are in `captures/`; their `dist` paths assume the builds sit in `../builds/<name>/dist` next to the capture folder.
2. **Voice with word timings.** `tools/kokoro_timed.py` synthesizes each sentence with the same model, voice and settings as the voice repository's `kokoro_base.py`, and reads phoneme timings from Kokoro's duration output to time every word. The voice repository's `narrate.py --narration` then converts the speech to the saved voice. The conversion keeps the timing.
3. **Spec.** `gen_spec.py` writes `spec.voiced.json` from `voice/narration.json` and `voice/timings.json`.
4. **Render.**

```bash
npx tsx src/cli/render-example.ts validate examples/gamedna-demo/spec.voiced.json
npx tsx src/cli/render-example.ts video examples/gamedna-demo/spec.voiced.json out/videos/gamedna-demo.mp4
```

Set `GAMEDNA_DIR` (Playwright comes from the game-dna checkout), `TTS_DIR` or `FFMPEG` when the tools cannot find these checkouts at `../game-dna` and `../youtube-voice-tts`.

## Notes

- The narration respells words for the voice: `Keero` for Kiro, `Game DNA` for GameDNA and `three J S` for three.js. On-screen text uses the real names.
- The voice conversion softens the N in "DNA". A speech-to-text check heard "DMA" in some lines. The on-screen text always reads GameDNA.
- Footage in `media/` was re-encoded at CRF 24 to keep the repository small; `gamedna-demo.mp4` was rendered from the original CRF 17 captures.
