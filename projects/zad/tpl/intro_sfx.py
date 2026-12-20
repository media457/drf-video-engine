# intro v2 sound design (library SFX from بركس aligned by measured peaks to the picture events)
import subprocess,glob,sys
R='/mnt/user-data/uploads/Downloads/بركس-20261209T110546Z-1-001/'
def F(n): return glob.glob(R+'**/'+n,recursive=True)[0]
OUT=sys.argv[1]; ins=[];fl=[];lab=[]
def add(n,at,vol,ss=0.0,dur=None,extra=''):
    if at<0: ss-=at; at=0
    i=len(lab); a=['-ss',str(ss)]+(['-t',str(dur)] if dur else [])
    ins.extend(a+['-i',F(n)])
    fl.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo{','+extra if extra else ''},volume={vol},adelay={int(at*1000)}|{int(at*1000)}[s{i}]"); lab.append(f'[s{i}]')
add('mixkit-tactical-drone-ambience-2744.wav',0,0.50,dur=5.2,extra='lowpass=f=240,afade=t=in:d=0.3')
add('mixkit-vacuum-swoosh-transition-1465.wav',-0.43,0.40)                         # heart rises in, peak on landing
add('bass impact.wav',1.05,0.45)                                                   # landing
add('impact shift.wav',0.80,0.20)
add('mixkit-cinematic-glass-hit-suspense-677.wav',1.12,0.09,dur=1.6,extra='highpass=f=1800,afade=t=out:st=0.9:d=0.7')   # shock ring shimmer
for t,s_,v in ((1.10,0.0,0.45),(1.42,0.10,0.35),(1.62,0.05,0.35)):                # name / divider / slogan
    add('mixkit-sparkle-hybrid-transition-3060.wav',t,v,ss=s_,dur=0.45,extra='highpass=f=2500,afade=t=out:st=0.3:d=0.15')
add('mixkit-short-sci-fi-swell-2669.wav',1.95,0.30)                                # ball born, tension
add('mixkit-swirling-whoosh-1493.wav',1.05,0.45)                                   # orbit, peak ~3.0
add('mixkit-cinematic-whoosh-fast-transition-1492.wav',2.40,0.40)                  # the cut, peak ~3.45
add('mixkit-fast-air-sweep-transition-168.wav',3.12,0.25)
add('mixkit-sparkle-hybrid-transition-3060.wav',3.30,0.30,dur=0.6,extra='highpass=f=2000')   # text hand-over
add('mixkit-drum-deep-impact-563.wav',3.60,0.42,dur=1.4,extra='afade=t=out:st=0.9:d=0.5')    # title complete
add('bass crack.wav',3.10,0.15)
add('mixkit-bass-double-swell-2666.wav',3.70,0.28,ss=0.6,dur=1.3,extra='afade=t=out:st=0.9:d=0.4')
add('mixkit-sparkle-hybrid-transition-3060.wav',3.95,0.38)
add('mixkit-christmas-magic-bell-hit-939.wav',4.22,0.07,extra='highpass=f=1800')   # the 2 badge pops                         # glint
fl.append(''.join(lab)+"amix=inputs=%d:normalize=0,atrim=0:5,afade=t=out:st=4.55:d=0.45,loudnorm=I=-16.5:TP=-1.5:LRA=11[out]"%len(lab))
subprocess.run(['ffmpeg','-nostdin','-v','error','-y']+ins+['-filter_complex',';'.join(fl),'-map','[out]','-ar','48000',OUT],check=True); print('ok')
