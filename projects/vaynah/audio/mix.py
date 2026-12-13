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
for clip,a,b,at,g in LIVE:
    add(FILES[clip],at,1.5*10**(g/20),ss=a,dur=b-a,extra='highpass=f=110,afftdn=nf=-28,dynaudnorm=f=150:g=7:p=0.6,afade=t=in:d=0.12,afade=t=out:st=%.2f:d=0.25'%(b-a-0.25))
    speech.append((at,at+b-a))
# ---- natural ambience of real-time shots (room tone, rustle, steps), low and under everything ----
for d in S:
    if d['clip']=='INTERVIEW' or 'live' in d or d.get('tl') or d.get('step') or d.get('ramp'): continue
    sp=(d['b']-d['a'])/d['dur']
    if abs(sp-1)>0.06: continue
    add(FILES[d['clip']],d['start'],0.22,ss=d['a'],dur=d['dur'],extra='highpass=f=90,lowpass=f=9000,afftdn=nf=-30,afade=t=in:d=0.15,afade=t=out:st=%.2f:d=0.2'%max(d['dur']-0.2,0))
# ---- hums: whole film, ducked under speech ----
duck='+'.join(f'between(t,{a-0.15:.2f},{b+0.25:.2f})' for a,b in speech)
add(HUMS,0,0.30,extra=f"aloop=loop=6:size=2e9,atrim=0:{TOT},volume='if({duck},0.42,1)':eval=frame,afade=t=in:d=2.0,afade=t=out:st={TOT-3.0}:d=3.0")
# ---- 1+2: cold, rain and wind ----
add(F('mixkit-rain-long-loop-2394.wav'),0,0.55,dur=M['arrival'],extra='lowpass=f=5000,afade=t=in:d=1.5,afade=t=out:st=%.2f:d=3'%(M['arrival']-3))
add(F('mixkit-wind-blowing-ambience-2658.wav'),0,0.30,ss=3,dur=M['arrival'],extra='lowpass=f=2600,afade=t=in:d=1.2,afade=t=out:st=%.2f:d=3'%(M['arrival']-3))
add(F('mixkit-tactical-drone-ambience-2744.wav'),0,0.13,ss=4,dur=M['arrival']-0.4,extra='lowpass=f=800,afade=t=in:d=2,afade=t=out:st=%.2f:d=4'%(M['arrival']-4.4))
add(F('mixkit-drum-deep-impact-563.wav'),0.15,0.7)
add(F('mixkit-cinematic-wind-swoosh-1471.wav'),0.2,0.30)
add(F('mixkit-cinematic-horror-trailer-long-sweep-561.wav'),M['run']-5.0,0.10,dur=5.2,extra='lowpass=f=1500,afade=t=in:d=1.5,afade=t=out:st=3.2:d=2')
add(F('mixkit-fast-rocket-whoosh-1714.wav'),M['run']+3.4,0.28,extra='lowpass=f=6000')      # girl runs into the lens
add(F('bass impact.wav'),M['run']+4.15,0.40,extra='lowpass=f=400')
add(F('mixkit-bass-double-swell-2666.wav'),M['arrival']-4.6,0.22,dur=4.6,extra='afade=t=out:st=4.0:d=0.6')
# ---- 3a arrival ----
add(F('impact shift.wav'),M['arrival']-0.15,0.45); add(F('mixkit-drum-deep-impact-563.wav'),M['arrival'],0.40,extra='highpass=f=40')
for d in S:   # transitions get their whoosh
    tin=d.get('tin')
    if not tin: continue
    t=d['start']; ty=tin['type']
    if ty=='whip': add(F('mixkit-air-woosh-1489.wav'),t-0.22,0.30)
    elif ty=='zoom': add(F('mixkit-fast-air-sweep-transition-168.wav'),t-0.35,0.36); add(F('bass impact.wav'),t,0.18,extra='lowpass=f=300')
    elif ty=='blur': add(F('whoosh clean.wav'),t-0.3,0.13,extra='highpass=f=300')
    elif ty=='dissolve': add(F('mixkit-transition-windy-swoosh-1474.wav'),t-0.35,0.12)
# hangers montage: a hit on every cut
for t in [M['hangers']+0.6*i for i in range(1,6)]: add(F('mixkit-martial-arts-fast-punch-2047.wav'),t-0.03,0.16,extra='lowpass=f=3500')
# stop-motion: a soft hit for every piece that lands (times found from frame changes)
SM=json.load(open(WORK+'/stopmo_hits_v2.json')) if os.path.exists(WORK+'/stopmo_hits_v2.json') else []
for t in SM: add(F('mixkit-wood-hard-hit-2182.wav'),t-0.01,0.12,extra='lowpass=f=2500'); add(F('mixkit-camera-shutter-click-1133.wav'),t,0.07)
# time-lapses / hyperlapses: clock + gears
for d in S:
    if d.get('tl') and d['tl']>1.9:
        add(F('mixkit-tick-tock-clock-close-up-1059.wav'),d['start'],0.55,ss=0.3,dur=d['dur'],extra='highpass=f=300,afade=t=in:d=0.25,afade=t=out:st=%.2f:d=0.4'%(d['dur']-0.4))
        add(F('MECHGear_SEQUENCE-Small Gears .wav'),d['start']+0.05,0.18,dur=min(d['dur'],3))
# chapter turns
for t in (M['pieces'],M['laying'],M['delivery'],M['meeting'],M['beforeafter'],M['thanksmontage']):
    add(F('impact shift.wav'),t-0.15,0.32); add(F('mixkit-christmas-magic-bell-hit-939.wav'),t+0.1,0.07)
add(F('mixkit-cool-impact-movie-trailer-2909.wav'),M['reveal'],0.35,extra='lowpass=f=5000')  # banner reveals the full floor
add(F('mixkit-short-sci-fi-swell-2669.wav'),M['reveal']-1.2,0.12,extra='lowpass=f=4000')
# tent to tent: wind + steps
add(F('mixkit-wind-blowing-ambience-2658.wav'),M['delivery'],0.22,ss=10,dur=M['meeting']-M['delivery'],extra='lowpass=f=2600,afade=t=in:d=0.8,afade=t=out:st=%.2f:d=1'%(M['meeting']-M['delivery']-1))
# 5: joy
add(F('mixkit-kids-playing-and-laughing-2261.wav'),M['meeting']+8.8,0.12,dur=3.6,extra='highpass=f=200,afade=t=in:d=0.5,afade=t=out:st=2.8:d=0.8')
add(F('mixkit-busy-park-playground-with-kids-playing-2264.wav'),M['vo6']+16.0,0.10,ss=20,dur=13,extra='highpass=f=150,afade=t=in:d=1.5,afade=t=out:st=10:d=3')
# 6: before -> after
for t in (M['after1'],M['after2']):
    add(F('mixkit-sparkle-hybrid-transition-3060.wav'),t-0.32,0.60); add(F('mixkit-bass-double-swell-2666.wav'),t-0.9,0.08,dur=1.2,extra='afade=t=out:st=0.9:d=0.3')
add(F('mixkit-camera-shutter-click-1133.wav'),M['after2']+3.4,0.10); add(F('mixkit-camera-shutter-click-1133.wav'),M['after2']+6.4,0.10)
# 7: close
add(F('mixkit-bass-double-swell-2666.wav'),M['vo8']+3.4,0.25,dur=4,extra='afade=t=out:st=3.2:d=0.8')
add(F('mixkit-cinematic-wind-swoosh-1471.wav'),END-0.6,0.30)
add(F('mixkit-movie-trailer-epic-impact-2908.wav'),END,0.32,extra='lowpass=f=3000')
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
