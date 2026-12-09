#!/usr/bin/env python3
"""One-command build: render -> end card -> audio mix -> mux -> QA, for every language.

usage:
  python3 build.py                         # all languages of the default project
  python3 build.py --lang en ar            # only these languages
  python3 build.py --project projects/x    # another project
  python3 build.py --only-audio            # re-mix and re-mux, reuse rendered chunks
Outputs: $DRF_WORK/builds/<stamp>/<name>_<LANG>.mp4 + qa-<LANG>.txt + build-report.md
"""
import argparse, os, sys, subprocess, shutil, time, glob, datetime
ROOT = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument('--project'); ap.add_argument('--project-file'); ap.add_argument('--lang', nargs='+', default=['en', 'no', 'ar'])
ap.add_argument('--out'); ap.add_argument('--name', default='WarmWinter2_DRF')
ap.add_argument('--only-audio', action='store_true'); ap.add_argument('--skip-qa', action='store_true')
a = ap.parse_args()
if a.project: os.environ['DRF_PROJECT'] = os.path.abspath(a.project)
if a.project_file: os.environ['DRF_PROJECT_FILE'] = os.path.abspath(a.project_file)
sys.path.insert(0, os.path.join(ROOT, 'engine'))
from paths import PROJECT, WORK, BUILD, BRAND  # noqa: E402
import yaml  # noqa: E402

P = yaml.safe_load(open(os.environ.get('DRF_PROJECT_FILE') or os.path.join(PROJECT, 'project.yaml')))
DUR = float(P['output']['duration'])
END_CARD = 60.9
CHUNKS = [(0, 21), (21, 43.2), (43.2, 62.1)]   # last chunk also writes the end-card background
SILENCE, SPEAKER = (11.03, 12.10), (53.0, 60.9)
PLACE = {'no': 'place.py', 'ar': 'place_ar.py'}   # splits the VO into phrases + writes lang/<xx>-words.json
AUDIO = {'en': 'audio_full.py', 'no': 'audio_no.py', 'ar': 'audio_ar.py'}
MIX = {'en': BUILD + 'full_mix.wav', 'no': BUILD + 'no/full_mix.wav', 'ar': BUILD + 'ar/full_mix.wav'}
stamp = datetime.datetime.now().strftime('%Y%m%d-%H%M')
OUT = a.out or os.path.join(WORK, 'builds', stamp); os.makedirs(OUT, exist_ok=True)
T0 = time.time(); report = []

def log(msg): print(f"[{time.time()-T0:6.0f}s] {msg}", flush=True)
def py(script, *args, env=None):
    r = subprocess.run([sys.executable, os.path.join(ROOT, 'engine', script), *map(str, args)], env=env, capture_output=True, text=True)
    if r.returncode: sys.exit(f"FAILED {script} {args}\n{r.stdout[-1500:]}\n{r.stderr[-3000:]}")
def ff(*args):
    r = subprocess.run(['ffmpeg', '-nostdin', '-y', '-v', 'error', *args], capture_output=True, text=True)
    if r.returncode: sys.exit('ffmpeg failed: ' + r.stderr[-2000:])

# brand layers for the end card
for f in glob.glob(os.path.join(BRAND, 'layers', 'N_*.png')): shutil.copy(f, BUILD + 'mo/')

for lang in a.lang:
    env = dict(os.environ); env.pop('VLANG', None)
    if lang != 'en': env['VLANG'] = lang
    d = os.path.join(BUILD, 'chunks', lang); os.makedirs(d, exist_ok=True)
    parts = [os.path.join(d, f'c{i}.mp4') for i in range(len(CHUNKS))]
    if lang in PLACE: log(f'{lang}: placing VO phrases'); py(PLACE[lang], env=env)
    if not a.only_audio:
        log(f'{lang}: rendering {len(CHUNKS)} chunks in parallel')
        procs = [subprocess.Popen([sys.executable, os.path.join(ROOT, 'engine', 'full.py'), str(s), str(e), p], env=env,
                                  stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True) for (s, e), p in zip(CHUNKS, parts)]
        for pr in procs:
            err = pr.communicate()[1]
            if pr.returncode: sys.exit(f'{lang}: render failed\n{err[-3000:]}')
        log(f'{lang}: end card'); py('endcard.py', env=env)
        shutil.copy(BUILD + 'mo/end_v2.mp4', os.path.join(d, 'end.mp4'))
    log(f'{lang}: audio mix')
    py(AUDIO[lang], env=env)
    lst = os.path.join(d, 'list.txt')
    open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts + [os.path.join(d, 'end.mp4')]))
    final = os.path.join(OUT, f'{a.name}_{lang.upper()}.mp4')
    log(f'{lang}: mux -> {final}')
    ff('-f', 'concat', '-safe', '0', '-i', lst, '-i', MIX[lang], '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
       '-c:a', 'aac', '-b:a', '256k', '-t', str(DUR), '-movflags', '+faststart', final)
    if not a.skip_qa:
        r = subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'qa_check.py'), final, '--duration', str(DUR),
                            '--silence', *map(str, SILENCE), '--speaker', *map(str, SPEAKER)], capture_output=True, text=True)
        open(os.path.join(OUT, f'qa-{lang}.txt'), 'w').write(r.stdout)
        ok = 'FAIL' not in r.stdout
        report.append(f"| {lang.upper()} | {os.path.basename(final)} | {'PASS' if ok else 'FAIL'} |")
        log(f"{lang}: QA {'PASS' if ok else 'FAIL'}"); print(r.stdout)

open(os.path.join(OUT, 'build-report.md'), 'w').write(
    f"# Build {stamp}\n\nProject: `{os.path.basename(PROJECT)}`  ·  time: {time.time()-T0:.0f}s\n\n"
    "| Lang | File | QA |\n|---|---|---|\n" + '\n'.join(report) + '\n')
log(f'done -> {OUT}')
