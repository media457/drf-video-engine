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
    if d['clip']=='INTERVIEW' or 'live' in d or d.get('tl') or d.get('step') or d.get('ramp'): continue
    sp=(d['b']-d['a'])/d['dur']
    if abs(sp-1)>0.06: continue
    add(FILES[d['clip']],d['start'],0.26,ss=d['a'],dur=d['dur'],extra='highpass=f=90,lowpass=f=9000,afftdn=nf=-30,afade=t=in:d=0.15,afade=t=out:st=%.2f:d=0.2'%max(d['dur']-0.2,0))
# ---- hums: whole film, ducked under speech ----
duck='+'.join(f'between(t,{a-0.15:.2f},{b+0.25:.2f})' for a,b in speech)
add(HUMS,0,0.26,extra=f"aloop=loop=6:size=2e9,atrim=0:{TOT},volume='if({duck},0.42,1)':eval=frame,afade=t=in:d=2.0,afade=t=out:st={TOT-3.0}:d=3.0")
# ---- SFX (v4): designed but quiet. Wind/rain in the cold, soft air on light-leak turns, cloth swish on the hangers,
# a felt (not heard) low hit where a speed ramp lands, a gentle suck-in through the tent door, warm chime on the last wave.
add(F('mixkit-rain-long-loop-2394.wav'),0,0.30,dur=M['arrival'],extra='lowpass=f=4500,afade=t=in:d=2.0,afade=t=out:st=%.2f:d=3'%(M['arrival']-3))
add(F('mixkit-wind-blowing-ambience-2658.wav'),0,0.22,ss=3,dur=M['arrival'],extra='lowpass=f=2400,afade=t=in:d=2.0,afade=t=out:st=%.2f:d=3'%(M['arrival']-3))
add(F('mixkit-wind-blowing-ambience-2658.wav'),M['delivery'],0.16,ss=10,dur=M['meeting']-M['delivery'],extra='lowpass=f=2400,afade=t=in:d=0.8,afade=t=out:st=%.2f:d=1'%(M['meeting']-M['delivery']-1))
for d in S:
    tin=d.get('tin',{}); t=d['start']
    if tin.get('type')=='leak':
        add(F('mixkit-cinematic-wind-swoosh-1471.wav'),t-0.6,0.14,extra='lowpass=f=7000,afade=t=in:d=0.2')
        add(F('mixkit-bass-double-swell-2666.wav'),t-1.0,0.07,dur=1.6,extra='lowpass=f=900,afade=t=in:d=0.4,afade=t=out:st=1.0:d=0.6')
    elif tin.get('type')=='zoom':
        add(F('mixkit-vacuum-swoosh-transition-1465.wav'),t-0.45,0.16,extra='lowpass=f=6000')
    if d.get('ramp'):
        add(F('whoosh clean.wav'),t+0.2,0.10,extra='highpass=f=250'); add(F('bass impact.wav'),t+d['dur']*0.42,0.12,extra='lowpass=f=260')
    if d.get('tl') and d['tl']>=2:
        add(F('mixkit-swirling-whoosh-1493.wav'),t,0.07,extra='lowpass=f=5000,afade=t=in:d=0.3')
for t in [M['hangers']+0.6*i for i in range(0,6)]:
    add(F('mixkit-air-woosh-1489.wav'),t-0.05,0.07,extra='highpass=f=600,lowpass=f=7000')
add(F('mixkit-christmas-magic-bell-hit-939.wav'),END-3.2,0.07)
add(F('mixkit-bass-double-swell-2666.wav'),END-1.6,0.10,dur=2.0,extra='lowpass=f=700,afade=t=out:st=1.4:d=0.6')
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
