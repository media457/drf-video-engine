"""One command for the final masters with intro + outro (approved Khalid layout, 2026-12-15).
Usage: python3 build_final.py [ar en no]
Per language: intro (tpl/intro.py, cached) -> 0.55s zoom-blur push into black -> templated film chunks -> 0.4s dissolve
into the outro (tpl/outro.py on the film's last frame, English for every language) ; audio = intro sfx + film mix + outro sfx.
Prereqs: film chunks (tpl/apply.py, VLANG=xx) listed in CHUNKS, mixes (ENDCARD=8 audio/mix.py, VO/VPLACE per lang)."""
import os,sys,subprocess,cv2,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); WK=os.environ.get('KH_WORK','/home/user/khalid'); OUTD=os.environ.get('OUT_DIR','/mnt/project-files/khalid-school/final')
FILM_END=63.3; INTRO=5.0; XF=0.4
CHUNKS={'ar':[f'{WK}/full/m_{t}.mp4' for t in (0,16,32,48)],'en':[f'{WK}/lang/m_en_{t}.mp4' for t in (0,16,32,48)],'no':[f'{WK}/lang/m_no_{t}.mp4' for t in (0,16,32,48)]}
MIX={'ar':f'{WK}/audio/mix_full.wav','en':f'{WK}/audio/mix_full_en.wav','no':f'{WK}/audio/mix_full_no.wav'}
NAME={'ar':'Khalid_AR','en':'Khalid_EN','no':'Khalid_NO'}
def run(c): subprocess.run(c,check=True)
def intro_tail(src,dst,CX=540,CY=1280):
    cap=cv2.VideoCapture(src); fr=[]
    while True:
        ok,f=cap.read()
        if not ok: break
        fr.append(f)
    H,W=fr[0].shape[:2]
    enc=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','12','-pix_fmt','yuv420p',dst],stdin=subprocess.PIPE)
    for i,f in enumerate(fr):
        u=(i/30-4.45)/0.55
        if u>0:
            u=min(u,1); e=u*u*(3-2*u); acc=np.zeros_like(f,np.float32); s0=1+0.45*e**1.6
            for k in range(8):
                s=s0*(1+0.10*e*k/8); acc+=cv2.warpAffine(f,np.float32([[s,0,CX*(1-s)],[0,s,CY*(1-s)]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
            g=acc/8; g=g+(255-g)*0.10*np.sin(np.pi*u); f=np.clip(g*(1-e**1.3),0,255).astype(np.uint8)
        enc.stdin.write(f.tobytes())
    enc.stdin.close(); enc.wait()
def build(L,ver):
    d=f'{WK}/build_{L}'; os.makedirs(d,exist_ok=True)
    iv=f'{d}/intro.mp4'
    if not os.path.exists(iv): subprocess.run(['python3',f'{HERE}/tpl/intro.py',iv],check=True,env=dict(os.environ,INTRO_LANG=L))
    it=f'{d}/intro_tr.mp4'; intro_tail(iv,it)
    ia=f'{WK}/intro/a4.wav'
    if not os.path.exists(ia): run(['python3',f'{HERE}/audio/intro_sfx.py',ia])
    ov=f'{WK}/outro/v1.mp4'; oa=f'{WK}/outro/a.wav'
    if not os.path.exists(ov): run(['python3',f'{HERE}/tpl/outro.py',ov])
    if not os.path.exists(oa): run(['python3',f'{HERE}/audio/outro_sfx.py',oa])
    lst=f'{d}/film.txt'; open(lst,'w').write(''.join(f'file {c}\n' for c in CHUNKS[L]))
    T=INTRO+FILM_END; TOT=T+5.0-XF; off=T-XF
    fc=(f"[0:v]fps=30,settb=1/30,format=yuv420p,setsar=1[i];[1:v]fps=30,settb=1/30,format=yuv420p,setsar=1[f];[2:v]fps=30,settb=1/30,format=yuv420p,setsar=1[o];"
        f"[i][f]concat=n=2:v=1:a=0,fps=30,settb=1/30[if];[if][o]xfade=transition=fade:duration={XF}:offset={off}[v];"
        f"[3:a]aresample=48000,aformat=channel_layouts=stereo,afade=t=out:st=4.5:d=0.5[a0];"
        f"[4:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{FILM_END},afade=t=out:st={FILM_END-0.4}:d=0.4,adelay={int(INTRO*1000)}|{int(INTRO*1000)}[a1];"
        f"[5:a]aresample=48000,aformat=channel_layouts=stereo,adelay={int(off*1000)}|{int(off*1000)}[a2];"
        f"[a0][a1][a2]amix=inputs=3:normalize=0,atrim=0:{TOT}[a]")
    out=f'{OUTD}/{NAME[L]}_{ver}.mp4'
    run(['ffmpeg','-nostdin','-v','error','-y','-i',it,'-f','concat','-safe','0','-i',lst,'-i',ov,'-i',ia,'-i',MIX[L],'-i',oa,'-filter_complex',fc,'-map','[v]','-map','[a]',
         '-c:v','libx264','-preset','slow','-crf','16','-tune','film','-maxrate','20M','-bufsize','40M','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-movflags','+faststart',out])
    print('ok',out)
if __name__=='__main__':
    langs=sys.argv[1:] or ['ar','en','no']; ver=os.environ.get('VER','vX')
    for L in langs: build(L,ver)
