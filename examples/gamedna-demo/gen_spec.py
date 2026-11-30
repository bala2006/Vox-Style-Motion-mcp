"""Builds spec.voiced.json for the GameDNA demo (Vox box style) from the narration and its aligned word timings.

Every number on screen comes from game-dna/evaluations/real-world (builds.json and results/*.json).
Footage is 960x540; screen overlays use the box's 1920x1080 recording pixels (footage px x 2).
"""
import json
from pathlib import Path

HERE = Path(__file__).parent
narr = {s['id']: s['text'] for s in json.loads((HERE / 'voice' / 'narration.json').read_text())}
timings = json.loads((HERE / 'voice' / 'timings.json').read_text())


def kicker(text, at=4, x=None):
    el = {'type': 'typewriter', 'text': text, 'at': at, 'y': 44, 'size': 24}
    if x is not None:
        el['x'] = x
    return el


def screen(x, y, w, url, src, at=4, rotate=-0.5, enter='bottom', time_map=None, max_sec=None, overlays=None, camera=None, badge=True, **media):
    m = {'src': src, **media}
    if time_map:
        m['timeMap'] = time_map
    if max_sec:
        m['maxSec'] = max_sec
    el = {'type': 'screen', 'at': at, 'x': x, 'y': y, 'w': w, 'rotate': rotate, 'enterFrom': enter, 'url': url, 'media': [m]}
    if badge:
        el['badge'] = {'text': 'LIVE', 'speed': 'REAL BUILD'}
    if overlays:
        el['overlays'] = overlays
    if camera:
        el['camera'] = camera
    return el


def later(at, n):
    """Anchor `at` shifted n frames later ("word", "word+4" or a frame number)."""
    if not isinstance(at, str):
        return at + n
    word, plus, off = at.partition('+')
    return f'{word}+{(int(off) if plus else 0) + n}'


def bar_value_labels(x, w, base, max_h, bars, fmt, size=40):
    top = max(v for _, v, _, _ in bars)
    slot = w / len(bars)
    return [{'type': 'label', 'at': later(at, 6), 'x': round(x + (i + 0.5) * slot), 'y': round(base - max_h * v / top - 58),
             'text': fmt(v), 'size': size, 'font': 'number', 'align': 'center', 'color': col}
            for i, (_, v, col, at) in enumerate(bars)]


scenes = []

# 1 HOOK: a passing test suite, a jump that changes with the screen -------------------------------
scenes.append({'id': 'hook', 'transition': 'cut', 'elements': [
    kicker('LAST LIGHT · A ZOMBIE GAME BUILT BY KIRO ALONE', at=2),
    screen(1000, 140, 820, 'kiro-lastlight · Kiro alone', 'media/kiro-lastlight-wall.mp4', at=2, rotate=0.8, enter='right', max_sec=2.9,
           camera=[{'at': 'start', 'x': 960, 'y': 560, 'zoom': 1.5}],
           overlays=[{'type': 'circle', 'at': 'you', 'box': [895, 465, 130, 200], 'pad': 18, 'color': 'red', 'width': 8},
                     {'type': 'tag', 'at': 'you+3', 'x': 1080, 'y': 450, 'text': 'YOU', 'color': 'yellow', 'size': 64, 'rotate': 3}]),
    {'type': 'terminal', 'at': 'passed-10', 'x': 110, 'y': 160, 'w': 800, 'title': 'LAST LIGHT · KIRO ALONE', 'size': 32, 'rotate': -1.2,
     'lines': [{'cmd': 'npx vitest --run', 'verdict': '45 PASSED', 'ok': True, 'at': 'passed-10'}]},
    {'type': 'paperCard', 'at': 'laptop-2', 'x': 110, 'y': 420, 'w': 390, 'h': 270, 'rotate': -2, 'fill': 'white', 'seed': 3,
     'kicker': 'GAMING LAPTOP · 144 HZ', 'title': '0.94 M', 'titleSize': 104, 'body': 'jump height', 'bodySize': 28},
    {'type': 'paperCard', 'at': 'phone-2', 'x': 530, 'y': 440, 'w': 390, 'h': 270, 'rotate': 1.6, 'seed': 6,
     'kicker': 'PHONE · 30 HZ', 'title': '0.86 M', 'titleSize': 104, 'body': 'jump height', 'bodySize': 28},
    {'type': 'tag', 'at': 'phone+4', 'x': 150, 'y': 770, 'text': 'SAME BUTTON, DIFFERENT JUMP', 'color': 'yellow', 'size': 44, 'rotate': -2},
    {'type': 'stamp', 'at': 'Players', 'text': 'PLAYERS NOTICE.', 'x': 1090, 'y': 740, 'size': 70, 'rotate': -4, 'color': 'red'},
    {'type': 'stamp', 'at': 'Tests#2', 'text': "TESTS DIDN'T.", 'x': 1330, 'y': 880, 'size': 58, 'rotate': 3, 'color': 'ink'},
]})

# 2 WHAT: GameDNA in one breath ---------------------------------------------------------------------
card3 = lambda x, rot, seed, at, kick, title, body, fill='white': {
    'type': 'paperCard', 'at': at, 'x': x, 'y': 630, 'w': 520, 'h': 230, 'rotate': rot, 'seed': seed, 'fill': fill,
    'kicker': kick, 'title': title, 'titleSize': 60, 'body': body, 'bodySize': 28}
scenes.append({'id': 'what', 'transition': 'pushRight', 'elements': [
    kicker('WHAT IS GAMEDNA?'),
    {'type': 'headline', 'text': 'Kiro can ==write a game.==', 'y': 92, 'size': 88, 'wordAt': ['Keero', 'can', 'write', 'a', 'game.']},
    {'type': 'paperCard', 'at': 'lacks', 'x': 120, 'y': 260, 'w': 820, 'h': 250, 'rotate': -1.5, 'seed': 4,
     'kicker': 'WHAT IT LACKS', 'title': "A STUDIO'S EXPERIENCE", 'titleSize': 58,
     'items': [{'text': 'A steady clock for physics', 'at': 'steady'},
               {'text': 'A camera that dodges walls', 'at': 'dodges'}]},
    {'type': 'cutout', 'at': 'Game-4', 'src': 'media/helix.svg', 'x': 1000, 'y': 230, 'w': 130, 'h': 347, 'rotate': -7},
    {'type': 'tag', 'at': 'packs', 'x': 1170, 'y': 300, 'text': 'GAMEDNA PACKS IT', 'color': 'yellow', 'size': 54, 'rotate': -2},
    {'type': 'tag', 'at': 'into', 'x': 1190, 'y': 390, 'text': 'INTO KIRO', 'color': 'yellow', 'size': 54, 'rotate': 1.5},
    card3(120, -2, 2, 'Twenty', 'KNOW-HOW', '25 SKILLS', 'Read when a decision comes up'),
    card3(700, 1.5, 5, 'twenty#2', 'TESTED CODE', '24 BUILDING BLOCKS', 'Kit modules, all covered by tests'),
    card3(1280, -1, 8, 'director', 'PLANNING', '1 DIRECTOR', 'Plans the work and calls the specialists', 'yellow'),
    {'type': 'stamp', 'at': 'still', 'text': 'KIRO STILL WRITES EVERY LINE', 'x': 1170, 'y': 490, 'size': 46, 'rotate': -3, 'color': 'red'},
]})

# 3 TEST: two real requests, four builds, twelve checks ---------------------------------------------
quad = [(110, 'kiro-lastlight · Kiro alone', 'media/kiro-lastlight-wall.mp4', 2.9, 'own', -1.2),
        (540, 'dna-lastlight · Kiro + GameDNA', 'media/dna-lastlight-walk.mp4', 4.9, 'Game', 1.0),
        (980, 'kiro-apex · Kiro alone', 'media/kiro-apex-drive.mp4', 4.9, 'own+4', -0.8),
        (1410, 'dna-apex · Kiro + GameDNA', 'media/dna-apex-drive.mp4', 4.9, 'Game+4', 1.2)]
scenes.append({'id': 'test', 'transition': 'pushBottom', 'source': 'Briefs: game-dna/evaluations/real-world/BRIEFS.md · checks: TESTS.md',
 'elements': [
    kicker('THE TEST · TWO REQUESTS · ONE RUN EACH · NO RETRIES'),
    {'type': 'paperCard', 'at': 'zombie-6', 'x': 110, 'y': 100, 'w': 840, 'h': 270, 'rotate': -1.4, 'fill': 'white', 'seed': 9,
     'kicker': 'REQUEST 1 · LAST LIGHT', 'bodySize': 28,
     'body': '"Build a small 3D zombie survival game… You play a person in third person, walking through a little village at dusk… Our players use everything from phones to gaming laptops with 144 Hz screens."'},
    {'type': 'paperCard', 'at': 'racer-6', 'x': 980, 'y': 120, 'w': 840, 'h': 270, 'rotate': 1.2, 'fill': 'white', 'seed': 12,
     'kicker': 'REQUEST 2 · APEX SPRINT', 'bodySize': 28,
     'body': '"Build a small 3D arcade racing game… Many of our players are on phones, others on gaming laptops with 144 Hz screens, and some use a controller."'},
    *[screen(x, 430, 410, url, src, at=at, rotate=rot, max_sec=ms, badge=False) for x, url, src, ms, at, rot in quad],
    {'type': 'tag', 'at': 'built', 'x': 120, 'y': 735, 'text': 'EACH REQUEST, BUILT TWICE', 'color': 'white', 'size': 40, 'rotate': -2},
    {'type': 'countUp', 'at': 'twelve', 'x': 1560, 'y': 730, 'to': 12, 'size': 190, 'frames': 12, 'label': 'PLAYER CHECKS', 'align': 'center'},
    {'type': 'stamp', 'at': 'written', 'text': 'WRITTEN BEFORE EITHER BUILD EXISTED', 'x': 120, 'y': 860, 'size': 50, 'rotate': -3, 'color': 'red'},
]})

# 4 CLOCK: LL-1 jump height on three screens ----------------------------------------------------------
jx, jw, jbase, jh = 120, 1080, 960, 430
jump_bars = [('30 HZ', 0.86, 'ink', 'eight'), ('60 HZ', 0.91, 'ink', 'phone'), ('144 HZ', 0.94, 'ink', 'nine'),
             ('30 HZ', 0.52, 'red', 'Point#3'), ('60 HZ', 0.52, 'red', 'Point#3+5'), ('144 HZ', 0.52, 'red', 'Point#3+10')]
scenes.append({'id': 'clock', 'transition': 'pushRight', 'source': 'LL-1 · results/kiro-lastlight.json and results/dna-lastlight.json · same input, Space held for 1/6 s',
 'elements': [
    kicker('CHECK 1 · THE SAME JUMP ON EVERY SCREEN'),
    {'type': 'headline', 'text': 'One jump, ==three screens.==', 'y': 92, 'size': 84, 'wordAt': ['Check', 'jump,', 'three', 'screens.']},
    {'type': 'barChart', 'x': jx, 'w': jw, 'baselineY': jbase, 'maxHeight': jh,
     'bars': [{'label': '', 'value': v, 'color': c, 'at': a} for l, v, c, a in jump_bars]},
    *bar_value_labels(jx, jw, jbase, jh, jump_bars, lambda v: f'{v:.2f} M'),
    *[{'type': 'label', 'at': later(a, 4), 'x': round(jx + (i + 0.5) * jw / 6), 'y': jbase + 14, 'text': l, 'size': 32, 'font': 'number', 'align': 'center', 'color': c}
      for i, (l, v, c, a) in enumerate(jump_bars)],
    {'type': 'tag', 'at': 'Keero', 'x': 150, 'y': 380, 'text': 'KIRO ALONE', 'color': 'white', 'size': 40, 'rotate': -2},
    {'type': 'tag', 'at': 'Game', 'x': 690, 'y': 600, 'text': 'KIRO + GAMEDNA', 'color': 'yellow', 'size': 36, 'rotate': 2, 'font': 'typewriter'},
    {'type': 'tag', 'at': 'tied', 'x': 1290, 'y': 300, 'text': 'TIED TO THE FRAME RATE', 'color': 'white', 'size': 40, 'rotate': -2},
    {'type': 'tag', 'at': 'laptop', 'x': 1330, 'y': 400, 'text': '8.5% APART', 'color': 'red', 'size': 76, 'rotate': 2},
    {'type': 'stamp', 'at': 'fixed', 'text': 'FIXED 60-TICK CLOCK', 'x': 1290, 'y': 620, 'size': 54, 'rotate': -3, 'color': 'ink'},
    {'type': 'tag', 'at': 'every', 'x': 1300, 'y': 780, 'text': '0% APART · EVERY SCREEN', 'color': 'yellow', 'size': 44, 'rotate': 1.5},
]})

# 5 CAMERA: LL-2 backing up against a house ----------------------------------------------------------
scenes.append({'id': 'camera', 'transition': 'pushBottom', 'source': 'LL-2 · 3 walls, 540 frames per build · deepest point past the wall surface: 4.59 m vs 0.1 m',
 'elements': [
    kicker('CHECK 2 · THE CAMERA STAYS OUT OF WALLS'),
    screen(80, 130, 840, 'kiro-lastlight · Kiro alone', 'media/kiro-lastlight-wall.mp4', at=2, rotate=-0.6, enter='left',
           time_map=[{'at': 'start', 't': 0.2}, {'at': 'back', 't': 0.7}, {'at': 'house.+14', 't': 2.4}], max_sec=2.9,
           overlays=[{'type': 'tag', 'at': 'camera', 'x': 420, 'y': 780, 'text': 'THE CAMERA IS INSIDE A HOUSE', 'color': 'red', 'size': 72, 'rotate': -2}]),
    screen(1000, 130, 840, 'dna-lastlight · Kiro + GameDNA', 'media/dna-lastlight-wall.mp4', at='Game-4', rotate=0.5, enter='right',
           time_map=[{'at': 'Game-4', 't': 0.7}, {'at': 'stops+12', 't': 2.4}], max_sec=2.9,
           overlays=[{'type': 'tag', 'at': 'surface', 'x': 700, 'y': 800, 'text': 'STOPS AT THE WALL', 'color': 'yellow', 'size': 72, 'rotate': 2}]),
    {'type': 'cutout', 'at': 'went', 'src': 'media/wall-kiro.png', 'x': 70, 'y': 700, 'w': 860, 'h': 300, 'rotate': -0.4},
    {'type': 'cutout', 'at': 'stops', 'src': 'media/wall-dna.png', 'x': 990, 'y': 700, 'w': 860, 'h': 300, 'rotate': 0.4},
    {'type': 'tag', 'at': 'dips', 'x': 1130, 'y': 940, 'text': 'DIPS 0.10 M', 'color': 'red', 'size': 40, 'rotate': -2},
    {'type': 'stamp', 'at': 'fails', 'exitAt': 'But', 'text': 'STRICT CHECK: BOTH FAIL', 'x': 640, 'y': 560, 'size': 58, 'rotate': -4, 'color': 'red'},
    {'type': 'tag', 'at': 'ten#2', 'x': 650, 'y': 560, 'text': '10 CM VS 4.59 M', 'color': 'yellow', 'size': 84, 'rotate': 2},
]})

# 6 TIE: the other ten checks -------------------------------------------------------------------------
pp = 'PASS · PASS'
scenes.append({'id': 'tie', 'transition': 'pushRight', 'source': 'LL-3 to LL-7 and AS-1 to AS-5 · Kiro alone / Kiro + GameDNA',
 'elements': [
    kicker('THE OTHER TEN CHECKS'),
    {'type': 'headline', 'text': 'Ten more checks. ==Both passed.==', 'y': 92, 'size': 80, 'wordAt': ['other', 'ten', 'checks?', 'Both', 'passed:']},
    {'type': 'paperCard', 'at': 'Both', 'x': 110, 'y': 270, 'w': 1080, 'h': 480, 'rotate': -1, 'fill': 'white', 'seed': 21,
     'kicker': 'KIRO ALONE · KIRO + GAMEDNA',
     'items': [{'text': 'The zombie finds its way around a house', 'value': pp, 'at': 'pathfinding'},
               {'text': 'Phone touch buttons, both games', 'value': pp, 'at': 'phone'},
               {'text': 'Game controller, both games', 'value': pp, 'at': 'controllers'},
               {'text': 'No memory build-up over 10 restarts, both games', 'value': pp, 'at': 'memory'},
               {'text': 'Life-size player and car', 'value': pp, 'at': 'life'},
               {'text': 'Racer speed is the same on every screen', 'value': pp, 'at': 'models+6'}]},
    {'type': 'stamp', 'at': 'good', 'text': 'KIRO ALONE IS GOOD', 'x': 1250, 'y': 360, 'size': 58, 'rotate': -5, 'color': 'ink'},
    {'type': 'tag', 'at': 'adds', 'x': 1270, 'y': 590, 'text': 'GAMEDNA ADDS', 'color': 'yellow', 'size': 58, 'rotate': -1.5},
    {'type': 'tag', 'at': 'studio', 'x': 1270, 'y': 690, 'text': 'WHAT A STUDIO KNOWS', 'color': 'yellow', 'size': 58, 'rotate': 1.5},
]})

# 7 CODE: less code, more tests -----------------------------------------------------------------------
cx_, cw_, cb_, ch_ = 140, 640, 960, 500
code_bars = [('KIRO ALONE', 3774, 'ink', 'racer'), ('KIRO WITH GAMEDNA', 2341, 'red', 'thirty')]
scenes.append({'id': 'code', 'transition': 'pushBottom', 'source': 'builds.json · non-test TypeScript lines outside src/kit (wc -l) · tests: vitest count',
 'elements': [
    kicker('APEX SPRINT · LINES OF GAME CODE EACH BUILD WROTE ITSELF'),
    {'type': 'headline', 'text': 'It also ==saves code.==', 'y': 92, 'size': 88, 'wordAt': ['It', 'also', 'saves', 'code.']},
    {'type': 'barChart', 'x': cx_, 'w': cw_, 'baselineY': cb_, 'maxHeight': ch_,
     'bars': [{'label': l, 'value': v, 'color': c, 'at': a} for l, v, c, a in code_bars]},
    *bar_value_labels(cx_, cw_, cb_, ch_, code_bars, lambda v: f'{v:,}', size=46),
    {'type': 'tag', 'at': 'percent', 'x': 760, 'y': 330, 'text': '38% LESS', 'color': 'red', 'size': 84, 'rotate': -3},
    {'type': 'countUp', 'at': 'seventeen', 'x': 1460, 'y': 250, 'to': 17, 'size': 200, 'frames': 14, 'label': 'TESTED KIT MODULES', 'align': 'center'},
    {'type': 'paperCard', 'at': 'zombie', 'x': 1110, 'y': 640, 'w': 700, 'h': 210, 'rotate': 1.5, 'seed': 14,
     'kicker': 'LAST LIGHT · TESTS SHIPPED',
     'items': [{'text': 'Kiro alone', 'value': '45', 'at': 'zombie'},
               {'text': 'Kiro + GameDNA', 'value': '95', 'valueColor': 'red', 'at': 'twice'}]},
]})

# 8 KIRO: how Kiro built GameDNA ----------------------------------------------------------------------
card4 = lambda x, rot, seed, at, kick, title, body, fill='white': {
    'type': 'paperCard', 'at': at, 'x': x, 'y': 330, 'w': 400, 'h': 280, 'rotate': rot, 'seed': seed, 'fill': fill,
    'kicker': kick, 'title': title, 'titleSize': 54, 'body': body, 'bodySize': 27}
scenes.append({'id': 'kiro', 'transition': 'pushRight', 'source': 'game-dna/.kiro (specs, steering, hooks) · integration/kiro/agents · evaluations/real-world/builds',
 'elements': [
    kicker('HOW KIRO BUILT GAMEDNA · ALL OF .KIRO/ IS IN THE REPO'),
    {'type': 'headline', 'text': 'Built with ==Kiro itself.==', 'y': 96, 'size': 96, 'wordAt': ['built', 'with', 'Keero', 'itself.']},
    card4(110, -2.5, 2, 'specs', '.KIRO/SPECS', '2 SPECS', 'gamedna-mvp and gamedna-2, with 46 tasks checked off'),
    card4(545, 1.5, 5, 'Steering', '.KIRO/STEERING', '5 STEERING FILES', 'Product, structure, tech, docs style, clean slate'),
    card4(980, -1.5, 8, 'Hooks', '.KIRO/HOOKS', '2 HOOKS', 'Rerun the regression suite after every task; check docs rules on save', 'yellow'),
    card4(1415, 2.5, 13, 'agents', 'INTEGRATION/KIRO/AGENTS', '10 AGENTS', 'A director and nine specialists split the work'),
    {'type': 'stamp', 'at': 'sub-agents', 'text': 'KIRO SUB-AGENTS BUILT ALL 4 BENCHMARK GAMES', 'x': 300, 'y': 720, 'size': 54, 'rotate': -2.5, 'color': 'red'},
    {'type': 'tag', 'at': 'games', 'x': 760, 'y': 850, 'text': 'ONE RUN EACH · NO RETRIES', 'color': 'white', 'size': 40, 'rotate': 1.5},
]})

# 9 TRY: the lab on GitHub Pages and the four demo games ---------------------------------------------
pol = lambda at, src, x, y, rot, cap: {'type': 'polaroid', 'at': at, 'src': src, 'x': x, 'y': y, 'w': 290, 'rotate': rot, 'caption': cap}
scenes.append({'id': 'try', 'transition': 'pushBottom', 'elements': [
    kicker('TRY IT · BALA2006.GITHUB.IO/GAME-DNA', x=1270),
    screen(70, 100, 1160, 'bala2006.github.io/game-dna/lab.html', 'media/site-lab-full.png', at=2, rotate=-0.5, badge=False,
           scroll=[{'at': 'lab', 'y': 0}, {'at': 'checks', 'y': 0}, {'at': 'browser.', 'y': 1060}],
           camera=[{'at': 'start', 'x': 960, 'y': 540, 'zoom': 1.42}],
           overlays=[{'type': 'cursor', 'exitAt': 'checks+6', 'path': [{'at': 'lab', 'x': 1100, 'y': 420}, {'at': 'runs', 'x': 780, 'y': 682, 'click': True}]}]),
    {'type': 'tag', 'at': 'right', 'x': 100, 'y': 830, 'text': '10 OF 12 CHECKS RUN LIVE · PHONE CHECKS SHOW RECORDED RESULTS', 'color': 'white', 'size': 28, 'rotate': -1, 'font': 'typewriter'},
    pol('play', 'media/gravity-shift.png', 1270, 110, -3, 'Gravity Shift'),
    pol('four', 'media/neon-survivor.png', 1580, 150, 2.5, 'Neon Survivor'),
    pol('demo', 'media/shipped-racer.png', 1270, 420, 2, 'Ridgeline Racer'),
    pol('games,', 'media/shipped-walk.jpg', 1580, 460, -2.5, 'Trail Walk'),
    {'type': 'tag', 'at': 'Kit', 'x': 1330, 'y': 790, 'text': 'ALL ON ONE KIT', 'color': 'yellow', 'size': 50, 'rotate': -2},
    {'type': 'stamp', 'at': 'Skeleton', 'text': 'SKELETON CREW', 'x': 1180, 'y': 900, 'size': 66, 'rotate': -4, 'color': 'red'},
]})

# 10 CLOSE --------------------------------------------------------------------------------------------
scenes.append({'id': 'close', 'transition': 'pushBottom', 'background': 'black', 'minDuration': 210, 'elements': [
    {'type': 'headline', 'text': 'Kiro writes the code. / GameDNA gives it / ==the instincts of a game studio.==', 'align': 'left', 'x': 150, 'y': 240,
     'size': 92, 'lineHeight': 1.2, 'color': 'onBlack',
     'wordAt': ['Keero', 'writes', 'the', 'code.', 'Game', 'gives', 'it', 'the#2', 'instincts', 'of', 'a', 'game#2', 'studio.']},
    {'type': 'typewriter', 'text': 'BALA2006.GITHUB.IO/GAME-DNA · MIT · KIROWEEN 2026', 'at': 'Game', 'x': 156, 'y': 800, 'size': 28, 'color': 'onBlack'},
]})

for s in scenes:
    s['narration'] = narr[s['id']]
spec = {
    'title': 'GameDNA: the instincts of a game studio, for Kiro',
    'cadence': 'smooth',
    'fade': {'in': 10, 'out': 22},
    'scenes': scenes,
    'voiceover': {k: {'audio': f'voice/{k}.wav', 'duration': v['duration'], 'words': v['words']} for k, v in timings.items()},
}
(HERE / 'spec.voiced.json').write_text(json.dumps(spec, indent=1, ensure_ascii=False) + '\n')
print('scenes', len(scenes))
