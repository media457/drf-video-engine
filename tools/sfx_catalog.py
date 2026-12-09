"""Build a searchable SFX catalog from the sound folders (yours + any new library).
usage: python3 tools/sfx_catalog.py [folder ...]     (default: $DRF_SFX or $DRF_FOOTAGE)
writes brand/sfx-catalog.yaml:  name, path, category, duration, peak (s), attack (s),
       brightness (spectral centroid Hz), low_end (0..1), loudness (dBFS)
Category comes from the file name first, then from the audio features.
"""
import os, sys, glob, yaml, numpy as np, librosa
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine'))
from paths import FOOTAGE, BRAND
NAME_RULES = [('heartbeat', 'heartbeat'), ('glass', 'shimmer'), ('bell', 'shimmer'), ('whoosh', 'whoosh'), ('woosh', 'whoosh'), ('swoosh', 'whoosh'), ('sweep', 'whoosh'),
              ('swirl', 'whoosh'), ('riser', 'riser'), ('swell', 'riser'), ('impact', 'impact'), ('hit', 'impact'), ('crack', 'impact'),
              ('drum', 'impact'), ('tick', 'tick'), ('clock', 'tick'), ('timer', 'tick'), ('gear', 'mechanical'), ('glass', 'shimmer'),
              ('bell', 'shimmer'), ('rain', 'ambience'), ('wind', 'ambience'), ('drone', 'ambience'), ('thunder', 'ambience'),
              ('stutter', 'glitch'), ('glitch', 'glitch'), ('transition', 'whoosh')]
def classify(name, f):
    n = name.lower()
    for k, c in NAME_RULES:
        if k in n: return c
    if f['duration'] > 6: return 'ambience'
    if f['attack'] < 0.03 and f['low_end'] > 0.5: return 'impact'
    if f['peak'] > f['duration'] * 0.6: return 'riser'
    return 'whoosh' if f['brightness'] > 1500 else 'impact'
def feats(p):
    y, sr = librosa.load(p, sr=22050, mono=True, duration=60)
    env = librosa.feature.rms(y=y, hop_length=256)[0]; tt = librosa.frames_to_time(np.arange(len(env)), sr=sr, hop_length=256)
    pk = int(np.argmax(env)); on = int(np.argmax(env > env[pk] * 0.1))
    S = np.abs(librosa.stft(y, n_fft=2048)); fr = librosa.fft_frequencies(sr=sr, n_fft=2048)
    low = float(S[fr < 150].sum() / (S.sum() + 1e-9))
    return dict(duration=round(len(y) / sr, 2), peak=round(float(tt[pk]), 3), attack=round(float(tt[pk] - tt[on]), 3),
                brightness=int(np.mean(librosa.feature.spectral_centroid(S=S, sr=sr))), low_end=round(min(low * 4, 1), 2),
                loudness=round(float(20 * np.log10(np.abs(y).max() + 1e-9)), 1))
if __name__ == '__main__':
    roots = sys.argv[1:] or [os.environ.get('DRF_SFX', FOOTAGE)]
    files = sorted({p for r in roots for ext in ('wav', 'mp3', 'aif', 'aiff', 'flac')
                    for p in glob.glob(os.path.join(r, '**', f'*.{ext}'), recursive=True) if '/vo' not in p.lower()})
    cat = []
    for p in files:
        try: f = feats(p)
        except Exception as e: print('skip', p, e); continue
        name = os.path.basename(p); root = next(r for r in roots if p.startswith(r)); cat.append(dict(name=name, file=os.path.relpath(p, root), category=classify(name, f), **f))
        print(f"{cat[-1]['category']:10s} {f['duration']:6.2f}s peak {f['peak']:5.2f}  {name}")
    cat = dict(note='file is relative to $DRF_SFX (default $DRF_FOOTAGE)', sounds=cat)
    yaml.safe_dump(cat, open(os.path.join(BRAND, 'sfx-catalog.yaml'), 'w'), allow_unicode=True, sort_keys=False)
    print(len(cat['sounds']), 'sounds ->', os.path.join(BRAND, 'sfx-catalog.yaml'))
