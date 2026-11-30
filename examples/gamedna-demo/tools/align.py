"""Word timings for finished narration clips, read from the audio itself.

faster-whisper transcribes each clip with word timestamps; the transcript is aligned to the script words
(difflib on normalised tokens). Script words that the recogniser heard get its times; the rest are spread
evenly between their matched neighbours. Prints a report and writes timings.json.

    python align.py scenes.json clips_dir out.json
"""
import difflib, json, re, sys
from pathlib import Path
import soundfile as sf
from faster_whisper import WhisperModel

scenes = json.loads(Path(sys.argv[1]).read_text())
clips = Path(sys.argv[2])
out = Path(sys.argv[3])
model = WhisperModel('small.en', device='cpu', compute_type='int8')
NUM = {'zero': '0', 'one': '1', 'two': '2', 'three': '3', 'four': '4', 'five': '5', 'six': '6', 'seven': '7', 'eight': '8', 'nine': '9', 'ten': '10'}

def norm(w):
    w = w.lower().replace('’', "'")
    w = re.sub(r"[^a-z0-9']", '', w)
    return NUM.get(w, w)

result = {}
for sc in scenes:
    wav = clips / f"{sc['id']}.wav"
    info = sf.info(str(wav))
    segs, _ = model.transcribe(str(wav), word_timestamps=True, beam_size=5, language='en')
    heard = [w for s in segs for w in (s.words or [])]
    script = sc['text'].split()
    a = [norm(w) for w in script]
    b = [norm(w.word) for w in heard]
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    times = [None] * len(script)
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            hw = heard[blk.b + k]
            times[blk.a + k] = (hw.start, hw.end)
    matched = sum(t is not None for t in times)
    # Fill gaps by spreading unmatched words between known neighbours.
    i = 0
    while i < len(times):
        if times[i] is not None:
            i += 1; continue
        j = i
        while j < len(times) and times[j] is None: j += 1
        lo = times[i - 1][1] if i > 0 else 0.05
        hi = times[j][0] if j < len(times) else info.duration - 0.05
        n = j - i
        for k in range(n):
            s = lo + (hi - lo) * k / n
            e = lo + (hi - lo) * (k + 1) / n
            times[i + k] = (s, e)
        i = j
    words = [{'text': w, 'start': round(t[0], 3), 'end': round(t[1], 3)} for w, t in zip(script, times)]
    result[sc['id']] = {'duration': round(info.duration, 3), 'words': words, 'matched': matched, 'total': len(script),
                        'heard': ' '.join(w.word.strip() for w in heard)}
    print(f"{sc['id']}: {info.duration:.2f}s, matched {matched}/{len(script)} | {result[sc['id']]['heard']}", flush=True)
out.write_text(json.dumps(result, indent=1))
