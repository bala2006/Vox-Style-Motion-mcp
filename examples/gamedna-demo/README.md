# GameDNA demo: the instincts of a game studio, for Kiro

A 2:26 box-style demo video for [GameDNA](https://github.com/bala2006/game-dna) (Kiroween 2026, Skeleton Crew). It explains GameDNA in plain words, then shows a real-world benchmark: two requests a person might type, each built twice by Kiro (alone, and with GameDNA), and the player checks that ran on all four builds. It ends with how Kiro was used to build GameDNA and where to try it. The final render is `gamedna-demo.mp4` (1920×1080, 30 fps, H.264/AAC, 146.5 s, −16.3 LUFS).

The visuals are rendered by this repository's Remotion pipeline. The narration comes from the local [youtube-voice-tts](https://github.com/bala2006/youtube-voice-tts) voice (`voice.ps1`). ElevenLabs and Sarvam are not used.

## Scenes

| Scene | What it shows | Source of the numbers |
|---|---|---|
| `hook` | The Kiro-alone zombie game passes its 45 tests, yet the jump is 0.94 m on a 144 Hz laptop and 0.86 m on a 30 Hz phone | game-dna `evaluations/real-world/builds.json`, `results/kiro-lastlight.json` (LL-1) |
| `what` | What GameDNA is: 25 skills, 24 Kit modules and a Director; Kiro still writes the code | game-dna `power/skills`, `packages/kit` |
| `test` | The two requests, the four builds, and the twelve checks written before any build | game-dna `evaluations/real-world/BRIEFS.md`, `TESTS.md` |
| `clock` | LL-1 jump height at 30, 60 and 144 Hz | `results/*-lastlight.json` (LL-1) |
| `camera` | LL-2: backing up against a house. The camera goes 4.59 m into the house without GameDNA and at most 0.1 m with it; both fail the strict check | `results/*-lastlight.json` (LL-2, trial 0 is the filmed wall) |
| `tie` | The other ten checks pass for both builds | `results/*.json` |
| `code` | The GameDNA racer wrote 38% fewer game lines (3,774 vs 2,341) with 17 Kit modules; the zombie game shipped 95 tests vs 45 | `builds.json` |
| `kiro` | How Kiro built GameDNA: 2 specs with 46 tasks checked off, 5 steering files, 2 hooks, 10 agents, and Kiro sub-agents that built the four benchmark games | game-dna `.kiro/`, `integration/kiro/agents` |
| `try` | The test lab on GitHub Pages and the four demo games | game-dna `site/` |
| `close` | "Kiro writes the code. GameDNA gives it the instincts of a game studio." | |

## Pipeline

1. **Gameplay footage.** `tools/film.mjs` loads a built benchmark game in headless Chromium (SwiftShader) with the game-dna lab harness (`site/lab/harness.js`) as an init script. The harness runs the game on a virtual clock, so a software renderer still yields frame-exact 30 fps footage at real game speed. The job files are in `captures/`; their `dist` paths assume the four builds sit in `../builds/<name>/dist` next to the job file.
2. **Site screenshots.** `tools/site-shots.mjs` serves the built game-dna site (`_site/`) and takes 1920×1080 screenshots of the home page and the lab.
3. **Wall diagrams.** `tools/wall-diagrams.mjs` draws the top-view diagrams for the camera scene from the LL-2 numbers.
4. **Voice.** Each line of `voice/narration.json` was synthesized with youtube-voice-tts `voice.ps1`, then sped up 1.07× with FFmpeg `atempo`. `tools/align.py` aligns every word of the final audio with faster-whisper (`small.en`) and writes `voice/timings.json`, so visuals are anchored to when each word is actually spoken.
5. **Spec.** `gen_spec.py` writes `spec.voiced.json` from the narration and the timings.
6. **Render.**

```bash
npx tsx src/cli/render-example.ts validate examples/gamedna-demo/spec.voiced.json
npx tsx src/cli/render-example.ts video examples/gamedna-demo/spec.voiced.json out/videos/gamedna-demo.mp4
```

The tools read Playwright from a game-dna checkout and FFmpeg from the youtube-voice-tts runtime. Set `GAMEDNA_DIR` for `wall-diagrams.mjs` when game-dna is not at `../game-dna`; `film.mjs` and `site-shots.mjs` use absolute paths at the top of each file.

## Notes

- The narration respells words for the voice: `Keero` for Kiro and `Game DNA` for GameDNA. On-screen text uses the real names.
- The voice softens some words. A speech-to-text check of the final audio heard "DMA" for DNA in some lines and "Hero" for Kiro. On-screen text always reads Kiro and GameDNA.
- Sync check: the same speech-to-text pass on the final render placed "Hooks", "Skeleton" and "instincts" within 0.07 s of the times the spec expects.
- Footage in `media/` was re-encoded at CRF 20 to keep the repository small.
