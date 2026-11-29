"""Builds spec.voiced.json for the GameDNA demo (Vox box style) from narration + Kokoro timings.

Footage is 1280x720; screen overlays use the box's 1920x1080 recording pixels (footage px x 1.5).
"""
import json
from pathlib import Path

HERE = Path(__file__).parent
narr = {s['id']: s['text'] for s in json.loads((HERE / 'voice' / 'narration.json').read_text())}
timings = json.loads((HERE / 'voice' / 'timings.json').read_text())

LEFT = dict(x=70, y=250, w=860, rotate=-0.7, enterFrom='left')
RIGHT = dict(x=990, y=250, w=860, rotate=0.6, enterFrom='right')


def screen(side, url, src, time_map, max_sec, camera=None, overlays=None, at=4):
    el = {'type': 'screen', 'at': at, **side, 'url': url, 'badge': {'text': 'LIVE', 'speed': 'REAL BUILD'},
          'media': [{'src': src, 'timeMap': time_map, 'maxSec': max_sec}]}
    if camera: el['camera'] = camera
    if overlays: el['overlays'] = overlays
    return el


def side_tags(at=8):
    return [
        {'type': 'tag', 'at': at, 'x': 92, 'y': 158, 'text': 'WITHOUT GAMEDNA', 'color': 'red', 'size': 40, 'rotate': -2},
        {'type': 'tag', 'at': at + 4, 'x': 1012, 'y': 158, 'text': 'WITH GAMEDNA', 'color': 'yellow', 'size': 40, 'rotate': 2},
    ]


def kicker(text, at=10, x=None):
    el = {'type': 'typewriter', 'text': text, 'at': at, 'y': 44, 'size': 24}
    if x is not None: el['x'] = x
    return el


def cam(*keys):
    return [{'at': a, 'x': x, 'y': y, 'zoom': z} for a, x, y, z in keys]


scenes = []

# 1 HOOK ------------------------------------------------------------------------------------------
scenes.append({'id': 'hook', 'transition': 'cut', 'minDuration': 236, 'elements': [
    kicker('KIROWEEN 2026 · SKELETON CREW · GAMEDNA', at=4),
    {'type': 'headline', 'text': 'Ask an AI for a 3D game, / and it will ==pass its own tests.==', 'y': 104, 'size': 76, 'lineHeight': 1.16},
    {'type': 'terminal', 'at': 'tests-4', 'x': 130, 'y': 470, 'w': 780, 'title': 'TRAIL WALK · BUILT BY ORDINARY KIRO', 'rotate': -1.5, 'size': 30,
     'lines': [{'cmd': 'npx tsc --noEmit', 'verdict': 'PASS', 'ok': True, 'at': 'tests-4'},
               {'cmd': 'npx vitest --run', 'verdict': '36 PASSED', 'ok': True, 'at': 'tests+10'}]},
    {'type': 'arrow', 'at': 'Then', 'from': [930, 640], 'to': [1060, 610], 'bend': -0.35},
    {'type': 'polaroid', 'at': 'press-2', 'src': 'media/plain-walk-empty.png', 'x': 1080, 'y': 380, 'w': 680, 'rotate': 3,
     'caption': '"3rd person" view, seed 7'},
    {'type': 'stamp', 'at': 'play+8', 'text': 'WHERE IS THE PLAYER?', 'x': 1130, 'y': 900, 'size': 52, 'rotate': -5},
]})

# 2 SETUP -----------------------------------------------------------------------------------------
scenes.append({'id': 'setup', 'transition': 'pushRight', 'source': 'Briefs, builds and measurements: gamedna-demo/builds · 2026-11-29',
 'elements': [
    kicker('THE EXPERIMENT · ONE RUN EACH · NO RETRIES'),
    {'type': 'headline', 'text': 'Same brief, same Kiro, / ==one run each.==', 'y': 96, 'size': 82, 'lineHeight': 1.15,
     'wordAt': ['Same', 'brief', 'same#2', 'Keero', 'one', 'run', 'each']},
    {'type': 'paperCard', 'at': 'project-4', 'x': 150, 'y': 420, 'w': 650, 'h': 360, 'rotate': -2.2, 'fill': 'white', 'seed': 3,
     'kicker': 'SPECIMEN A · EMPTY PROJECT', 'title': 'WITHOUT GAMEDNA', 'titleSize': 64,
     'items': [{'text': 'three 0.170 · vite 7.3 · vitest 4.1', 'at': 'project'},
               {'text': 'Kiro, the session model', 'at': 'starts'},
               {'text': 'Skills and Kit modules', 'value': '0', 'valueColor': 'red', 'at': 'empty'}]},
    {'type': 'cutout', 'at': 'DNA-6', 'src': 'media/helix.svg', 'x': 850, 'y': 360, 'w': 220, 'h': 586, 'rotate': -8},
    {'type': 'paperCard', 'at': 'other', 'x': 1120, 'y': 420, 'w': 650, 'h': 360, 'rotate': 2, 'seed': 7,
     'kicker': 'SPECIMEN B · INSTALL.MJS --KIT', 'title': 'WITH GAMEDNA', 'titleSize': 64,
     'items': [{'text': 'Same stack, same model', 'at': 'other'},
               {'text': 'Director + 25 skills', 'at': 'DNA'},
               {'text': 'Kit modules in src/kit', 'value': '24', 'valueColor': 'red', 'at': 'installed'}]},
    {'type': 'tape', 'at': 'project-4', 'x': 420, 'y': 402, 'w': 140, 'rotate': -5},
    {'type': 'tape', 'at': 'other', 'x': 1380, 'y': 402, 'w': 140, 'rotate': 4},
]})

# 3 RACE ------------------------------------------------------------------------------------------
race_map = [{'at': 'start', 't': 0.3}, {'at': 'end', 't': 11.9}]
scenes.append({'id': 'race', 'transition': 'pushBottom', 'elements': [
    kicker('GAME 1 · RIDGELINE RACER · SEED 7 · AUTOMATIC DRIVER'),
    *side_tags(),
    screen(LEFT, 'plain-racer · ordinary Kiro', 'media/plain-racer-chase.mp4', race_map, 11.95,
           camera=cam(('start', 960, 540, 1), ('flat-8', 960, 540, 1), ('boxy+6', 960, 640, 1.55), ('stage-6', 960, 640, 1.55), ('stage+10', 960, 540, 1)),
           overlays=[{'type': 'markerBox', 'at': 'boxy', 'box': [800, 540, 330, 230], 'color': 'red', 'width': 6, 'exitAt': 'stage'}]),
    screen(RIGHT, 'dna-racer · Kiro + GameDNA', 'media/dna-racer-chase.mp4', race_map, 11.95,
           camera=cam(('start', 960, 540, 1), ('coupe-10', 960, 540, 1), ('coupe+8', 960, 600, 1.5)),
           overlays=[{'type': 'markerBox', 'at': 'coupe', 'box': [790, 500, 340, 250], 'exitAt': 'end'}], at=8),
    {'type': 'stamp', 'at': 'test', 'text': '21 TESTS PASS', 'x': 250, 'y': 800, 'size': 46, 'rotate': -4, 'color': 'ink'},
    {'type': 'stamp', 'at': 'test+6', 'text': '28 TESTS PASS', 'x': 1180, 'y': 800, 'size': 46, 'rotate': 3, 'color': 'ink'},
    {'type': 'tag', 'at': 'flat', 'x': 170, 'y': 920, 'text': 'FLAT LIGHT · BOXY CAR', 'color': 'white', 'size': 40, 'rotate': -2},
    {'type': 'tag', 'at': 'sky', 'x': 1080, 'y': 905, 'text': 'SKY · SUN SHADOWS · FOG', 'color': 'yellow', 'size': 40, 'rotate': 2},
    {'type': 'tag', 'at': 'dimensions-4', 'x': 1240, 'y': 985, 'text': 'COUPE 4.5 × 1.9 × 1.28 M', 'color': 'white', 'size': 30, 'rotate': -1, 'font': 'typewriter'},
]})

# 4 COCKPIT ---------------------------------------------------------------------------------------
cock_map = [{'at': 'start', 't': 10.3}, {'at': 'cockpit', 't': 11.1}, {'at': 'eye', 't': 12.9}, {'at': 'end', 't': 13.9}]
scenes.append({'id': 'cockpit', 'transition': 'pushRight', 'elements': [
    kicker('PRESS C · CHASE, CHASE FAR, HOOD, COCKPIT'),
    *side_tags(),
    screen(LEFT, 'plain-racer · cockpit view', 'media/plain-racer.mp4', cock_map, 13.95,
           overlays=[{'type': 'highlight', 'at': 'glowing', 'box': [0, 668, 1920, 412], 'color': 'red', 'exitAt': 'camera'},
                     {'type': 'markerBox', 'at': 'glowing+2', 'box': [12, 668, 1896, 400], 'color': 'red', 'width': 7}]),
    screen(RIGHT, 'dna-racer · cockpit view', 'media/dna-racer.mp4', cock_map, 13.95,
           camera=cam(('start', 960, 540, 1), ('eye-8', 960, 540, 1), ('eye+10', 900, 560, 1.3)),
           overlays=[{'type': 'markerBox', 'at': 'dash', 'box': [430, 680, 1480, 250], 'exitAt': 'pillars'},
                     {'type': 'markerBox', 'at': 'pillars', 'box': [370, 370, 270, 330], 'exitAt': 'mirror'},
                     {'type': 'circle', 'at': 'mirror', 'box': [355, 630, 175, 100], 'color': 'red', 'pad': 16}], at=8),
    {'type': 'tag', 'at': 'third', 'x': 180, 'y': 830, 'text': '39% OF THE VIEW IS HOOD', 'color': 'white', 'size': 42, 'rotate': -3},
    {'type': 'tag', 'at': 'driver', 'x': 1080, 'y': 830, 'text': "CAMERA ON THE CAR'S EYE MOUNT", 'color': 'yellow', 'size': 38, 'rotate': 2},
    {'type': 'label', 'at': 'mirror', 'x': 1090, 'y': 930, 'text': 'buildCar() · @gamedna/kit/vehicle', 'size': 26, 'font': 'typewriter'},
]})

# 5 WALK ------------------------------------------------------------------------------------------
scenes.append({'id': 'walk', 'transition': 'pushBottom', 'elements': [
    kicker('GAME 2 · TRAIL WALK · THIRD PERSON · SEED 7'),
    *side_tags(),
    screen(LEFT, 'plain-walk · "3rd person"', 'media/plain-walk-third.mp4', [{'at': 'start', 't': 0.4}, {'at': 'end', 't': 14.6}], 14.7,
           overlays=[{'type': 'circle', 'at': 'person#2', 'box': [790, 500, 340, 470], 'color': 'red', 'pad': 20, 'width': 8}]),
    screen(RIGHT, 'dna-walk · third person', 'media/dna-walk-third.mp4',
           [{'at': 'start', 't': 0.4}, {'at': 'walker-4', 't': 0.6}, {'at': 'parked', 't': 4.3}, {'at': 'end', 't': 6.6}], 14.7,
           overlays=[{'type': 'markerBox', 'at': 'walker', 'box': [780, 470, 260, 520], 'exitAt': 'strolls'}], at=8),
    {'type': 'stamp', 'at': 'person#2+4', 'text': 'THE INVISIBLE MAN', 'x': 200, 'y': 830, 'size': 58, 'rotate': -6},
    {'type': 'tag', 'at': 'meters', 'x': 1040, 'y': 820, 'text': '1.75 M · MEASURED BODY RATIOS', 'color': 'white', 'size': 32, 'rotate': -2, 'font': 'typewriter'},
    {'type': 'stamp', 'at': 'village-6', 'text': "IT'S ALIVE!", 'x': 1330, 'y': 900, 'size': 74, 'rotate': 5, 'color': 'red'},
]})

# 6 BUG -------------------------------------------------------------------------------------------
scenes.append({'id': 'bug', 'transition': 'pushRight', 'source': 'builds/plain-walk/src/sim/player.ts, lines 127 to 133; walker transforms read from the live three.js scene',
 'elements': [
    kicker('WHY THE WALKER VANISHED', x=120),
    {'type': 'headline', 'text': 'So where / ==did he go?==', 'align': 'left', 'x': 120, 'y': 96, 'size': 92, 'width': 760},
    {'type': 'paperCard', 'at': 'frame', 'x': 120, 'y': 390, 'w': 860, 'h': 250, 'rotate': -1.2, 'fill': 'white', 'seed': 11,
     'kicker': 'PLAIN-WALK · SRC/SIM/PLAYER.TS',
     'items': [{'prefix': '127', 'text': 'const ax = (p.x - x0) / dt;', 'at': 'frame'},
               {'prefix': '128', 'text': 'const az = (p.z - z0) / dt;', 'at': 'frame+3'},
               {'prefix': '133', 'text': 'p.speed = Math.hypot(ax, az);', 'at': 'Speed'}]},
    {'type': 'bigNumber', 'at': 'Not-2', 'text': 'NaN', 'x': 1440, 'y': 110, 'size': 250, 'color': 'red', 'align': 'center'},
    {'type': 'steps', 'at': 'zero', 'x': 1060, 'y': 440, 'w': 760, 'size': 30,
     'items': [{'tool': 'frame 1', 'text': 'dt = 0 s', 'at': 'zero'},
               {'tool': 'speed', 'text': '0 / 0 = NaN', 'at': 'divided'},
               {'tool': 'animation', 'text': 'swing stays NaN', 'at': 'recovers'},
               {'tool': 'three.js', 'text': 'walker is never drawn', 'at': 'drawn', 'highlight': True}]},
    {'type': 'terminal', 'at': 'thirty', 'x': 120, 'y': 760, 'w': 860, 'title': 'PLAIN-WALK', 'size': 28, 'rotate': 0.8,
     'lines': [{'cmd': 'npx vitest --run', 'verdict': '36 PASSED', 'ok': True, 'at': 'thirty', 'output': 'every test steps a fixed dt'}]},
    {'type': 'stamp', 'at': 'fixed', 'text': 'TESTS PASS · GAME BROKEN', 'x': 1080, 'y': 910, 'size': 50, 'rotate': -4},
]})

# 7 KIT -------------------------------------------------------------------------------------------
scenes.append({'id': 'kit', 'transition': 'pushBottom', 'source': 'packages/kit/src/loop.ts · npx vitest --run packages/kit: 18 files, 210 tests',
 'elements': [
    kicker('WITH GAMEDNA · @GAMEDNA/KIT/LOOP'),
    {'type': 'headline', 'text': 'Sixty ticks a second. / ==Never a zero-length step.==', 'y': 96, 'size': 80, 'lineHeight': 1.16},
    {'type': 'cutout', 'at': 'Game', 'src': 'media/helix.svg', 'x': 130, 'y': 380, 'w': 200, 'h': 533, 'rotate': -6},
    {'type': 'terminal', 'at': 'loop-6', 'x': 420, 'y': 420, 'w': 960, 'title': 'DNA-WALK · SRC/MAIN.TS', 'size': 28, 'rotate': -0.8,
     'lines': [{'cmd': 'runFixedStep({ hz: 60, tick, render })', 'at': 'loop-6', 'output': 'tick() only ever runs whole 1/60 s steps'},
               {'cmd': 'npx vitest --run packages/kit', 'at': 'covered', 'verdict': '210 PASSED', 'ok': True}]},
    {'type': 'countUp', 'at': 'hundred', 'x': 1630, 'y': 470, 'to': 210, 'size': 190, 'frames': 18, 'label': 'KIT TESTS', 'align': 'center'},
    {'type': 'tag', 'at': 'written', 'x': 1460, 'y': 800, 'text': 'WRITTEN ONCE', 'color': 'yellow', 'size': 46, 'rotate': 3},
]})

# 8 NUMBERS ---------------------------------------------------------------------------------------
scenes.append({'id': 'numbers', 'transition': 'pushRight',
 'source': 'Non-test TypeScript lines outside src/kit (wc -l). Racer 2,609 vs 1,795; walk 2,514 vs 1,535',
 'elements': [
    kicker('LINES OF GAME CODE EACH BUILD WROTE ITSELF'),
    {'type': 'barChart', 'x': 140, 'w': 1120, 'baselineY': 940, 'maxHeight': 560,
     'bars': [{'label': 'RACER · PLAIN', 'value': 2609, 'color': 'ink', 'at': 'fewer'},
              {'label': 'RACER · GAMEDNA', 'value': 1795, 'color': 'red', 'at': 'Thirty'},
              {'label': 'WALK · PLAIN', 'value': 2514, 'color': 'ink', 'at': 'fewer+4'},
              {'label': 'WALK · GAMEDNA', 'value': 1535, 'color': 'red', 'at': 'nine'}]},
    *[{'type': 'label', 'at': at, 'x': cx, 'y': 940 - round(560 * v / 2609) - 62, 'text': f'{v:,}', 'size': 46, 'font': 'number', 'align': 'center', 'color': col}
      for cx, v, at, col in [(280, 2609, 'fewer+6', 'ink'), (560, 1795, 'Thirty+6', 'red'), (840, 2514, 'fewer+10', 'ink'), (1120, 1535, 'nine+6', 'red')]],
    {'type': 'countUp', 'at': 'fifteen', 'x': 1590, 'y': 170, 'to': 15, 'size': 210, 'label': 'KIT MODULES EACH', 'align': 'center'},
    {'type': 'tag', 'at': 'Thirty', 'x': 1400, 'y': 600, 'text': '-31% RACER', 'color': 'red', 'size': 64, 'rotate': -3},
    {'type': 'tag', 'at': 'nine', 'x': 1400, 'y': 760, 'text': '-39% WALK', 'color': 'red', 'size': 64, 'rotate': 2},
]})

# 9 HOW -------------------------------------------------------------------------------------------
scenes.append({'id': 'how', 'transition': 'pushBottom', 'elements': [
    kicker('INSIDE GAMEDNA · THE DIRECTOR SKILL', x=120),
    {'type': 'headline', 'text': 'Knowledge that / ==points at code.==', 'align': 'left', 'x': 120, 'y': 96, 'size': 86, 'width': 760, 'at': 'How'},
    {'type': 'steps', 'at': 'fingerprints', 'x': 120, 'y': 400, 'w': 720, 'size': 34,
     'items': [{'tool': 'fingerprint', 'text': 'three 0.170.0, tested', 'at': 'fingerprints'},
               {'tool': 'contracts', 'text': 'units, timestep, events', 'at': 'Contracts'},
               {'tool': 'skill', 'text': '1 of 25, when needed', 'at': 'decision'},
               {'tool': 'src/kit', 'text': 'tested module, not prose', 'at': 'tested', 'highlight': True}]},
    {'type': 'terminal', 'at': 'fingerprints', 'x': 920, 'y': 400, 'w': 900, 'title': 'GAME-DNA', 'size': 27, 'rotate': 1,
     'lines': [{'cmd': 'node fingerprint.mjs', 'verdict': 'THREE 0.170.0 · TESTED', 'ok': True, 'at': 'fingerprints'},
               {'cmd': 'npm run check:knowledge', 'verdict': '25 SKILLS · 0 PROBLEMS', 'ok': True, 'at': 'focused'},
               {'cmd': 'npx vitest --run', 'verdict': '347 PASSED', 'ok': True, 'at': 'points'}]},
    {'type': 'tag', 'at': 'prose', 'x': 980, 'y': 760, 'text': 'ALL 25 SKILL DESCRIPTIONS: ABOUT 2,100 TOKENS', 'color': 'white', 'size': 28, 'rotate': -2, 'font': 'typewriter'},
]})

# 10 KIRO -----------------------------------------------------------------------------------------
card = lambda x, rot, seed, at, kick, title, body, fill='white': {
    'type': 'paperCard', 'at': at, 'x': x, 'y': 400, 'w': 400, 'h': 340, 'rotate': rot, 'seed': seed, 'fill': fill,
    'kicker': kick, 'title': title, 'titleSize': 60, 'body': body, 'bodySize': 27}
scenes.append({'id': 'kiro', 'transition': 'pushRight', 'source': 'game-dna/.kiro and integration/kiro · evaluations/delegation/README.md',
 'elements': [
    kicker('BUILT WITH KIRO · .KIRO/ IS IN THE REPO'),
    {'type': 'headline', 'text': 'Built with ==Kiro itself.==', 'y': 110, 'size': 92, 'wordAt': ['built', 'with', 'Keero', 'itself']},
    card(110, -2.5, 2, 'Specs', '.KIRO/SPECS', 'SPECS', 'gamedna-mvp and gamedna-2: requirements, design and tasks for every phase'),
    card(545, 1.5, 5, 'Steering', '.KIRO/STEERING', 'STEERING', 'Five files: product, structure, tech, docs style, clean slate'),
    card(980, -1.5, 8, 'Hooks', '.KIRO/HOOKS', 'HOOKS', 'PostTaskExec and Stop run the regression suite', 'yellow'),
    card(1415, 2.5, 13, 'agents', 'INTEGRATION/KIRO/AGENTS', 'AGENTS', 'Director + 9 specialists, each with its own skills'),
    {'type': 'stamp', 'at': 'scope', 'text': '0 OUT-OF-SCOPE WRITES', 'x': 1080, 'y': 880, 'size': 54, 'rotate': -4},
]})

# 11 SKELETON -------------------------------------------------------------------------------------
scenes.append({'id': 'skeleton', 'transition': 'pushBottom', 'elements': [
    kicker('SKELETON CREW · ONE FOUNDATION, FOUR GAMES'),
    {'type': 'headline', 'text': 'One skeleton, ==four games.==', 'y': 100, 'size': 92},
    {'type': 'polaroid', 'at': 'Phaser', 'src': 'media/gravity-shift.png', 'x': 90, 'y': 330, 'w': 380, 'rotate': -4, 'caption': 'Gravity Shift · Phaser'},
    {'type': 'polaroid', 'at': 'Phaser+8', 'src': 'media/neon-survivor.png', 'x': 540, 'y': 400, 'w': 380, 'rotate': 3, 'caption': 'Neon Survivor · Phaser'},
    {'type': 'polaroid', 'at': 'three', 'src': 'media/shipped-racer.png', 'x': 990, 'y': 330, 'w': 380, 'rotate': -2, 'caption': 'Ridgeline Racer · three.js'},
    {'type': 'polaroid', 'at': 'S', 'src': 'media/shipped-walk.jpg', 'x': 1440, 'y': 400, 'w': 380, 'rotate': 4, 'caption': 'Trail Walk · three.js'},
    {'type': 'stamp', 'at': 'same', 'text': 'SAME KIT', 'x': 820, 'y': 880, 'size': 72, 'rotate': -5},
]})

# 12 CLOSE ----------------------------------------------------------------------------------------
scenes.append({'id': 'close', 'transition': 'pushBottom', 'background': 'black', 'minDuration': 236, 'elements': [
    {'type': 'headline', 'text': 'Kiro writes the code. / GameDNA gives it / ==the instincts of a game studio.==', 'align': 'left', 'x': 150, 'y': 250,
     'size': 92, 'lineHeight': 1.2, 'wordAt': ['Keero', 'writes', 'the', 'code', 'Game', 'gives', 'it', 'the#2', 'instincts', 'of', 'a', 'game#2', 'studio']},
    {'type': 'typewriter', 'text': 'GITHUB.COM/BALA2006/GAME-DNA · MIT · KIROWEEN 2026', 'at': 'studio+6', 'x': 156, 'y': 800, 'size': 26, 'color': 'onBlack'},
]})

for s in scenes:
    s['narration'] = narr[s['id']]
spec = {
    'title': 'GameDNA: the same brief, with and without',
    'cadence': 'smooth',
    'fade': {'in': 12, 'out': 22},
    'scenes': scenes,
    'voiceover': {k: {'audio': f'voice/{k}.wav', 'duration': v['duration'], 'words': v['words']} for k, v in timings.items()},
}
(HERE / 'spec.voiced.json').write_text(json.dumps(spec, indent=1, ensure_ascii=False) + '\n')
print('scenes', len(scenes))
