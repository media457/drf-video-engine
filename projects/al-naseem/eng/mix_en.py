import os as _os; _HERE=_os.path.dirname(_os.path.abspath(__file__)); _W=_os.environ.get('NASEEM_WORK','/home/user/naseem'); _F=_os.environ.get('NASEEM_FOOTAGE','/mnt/user-data/uploads/بركس-20261209T110546Z-1-001'); _FONT=_os.environ.get('THMANYAH_BOLD','/mnt/user-data/uploads/Fonts/thmanyahserifdisplay-Bold.otf')
import subprocess,sys,glob,os
sys.path.insert(0,_HERE+'/../eng'); from timeline import VO_PARTS,GIRL,END
END=72.6; E=64.6
SFX=_F+'/SFXI-/'
def F(n): return glob.glob(SFX+'**/'+n,recursive=True)[0]
ROOT=_F
FILES={os.path.basename(x).rsplit('.',1)[0]:x for x in glob.glob(ROOT+'/**/*.*',recursive=True)}
VO=_W+'/vo/vo-ar.mp3'; HUMS='/mnt/project-files/winter-warm-2/audio/hums.mp3'
ins=[];fl=[];labels=[]
def add(path,at,vol,ss=None,dur=None,extra=''):
    i=len(labels); a=[]
    if ss is not None: a+=['-ss',str(ss)]
    if dur is not None: a+=['-t',str(dur)]
    ins.extend(a+['-i',path])
    chain=f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo{','+extra if extra else ''},volume={vol},adelay={int(at*1000)}|{int(at*1000)}[s{i}]"
    fl.append(chain); labels.append(f'[s{i}]')
# VO parts
sys.path.insert(0,_HERE+'/../tpl'); from capen import SEG
VO=_W+'/vo/vo-en.mp3'
for a,b,at in SEG:
    a0=max(a-0.06,0); d=(b+0.10)-a0
    add(VO,at-(a-a0),1.0,ss=a0,dur=d,extra='afade=t=in:d=0.03,afade=t=out:st=%.2f:d=0.08'%(d-0.08))
# girl live audio
c,a,b,at=GIRL
add(FILES[c],at,1.6,ss=a,dur=b-a,extra='highpass=f=140,lowpass=f=7000,afftdn=nf=-25,afade=t=in:d=0.15,afade=t=out:st=%.2f:d=0.3'%(b-a-0.3))
# hums bed: duck under VO & girl, swell in pauses
duck="volume='if(between(t,0.8,16.2)+between(t,18.0,41.2)+between(t,48.8,64.2),0.55,1)*if(between(t,42.4,46.4),0.35,1)':eval=frame"
add(HUMS,0,0.24,dur=END,extra=f"aloop=loop=3:size=2e9,atrim=0:{END},{duck},afade=t=in:d=1.5,afade=t=out:st={END-2.5}:d=2.5")
# ===== ACT 1: suffering (0-18) cold, heavy =====
add(F('mixkit-wind-blowing-ambience-2658.wav'),0,0.30,ss=3,dur=18.6,extra='lowpass=f=2800,afade=t=in:d=1.0,afade=t=out:st=16.2:d=2.4')
add(F('mixkit-tactical-drone-ambience-2744.wav'),0,0.16,ss=4,dur=18.6,extra='lowpass=f=900,afade=t=in:d=2,afade=t=out:st=15.6:d=3')
add(F('mixkit-distant-thunder-explosion-1278.wav'),0.0,0.32,dur=9,extra='lowpass=f=1800,afade=t=out:st=6:d=3')
add(F('mixkit-drum-deep-impact-563.wav'),0.0,0.85)                 # cold open hit
add(F('mixkit-cinematic-glass-hit-suspense-677.wav'),2.75,0.20,extra='lowpass=f=6000')  # "خيمة واحدة"
add(F('mixkit-transition-windy-swoosh-1474.wav'),6.6,0.22)          # into 7.6 cut
add(F('mixkit-cinematic-horror-trailer-long-sweep-561.wav'),8.4,0.10,dur=5,extra='lowpass=f=1500,afade=t=in:d=1.5,afade=t=out:st=3:d=2')
add(F('bass impact.wav'),10.05,0.22,extra='lowpass=f=400')            # cut 10.3
add(F('mixkit-cinematic-transition-swoosh-heartbeat-trailer-488.wav'),11.85,0.17,extra='afade=t=out:st=5.4:d=1.5')  # heartbeat under "هنا ينتظر الصغار"
add(F('mixkit-bass-double-swell-2666.wav'),15.4,0.30,dur=3.4,extra='afade=t=out:st=2.9:d=0.5')  # build to the turn
# ===== THE TURN 18.0 "وصلت الكسوة" =====
add(F('impact shift.wav'),17.70,0.55)
add(F('mixkit-drum-deep-impact-563.wav'),17.85,0.55,extra='highpass=f=40')
add(F('mixkit-christmas-magic-bell-hit-939.wav'),18.0,0.14)
# ===== ACT 2: team, measuring, time-lapse (18-38) =====
add(F('mixkit-swirling-whoosh-1493.wav'),18.05,0.40)                 # bag wipe 20.0
add(F('whoosh clean.wav'),23.05,0.22)                                 # cut 23.6
add(F('mixkit-cinematic-wind-swoosh-1471.wav'),25.65,0.35)            # into TL 26.0
add(F('mixkit-tick-tock-clock-close-up-1059.wav'),26.0,1.6,ss=0.3,dur=3.9,extra='highpass=f=300,afade=t=in:d=0.3,afade=t=out:st=3.4:d=0.5')
add(F('MECHGear_SEQUENCE-Small Gears .wav'),26.05,0.38)
add(F('MECHGear_SEQUENCE-Small Gears .wav'),27.90,0.45)
add(F('mixkit-air-woosh-1489.wav'),29.2,0.28)                         # out of TL 29.9
add(F('whoosh clean.wav'),31.95,0.16,extra='highpass=f=300')          # 32.5
add(F('mixkit-transition-windy-swoosh-1474.wav'),33.0,0.16)           # 34.0
add(F('mixkit-sparkle-hybrid-transition-3060.wav'),35.15,1.2)         # 35.4
# ===== ACT 3: joy (38-) =====
add(F('mixkit-bass-double-swell-2666.wav'),36.0,0.13,dur=2.8,extra='afade=t=out:st=2.3:d=0.5')
add(F('mixkit-christmas-magic-bell-hit-939.wav'),38.2,0.13)           # "ابتسامة"
add(F('mixkit-cinematic-wind-swoosh-1471.wav'),37.85,0.25)
add(F('mixkit-tick-tock-clock-close-up-1059.wav'),38.2,1.3,ss=4,dur=2.4,extra='highpass=f=300,afade=t=in:d=0.3,afade=t=out:st=1.9:d=0.5')
add(F('MECHGear_SEQUENCE-Small Gears .wav'),38.3,0.4)
add(F('mixkit-kids-playing-and-laughing-2261.wav'),38.6,0.20,dur=3.8,extra='highpass=f=200,afade=t=in:d=0.8,afade=t=out:st=3.0:d=0.8')
add(F('mixkit-kids-playing-and-laughing-2261.wav'),46.4,0.16,ss=2.5,dur=4.4,extra='highpass=f=200,afade=t=in:d=0.8,afade=t=out:st=3.4:d=1')
add(F('mixkit-swirling-whoosh-1493.wav'),46.65,0.32)                  # ramp 48.6
add(F('mixkit-sparkle-hybrid-transition-3060.wav'),51.55,0.9)
add(F('whoosh clean.wav'),53.75,0.18)                                 # 54.3
add(F('mixkit-air-woosh-1489.wav'),55.3,0.20)                         # 56.0
add(F('mixkit-cinematic-wind-swoosh-1471.wav'),58.0,0.30)             # 58.4
add(F('mixkit-drum-deep-impact-563.wav'),58.8,0.38)                   # "مؤسسة دعوة الإغاثية"
add(F('bass impact.wav'),58.88,0.18,extra='lowpass=f=300')
add(F('mixkit-christmas-magic-bell-hit-939.wav'),61.5,0.10)
# ===== END CARD (64.6-72.6) =====
add(F('mixkit-cinematic-wind-swoosh-1471.wav'),E+0.30,0.35)
add(F('mixkit-cinematic-transition-swoosh-heartbeat-trailer-488.wav'),E+0.8,0.40,ss=2.0,dur=5,extra='afade=t=out:st=4:d=1')
add(F('mixkit-air-woosh-1489.wav'),E+1.5,0.28)
add(F('mixkit-drum-deep-impact-563.wav'),E+1.9,0.55)
add(F('mixkit-christmas-magic-bell-hit-939.wav'),E+3.2,0.12)
fl.append(''.join(labels)+f"amix=inputs={len(labels)}:normalize=0,atrim=0:{END},afade=t=out:st={END-0.8}:d=0.8,loudnorm=I=-14:TP=-1.5:LRA=11[out]")
subprocess.run(['ffmpeg','-nostdin','-v','error','-y']+ins+['-filter_complex',';'.join(fl),'-map','[out]','-ar','48000',_W+'/out/mix_en.wav'],check=True)
print('ok')
