# Zad lite v2 mix: designed SFX layers (sfx2/) + selected library hits (treated), VO per phrase, hums + warm pad ducked by VO
import subprocess,glob,sys,os
sys.path.insert(0,'/home/user/zad/eng'); os.environ.setdefault('PREVIEW','1')
from timeline import VO_RAW,VO_END,VO_AT,END,BLACK,T_HOME,T_100B,OFF,GRID_END
R='/mnt/user-data/uploads/Downloads/بركس-20261209T110546Z-1-001/'; D='/home/user/zad/sfx2/'
def F(n): return D+n if os.path.exists(D+n) else glob.glob(R+'**/'+n,recursive=True)[0]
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
# ---- intro plate + act 1 (cold): wind bed, flutter, low drone, reveal swell, whip, riser into silence ----
add('wind_bed.wav',0,0.55,dur=f(12.6),extra=f'afade=t=in:d=1.2,afade=t=out:st={f(12.6)-1.2}:d=1.2')
add('mixkit-tactical-drone-ambience-2744.wav',0,0.30,dur=f(12.6),extra=f'lowpass=f=200,afade=t=in:d=2,afade=t=out:st={f(11.6)}:d=1.0')
add('boom_soft.wav',0.0,0.30)                                       # intro plate opens
endat('revswell.wav',f(0.0)+0.1,0.30)                               # dissolve into the tent flap
endat('revswell.wav',f(2.4)+0.35,0.45)                              # grandma light reveal
add('shimmer_lo.wav',f(2.45),0.18)
add('whoosh3.wav',f(4.6)-0.42,0.35)                                 # whip to the girl
add('boom_soft.wav',f(6.8),0.22)
endat('riser3.wav',f(12.6),0.42,extra='afade=t=out:st=2.95:d=0.05')   # riser cut by the silence
# ---- 13.1 the turn ----
add('boom_big.wav',f(13.1),0.85)
add('mixkit-drum-deep-impact-563.wav',f(13.1),0.35,dur=2.0,extra='lowpass=f=4000,aecho=0.8:0.6:60|120:0.3|0.2,afade=t=out:st=1.4:d=0.6')
add('zoomthru.wav',T_HOME-1.0,0.55)                                # zoom-out snap
add('boom_mid.wav',T_HOME-0.12,0.40)
add('whoosh0.wav',f(16.7)-0.42,0.38)
add('spin.wav',f(19.2)-0.5,0.50)
add('whoosh1.wav',f(21.4)-0.5,0.32)
for k in range(10): add(f'pop{k}.wav',f(21.4)+0.3*k,0.30 if k<9 else 0.42)
add('shimmer_hi.wav',f(24.1),0.16)
add('zoomthru.wav',f(24.6)-0.95,0.40)
add('whoosh2.wav',f(26.3)-0.6,0.22)
add('mixkit-wood-hard-hit-2182.wav',f(26.95),0.12,extra='aecho=0.8:0.5:40:0.25')
add('mixkit-wood-hard-hit-2182.wav',f(28.30),0.10,extra='aecho=0.8:0.5:40:0.25')
add('whoosh3.wav',f(29.2)-0.42,0.35)
add('riser1.wav',T_100B-1.0,0.25,extra='afade=t=out:st=0.95:d=0.05')
for k,t in enumerate((T_100B,T_100B+0.55,T_100B+1.10)): add(f'grid{k}.wav',t-0.01,0.45+0.1*k)
add('boom_mid.wav',T_100B+1.10,0.40)
add('shimmer_hi.wav',T_100B+1.15,0.14)
add('zoomthru.wav',GRID_END-0.95,0.38)
endat('riser1.wav',f(36.81),0.35,extra='afade=t=out:st=0.95:d=0.05')   # sealed with trust
add('boom_big.wav',f(36.81),0.55)
add('mixkit-cool-impact-movie-trailer-2909.wav',f(36.81),0.22,dur=1.4,extra='lowpass=f=6000,afade=t=out:st=0.9:d=0.5')
add('zoomthru.wav',f(37.8)-0.95,0.50)
# ---- act 3 road: heartbeat, body wipes ----
add('heartbeat.wav',f(38.0),0.55,dur=6.6,extra='afade=t=in:d=1.0,afade=t=out:st=5.6:d=1.0')
add('whoosh1.wav',f(39.52)-0.5,0.50)
add('whoosh0.wav',f(42.3)-0.42,0.45)
add('boom_soft.wav',f(42.6),0.22)
# ---- act 4 arrival: warm pad, light swells, whips ----
add('pad_warm.wav',f(44.4),0.26,extra='afade=t=in:d=2')
add('pad_warm.wav',f(57.0),0.24,extra=f'afade=t=in:d=2')
endat('revswell.wav',f(44.6)+0.25,0.32); add('shimmer_lo.wav',f(44.6),0.14)
add('whoosh2.wav',f(47.0)-0.6,0.18)
add('whoosh3.wav',f(50.2)-0.42,0.32)
endat('revswell.wav',f(52.8)+0.25,0.32); add('shimmer_hi.wav',f(52.85),0.14)
add('whoosh0.wav',f(55.2)-0.42,0.32)
add('zoomthru.wav',f(59.2)-0.95,0.36)
add('boom_soft.wav',f(59.2),0.25)
endat('revswell.wav',f(66.6)+0.2,0.35); add('shimmer_lo.wav',f(66.6),0.18)
add('boom_soft.wav',f(66.6),0.25)
# ---- hums bed ducked by VO, total silence in the black ----
i=nid(); ins.extend(['-stream_loop','-1','-i',HUM]); b0,b1=BLACK
fl.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{END},volume='if(lt(t,{b0}),0.08,if(lt(t,{b1}),0,if(lt(t,{f(44.6)}),0.22,0.30)))':eval=frame,afade=t=out:st={END-1.8}:d=1.8[humraw]")
fl.append(''.join(lab)+f"amix=inputs={len(lab)}:normalize=0[sfx]")
fl.append("[humraw][vosc]sidechaincompress=threshold=0.04:ratio=6:attack=40:release=420[hum]")
fl.append(f"[sfx][hum][vo]amix=inputs=3:normalize=0,atrim=0:{END},volume='if(between(t,{b0},{b1}),0,1)':eval=frame,alimiter=limit=0.9,loudnorm=I=-14:TP=-1:LRA=11[out]")
subprocess.run(['ffmpeg','-nostdin','-v','error','-y']+ins+['-filter_complex',';'.join(fl),'-map','[out]','-ar','48000',OUT],check=True); print('ok',OUT)
