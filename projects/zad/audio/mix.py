# Zad Al-Bait lite mix: English Gideon VO placed per phrase + layered library SFX + hums bed (ducked), black gap = silence
import subprocess,glob,sys,os
sys.path.insert(0,'/home/user/zad/eng'); os.environ.setdefault('PREVIEW','1')
from timeline import VO_RAW,VO_END,VO_AT,END,BLACK,T_HOME,T_OIL,T_SUG,T_OLV,T_CHE,T_100A,T_100B
R='/mnt/user-data/uploads/Downloads/بركس-20261209T110546Z-1-001/'
def F(n): return glob.glob(R+'**/'+n,recursive=True)[0]
VO='/mnt/project-files/zad-albait/vo/vo-zad-en-raw.mp3'; HUM='/mnt/project-files/winter-warm-2/audio/hums.mp3'
OUT=sys.argv[1]
ins=[];fl=[];lab=[]
def inp(args): ins.extend(args); return len(ins_idx)
ins_idx=[]
def add(n,at,vol,ss=0.0,dur=None,extra='',path=None):
    if at<0: ss-=at; at=0
    i=len(ins_idx); ins_idx.append(1)
    ins.extend(['-ss',str(ss)]+(['-t',str(dur)] if dur else [])+['-i',path or F(n)])
    fl.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo{','+extra if extra else ''},volume={vol},adelay={int(at*1000)}|{int(at*1000)}[s{i}]"); lab.append(f'[s{i}]')
# ---- VO phrases ----
vlab=[]
for a,e,t in zip(VO_RAW,VO_END,VO_AT):
    i=len(ins_idx); ins_idx.append(1)
    ins.extend(['-ss',f'{a-0.06:.3f}','-t',f'{e-a+0.22:.3f}','-i',VO])
    fl.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.03,afade=t=out:st={e-a+0.12:.3f}:d=0.10,adelay={int((t-0.06)*1000)}|{int((t-0.06)*1000)}[v{i}]"); vlab.append(f'[v{i}]')
fl.append(''.join(vlab)+f"amix=inputs={len(vlab)}:normalize=0,volume=1.9,asplit=2[vo][vosc]")
# ---- ACT 1: cold wind, tent cloth, low drone, reverse riser into silence ----
add('mixkit-wind-blowing-ambience-2658.wav',0,0.30,ss=3,dur=12.6,extra='afade=t=in:d=0.6,afade=t=out:st=11.6:d=1.0')
add('coldair.mp3',0,0.30,dur=12.6,extra='afade=t=in:d=1,afade=t=out:st=11.5:d=1.1')
add('mixkit-tactical-drone-ambience-2744.wav',0,0.35,dur=12.6,extra='lowpass=f=220,afade=t=in:d=1.5,afade=t=out:st=11.8:d=0.8')
add('mixkit-cinematic-wind-swoosh-1471.wav',2.2,0.25)            # cut to grandma, light reveal
add('mixkit-cinematic-glass-hit-suspense-677.wav',2.45,0.07,dur=1.5,extra='highpass=f=1500,afade=t=out:st=0.8:d=0.7')
add('mixkit-transition-windy-swoosh-1474.wav',4.2,0.22)
add('riser.mp3',0,0.0)   # placeholder index keeps numbering simple
add('mixkit-cinematic-horror-trailer-long-sweep-561.wav',9.0,0.20,dur=3.6,extra='afade=t=in:d=1.2,afade=t=out:st=3.3:d=0.3')   # tension into the silence
# ---- 13.1 turn: deep impact, title ----
add('mixkit-drum-deep-impact-563.wav',13.08,0.50,dur=2.0,extra='afade=t=out:st=1.4:d=0.6')
add('bass impact.wav',13.08,0.40)
add('mixkit-cinematic-whoosh-fast-transition-1492.wav',T_HOME-0.75,0.45)   # zoom-out snap
add('mixkit-sparkle-hybrid-transition-3060.wav',T_HOME-0.1,0.35)
add('mixkit-bass-double-swell-2666.wav',T_HOME-0.1,0.22,ss=0.5,dur=1.6,extra='afade=t=out:st=1.0:d=0.6')
add('mixkit-air-woosh-1489.wav',16.55,0.20)
for t in (T_OIL,T_SUG,T_OLV,T_CHE):
    add('mixkit-cinematic-glass-hit-suspense-677.wav',t-0.02,0.12,dur=0.6,extra='highpass=f=2200,afade=t=out:st=0.3:d=0.3')
    add('mixkit-wood-hard-hit-2182.wav',t-0.02,0.18)
add('mixkit-swirling-whoosh-1493.wav',18.6,0.38)                  # spin
for k in range(10):                                                # stop-motion clicks
    add('mixkit-camera-shutter-click-1133.wav',21.4+0.3*k,0.16 if k<9 else 0.25)
add('mixkit-christmas-magic-bell-hit-939.wav',24.1,0.09,extra='highpass=f=1500')   # parcel complete
add('mixkit-fast-air-sweep-transition-168.wav',24.45,0.25)
add('whooshA.mp3',26.15,0.25)
add('mixkit-wood-hard-hit-2182.wav',26.95,0.18)
add('mixkit-wood-hard-hit-2182.wav',28.30,0.15)
add('mixkit-fast-rocket-whoosh-1714.wav',28.9,0.25,dur=1.6,extra='afade=t=out:st=1.1:d=0.5')    # rush between rows
add('mixkit-clock-countdown-bleeps-916.wav',T_100A,0.10,dur=1.0,extra='afade=t=out:st=0.7:d=0.3')
add('mixkit-cool-impact-movie-trailer-2909.wav',T_100A+0.95,0.30,dur=1.5,extra='afade=t=out:st=1.0:d=0.5')
for k,t in enumerate((T_100B,T_100B+0.55,T_100B+1.1)):
    add('impact shift.wav',t-0.03,0.16+0.05*k)
add('mixkit-movie-trailer-epic-impact-2908.wav',T_100B+1.1,0.18,dur=1.6,extra='afade=t=out:st=1.0:d=0.6')
add('whooshB.mp3',34.05,0.22)
add('mixkit-cool-impact-movie-trailer-2909.wav',36.79,0.42,dur=1.4,extra='afade=t=out:st=0.9:d=0.5')    # sealed with trust
add('bass crack.wav',36.79,0.25)
add('mixkit-vacuum-swoosh-transition-1465.wav',37.20,0.40)        # zoom-through
# ---- ACT 3 road: heartbeat, body wipes ----
add('mixkit-cinematic-transition-swoosh-heartbeat-trailer-488.wav',38.6,0.22,dur=6.0,extra='afade=t=in:d=0.8,afade=t=out:st=5.0:d=1.0')
add('whoosh clean.wav',39.35,0.35)
add('whoosh clean.wav',42.0,0.32)
add('mixkit-air-woosh-1489.wav',44.4,0.18)
# ---- ACT 4 arrival ----
add('breeze.mp3',44.6,0.25,dur=3.0,extra='afade=t=out:st=2.2:d=0.8')
add('swoosh.mp3',47.05,0.25)
add('mixkit-sparkle-hybrid-transition-3060.wav',52.45,0.32)
add('mixkit-christmas-magic-bell-hit-939.wav',52.5,0.10,extra='highpass=f=1500')
for k in range(3): add('mixkit-fast-air-sweep-transition-168.wav',53.85+0.16*k,0.22)
add('mixkit-fast-air-sweep-transition-168.wav',55.9,0.20)
add('chime.mp3',56.2,0.20)
add('mixkit-cinematic-wind-swoosh-1471.wav',56.0,0.20)
add('mixkit-transition-windy-swoosh-1474.wav',61.6,0.15)
add('breeze.mp3',64.4,0.30,dur=3.8,extra='afade=t=in:d=0.5,afade=t=out:st=3.0:d=0.8')
add('mixkit-bass-double-swell-2666.wav',66.6,0.20,ss=0.3,dur=1.6,extra='afade=t=out:st=0.9:d=0.7')
# ---- hums bed: quiet in act 1, rises from the turn, ducked by VO; total silence in the black gap ----
i=len(ins_idx); ins_idx.append(1); ins.extend(['-stream_loop','-1','-i',HUM])
b0,b1=BLACK
fl.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{END},volume='if(lt(t,{b0}),0.10,if(lt(t,{b1}),0,if(lt(t,44.6),0.26,0.34)))':eval=frame,afade=t=out:st={END-1.6}:d=1.6[humraw]")
fl.append("[humraw][vosc]sidechaincompress=threshold=0.04:ratio=6:attack=40:release=420[hum]")
fl.append(''.join(lab)+f"amix=inputs={len(lab)}:normalize=0[sfx]")
fl.append(f"[sfx][hum][vo]amix=inputs=3:normalize=0,atrim=0:{END},volume='if(between(t,{b0},{b1}),0,1)':eval=frame,loudnorm=I=-14:TP=-1:LRA=11[out]")
subprocess.run(['ffmpeg','-nostdin','-v','error','-y']+ins+['-filter_complex',';'.join(fl),'-map','[out]','-ar','48000',OUT],check=True); print('ok',OUT)
