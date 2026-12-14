# 5s intro sound design: every visual event has its sound on the same frame (library SFX aligned by measured peak)
import subprocess,glob,sys
R='/mnt/user-data/uploads/بركس-20261209T110546Z-1-001/'
def F(n): return glob.glob(R+'**/'+n,recursive=True)[0]
OUT=sys.argv[1]; ins=[];fl=[];lab=[]
def add(n,at,vol,ss=None,dur=None,extra=''):
    i=len(lab); a=[]
    if ss is not None: a+=['-ss',str(ss)]
    if dur is not None: a+=['-t',str(dur)]
    if at<0: a=['-ss',str(-at+(ss or 0))]+(['-t',str(dur)] if dur else []); at=0
    ins.extend(a+['-i',F(n)])
    fl.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo{','+extra if extra else ''},volume={vol},adelay={int(at*1000)}|{int(at*1000)}[s{i}]"); lab.append(f'[s{i}]')
add('mixkit-tactical-drone-ambience-2744.wav',0,0.55,dur=5.2,extra='lowpass=f=260,afade=t=in:d=0.25')       # low bed
add('mixkit-bass-double-swell-2666.wav',0,0.30,ss=1.6,dur=3.0,extra='afade=t=out:st=2.2:d=0.8')              # swell peaks as the heart lands
add('mixkit-air-woosh-1489.wav',0.28,0.45)                                                                    # heart glides up (peak 0.98)
for k,(t,s) in enumerate([(0.92,0.0),(1.18,0.12),(1.44,0.05),(2.05,0.18)]):                                   # line reveals
    add('mixkit-sparkle-hybrid-transition-3060.wav',t-0.12,0.55 if k<3 else 0.4,ss=s,dur=0.4,extra='highpass=f=2500,afade=t=out:st=0.25:d=0.15')
add('mixkit-short-sci-fi-swell-2669.wav',1.70,0.30)                                                           # ball born, tension builds
add('mixkit-swirling-whoosh-1493.wav',0.95,0.60)                                                              # orbit, fastest over the top
add('mixkit-cinematic-whoosh-fast-transition-1492.wav',2.15,0.50)                                             # ball cuts the heart (peak 3.2)
add('mixkit-fast-air-sweep-transition-168.wav',2.92,0.35)
add('bass impact.wav',3.42,0.60)                                                                              # title assembles
add('mixkit-drum-deep-impact-563.wav',3.40,0.50,dur=1.6,extra='afade=t=out:st=1.0:d=0.6')
add('mixkit-cinematic-glass-hit-suspense-677.wav',3.45,0.16,dur=1.5,extra='highpass=f=1800,afade=t=out:st=0.8:d=0.7')
fl.append(''.join(lab)+f"amix=inputs={len(lab)}:normalize=0,atrim=0:5,afade=t=out:st=4.5:d=0.5,loudnorm=I=-14:TP=-1.5:LRA=11[out]")
subprocess.run(['ffmpeg','-nostdin','-v','error','-y']+ins+['-filter_complex',';'.join(fl),'-map','[out]','-ar','48000',OUT],check=True); print('ok')
