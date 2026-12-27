# Vaynah video 2 mix: EN VO (Alistair) + Tasneem's speech + kids' live thanks + clip ambience + hums + Epidemic SFX
import subprocess,sys,glob,os,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/../eng')
from timeline import S,VO_AT,LIVE,TAS_AT,TAS_A,TAS_B,END,M
from prep import FILES
WORK=os.environ.get('VAY_WORK','/home/user/vay3')
TAIL=float(os.environ.get('TAIL','7.0'))       # end card length
TOT=END+TAIL
VO=WORK+'/vo/vo%d.mp3'; HUMS='/mnt/project-files/winter-warm-2/audio/hums.mp3'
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
# ---- speech: VO, Tasneem, kids ----
speech=[]
for k,at in VO_AT.items():
    d=vdur(VO%k); add(VO%k,at,1.0,extra='afade=t=in:d=0.01'); speech.append((at,at+d))
# Tasneem: one continuous take of her speech (the cutaways run under her voice, cut lengths match the source gaps)
td=TAS_B-TAS_A
add(FILES['TAS'],TAS_AT,1.25,ss=TAS_A,dur=td,extra='highpass=f=80,afftdn=nf=-28,equalizer=f=3000:t=q:w=1.2:g=2.5,acompressor=threshold=0.12:ratio=2.5:attack=8:release=120,afade=t=in:d=0.12,afade=t=out:st=%.2f:d=0.4'%(td-0.4))
speech.append((TAS_AT,TAS_AT+td))
for clip,a,b,at,g in LIVE:
    if clip=='REVEAL':      # approved hook keeps its own designed sound
        add(FILES[clip],at,1.0,ss=a,dur=b-a,extra='afade=t=out:st=%.2f:d=0.3'%(b-a-0.3)); continue
    add(FILES[clip],at,1.7*10**(g/20),ss=a,dur=b-a,extra='highpass=f=90,afftdn=nf=-30,equalizer=f=3200:t=q:w=1.2:g=4,equalizer=f=250:t=q:w=1:g=-2,acompressor=threshold=0.1:ratio=3:attack=5:release=80,afade=t=in:d=0.03,afade=t=out:st=%.2f:d=0.08'%(b-a-0.08))
    speech.append((at,at+b-a))
# ---- natural ambience of the real-time shots, low and under everything ----
for d in S:
    if d['clip'] in ('TAS','ENDCARD','KITS') or d.get('raw') or d.get('mute') or 'live' in d: continue
    add(FILES[d['clip']],d['start'],0.24,ss=d['a'],dur=d['dur'],extra='highpass=f=90,lowpass=f=9000,afftdn=nf=-30,afade=t=in:d=0.15,afade=t=out:st=%.2f:d=0.2'%max(d['dur']-0.2,0))
# ---- hums: from the camp to the end card, ducked under speech, out under Tasneem ----
duck='+'.join(f'between(t,{a-0.15:.2f},{b+0.25:.2f})' for a,b in speech)
add(HUMS,0,0.24,extra=f"aloop=loop=6:size=2e9,atrim=0:{TOT},volume='if({duck},0.40,1)':eval=frame,afade=t=in:st={M['camp']-1}:d=2.0,afade=t=out:st={TOT-3.0}:d=3.0")
FS='/home/user/vaynah/fs/'; ES='/home/user/vaynah/es/'
SFXG=float(os.environ.get('SFXG','0.75'))
def sx(p,at,vol,**k): add(p,at,vol*SFXG,**k)
def ev(p,on,pk,end,t,vol,fade=0.25):   # one event of a variations file, its peak on t
    sx(FS+p,t-(pk-on),vol,ss=on,dur=end-on,extra='afade=t=in:d=0.02,afade=t=out:st=%.2f:d=%.2f'%(max(end-on-fade,0.01),fade))
from itertools import cycle
WH=cycle([('whooshA.mp3',0.12,1.16,3.3),('whooshB.mp3',5.0,6.2,8.6),('whooshA.mp3',9.55,10.52,12.8),
          ('whooshB.mp3',0.08,1.3,3.8),('whooshA.mp3',4.8,5.8,8.1),('whooshB.mp3',9.9,10.92,13.4)])
CA=cycle([('coldair.mp3',0.48,1.6,2.74),('coldair.mp3',4.55,5.32,6.68),('coldair.mp3',8.8,9.6,11.8),
          ('coldair.mp3',17.3,18.28,20.5),('coldair.mp3',22.1,23.14,25.3)])
# cold: tent-camp wind under the camp chapter
sx(FS+'wind.mp3',M['camp']-0.5,0.30,ss=20,dur=M['prep']-M['camp']+1.5,extra='afade=t=in:d=1.5,afade=t=out:st=%.2f:d=2'%(M['prep']-M['camp']-0.5))
for d in S:
    tin=d.get('tin',{}); t=d['start']; ty=tin.get('type')
    if d['clip']=='ENDCARD':
        sx(os.environ.get('OUTRO','/home/user/vaynah/es/outro_es.wav'),t,0.95/SFXG*SFXG); continue
    if d.get('label','').startswith('THANKS'):   # thank-yous: only every other whip gets a soft air, the kids carry it
        if ty and S.index(d)%2==0: ev(*next(CA),t,0.10)
        continue
    cold=t<M['prep']
    if ty=='zoom':  ev(*('coldair.mp3',13.15,13.88,15.8),t,0.34)
    elif ty=='leak': ev(*next(WH),t,0.28)
    elif ty=='whip': ev(*next(WH),t,0.22)
    elif ty=='blur': ev(*next(CA),t,0.18)
    elif ty=='dissolve': ev(*(next(CA) if cold else next(WH)),t,0.16)
# chapter weight: one low boom each, pitched apart
for k,rate in (('camp',1.0),('tasneem',0.88),('dress',1.06),('thanks',1.12)):
    sx(FS+'booms.mp3',M[k]-1.05,0.36,ss=0.0,dur=5.0,extra='asetrate=%d,aresample=48000,afade=t=out:st=3.5:d=1.5'%int(48000*rate))
# warm swell into the group shot
sx(FS+'riser.mp3',M['group']-5.1,0.40,ss=4.0,dur=6.9,extra='afade=t=in:d=1.0,afade=t=out:st=5.6:d=1.3')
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
