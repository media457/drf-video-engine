import sys,subprocess,os
sys.path.insert(0,'/home/user/zad/tpl')
from build_final import intro_tail
Z='/home/user/zad'; OUT=sys.argv[1]
intro_tail(f'{Z}/intro/intro_full.mp4',f'{Z}/intro/intro_tr_full.mp4',CX=540,CY=1280)
open(f'{Z}/tplfull/l.txt','w').write(''.join(f"file '{Z}/tplfull/m_{t}.mp4'\n" for t in (5,22,39,55)))
XF=0.3; off=71.6-XF; TOT=off+5.0
fc=(f"[0:v]fps=30,settb=1/30,format=yuv420p,setsar=1[i];[1:v]fps=30,settb=1/30,format=yuv420p,setsar=1,fade=t=in:st=0:d=0.25[f];[2:v]fps=30,settb=1/30,format=yuv420p,setsar=1[o];"
    f"[i][f]concat=n=2:v=1:a=0,fps=30,settb=1/30[if];[if][o]xfade=transition=fade:duration={XF}:offset={off}[v];"
    f"[3:a]aresample=48000,aformat=channel_layouts=stereo,afade=t=out:st=4.5:d=0.5[a0];"
    f"[4:a]aresample=48000,aformat=channel_layouts=stereo,volume='if(lt(t,5),0.35,if(gt(t,71.6),0.55,1))':eval=frame[a1];"
    f"[5:a]aresample=48000,aformat=channel_layouts=stereo,adelay={int(off*1000)}|{int(off*1000)}[a2];"
    f"[6:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.55[a3];[a0][a1][a2][a3]amix=inputs=4:normalize=0,atrim=0:{TOT},afade=t=out:st={TOT-0.6}:d=0.6[a]")
subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',f'{Z}/intro/intro_tr_full.mp4','-f','concat','-safe','0','-i',f'{Z}/tplfull/l.txt','-i',f'{Z}/outro/outro_full.mp4',
  '-i',f'{Z}/intro/a.wav','-i',f'{Z}/mix3_lite.wav','-i',f'{Z}/outro/a.wav','-i',f'{Z}/audio_ticks.wav','-filter_complex',fc,'-map','[v]','-map','[a]',
  '-c:v','libx264','-preset','slow','-crf','16','-tune','film','-maxrate','20M','-bufsize','40M','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-movflags','+faststart',OUT],check=True)
print('ok',OUT)
