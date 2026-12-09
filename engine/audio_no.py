import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) if '__file__' in dir() else '.')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','engine'))
from paths import *
import numpy as np, subprocess, wave, json, glob, os
SR=48000; END=68.9
D=FOOTAGE+''
def F(name):
    r=[x for x in glob.glob(D+'**/*',recursive=True) if os.path.basename(x)==name]; assert r,name; return r[0]
def peak(p):
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar','8000','-f','f32le','-'],capture_output=True).stdout,np.float32)
    e=np.sqrt(np.convolve(a**2,np.ones(400)/400,'same')); return e.argmax()/8000
# --- heartbeat synth: 17.45-29.3 accelerate, 29.3-36.5 slow & fade
def thump(f0=55,dur=0.22,amp=1.0):
    t=np.arange(int(SR*dur))/SR; f=f0*(1+1.2*np.exp(-t*30))
    return amp*np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*18)*(1-np.exp(-t*400))
hb=np.zeros(int(SR*END)); t=17.45; bpm=84
while t<36.5:
    g=1.0 if t<29.3 else max(0,1-(t-29.3)/7.2)
    for off,a in ((0,1.0),(0.26,0.6)):
        x=thump(amp=a*g); i=int((t+off)*SR); hb[i:i+len(x)]+=x
    bpm=min(bpm+4,120) if t<29.3 else max(bpm-6,66); t+=60/bpm
hb=hb/np.abs(hb).max()*0.7
w=wave.open(BUILD+'hb_full.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((hb*32767).astype(np.int16).tobytes()); w.close()
# --- hums extended
H0=WORK+'audio/hums.mp3'
subprocess.run(['ffmpeg','-nostdin','-y','-v','error','-i',H0,'-ss','8','-i',H0,'-filter_complex','[0:a][1:a]acrossfade=d=4:c1=tri:c2=tri','-ar',str(SR),BUILD+'hums_ext.wav'])
VO=WORK+'vo/vo-en-gideon-tight-v1.wav'
DIRA=WORK+'audio/director/director-clean-loud.wav'
ins=[]; ch=[]
def add(path,at,vol,ss=0,dur=None,extra='',align='start'):
    k=len(ins); a=['-ss',f'{ss}']+(['-t',f'{dur}'] if dur else [])
    ins.append(a+['-i',path]); pk=peak(path)-ss if align=='peak' else 0
    d=max(int(round((at-pk)*1000)),0)
    ch.append(f"[{k}:a]aformat=sample_rates={SR}:channel_layouts=stereo{(','+extra) if extra else ''},volume={vol},adelay={d}|{d}[s{k}]")
SIL0,SIL1=11.03,12.10
add(BUILD+'no/'+'vo_no_A.wav',0,1.0)                                   # 0: VO part A (to 'them' 51.79+)
add(BUILD+'hums_ext.wav',0,0.20,dur=END,extra=f"afade=t=in:d=1.2,volume='if(between(t,{SIL0},{SIL1}),0,if(between(t,53.0,60.9),0.35,1))':eval=frame")  # 1
# camp
add(F('mixkit-rain-long-loop-2394.wav'),0,0.32,ss=5,dur=SIL0,extra="afade=t=in:d=0.8,volume='0.7+0.5*t/11':eval=frame")
add(F('mixkit-wind-blowing-ambience-2658.wav'),0,0.22,ss=3,dur=SIL0,extra="afade=t=in:d=1.5,volume='0.6+0.7*t/11':eval=frame")
add(F('mixkit-distant-thunder-explosion-1278.wav'),1.45,0.30,dur=6,align='peak',extra='lowpass=f=900,afade=t=out:st=4:d=2')
add(F('mixkit-cinematic-horror-trailer-long-sweep-561.wav'),0,0.08,dur=1.6,extra='lowpass=f=1500,afade=t=out:st=0.8:d=0.8')
add(F('mixkit-cinematic-horror-trailer-long-sweep-561.wav'),SIL0-5.0,0.26,dur=5.0,extra='areverse,afade=t=in:d=2.5')
add(F('bass impact.wav'),3.25,0.18,align='peak',extra='lowpass=f=150')
# arrival
add(F('mixkit-drum-deep-impact-563.wav'),SIL1,0.85,align='peak')
add(F('bass impact.wav'),SIL1,0.45,align='peak',extra='lowpass=f=200')
add(F('IMG_9330.MOV'),SIL1,0.42,ss=3.0,dur=3.2,extra='highpass=f=60,afade=t=in:d=0.15,afade=t=out:st=2.6:d=0.6')
add(F('mixkit-tactical-drone-ambience-2744.wav'),SIL1,0.13,ss=2,dur=17.2,extra='afade=t=in:d=1.5,afade=t=out:st=15.5:d=1.7')
add(F('impact shift.wav'),14.55,0.38,align='peak')
add(F('whoosh clean.wav'),15.35,0.28,extra='asetrate=36000,aresample=48000,lowpass=f=2500',align='peak')
add(F('mixkit-cinematic-whoosh-fast-transition-1492.wav'),16.47,0.65,align='peak')
add(F('mixkit-fast-air-sweep-transition-168.wav'),16.93,0.55,align='peak')
add(F('IMG_9316.MOV'),16.47,0.4,ss=6.9,dur=0.46)
add(F('IMG_9318.MOV'),16.93,0.4,ss=1.4,dur=0.55)
add(F('IMG_9366.MOV'),17.48,0.4,ss=0.9,dur=1.4,extra='afade=t=out:st=1.1:d=0.3')
add(F('mixkit-wood-hard-hit-2182.wav'),18.98,0.75,align='peak')
add(F('bass crack.wav'),18.98,0.28,align='peak',extra='lowpass=f=400')
add(F('IMG_9325.MOV'),19.60,0.35,ss=0.5,dur=1.6,extra='afade=t=in:d=0.2')
# sorting
add(F('IMG_9317.MOV'),21.19,0.45,ss=7.4,dur=1.0,extra='afade=t=out:st=0.8:d=0.2')
add(F('mixkit-air-woosh-1489.wav'),21.62,0.35,align='peak')
add(F('mixkit-wood-hard-hit-2182.wav'),21.62,0.35,align='peak',extra='lowpass=f=1200')
add(F('IMG_9351.MOV'),22.20,0.4,ss=0.6,dur=0.95)
for tt in (23.15,23.56,24.10): add(F('whoosh clean.wav'),tt,0.30,align='peak',extra='atempo=1.6,highpass=f=300')
add(F('mixkit-transition-windy-swoosh-1474.wav'),24.69,0.3,align='peak')
add(F('mixkit-christmas-magic-bell-hit-939.wav'),28.55,0.10,align='peak')
add(F('IMG_9502.MOV'),27.94,0.4,ss=2.6,dur=1.3,extra='afade=t=out:st=1.0:d=0.3')
add(F('mixkit-air-woosh-1489.wav'),31.39,0.3,align='peak'); add(F('mixkit-air-woosh-1489.wav'),32.63,0.3,align='peak')
add(F('mixkit-drum-deep-impact-563.wav'),32.63,0.22,align='peak',extra='lowpass=f=300')
add(F('mixkit-vacuum-swoosh-transition-1465.wav'),33.25,0.45,align='peak')
# numbers & grid
add(F('mixkit-ticking-timer-1056.wav'),37.47,0.35,dur=1.2,extra='atempo=2.0,afade=t=out:st=0.5:d=0.15')
for tt in (37.79,38.15,38.60): add(F('mixkit-fast-air-sweep-transition-168.wav'),tt,0.22,align='peak',extra='highpass=f=500')
add(F('mixkit-cinematic-glass-hit-suspense-677.wav'),38.15,0.32,align='peak')
add(F('mixkit-cool-impact-movie-trailer-2909.wav'),40.45,0.30,align='peak',extra='lowpass=f=2000')
add(F('mixkit-cool-impact-movie-trailer-2909.wav'),41.84,0.30,align='peak',extra='lowpass=f=2000')
# effort
add(F('IMG_9463.MOV'),43.21,0.4,ss=1.2,dur=0.74)
add(F('IMG_9488.MOV'),43.95,0.35,ss=3.0,dur=1.7,extra='afade=t=out:st=1.4:d=0.3')
add(F('mixkit-swirling-whoosh-1493.wav'),44.6,0.35,align='peak')
add(F('MECHGear_SEQUENCE-Small Gears .wav'),45.67,0.30,dur=2.7,extra='afade=t=in:d=0.3,afade=t=out:st=2.3:d=0.4')
add(F('mixkit-tick-tock-clock-close-up-1059.wav'),45.67,0.30,dur=3.0,extra='atempo=1.5,afade=t=out:st=1.5:d=0.3')
add(F('mixkit-movie-trailer-epic-impact-2908.wav'),47.87,0.55,align='peak')
add(F('IMG_9473.MOV'),48.38,0.3,ss=2.5,dur=2.23,extra='afade=t=in:d=0.3,afade=t=out:st=1.9:d=0.3')
add(F('mixkit-short-sci-fi-swell-2669.wav'),50.61,0.25,extra='lowpass=f=3000,afade=t=out:st=1.8:d=0.6')
# director
add(DIRA,53.0,1.0,ss=0.6,dur=8.1,extra='afade=t=in:d=0.08,afade=t=out:st=7.6:d=0.5')
# end card (starts 60.9)
E=60.9
add(BUILD+'no/'+'vo_no_E.wav',0,1.0)
add(F('mixkit-cinematic-transition-swoosh-heartbeat-trailer-488.wav'),E+0.8,0.6,ss=2.0,dur=5)
add(F('mixkit-drum-deep-impact-563.wav'),E+2.05,0.5)
add(F('mixkit-cinematic-wind-swoosh-1471.wav'),E+0.35,0.4)
add(F('mixkit-air-woosh-1489.wav'),E+1.55,0.35)
add(BUILD+'hb_full.wav',0,0.75)
n=len(ins)
fc=";".join(ch)
# VO key = part A + end VO + director for ducking
fc+=f";[s0]asplit=2[vo][k0];[s{n-6}]asplit=2[ve][k1];[s{n-7}]asplit=2[dr][k2];[k0][k1][k2]amix=inputs=3:normalize=0[key];[s1][key]sidechaincompress=threshold=0.03:ratio=5:attack=25:release=450[hd]"
rest="".join(f"[s{k}]" for k in range(2,n) if k not in (n-6,n-7))
fc+=f";[vo][ve][dr][hd]{rest}amix=inputs={n}:normalize=0,atrim=0:{END},afade=t=out:st={END-0.6}:d=0.6,volume='if(between(t,{SIL0},{SIL1}),0,1)':eval=frame[m]"
r=subprocess.run(['ffmpeg','-nostdin','-y','-v','error']+[x for a in ins for x in a]+['-filter_complex',fc,'-map','[m]','-ar',str(SR),BUILD+'no/'+'full_pre.wav'],capture_output=True,text=True); print(r.stderr[-3000:])
m=subprocess.run(['ffmpeg','-nostdin','-i',BUILD+'no/'+'full_pre.wav','-af','loudnorm=I=-14:TP=-1:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr
j=json.loads(m[m.rfind('{'):m.rfind('}')+1])
subprocess.run(['ffmpeg','-nostdin','-y','-v','error','-i',BUILD+'no/'+'full_pre.wav','-af',f"loudnorm=I=-14:TP=-1:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true",'-ar',str(SR),BUILD+'no/'+'full_mix.wav'])
print('in',j['input_i'])
