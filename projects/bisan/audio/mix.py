import subprocess,sys,glob,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/../eng')
from timeline import VO_SEGS,END
import json
LANG=os.environ.get('VLANG','ar')
if LANG!='ar': VO_SEGS=[tuple(x) for x in json.load(open(os.environ.get('BISAN_WORK','/home/user/bisan')+f'/vo/{LANG}_place.json'))]
from prep import FILES
E=END; TOT=END+8.0
SFX='/mnt/user-data/uploads/Downloads/بركس-20261209T110546Z-1-001/SFXI-/'
def F(n): return glob.glob(SFX+'**/'+n,recursive=True)[0]
VO=os.environ.get('VO','/mnt/project-files/bisan/vo/vo-bisan-ar-raw.mp3'); HUMS='/mnt/project-files/winter-warm-2/audio/hums.mp3'
OUT=os.environ.get('BISAN_WORK','/home/user/bisan')+'/out/mix_'+LANG+'.wav'
ins=[];fl=[];labels=[]
def add(path,at,vol,ss=None,dur=None,extra='',lavfi=False):
    i=len(labels); a=[]
    if ss is not None: a+=['-ss',str(ss)]
    if dur is not None: a+=['-t',str(dur)]
    ins.extend(a+(['-f','lavfi'] if lavfi else [])+['-i',path])
    fl.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo{','+extra if extra else ''},volume={vol},adelay={int(at*1000)}|{int(at*1000)}[s{i}]"); labels.append(f'[s{i}]')
for a,b,at in VO_SEGS:
    add(VO,at,1.0,ss=a,dur=b-a+0.12,extra='afade=t=in:d=0.02,afade=t=out:st=%.2f:d=0.12'%(b-a))
# live cheer: the shout is at src 1.0-4.0 -> src 3.3 lands on the cut to the cheer shot (74.0)
CH_AT=71.5
add(FILES['IMG_0415'],CH_AT+1.95,1.7,ss=2.75,dur=2.85,extra="highpass=f=120,afftdn=nf=-25,afade=t=in:d=0.04,afade=t=out:st=1.95:d=0.9")  # starts AFTER the cameraman's 1-2-3 count (src 0.9-2.6): only the kids' cheer
add(F('mixkit-kids-playing-and-laughing-2261.wav'),76.3,1.0,dur=2.0,extra='highpass=f=200,afade=t=in:d=0.3,afade=t=out:st=1.4:d=0.6')
add(F('mixkit-kids-playing-and-laughing-2261.wav'),77.6,0.9,dur=2.0,extra='highpass=f=200,afade=t=in:d=0.3,afade=t=out:st=1.4:d=0.6')
add(F('mixkit-busy-park-playground-with-kids-playing-2264.wav'),75.8,2.4,ss=27,dur=4.0,extra='afade=t=in:d=0.8,afade=t=out:st=3.2:d=0.8')
vo_on='+'.join(f'between(t,{at-0.1:.2f},{at+b-a+0.1:.2f})' for a,b,at in VO_SEGS)
add(HUMS,0,0.22,dur=TOT,extra=f"aloop=loop=3:size=2e9,atrim=0:{TOT},volume='if({vo_on},0.55,1)*if(between(t,29.8,36.0),0.15,1)*if(between(t,71.4,79.6),0.3,1)':eval=frame,afade=t=in:d=1.5,afade=t=out:st={TOT-2.5}:d=2.5")
# ===== OPEN + WAITING (0-18.6): cold, wind, heavy =====
add(F('mixkit-wind-blowing-ambience-2658.wav'),0,0.30,ss=3,dur=19.4,extra='lowpass=f=2800,afade=t=in:d=0.8,afade=t=out:st=17.0:d=2.4')
add(F('mixkit-tactical-drone-ambience-2744.wav'),0,0.15,ss=4,dur=19.0,extra='lowpass=f=900,afade=t=in:d=2,afade=t=out:st=16:d=3')
add(F('mixkit-drum-deep-impact-563.wav'),0.0,0.8)
add(F('mixkit-cinematic-wind-swoosh-1471.wav'),0.05,0.35)
add(F('mixkit-cinematic-glass-hit-suspense-677.wav'),2.15,0.18,extra='lowpass=f=6000')
add(F('whoosh clean.wav'),5.35,0.14,extra='highpass=f=300')
add(F('mixkit-transition-windy-swoosh-1474.wav'),8.7,0.18)
add(F('mixkit-cinematic-horror-trailer-long-sweep-561.wav'),10.0,0.10,dur=5,extra='lowpass=f=1500,afade=t=in:d=1.5,afade=t=out:st=3:d=2')
add(F('bass impact.wav'),12.3,0.22,extra='lowpass=f=400')
add(F('mixkit-cinematic-transition-swoosh-heartbeat-trailer-488.wav'),12.5,0.17,extra='afade=t=out:st=5.4:d=1.2')
add(F('mixkit-bass-double-swell-2666.wav'),15.6,0.30,dur=3.2,extra='afade=t=out:st=2.7:d=0.5')
# ===== TURN 18.6: team =====
add(F('impact shift.wav'),18.40,0.50)
add(F('mixkit-drum-deep-impact-563.wav'),18.55,0.45,extra='highpass=f=40')
add(F('mixkit-christmas-magic-bell-hit-939.wav'),19.1,0.10)
add(F('mixkit-wind-blowing-ambience-2658.wav'),18.6,0.10,ss=30,dur=11.0,extra='lowpass=f=2000,afade=t=in:d=1,afade=t=out:st=10.4:d=0.6')
add(F('mixkit-fast-air-sweep-transition-168.wav'),20.75,0.40)
add(F('whoosh clean.wav'),22.0,0.18,extra='highpass=f=250')
add(F('mixkit-air-woosh-1489.wav'),24.1,0.20)
add(F('mixkit-swirling-whoosh-1493.wav'),26.65,0.22)
add(F('whoosh clean.wav'),28.5,0.14,extra='highpass=f=300')
# ===== BOMB 30.2 (everything else drops out 29.85) =====
B=30.2
add(F('mixkit-distant-thunder-explosion-1278.wav'),B-0.02,1.0,dur=7,extra='afade=t=out:st=4.5:d=2.5')
add(F('bass impact.wav'),B,0.95)
add(F('bass crack.wav'),B,0.55)
add(F('mixkit-movie-trailer-epic-impact-2908.wav'),B,0.45,extra='lowpass=f=2500')
add('sine=frequency=6400:sample_rate=48000',B+0.05,0.035,dur=3.6,extra='afade=t=in:d=0.08,afade=t=out:st=0.6:d=3.0',lavfi=True)
add(F('mixkit-tactical-drone-ambience-2744.wav'),B+0.4,0.30,ss=20,dur=5.0,extra='lowpass=f=420,afade=t=in:d=0.6,afade=t=out:st=3.6:d=1.4')
add(F('mixkit-cinematic-whoosh-fast-transition-1492.wav'),34.8,0.45)
add(F('mixkit-busy-park-playground-with-kids-playing-2264.wav'),35.4,0.07,ss=12,dur=2.6,extra='lowpass=f=3000,afade=t=in:d=0.3,afade=t=out:st=1.8:d=0.8')
# time-lapse 37.9-40.4
add(F('mixkit-cinematic-wind-swoosh-1471.wav'),37.6,0.30)
add(F('mixkit-tick-tock-clock-close-up-1059.wav'),37.9,1.5,ss=0.3,dur=2.6,extra='highpass=f=300,afade=t=in:d=0.2,afade=t=out:st=2.2:d=0.4')
add(F('MECHGear_SEQUENCE-Small Gears .wav'),37.95,0.38)
add(F('mixkit-air-woosh-1489.wav'),40.1,0.24)
add(F('whoosh clean.wav'),41.7,0.13,extra='highpass=f=300')
add(F('mixkit-transition-windy-swoosh-1474.wav'),42.6,0.13)
add(F('whoosh clean.wav'),44.2,0.12,extra='highpass=f=300')
# ===== BEFORE/AFTER: warm light wipes =====
for t in (46.9,50.2,53.5,56.3,59.4):
    add(F('mixkit-sparkle-hybrid-transition-3060.wav'),t-0.30,0.85)
    add(F('mixkit-bass-double-swell-2666.wav'),t-0.9,0.08,dur=1.2,extra='afade=t=out:st=0.9:d=0.3')
add(F('mixkit-christmas-magic-bell-hit-939.wav'),47.0,0.10)
# ===== SMILES 61-71.4 =====
add(F('mixkit-christmas-magic-bell-hit-939.wav'),61.0,0.13)
add(F('mixkit-kids-playing-and-laughing-2261.wav'),61.3,0.18,dur=5.0,extra='highpass=f=200,afade=t=in:d=0.8,afade=t=out:st=4.0:d=1')
add(F('mixkit-kids-playing-and-laughing-2261.wav'),65.8,0.15,ss=2.5,dur=3.4,extra='highpass=f=200,afade=t=in:d=0.6,afade=t=out:st=2.6:d=0.8')
add(F('whoosh clean.wav'),62.8,0.12,extra='highpass=f=300')
add(F('mixkit-air-woosh-1489.wav'),64.1,0.16)
add(F('mixkit-cinematic-wind-swoosh-1471.wav'),68.7,0.28)
add(F('mixkit-tick-tock-clock-close-up-1059.wav'),69.0,1.3,ss=4,dur=2.4,extra='highpass=f=300,afade=t=in:d=0.2,afade=t=out:st=2.0:d=0.4')
add(F('MECHGear_SEQUENCE-Small Gears .wav'),69.1,0.38)
# ===== CLIMAX =====
add(F('mixkit-bass-double-swell-2666.wav'),72.4,0.30,dur=2.4,extra='afade=t=out:st=2.0:d=0.4')
add(F('mixkit-movie-trailer-epic-impact-2908.wav'),74.75,0.45)
add(F('mixkit-cinematic-transition-swoosh-heartbeat-trailer-488.wav'),74.9,0.15,ss=0.5,dur=2.2,extra='afade=t=out:st=1.7:d=0.5')
add(F('mixkit-swirling-whoosh-1493.wav'),76.8,0.30)
add(F('whoosh clean.wav'),79.0,0.16)
add(F('mixkit-drum-deep-impact-563.wav'),79.75,0.42)
add(F('bass impact.wav'),79.8,0.18,extra='lowpass=f=300')
add(F('mixkit-christmas-magic-bell-hit-939.wav'),82.4,0.10)
# ===== END CARD =====
add(F('mixkit-cinematic-wind-swoosh-1471.wav'),E+0.30,0.35)
add(F('mixkit-cinematic-transition-swoosh-heartbeat-trailer-488.wav'),E+0.8,0.40,ss=2.0,dur=5,extra='afade=t=out:st=4:d=1')
add(F('mixkit-air-woosh-1489.wav'),E+1.5,0.28)
add(F('mixkit-drum-deep-impact-563.wav'),E+1.9,0.55)
add(F('mixkit-christmas-magic-bell-hit-939.wav'),E+3.2,0.12)
fl.append(''.join(labels)+f"amix=inputs={len(labels)}:normalize=0,atrim=0:{TOT},afade=t=out:st={TOT-0.8}:d=0.8,loudnorm=I=-14:TP=-1.5:LRA=11[out]")
subprocess.run(['ffmpeg','-nostdin','-v','error','-y']+ins+['-filter_complex',';'.join(fl),'-map','[out]','-ar','48000',OUT],check=True)
print('ok',OUT)
