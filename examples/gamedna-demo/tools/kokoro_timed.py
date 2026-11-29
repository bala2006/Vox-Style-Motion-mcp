# Base speech with word timings, using the same model, voice and settings as
# youtube-voice-tts/skills/story-telling-youtube-voice/scripts/kokoro_base.py (am_michael, en-us,
# speed 1.0, INT8 on CPU, 0.22 s between paragraphs). Kokoro's duration output gives phoneme times,
# which are grouped into words. Run with the TTS runtime's Python.
#   python kokoro_timed.py runtime.json scenes.json outdir
#   scenes.json = [{ "id": "hook", "text": "Sentence one. Sentence two." }, ...]
import json, re, sys, wave
from pathlib import Path

config_path, scenes_path, out_dir = map(Path, sys.argv[1:4])
config = json.loads(config_path.read_text(encoding='utf-8-sig'))
runtime = config_path.parent
sys.path.insert(0, str(runtime / config['tts_packages']))
import numpy as np
import onnxruntime as ort
from kokoro_onnx import Kokoro

opts = ort.SessionOptions(); opts.intra_op_num_threads = 6
session = ort.InferenceSession(str(runtime / config['tts_weights'] / 'kokoro-v1.0.int8.onnx'), sess_options=opts, providers=['CPUExecutionProvider'])
kokoro = Kokoro.from_session(session, str(runtime / config['tts_weights'] / 'voices-v1.0.bin'))
GAP = 0.22
out_dir.mkdir(parents=True, exist_ok=True)

def split_sentences(text):
    return [s for s in re.split(r'(?<=[.!?])\s+', ' '.join(text.split())) if s]

def words_from(sentence, timings, offset, dur):
    words = sentence.split()
    # Phoneme words are separated by spaces; punctuation tokens are dropped.
    groups, cur = [], []
    for t in timings:
        if t.phoneme == ' ':
            if cur: groups.append(cur); cur = []
        elif re.match(r"^[\w\u0250-\u02af\u02b0-\u02ff\u00e6\u00f0\u00f8\u0127\u014b\u0153\u03b8\u03c7\u1d4a\u1d7b]+$", t.phoneme) or t.phoneme.isalpha():
            cur.append(t)
        elif cur and t.phoneme not in ',.!?;:—…"()':
            cur.append(t)
    if cur: groups.append(cur)
    if len(groups) == len(words):
        return [{'text': w, 'start': round(offset + g[0].start, 3), 'end': round(offset + g[-1].end, 3)} for w, g in zip(words, groups)], True
    # A word can phonemize to several groups ("GameDNA" -> game D N A): count each word's own groups.
    per = [max(1, len(kokoro.tokenizer.phonemize(re.sub(r'[^\w\'-]', '', w) or w, 'en-us').split())) for w in words]
    if sum(per) == len(groups):
        res, k = [], 0
        for w, n in zip(words, per):
            g = [p for grp in groups[k:k + n] for p in grp]; k += n
            res.append({'text': w, 'start': round(offset + g[0].start, 3), 'end': round(offset + g[-1].end, 3)})
        return res, True
    # Otherwise spread words over the real phoneme sequence by each word's phoneme count.
    seq = [p for grp in groups for p in grp]
    if seq:
        lens = [max(1, len(re.sub(r'\s', '', kokoro.tokenizer.phonemize(re.sub(r'[^\w\'-]', '', w) or w, 'en-us')))) for w in words]
        scale = len(seq) / sum(lens)
        res, acc = [], 0.0
        for w, L in zip(words, lens):
            a = min(len(seq) - 1, int(round(acc))); acc += L * scale; b = max(a, min(len(seq) - 1, int(round(acc)) - 1))
            res.append({'text': w, 'start': round(offset + seq[a].start, 3), 'end': round(offset + seq[b].end, 3)})
        return res, True
    # Fallback: spread by syllable weight (same rule the Vox Sarvam client uses).
    def weight(w):
        core = re.sub(r'[^A-Za-z0-9]', '', w)
        return max(1, len(re.findall(r'[aeiouy]+', core.lower())) + 1.4 * len(re.findall(r'\d', core))) + len(core) * 0.08
    pause = [0.35 if re.search(r'[.,?!;:]$', w) else 0 for w in words]
    total = sum(weight(w) + p for w, p in zip(words, pause)) or 1
    acc, res = 0, []
    for w, p in zip(words, pause):
        s = acc / total * dur; acc += weight(w); e = acc / total * dur; acc += p
        res.append({'text': w, 'start': round(offset + s, 3), 'end': round(offset + e, 3)})
    return res, False

report = {}
for scene in json.loads(scenes_path.read_text(encoding='utf-8')):
    parts, words, cursor, exact = [], [], 0.0, True
    for i, sentence in enumerate(split_sentences(scene['text'])):
        speech, rate, timings = kokoro.create_timed(sentence, voice='am_michael', lang='en-us', speed=scene.get('speed', 1.0))
        if not len(speech) or not np.isfinite(speech).all():
            raise ValueError(f'No valid speech for: {sentence}')
        if parts:
            parts.append(np.zeros(round(GAP * rate), dtype=np.float32)); cursor += GAP
        w, ok = words_from(sentence, timings, cursor, len(speech) / rate)
        exact &= ok
        words += w
        parts.append(speech.astype(np.float32)); cursor += len(speech) / rate
    pcm = np.clip(np.concatenate(parts), -.98, .98)
    with wave.open(str(out_dir / f"{scene['id']}.base.wav"), 'wb') as f:
        f.setparams((1, 2, rate, 0, 'NONE', 'not compressed'))
        f.writeframes((pcm * 32767).astype('<i2').tobytes())
    report[scene['id']] = {'duration': round(len(pcm) / rate, 3), 'words': words, 'exact': exact}
    print(f"{scene['id']}: {len(pcm)/rate:.2f}s, {len(words)} words, exact={exact}", flush=True)
(out_dir / 'timings.json').write_text(json.dumps(report, indent=1))
