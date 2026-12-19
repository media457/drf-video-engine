# Zad lite v2 mix: designed SFX layers (sfx2/) + selected library hits (treated), VO per phrase, hums + warm pad ducked by VO
import subprocess,glob,sys,os
sys.path.insert(0,'/home/user/zad/eng'); os.environ.setdefault('PREVIEW','1')
from timeline import VO_RAW,VO_END,VO_AT,END,BLACK,T_HOME,T_100B,OFF,GRID_END
E='/home/user/zad/es/'
R='/mnt/user-data/uploads/Downloads/بركس-20261209T110546Z-1-001/'; D='/home/user/zad/sfx2/'
def F(n):
    if os.path.exists(E+n): return E+n
    return D+n if os.path.exists(D+n) else glob.glob(R+'**/'+n,recursive=True)[0]
VO='/mnt/project-files/zad-albait/vo/vo-zad-en-raw.mp3'; HUM='/mnt/project-files/winter-warm-2/audio/hums.mp3'
OUT=sys.argv[1]; ins=[];fl=[];lab=[];N=[0]
def nid(): N[0]+=1; return N[0]-1
def add(n,at,vol,ss=0.0,dur=None,extra=''):
    if at<0: ss-=at; at=0
    i=nid(); ins.extend(['-ss',str(ss)]+(['-t',str(dur)] if dur else [])+['-i',F(n)])
    fl.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo{','+extra if extra else ''},volume={vol},adelay={int(at*1000)}|{int(at*1000)}[s{i}]"); lab.append(f'[s{i}]')
def endat(n,t_end,vol,extra=''):   # place a file so that it ENDS at t_end
    d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',F(n)],capture_output=True,text=True).stdout)
    add(n,t_end-d,vol,extra=extra)
f=lambda t:t+OFF   # film time -> video time
vlab=[]
for a,e,t in zip(VO_RAW,VO_END,VO_AT):
    i=nid(); ins.extend(['-ss',f'{a-0.06:.3f}','-t',f'{e-a+0.22:.3f}','-i',VO])
    fl.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.03,afade=t=out:st={e-a+0.12:.3f}:d=0.10,adelay={int((t-0.06)*1000)}|{int((t-0.06)*1000)}[v{i}]"); vlab.append(f'[v{i}]')
fl.append(''.join(vlab)+f"amix=inputs={len(vlab)}:normalize=0,volume=1.9,highpass=f=70,acompressor=threshold=0.12:ratio=2.5:attack=8:release=120,asplit=2[vo][vosc]")
PK={'wh_med.mp3':0.85,'wh_airy.mp3':1.18,'wh_fast.mp3':1.43,'wh_deep.mp3':0.95,'boom_big.mp3':0.75,'boom_clean.mp3':0.08,'boom_low.mp3':0.07,'riser.mp3':3.06,'revswell.mp3':3.95,'twinkle.mp3':0.42,'dust.mp3':2.58}
def hit(n,t,vol,extra='',dur=None): add(n,t-PK.get(n,0),vol,extra=extra,dur=dur)   # align the file's peak to t
# ---- intro plate + act 1 (cold): Epidemic cloth/wind bed, low drone, reverse swells, whooshes, riser cut by the silence ----
add('cloth.mp3',0,0.55,ss=4,dur=f(12.6),extra=f'afade=t=in:d=1.5,afade=t=out:st={f(12.6)-1.2}:d=1.2')
add('mixkit-tactical-drone-ambience-2744.wav',0,0.26,dur=f(12.6),extra=f'lowpass=f=200,afade=t=in:d=2,afade=t=out:st={f(11.6)}:d=1.0')
hit('boom_low.mp3',0.05,0.28)
hit('revswell.mp3',f(0.0)+0.1,0.30,dur=4.1)
hit('revswell.mp3',f(2.4)+0.30,0.42,dur=4.1)
hit('dust.mp3',f(2.7),0.16)
hit('wh_fast.mp3',f(4.6),0.38)
hit('boom_low.mp3',f(6.8),0.20)
hit('riser.mp3',f(12.6),0.45,dur=3.06,extra='afade=t=out:st=3.0:d=0.06')
# ---- the turn ----
hit('boom_big.mp3',f(13.1)+0.02,0.85)
hit('wh_deep.mp3',T_HOME-0.15,0.55)
hit('boom_clean.mp3',T_HOME-0.12,0.40)
hit('wh_med.mp3',f(16.7),0.40)
add('spin.wav',f(19.2)-0.5,0.40); hit('wh_airy.mp3',f(19.2),0.30)
hit('wh_fast.mp3',f(21.4),0.34)
for k in range(10): add(f'pop{k}.wav',f(21.4)+0.3*k,0.28 if k<9 else 0.40)
hit('twinkle.mp3',f(24.15),0.22)
hit('wh_deep.mp3',f(24.6),0.45)
hit('wh_airy.mp3',f(26.3),0.22)
add('mixkit-wood-hard-hit-2182.wav',f(26.95),0.10,extra='aecho=0.8:0.5:40:0.25')
add('mixkit-wood-hard-hit-2182.wav',f(28.30),0.08,extra='aecho=0.8:0.5:40:0.25')
hit('wh_med.mp3',f(29.2),0.38)
for k,t in enumerate((T_100B,T_100B+0.55,T_100B+1.10)): hit('boom_clean.mp3' if k<2 else 'boom_low.mp3',t,0.30+0.12*k); add(f'grid{k}.wav',t-0.01,0.22)
hit('dust.mp3',T_100B+1.15,0.14)
hit('wh_deep.mp3',GRID_END,0.40)
hit('revswell.mp3',f(36.81),0.32,dur=3.95)
hit('boom_big.mp3',f(36.81),0.55)
hit('wh_deep.mp3',f(37.8),0.50)
# ---- act 3 road ----
add('heart.mp3',f(38.0),0.50,dur=6.6,extra='afade=t=in:d=1.0,afade=t=out:st=5.6:d=1.0')
hit('wh_fast.mp3',f(39.52),0.50)
hit('wh_med.mp3',f(42.3),0.45)
hit('boom_low.mp3',f(42.6),0.20)
# ---- act 4 arrival ----
add('pad_warm.wav',f(44.4),0.22,extra='afade=t=in:d=2')
add('pad_warm.wav',f(57.0),0.20,extra='afade=t=in:d=2')
hit('revswell.mp3',f(44.6)+0.2,0.30,dur=4.0); hit('twinkle.mp3',f(44.65),0.16)
hit('wh_airy.mp3',f(47.0),0.18)
hit('wh_fast.mp3',f(50.2),0.32)
hit('revswell.mp3',f(52.8)+0.2,0.30,dur=4.0); hit('dust.mp3',f(52.95),0.14)
hit('wh_med.mp3',f(55.2),0.32)
hit('wh_deep.mp3',f(59.2),0.38); hit('boom_low.mp3',f(59.2),0.22)
hit('revswell.mp3',f(66.6)+0.15,0.34,dur=4.0); hit('twinkle.mp3',f(66.65),0.20)
hit('boom_clean.mp3',f(66.6),0.22)
# ---- hums bed ducked by VO, total silence in the black ----
i=nid(); ins.extend(['-stream_loop','-1','-i',HUM]); b0,b1=BLACK
fl.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{END},volume='if(lt(t,{b0}),0.08,if(lt(t,{b1}),0,if(lt(t,{f(44.6)}),0.22,0.30)))':eval=frame,afade=t=out:st={END-1.8}:d=1.8[humraw]")
fl.append(''.join(lab)+f"amix=inputs={len(lab)}:normalize=0[sfx]")
fl.append("[humraw][vosc]sidechaincompress=threshold=0.04:ratio=6:attack=40:release=420[hum]")
fl.append(f"[sfx][hum][vo]amix=inputs=3:normalize=0,atrim=0:{END},volume='if(between(t,{b0},{b1}),0,1)':eval=frame,alimiter=limit=0.9,loudnorm=I=-14:TP=-1:LRA=11[out]")
subprocess.run(['ffmpeg','-nostdin','-v','error','-y']+ins+['-filter_complex',';'.join(fl),'-map','[out]','-ar','48000',OUT],check=True); print('ok',OUT)
