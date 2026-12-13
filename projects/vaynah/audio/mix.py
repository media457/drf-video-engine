# Vaynah mix: NO VO (Alistair) + interview + kids' live thanks + natural clip ambience + hums + SFXI library
import subprocess,sys,glob,os,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/../eng')
from timeline import S,VO_AT,LIVE,INTERVIEW_AT,END,M
from prep import FILES
WORK=os.environ.get('VAY_WORK','/home/user/vaynah')
TAIL=float(os.environ.get('TAIL','10.0'))       # end card length
TOT=END+TAIL
SFX=WORK+'/sfx/SFXI-/'
def F(n):
    g=glob.glob(SFX+'**/'+n,recursive=True)
    if not g: raise SystemExit('missing sfx '+n)
    return g[0]
VO=WORK+'/vo/vo%d.wav'; HUMS='/mnt/project-files/winter-warm-2/audio/hums.mp3'
OUT=os.environ.get('OUT',WORK+'/out/mix.wav')
ins=[];fl=[];labels=[]
def add(path,at,vol,ss=None,dur=None,extra=''):
    i=len(labels); a=[]
    if ss is not None: a+=['-ss',f'{ss:.3f}']
    if dur is not None: a+=['-t',f'{dur:.3f}']
    ins.extend(a+['-i',path])
    ms=max(int(at*1000),0)
    fl.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo{','+extra if extra else ''},volume={vol},adelay={ms}|{ms}[s{i}]"); labels.append(f'[s{i}]')
def vdur(p): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p],capture_output=True,text=True).stdout)
# ---- speech: VO, interview, kids ----
speech=[]
for k,at in VO_AT.items():
    d=vdur(VO%k); add(VO%k,at,1.0,extra='afade=t=in:d=0.01'); speech.append((at,at+d))
IV=FILES['INTERVIEW']; ivd=vdur(IV)
add(IV,INTERVIEW_AT,1.0,dur=ivd,extra='highpass=f=70,afade=t=in:d=0.15,afade=t=out:st=%.2f:d=0.3'%(ivd-0.3)); speech.append((INTERVIEW_AT,INTERVIEW_AT+ivd))
THX_GAIN={'T9':2.2,'T2':1.3,'T4':1.3,'T3':1.15}
for clip,a,b,at,g in LIVE:
    add(FILES[clip],at,1.6*THX_GAIN.get(clip,1.0)*10**(g/20),ss=a,dur=b-a,extra='highpass=f=90,equalizer=f=3200:t=q:w=1.2:g=4,equalizer=f=250:t=q:w=1:g=-2,acompressor=threshold=0.1:ratio=3:attack=5:release=80,afade=t=in:d=0.03,afade=t=out:st=%.2f:d=0.08'%(b-a-0.08))
    speech.append((at,at+b-a))
# ---- natural ambience of real-time shots (room tone, rustle, steps), low and under everything ----
for d in S:
    if d['clip'] in ('INTERVIEW','ENDCARD') or d.get('raw') or d.get('mute') or 'live' in d or d.get('tl') or d.get('step') or d.get('ramp') or d.get('hold'): continue
    sp=(d['b']-d['a'])/d['dur']
    if abs(sp-1)>0.06: continue
    add(FILES[d['clip']],d['start'],0.26,ss=d['a'],dur=d['dur'],extra='highpass=f=90,lowpass=f=9000,afftdn=nf=-30,afade=t=in:d=0.15,afade=t=out:st=%.2f:d=0.2'%max(d['dur']-0.2,0))
# ---- hums: whole film, ducked under speech ----
duck='+'.join(f'between(t,{a-0.15:.2f},{b+0.25:.2f})' for a,b in speech)
add(HUMS,0,0.26,extra=f"aloop=loop=6:size=2e9,atrim=0:{TOT},volume='if({duck},0.42,1)':eval=frame,afade=t=in:d=2.0,afade=t=out:st={TOT-3.0}:d=3.0")
# ---- SFX (v5): all original, designed in audio/sfxgen.py (no library samples). Each placement gets its own variant.
X=os.environ.get('SFX2',WORK+'/sfx2')+'/'
SFXG=float(os.environ.get('SFXG','0.45'))   # user 23:17: SFX present but light
def sx(p,at,vol,**k): add(p,at,vol*SFXG,**k)
from itertools import cycle
WH=cycle([1,4,7,2,5,8,3,6]); RI=cycle([1,3,5,2,4,6]); SH=cycle([2,5,1,4,6,3]); SM=cycle([3,6,1,4,2,5]); SW=cycle(range(1,13)); SD=cycle([1,3,2,4]); SU=cycle([1,2,3])
# cold: two layers of designed wind + a slow, felt heartbeat under the barefoot shots
sx(X+'wind_1.wav',0,0.55,dur=M['arrival'],extra='afade=t=in:d=2.5,afade=t=out:st=%.2f:d=3'%(M['arrival']-3))
sx(X+'heart_1.wav',M['cold'],0.22,dur=M['arrival']-M['cold'],extra='afade=t=in:d=2,afade=t=out:st=%.2f:d=2.5'%(M['arrival']-M['cold']-2.5))
sx(X+'wind_2.wav',M['delivery'],0.35,dur=M['meeting']-M['delivery'],extra='afade=t=in:d=0.8,afade=t=out:st=%.2f:d=1'%(M['meeting']-M['delivery']-1))
sx(X+'air_1.wav',M['meeting'],0.10,dur=END-M['meeting'],extra='afade=t=in:d=3,afade=t=out:st=%.2f:d=3'%(END-M['meeting']-3))
for d in S:
    tin=d.get('tin',{}); t=d['start']; ty=tin.get('type')
    if d['clip']=='ENDCARD':     # outro: riser into the light, low hit as the ring closes, shimmer as the seal glows
        sx(X+'riser_%d.wav'%next(RI),t-1.9,0.30); sx(X+'subhit_%d.wav'%next(SH),t+1.35,0.42); sx(X+'shimmer_%d.wav'%next(SM),t+1.9,0.20)
        continue
    if ty=='leak':
        sx(X+'riser_%d.wav'%next(RI),t-1.55,0.14); sx(X+'shimmer_%d.wav'%next(SM),t-0.1,0.10)
    elif ty=='zoom':
        sx(X+'suck_%d.wav'%next(SU),t-0.75,0.26)
    elif ty=='dissolve':
        sx(X+'whoosh_%d.wav'%next(WH),t-0.55,0.08)
    if d.get('ramp'):
        sx(X+'slowdown_%d.wav'%next(SD),t+d['dur']*0.25,0.18); sx(X+'subhit_%d.wav'%next(SH),t+d['dur']*0.42,0.16)
    if d.get('tl') and d['tl']>=2:
        sx(X+'whoosh_%d.wav'%next(WH),t+0.1,0.10)
for t in [M['hangers']+0.6*i for i in range(0,6)]:
    sx(X+'swish_%d.wav'%next(SW),t-0.04,0.16)
for k in ('arrival','interview','meeting'):      # chapter weight, felt more than heard
    sx(X+'subhit_%d.wav'%next(SH),M[k]-0.05,0.18)
n=len(labels)
fc=';'.join(fl)+';'+''.join(labels)+f'amix=inputs={n}:normalize=0:dropout_transition=0,atrim=0:{TOT},alimiter=limit=0.95[m]'
os.makedirs(os.path.dirname(OUT),exist_ok=True)
tmp=OUT+'.pre.wav'
subprocess.run(['ffmpeg','-nostdin','-v','error','-y']+ins+['-filter_complex',fc,'-map','[m]','-ar','48000','-c:a','pcm_s24le',tmp],check=True)
# two-pass loudness to -14 LUFS / -1 dBTP
r=subprocess.run(['ffmpeg','-nostdin','-i',tmp,'-af','loudnorm=I=-14:TP=-1:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr
j=json.loads(r[r.rfind('{'):r.rfind('}')+1])
subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',tmp,'-af',f"loudnorm=I=-14:TP=-1:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true",'-ar','48000','-c:a','pcm_s24le',OUT],check=True)
os.remove(tmp); print(OUT,n,'layers')
