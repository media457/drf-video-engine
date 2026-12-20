# OUTRO sound design (intro palette) (library SFX from بركس aligned by measured peaks to the picture events)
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
add('bass impact.wav',1.05,0.42)                                                   # landing (centre)
add('impact shift.wav',0.80,0.18)
add('mixkit-cinematic-glass-hit-suspense-677.wav',1.12,0.09,dur=1.6,extra='highpass=f=1800,afade=t=out:st=0.9:d=0.7')
add('mixkit-fast-air-sweep-transition-168.wav',1.00,0.28)                          # hands slide in
add('mixkit-cinematic-whoosh-fast-transition-1492.wav',1.25-0.85,0.22)
add('mixkit-drum-deep-impact-563.wav',1.78,0.40,dur=1.4,extra='afade=t=out:st=0.9:d=0.5')    # hands meet
add('mixkit-bass-double-swell-2666.wav',1.80,0.26,ss=0.6,dur=1.6,extra='afade=t=out:st=1.0:d=0.6')
add('mixkit-christmas-magic-bell-hit-939.wav',1.82,0.08,extra='highpass=f=1500')
for t,s_,v in ((1.96,0.0,0.42),(2.30,0.10,0.32),(2.42,0.05,0.32)):                # name / divider / slogan
    add('mixkit-sparkle-hybrid-transition-3060.wav',t,v,ss=s_,dur=0.45,extra='highpass=f=2500,afade=t=out:st=0.3:d=0.15')
add('mixkit-sparkle-hybrid-transition-3060.wav',3.25,0.30,dur=0.8,extra='highpass=f=2000')   # glint
fl.append(''.join(lab)+"amix=inputs=%d:normalize=0,atrim=0:5,afade=t=out:st=4.4:d=0.6,loudnorm=I=-16.5:TP=-1.5:LRA=11[out]"%len(lab))
subprocess.run(['ffmpeg','-nostdin','-v','error','-y']+ins+['-filter_complex',';'.join(fl),'-map','[out]','-ar','48000',OUT],check=True); print('ok')
