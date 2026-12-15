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
VO=WORK+('/voen' if os.environ.get('VLANG')=='en' else '/vo')+'/vo%d.wav'; HUMS='/mnt/project-files/winter-warm-2/audio/hums.mp3'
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
IV=FILES['INTERVIEW_EN' if os.environ.get('VLANG')=='en' else 'INTERVIEW']; ivd=vdur(IV)
add(IV,INTERVIEW_AT,0.5 if os.environ.get('VLANG')=='en' else 1.0,dur=ivd,extra='highpass=f=70,afade=t=in:d=0.15,afade=t=out:st=%.2f:d=0.3'%(ivd-0.3)); speech.append((INTERVIEW_AT,INTERVIEW_AT+ivd))
THX_GAIN={'T9':2.2,'T2':1.3,'T4':1.3,'T3':1.15}
for clip,a,b,at,g in LIVE:
    add(FILES[clip],at,1.6*THX_GAIN.get(clip,1.0)*10**(g/20),ss=a,dur=b-a,extra='highpass=f=90,equalizer=f=3200:t=q:w=1.2:g=4,equalizer=f=250:t=q:w=1:g=-2,acompressor=threshold=0.1:ratio=3:attack=5:release=80,afade=t=in:d=0.03,afade=t=out:st=%.2f:d=0.08'%(b-a-0.08))
    speech.append((at,at+b-a))
# ---- natural ambience of real-time shots (room tone, rustle, steps), low and under everything ----
for d in S:
    if d['clip'] in ('INTERVIEW','INTERVIEW_EN','ENDCARD') or d.get('raw') or d.get('mute') or 'live' in d or d.get('tl') or d.get('step') or d.get('ramp') or d.get('hold'): continue
    sp=(d['b']-d['a'])/d['dur']
    if abs(sp-1)>0.06: continue
    add(FILES[d['clip']],d['start'],0.26,ss=d['a'],dur=d['dur'],extra='highpass=f=90,lowpass=f=9000,afftdn=nf=-30,afade=t=in:d=0.15,afade=t=out:st=%.2f:d=0.2'%max(d['dur']-0.2,0))
# ---- hums: whole film, ducked under speech ----
duck='+'.join(f'between(t,{a-0.15:.2f},{b+0.25:.2f})' for a,b in speech)
add(HUMS,0,0.26,extra=f"aloop=loop=6:size=2e9,atrim=0:{TOT},volume='if({duck},0.42,1)':eval=frame,afade=t=in:d=2.0,afade=t=out:st={TOT-3.0}:d=3.0")
# ---- SFX (v6, user 2026-12-14): professional Epidemic Sound library (licensed via Higgsfield, no credits),
# files in /home/user/vaynah/fs (+ outro mix es/outro_es.wav). Every cue is placed by its PEAK on the picture event,
# and variants rotate so no sound repeats back to back.
FS='/home/user/vaynah/fs/'
SFXG=float(os.environ.get('SFXG','0.75'))
def sx(p,at,vol,**k): add(p,at,vol*SFXG,**k)
def ev(p,on,pk,end,t,vol,fade=0.25):   # place one event of a variations file so its peak lands on t
    sx(FS+p,t-(pk-on),vol,ss=on,dur=end-on,extra='afade=t=in:d=0.02,afade=t=out:st=%.2f:d=%.2f'%(max(end-on-fade,0.01),fade))
from itertools import cycle
WH=cycle([('whooshA.mp3',0.12,1.16,3.3),('whooshB.mp3',5.0,6.2,8.6),('whooshA.mp3',9.55,10.52,12.8),
          ('whooshB.mp3',0.08,1.3,3.8),('whooshA.mp3',4.8,5.8,8.1),('whooshB.mp3',9.9,10.92,13.4)])
CA=cycle([('coldair.mp3',0.48,1.6,2.74),('coldair.mp3',4.55,5.32,6.68),('coldair.mp3',8.8,9.6,11.8),
          ('coldair.mp3',17.3,18.28,20.5),('coldair.mp3',22.1,23.14,25.3)])
# cold: real tent-camp wind with cloth flapping under the barefoot shots
sx(FS+'wind.mp3',0,0.32,ss=20,dur=M['arrival']+1.5,extra='afade=t=in:d=2.5,afade=t=out:st=%.2f:d=3'%(M['arrival']-1.5))
slow=cycle(['B','A'])
for d in S:
    tin=d.get('tin',{}); t=d['start']; ty=tin.get('type')
    if d['clip']=='ENDCARD':
        sx(os.environ.get('OUTRO','/home/user/vaynah/es/outro_es.wav'),t,0.95/SFXG*SFXG); continue
    cold=t<M['arrival']
    if ty=='zoom':  ev(*('coldair.mp3',13.15,13.88,15.8),t,0.34)
    elif ty=='leak': ev(*next(WH),t,0.30)
    elif ty=='dissolve': ev(*(next(CA) if cold else next(WH)),t,0.20)
    elif ty=='tl': ev(*next(CA),t,0.16)
    if d.get('ramp') and d['clip']!='IMG_0078':   # user 2026-12-14: no sound on the 2:37 ramp
        if next(slow)=='B': sx(FS+'slowB.mp3',t+d['dur']*0.15,0.30,ss=0.0,dur=min(d['dur'],3.0),extra='afade=t=out:st=%.2f:d=0.8'%(min(d['dur'],3.0)-0.8))
        else: sx(FS+'slowA.mp3',t+d['dur']*0.1,0.26,ss=1.5,dur=min(d['dur'],3.0),extra='afade=t=in:d=0.3,afade=t=out:st=%.2f:d=0.8'%(min(d['dur'],3.0)-0.8))
    if d.get('tl') and d['tl']>=2 and not ty: ev(*next(CA),t,0.14)
# clothes on hangers: real rack handling under the hanger shots
sx(FS+'hangers.mp3',M['hangers']-0.2,0.9,ss=4.6,dur=5.5,extra='afade=t=in:d=0.3,afade=t=out:st=4.7:d=0.8')
# chapter weight: one clean low boom each, pitched differently so they never sound the same
for k,rate in (('arrival',1.0),('interview',0.88),('meeting',1.12)):
    sx(FS+'booms.mp3',M[k]-1.05,0.40,ss=0.0,dur=5.0,extra='asetrate=%d,aresample=48000,afade=t=out:st=3.5:d=1.5'%int(48000*rate))
# a warm sunrise swell that blooms into the meeting (children receive their kits)
if 0: sx(FS+'riser.mp3',M['meeting']-5.1,0.55,ss=4.0,dur=6.9,extra='afade=t=in:d=1.0,afade=t=out:st=5.6:d=1.3')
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
