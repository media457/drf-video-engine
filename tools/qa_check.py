"""Automatic QA report for a rendered master.  usage: python3 tools/qa_check.py video.mp4 [--speaker 53.0 60.9] [--silence 11.03 12.10]"""
import subprocess, sys, json, re, argparse
ap=argparse.ArgumentParser(); ap.add_argument('video'); ap.add_argument('--speaker',nargs=2,type=float); ap.add_argument('--silence',nargs=2,type=float)
ap.add_argument('--duration',type=float); a=ap.parse_args()
def run(cmd): return subprocess.run(cmd,capture_output=True,text=True)
res=[]; ok=True
def rep(name,good,detail):
    global ok; ok&=good; res.append(f"{'PASS' if good else 'FAIL'}  {name}: {detail}")
pr=json.loads(run(['ffprobe','-v','error','-show_entries','stream=codec_type,width,height,r_frame_rate:format=duration','-of','json',a.video]).stdout)
v=[s for s in pr['streams'] if s['codec_type']=='video'][0]; dur=float(pr['format']['duration'])
rep('resolution',(v['width'],v['height'])==(720,1280),f"{v['width']}x{v['height']}")
rep('fps',v['r_frame_rate']=='30/1',v['r_frame_rate'])
rep('audio stream',any(s['codec_type']=='audio' for s in pr['streams']),'present')
if a.duration: rep('duration',abs(dur-a.duration)<0.1,f"{dur:.2f}s (target {a.duration})")
e=run(['ffmpeg','-nostdin','-i',a.video,'-af','ebur128=peak=true','-f','null','-']).stderr
I=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',e)[-1]); P=float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',e)[-1])
rep('loudness',abs(I+14)<=1,f"{I} LUFS (target -14)"); rep('true peak',P<=-0.5,f"{P} dBFS")
bd=run(['ffmpeg','-nostdin','-i',a.video,'-vf','blackdetect=d=0.2:pix_th=0.06','-an','-f','null','-']).stderr
blacks=[(float(s),float(t)) for s,t in re.findall(r'black_start:([\d.]+) black_end:([\d.]+)',bd)]
unexpected=[b for b in blacks if not (a.silence and abs(b[0]-a.silence[0])<0.2) and b[0]>0.5 and b[1]<dur-1.0]
rep('unexpected black frames',not unexpected,str(unexpected or 'none'))
sd=run(['ffmpeg','-nostdin','-i',a.video,'-af','silencedetect=n=-45dB:d=0.6','-f','null','-']).stderr
sil=[(float(s),float(t)) for s,t in re.findall(r'silence_start: ([\d.]+)[\s\S]*?silence_end: ([\d.]+)',sd)]
if a.silence:
    hit=any(s<=a.silence[0]+0.15 and t>=a.silence[1]-0.15 for s,t in sil); rep('planned silence',hit,f"{a.silence}")
long=[x for x in sil if x[1]-x[0]>1.2 and not (a.silence and abs(x[0]-a.silence[0])<0.3)]
rep('unplanned silence >1.2s',not long,str(long or 'none'))
if a.speaker:
    s0,s1=a.speaker; e2=run(['ffmpeg','-nostdin','-ss',str(s0),'-t',str(s1-s0),'-i',a.video,'-af','ebur128','-f','null','-']).stderr
    Is=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',e2)[-1]); rep('speaker level',abs(Is-I)<=3,f"{Is} LUFS vs master {I}")
print('\n'.join(res)); print('RESULT:', 'ALL PASS' if ok else 'CHECK FAILURES'); sys.exit(0 if ok else 1)
