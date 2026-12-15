# Khalid v2 mix: VO phrases placed on the picture + layered library SFX (SFXI-/film-sfx, like Bisan) + hums + live foley
import subprocess,sys,glob,os,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/../eng')
from timeline import S,END,BLACK
from prep import FILES
TOT=END+float(os.environ.get('ENDCARD','0'))
ROOTS=['/mnt/user-data/uploads/بركس-20261209T110546Z-1-001/']
def F(n):
    for r in ROOTS:
        g=glob.glob(r+'**/'+n,recursive=True)
        if g: return g[0]
    raise FileNotFoundError(n)
VO=os.environ.get('VO','/home/user/khalid/vo/vo_raw.mp3')
PLACE=json.load(open(os.path.dirname(os.path.abspath(__file__))+os.environ.get('VPLACE','/vo_place.json'))) if os.path.exists(VO) else []
HUMS='/mnt/project-files/winter-warm-2/audio/hums.mp3'
OUT=sys.argv[1]
ins=[];fl=[];labels=[]
def add(path,at,vol,ss=None,dur=None,extra='',lavfi=False):
    i=len(labels); a=[]
    if ss is not None: a+=['-ss',str(ss)]
    if dur is not None: a+=['-t',str(dur)]
    ins.extend(a+(['-f','lavfi'] if lavfi else [])+['-i',path])
    fl.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo{','+extra if extra else ''},volume={vol},adelay={int(at*1000)}|{int(at*1000)}[s{i}]"); labels.append(f'[s{i}]')
for p in PLACE:
    add(VO,p['at'],1.0,ss=p['a'],dur=p['b']-p['a']+0.12,extra='afade=t=in:d=0.02,afade=t=out:st=%.2f:d=0.12'%(p['b']-p['a']))
vo_on='+'.join(f"between(t,{p['at']-0.1:.2f},{p['at']+p['b']-p['a']+0.1:.2f})" for p in PLACE) or '0'
# hums bed from the arrival on, ducked under VO
add(HUMS,14.4,0.20,dur=TOT-14.4,extra=f"aloop=loop=3:size=2e9,atrim=0:{TOT-14.4},volume='if({vo_on.replace('t,','(t+14.4),')},0.5,1)':eval=frame,afade=t=in:d=2.5,afade=t=out:st={TOT-14.4-2.0}:d=2.0")
# live foley of 1:1 shots (low), no kid speech used
for d in S:
    if d.get('tl') or d.get('ramp') or d['start']<14: continue
    if abs((d['b']-d['a'])/d['dur']-1)>0.02: continue
    g={'IMG_0581':0.35,'IMG_0564':0.45,'IMG_0545':0.25}.get(d['clip'],0.12)
    add(FILES[d['clip']],d['start'],g,ss=d['a'],dur=d['dur'],extra=f"highpass=f=120,afade=t=in:d=0.05,afade=t=out:st={d['dur']-0.08:.2f}:d=0.08")
# ===== HOOK 0-6 : cold, heavy =====
add(F('mixkit-wind-blowing-ambience-2658.wav'),0,0.34,ss=3,dur=13.8,extra='lowpass=f=2600,afade=t=in:d=0.6,afade=t=out:st=12.6:d=1.2')
add(F('coldair.mp3'),0,0.35,dur=6,extra='afade=t=in:d=0.4,afade=t=out:st=5:d=1')
add(F('mixkit-tactical-drone-ambience-2744.wav'),0,0.16,ss=4,dur=13.6,extra='lowpass=f=800,afade=t=in:d=1.5,afade=t=out:st=12:d=1.6')
add(F('mixkit-drum-deep-impact-563.wav'),0.00,0.55)
add(F('mixkit-cinematic-wind-swoosh-1471.wav'),2.15,0.30)
add(F('mixkit-cinematic-glass-hit-suspense-677.wav'),3.55,0.20,extra='lowpass=f=6000')
add(F('bass impact.wav'),4.40,0.85)             # «اليتيم» freeze
add(F('bass crack.wav'),4.40,0.40)
add(F('mixkit-movie-trailer-epic-impact-2908.wav'),4.38,0.32,extra='lowpass=f=2200')
# ===== WORLD 6-13.6 =====
add(F('whoosh clean.wav'),5.85,0.16,extra='highpass=f=300')
add(F('mixkit-transition-windy-swoosh-1474.wav'),8.00,0.16)
add(F('mixkit-busy-park-playground-with-kids-playing-2264.wav'),8.25,0.08,ss=10,dur=5.2,extra='lowpass=f=2500,afade=t=in:d=0.6,afade=t=out:st=4.2:d=1')
add(F('mixkit-cinematic-horror-trailer-long-sweep-561.wav'),10.40,0.10,dur=3.2,extra='lowpass=f=1500,afade=t=in:d=1.2,afade=t=out:st=2.6:d=0.6')
add(F('riser.mp3'),11.00,0.40,dur=2.6,extra='afade=t=out:st=2.4:d=0.2')
# ===== ARRIVAL 14.4 =====
add(F('impact shift.wav'),14.30,0.50)
add(F('mixkit-drum-deep-impact-563.wav'),14.40,0.45,extra='highpass=f=40')
add(F('mixkit-christmas-magic-bell-hit-939.wav'),14.60,0.08)
add(F('mixkit-fast-air-sweep-transition-168.wav'),15.8,0.40)     # ramp speeds up into the tent
add(F('mixkit-swirling-whoosh-1493.wav'),18.0,0.22)
add(F('mixkit-bass-double-swell-2666.wav'),19.3,0.22,dur=2.4,extra='afade=t=out:st=2.0:d=0.4')  # banner slows
add(F('whoosh clean.wav'),20.25,0.12,extra='highpass=f=300')
# ===== HANDS 22.6-33.6 =====
add(F('mixkit-cinematic-transition-swoosh-heartbeat-trailer-488.wav'),23.20,0.20,dur=6.5,extra='afade=t=out:st=5.5:d=1.0')
add(F('mixkit-air-woosh-1489.wav'),25.20,0.16)
add(F('whoosh clean.wav'),27.40,0.12,extra='highpass=f=300')
add(F('mixkit-bass-double-swell-2666.wav'),29.80,0.16,dur=2.6,extra='afade=t=out:st=2.1:d=0.5')
add(F('mixkit-christmas-magic-bell-hit-939.wav'),32.85,0.12)    # the kiss on the head
# ===== SOCK / SHOE / COAT (tick on each word) =====
add(F('mixkit-tick-tock-clock-close-up-1059.wav'),34.40,1.1,ss=0.3,dur=5.0,extra='highpass=f=300,afade=t=in:d=0.2,afade=t=out:st=4.6:d=0.4')
for t in (34.4,35.6,37.1): add(F('whoosh clean.wav'),t-0.15,0.12,extra='highpass=f=400')
add(F('hangers.mp3'),37.10,0.25,dur=2.0,extra='afade=t=out:st=1.6:d=0.4')
# ===== COLD LEFT BEHIND =====
add(F('mixkit-movie-trailer-epic-impact-2908.wav'),39.50,0.45)
add(F('mixkit-drum-deep-impact-563.wav'),39.52,0.40)
add(F('mixkit-cinematic-wind-swoosh-1471.wav'),41.00,0.26)
# ===== BEFORE/AFTER light wipe =====
add(F('mixkit-sparkle-hybrid-transition-3060.wav'),43.80,0.75)
add(F('mixkit-bass-double-swell-2666.wav'),43.20,0.08,dur=1.2,extra='afade=t=out:st=0.9:d=0.3')
# ===== RECEIVING / SMILES =====
add(F('mixkit-kids-playing-and-laughing-2261.wav'),45.80,0.14,dur=6.0,extra='highpass=f=200,afade=t=in:d=0.8,afade=t=out:st=5:d=1')
for t in (47.35,49.15,52.75): add(F('mixkit-air-woosh-1489.wav'),t,0.12)
add(F('mixkit-christmas-magic-bell-hit-939.wav'),49.10,0.10)
add(F('mixkit-kids-playing-and-laughing-2261.wav'),52.50,0.12,ss=2.5,dur=5.5,extra='highpass=f=200,afade=t=in:d=0.6,afade=t=out:st=4.6:d=0.9')
# ===== CLOSE =====
add(F('mixkit-bass-double-swell-2666.wav'),56.30,0.24,dur=2.4,extra='afade=t=out:st=2.0:d=0.4')
add(F('mixkit-drum-deep-impact-563.wav'),56.50,0.38)
add(F('chime.mp3'),60.45,0.35)               # the kiss
add(F('breeze.mp3'),60.00,0.25)
# ===== END CARD (appended after the last shot) =====
if TOT>END+1:
    E=END
    add(F('mixkit-cinematic-wind-swoosh-1471.wav'),E+0.30,0.35)
    add(F('mixkit-cinematic-transition-swoosh-heartbeat-trailer-488.wav'),E+0.8,0.40,ss=2.0,dur=5,extra='afade=t=out:st=4:d=1')
    add(F('mixkit-air-woosh-1489.wav'),E+1.5,0.28)
    add(F('mixkit-drum-deep-impact-563.wav'),E+1.9,0.55)
    add(F('mixkit-christmas-magic-bell-hit-939.wav'),E+3.2,0.12)
fl.append(''.join(labels)+f"amix=inputs={len(labels)}:normalize=0,volume='if(between(t,{BLACK[0]},{BLACK[1]-0.1}),0,1)':eval=frame,atrim=0:{TOT},afade=t=out:st={TOT-0.8}:d=0.8,loudnorm=I=-14:TP=-1.5:LRA=11[out]")
subprocess.run(['ffmpeg','-nostdin','-v','error','-y']+ins+['-filter_complex',';'.join(fl),'-map','[out]','-ar','48000',OUT],check=True)
print('ok',OUT,len(labels),'layers')
