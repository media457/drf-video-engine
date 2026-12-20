import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from timeline import S
from prep import prep,key_of,retime_of
from concurrent.futures import ThreadPoolExecutor
jobs=[]
for d in S:
    if 'split' in d:
        for sd in d['split']: x=dict(sd); x['dur']=d['dur']; jobs.append(x)
    else: jobs.append(d)
jobs.sort(key=lambda d:-(d['b']-d['a'])*(3 if retime_of(d) else 1))
def run(d): return prep(key_of(d),d['clip'],d['a'],d['b'],tl=d.get('tl',1),stab=d.get('stab',False),retime=retime_of(d),mfps=d.get('mfps',120))
with ThreadPoolExecutor(1) as ex:
    for r in ex.map(run,jobs): print(r,flush=True)
