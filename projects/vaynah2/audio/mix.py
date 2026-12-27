# Vaynah video 2 mix: EN VO (Alistair) + Tasneem's speech + kids' live thanks + clip ambience + hums + Epidemic SFX
import subprocess,sys,glob,os,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/../eng')
from timeline import S,VO_AT,LIVE,TAS_AT,TAS_A,TAS_B,END,M
from prep import FILES
WORK=os.environ.get('VAY_WORK','/home/user/vay3')
TAIL=float(os.environ.get('TAIL','7.0'))       # end card length
TOT=END+TAIL
VO=WORK+'/vo2/vo%d.mp3'; HUMS='/mnt/project-files/winter-warm-2/audio/hums.mp3'
OUT=os.environ.get('OUT',WORK+'/out/mix.wav')
ins=[];fl=[];labels=[]
def add(path,at,vol,ss=None,dur=None,extra=''):
    i=len(labels); a=[]
    if ss is not None: a+=['-ss',f'{ss:.3f}']
    if dur is not None: a+=['-t',f'{dur:.3f}']
    ins.extend(a+['-i',path])
    ms=max(int(at*1000),0)
    fl.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo{','+extra if extra else ''},volume={vol},adelay={ms}|{ms}[s{i}]"); labels.append(f'[s{i}]')
def vdur(p): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p],capture_output=True,text=True).stdout)
# ---- speech: VO, Tasneem, kids ----
speech=[]
for k,at in VO_AT.items():
    d=vdur(VO%k); add(VO%k,at,1.0,extra='afade=t=in:d=0.01'); speech.append((at,at+d))
# Tasneem: one continuous take of her speech (the cutaways run under her voice, cut lengths match the source gaps)
td=TAS_B-TAS_A
add(FILES['TAS'],TAS_AT,1.25,ss=TAS_A,dur=td,extra='highpass=f=80,afftdn=nf=-28,equalizer=f=3000:t=q:w=1.2:g=2.5,acompressor=threshold=0.12:ratio=2.5:attack=8:release=120,afade=t=in:d=0.12,afade=t=out:st=%.2f:d=0.4'%(td-0.4))
speech.append((TAS_AT,TAS_AT+td))
for clip,a,b,at,g in LIVE:
    if clip=='REVEAL':      # approved hook keeps its own designed sound
        add(FILES[clip],at,1.0,ss=a,dur=b-a,extra='afade=t=out:st=%.2f:d=0.3'%(b-a-0.3)); continue
    add(FILES[clip],at,1.7*10**(g/20),ss=a,dur=b-a,extra='highpass=f=90,afftdn=nf=-30,equalizer=f=3200:t=q:w=1.2:g=4,equalizer=f=250:t=q:w=1:g=-2,acompressor=threshold=0.1:ratio=3:attack=5:release=80,afade=t=in:d=0.03,afade=t=out:st=%.2f:d=0.08'%(b-a-0.08))
    speech.append((at,at+b-a))
# ---- natural ambience of the real-time shots, low and under everything ----
for d in S:
    if d['clip'] in ('TAS','ENDCARD','KITS') or d.get('raw') or d.get('mute') or 'live' in d: continue
    add(FILES[d['clip']],d['start'],0.24,ss=d['a'],dur=d['dur'],extra='highpass=f=90,lowpass=f=9000,afftdn=nf=-30,afade=t=in:d=0.15,afade=t=out:st=%.2f:d=0.2'%max(d['dur']-0.2,0))
# ---- hums: from the camp to the end card, ducked under speech, out under Tasneem ----
duck='+'.join(f'between(t,{a-0.15:.2f},{b+0.25:.2f})' for a,b in speech)
add(HUMS,0,0.18,extra=f"aloop=loop=6:size=2e9,atrim=0:{TOT},volume='if({duck},0.40,1)':eval=frame,afade=t=in:st={M['camp']-1}:d=2.0,afade=t=out:st={TOT-3.0}:d=3.0")
# ---- SFX v2 (fdel 15:47: the old ones were bad): new Epidemic Sound set in /home/user/vay3/es, every cue on its picture
# event, variants rotate, nothing repeats back to back, all kept under the voices.
ES='/home/user/vay3/es/'
SFXG=float(os.environ.get('SFXG','0.8'))
def sx(p,at,vol,**k): add(ES+p,at,vol*SFXG,**k)
def ev(p,on,pk,end,t,vol,fade=0.2):   # one event of a variations file, its peak on t
    add(ES+p,t-(pk-on),vol*SFXG,ss=on,dur=end-on,extra='afade=t=in:d=0.02,afade=t=out:st=%.2f:d=%.2f'%(max(end-on-fade,0.01),fade))
from itertools import cycle
WHIP=cycle([('dbl1.mp3',0.05,0.25,0.85),('dbl3.mp3',2.9,3.15,3.95),('dbl1.mp3',2.55,3.15,3.35),('dbl3.mp3',0.25,0.95,1.1),
            ('dbl1.mp3',4.55,4.8,5.45),('dbl3.mp3',5.55,5.75,6.2)])
AIR=cycle([('airy.mp3',0.45,1.3,2.4),('airy.mp3',4.35,4.85,5.7)])
BOOMR=cycle([1.0,0.9,1.08,0.84,1.15])
def boom(t,vol=0.30):
    r=next(BOOMR); add(ES+'boom.mp3',t-0.04,vol*SFXG,dur=3.4,extra='asetrate=%d,aresample=48000,afade=t=out:st=2.2:d=1.2'%int(48000*r))
# beds: cold wind over the hook, warehouse room tone, tent wind low under the camp
sx('wind.mp3',0,0.34,ss=40,dur=M['warehouse']+1.0,extra='afade=t=in:d=1.2,afade=t=out:st=%.2f:d=1.5'%(M['warehouse']-0.5))
sx('tent.mp3',0,0.18,ss=20,dur=M['warehouse']+1.0,extra='afade=t=in:d=1.5,afade=t=out:st=%.2f:d=1.5'%(M['warehouse']-0.5))
wd=M['reveal']-M['warehouse']
sx('wh.mp3',M['warehouse'],0.14,ss=10,dur=wd,extra='highpass=f=120,afade=t=in:d=1.0,afade=t=out:st=%.2f:d=1.5'%(wd-1.5))
cd=M['tasneem']-M['camp']
sx('tent.mp3',M['camp'],0.10,ss=80,dur=cd,extra='afade=t=in:d=1,afade=t=out:st=%.2f:d=1'%(cd-1))
for d in S:
    tin=d.get('tin',{}); t=d['start']; ty=tin.get('type'); L=d.get('label','')
    if d['clip']=='ENDCARD':
        add(os.environ.get('OUTRO','/home/user/vaynah/es/outro_es.wav'),t,0.95); continue
    if L.startswith('THANKS'):
        if ty and S.index(d)%3==0: ev(*next(AIR),t,0.08)
        continue
    if ty=='whip': ev(*next(WHIP),t,0.26)
    elif ty in ('blur','dissolve'): ev(*next(AIR),t,0.20)
    elif ty=='leak': ev('tonal.mp3',0.8,1.65,2.8,t,0.26)
    elif ty=='zoom': ev('flyby.mp3',0.0,0.2,0.5,t,0.22); boom(t,0.22)
    # foley on the picture
    c=d['clip']; k=S.index(d)
    if c in ('IMG_1297','IMG_1310','IMG_1293'): sx('bag.mp3',t,0.24,ss=1.0+k%5,dur=d['dur'],extra='afade=t=in:d=0.2,afade=t=out:st=%.2f:d=0.3'%(d['dur']-0.3))
    if c=='IMG_1290': ev('box.mp3',0.9,1.0,1.4,t+d['dur']-0.35,0.40,fade=0.1)
    if c in ('IMG_1312','IMG_1313','IMG_1311'): ev('cloth.mp3',0.0,0.1,0.4,t+0.8,0.32,fade=0.1); ev('cloth.mp3',0.45,0.55,0.95,t+1.7,0.26,fade=0.1)
    if L.startswith('kit built'): [ev('cloth.mp3',(0.0,0.45)[j%2],(0.1,0.55)[j%2],(0.4,0.95)[j%2],t+0.25+0.6*j,0.30-0.04*j,fade=0.1) for j in range(3)]
    if c in ('IMG_1373','IMG_1359','IMG_1394'): sx('bag.mp3',t,0.22,ss=6.0+k%4,dur=d['dur'],extra='afade=t=in:d=0.2,afade=t=out:st=%.2f:d=0.3'%(d['dur']-0.3))
    if L=='jacket zipped': ev('zip.mp3',0.4,0.55,0.8,t+1.6,0.45,fade=0.1)
    if 'ties boy shoes' in L or L=='second shoe': sx('lace.mp3',t+0.3,0.30,ss=0.5,dur=min(3.2,d['dur']-0.4),extra='afade=t=out:st=2.6:d=0.6')
    if L in ('girl shoes','boy shoes (after the logo)','wheelchair girl shoes'): ev('cloth.mp3',0.0,0.1,0.4,t+1.0,0.25,fade=0.1)
    if ty=='subj': ev('tonal.mp3',0.8,1.65,2.8,t,0.30); ev('flyby.mp3',0.0,0.2,0.5,t-0.02,0.30)
# chapter weight
for k in ('warehouse','flatlay','reveal','tasneem','dress','group'): boom(M[k],{'reveal':0.20,'tasneem':0.34,'flatlay':0.18}.get(k,0.26))
# warm swell that blooms as the kits appear, and into the group shot
sx('pad.mp3',M['reveal']+2.4-2.7,0.32,extra='afade=t=in:d=1.0,afade=t=out:st=3.5:d=1.0')
sx('pad.mp3',M['group']-2.6,0.28,extra='asetrate=%d,aresample=48000,afade=t=in:d=1.2,afade=t=out:st=3.6:d=1.2'%int(48000*0.94))
# Tasneem's big words: a soft air as each word rises
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/../eng')
import tasfx
for w0,w1,w in tasfx.WORDS:
    ev('flyby.mp3',0.0,0.2,0.5,TAS_AT+(w0-TAS_A)+0.25,0.07)
n=len(labels)
fc=';'.join(fl)+';'+''.join(labels)+f'amix=inputs={n}:normalize=0:dropout_transition=0,atrim=0:{TOT},alimiter=limit=0.95[m]'
os.makedirs(os.path.dirname(OUT),exist_ok=True)
tmp=OUT+'.pre.wav'
subprocess.run(['ffmpeg','-nostdin','-v','error','-y']+ins+['-filter_complex',fc,'-map','[m]','-ar','48000','-c:a','pcm_s24le',tmp],check=True)
# two-pass loudness to -14 LUFS / -1 dBTP
r=subprocess.run(['ffmpeg','-nostdin','-i',tmp,'-af','loudnorm=I=-14:TP=-1:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr
j=json.loads(r[r.rfind('{'):r.rfind('}')+1])
subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',tmp,'-af',f"loudnorm=I=-14:TP=-1:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true",'-ar','48000','-c:a','pcm_s24le',OUT],check=True)
os.remove(tmp); print(OUT,n,'layers')
