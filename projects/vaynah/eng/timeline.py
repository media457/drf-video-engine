# Vaynah Norway v2 timeline: both footage folders (فاينا نورواي + new Samsung set N01..N34) + 9 kids' thanks (T1..T9).
# Shots are laid end to end with a cursor; M holds named marks used by the VO placement and the SFX cues.
import os
VLANG=os.environ.get('VLANG','no')
IVC='INTERVIEW_EN' if VLANG=='en' else 'INTERVIEW'
LIVE=[]; S=[]; M={}
_c=[0.0]
def add(dur,**d):
    d['start']=round(_c[0],3); d['dur']=round(dur,3); S.append(d); _c[0]+=dur
    if 'live' in d: LIVE.append((d['clip'],d['a'],d['b'],d['start'],d['live']))
    return d['start']
def mark(name): M[name]=round(_c[0],3)
def thanks(k,tin=None,look='warm'):     # one child, one clean «شكرًا ڤاينا», real time, own voice
    import subprocess
    from prep import FILES
    dd=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',FILES[k]],capture_output=True,text=True).stdout)
    b=round(dd-0.04,3)
    d=dict(clip=k,a=0.0,b=b,look=look,z=[(0,1.06),(1,1.14)],live=0,label='THANKS '+k)
    if tin: d['tin']=tin
    return add(b,**d)
W=dict(type='whip',dur=0.36); WL=dict(type='whip',dur=0.36,dir=-1)
Z=dict(type='zoom',dur=0.5); B=dict(type='blur',dur=0.6); D=dict(type='dissolve',dur=0.5)
Zs=dict(type='zoom',dur=0.4)

# ---------- 1. THE SEA, THE WIND (cold open) ----------
mark('open')
add(5.6, clip='IMG_9838',a=0.0,b=5.6,look='cold',z=[(0,1.12),(1,1.04)],fade_in=1.0,label='alley open')
mark('run')
add(3.9, clip='IMG_9838',a=15.4,b=19.3,look='cold',z=[(0,1.06),(1,1.16)],fade_out=0.35,label='girl runs to lens')
# ---------- 2. THE COLD ----------
mark('cold')
add(2.6, clip='IMG_0260',a=0.0,b=1.65,look='cold',z=[(0,1.10),(1,1.22)],fy=[(0,0.5),(1,0.56)],fade_in=0.4,label='before boy')
add(3.2, clip='N17',a=0.0,b=3.2,look='cold',z=[(0,1.02),(1,1.28)],fy=[(0,0.55),(1,0.36)],label='barefoot toddler, push to face')
add(2.4, clip='IMG_9976',a=1.1,b=2.45,look='cold',z=[(0,1.06),(1,1.30)],fy=[(0,0.45),(1,0.66)],tin=B,label='barefoot girl tilt to feet')
add(2.6, clip='IMG_0275',a=0.0,b=2.8,look='cold',z=[(0,1.35),(1,1.42)],fy=[(0,0.74),(1,0.72)],fx=[(0,0.45),(1,0.48)],label='sandals close')
add(2.6, clip='IMG_9997',a=36.0,b=38.8,look='cold',z=[(0,1.30),(1,1.36)],fy=[(0,0.74),(1,0.74)],label='barefoot boy feet')
add(3.6, clip='IMG_0081',a=0.0,b=2.2,look='cold',z=[(0,1.10),(1,1.20)],label='small boy waits (slow)')
add(3.8, clip='IMG_0254',a=0.5,b=4.3,look='cold',z=[(0,1.06),(1,1.14)],tin=D,fade_out=0.3,label='volunteer opens kit for boy')
# ---------- 3a. ARRIVAL ----------
mark('arrival')
add(4.4, clip='IMG_9330',a=1.4,b=8.2,look='mid',ramp=[(0,0),(0.45,0.66),(1,1)],z=[(0,1.04),(1,1.10)],fade_in=0.3,label='out the door, truck stops (ramp)')
add(2.6, clip='IMG_9316',a=1.0,b=3.6,look='mid',z=[(0,1.06),(1,1.12)],tin=W,label='unloading')
add(2.2, clip='IMG_9318',a=0.8,b=3.0,look='mid',z=[(0,1.06),(1,1.10)],label='yellow sack')
add(2.2, clip='IMG_9349',a=0.1,b=2.3,look='mid',z=[(0,1.04),(1,1.10)],label='sack on shoulder')
add(1.8, clip='IMG_9364',a=1.1,b=2.9,look='mid',z=[(0,1.06),(1,1.10)],label='carton down')
add(3.2, clip='IMG_9347',a=0.6,b=3.8,look='mid',z=[(0,1.06),(1,1.12)],yaw=[(0,-2),(1,2)],label='sorting')
# ---------- 3b. PIECE BY PIECE ----------
mark('pieces')
add(3.8, clip='IMG_9411',a=0.1,b=3.9,look='mid',z=[(0,1.04),(1,1.12)],yaw=[(0,4),(1,-2)],tin=Z,label='banner -> rows')
mark('hangers')
add(0.6, clip='IMG_9426',a=0.6,b=1.2,look='mid',z=[(0,1.08),(1,1.14)],tin=W,label='olive')
add(0.6, clip='IMG_9427',a=0.6,b=1.2,look='mid',z=[(0,1.08),(1,1.14)],tin=WL,label='blue')
add(0.6, clip='IMG_9428',a=0.8,b=1.4,look='mid',z=[(0,1.08),(1,1.14)],tin=W,label='black')
add(0.6, clip='IMG_9429',a=0.6,b=1.2,look='mid',z=[(0,1.08),(1,1.14)],tin=WL,label='grey pink')
add(0.6, clip='IMG_9431',a=0.5,b=1.1,look='mid',z=[(0,1.08),(1,1.14)],tin=W,label='mint')
add(0.8, clip='IMG_9432',a=0.6,b=1.4,look='mid',z=[(0,1.08),(1,1.14)],tin=WL,label='beige')
mark('stopmo')
add(3.0, clip='IMG_9512',a=0.1,b=3.1,look='mid',z=[(0,1.04),(1,1.22)],roll=[(0,-2),(1,1.5)],label='finished kit push')
add(2.2, clip='IMG_9372',a=0.4,b=2.6,look='mid',z=[(0,1.06),(1,1.14)],yaw=[(0,-3),(1,2)],tin=B,label='shoe macro')
add(5.2, clip='IMG_9412',a=0.0,b=15.5,tl=2.98,stab=True,look='mid',z=[(0,1.08),(1,1.12)],label='HYPERLAPSE clothesline')
add(3.0, clip='IMG_9444',a=0.5,b=6.5,tl=2.0,stab=True,look='mid',z=[(0,1.06),(1,1.12)],tin=B,label='low dolly rows')
# ---------- 3c. LAYING OUT ----------
mark('laying')
add(3.0, clip='IMG_9453',a=2.0,b=5.4,look='mid',z=[(0,1.04),(1,1.12)],label='worker lays blue kits')
add(3.6, clip='IMG_9488',a=1.6,b=5.2,look='mid',z=[(0,1.04),(1,1.12)],label='4 workers bend (ramp)')
add(3.0, clip='IMG_9463',a=0.4,b=4.4,look='mid',z=[(0,1.06),(1,1.12)],tin=W,label='laying pink kits')
add(3.2, clip='IMG_9456',a=0.2,b=6.5,tl=1.97,stab=True,look='mid',z=[(0,1.06),(1,1.12)],label='TL walk across rows')
add(4.0, clip='IMG_9475',a=0.8,b=9.8,tl=2.25,stab=True,look='mid',z=[(0,1.04),(1,1.10)],label='TL around banner')
add(3.0, clip='IMG_9495',a=0.5,b=10.6,tl=3.37,stab=True,look=('mid','warm'),z=[(0,1.04),(1,1.10)],label='HYPERLAPSE floor + banner')
mark('reveal')
add(5.0, clip='IMG_9559',a=0.4,b=4.3,look=('mid','warm'),z=[(0,1.06),(1,1.16)],tin=Z,label='banner reveal floor (slow)')
add(3.0, clip='IMG_9562',a=0.0,b=6.6,tl=2.2,stab=True,look='warm',z=[(0,1.04),(1,1.10)],label='low wide rows')
mark('thx1')
thanks('T2',tin=B); thanks('T5',tin=W)
# ---------- 4. INTERVIEW (audio runs continuously from INTERVIEW_AT) ----------
mark('interview'); INTERVIEW_AT=M['interview']
add(10.6, clip=IVC,a=0.0,b=10.6,look='mid',z=[(0,1.0),(1,1.06)],tin=B,label='interview A')
add(4.0,  clip='N05',a=0.6,b=4.6,look='mid',z=[(0,1.04),(1,1.12)],label='cutaway: she dresses the boy')
add(7.0,  clip=IVC,a=14.6,b=21.6,look='mid',z=[(0,1.06),(1,1.10)],label='interview B')
add(3.3,  clip='N09',a=0.0,b=3.3,look='mid',z=[(0,1.04),(1,1.12)],label='cutaway: she zips the girl')
add(13.5 if VLANG=='en' else 9.667,clip=IVC,a=24.9,b=38.4 if VLANG=='en' else 34.567,look='mid',z=[(0,1.06),(1,1.12)],label='interview C')
thanks('T6',tin=B)
# ---------- 5. TENT TO TENT (no VO: steps, wind, hums) ----------
mark('delivery')
add(3.0, clip='N22',a=0.0,b=7.5,tl=2.5,stab=True,look='mid',z=[(0,1.04),(1,1.12)],tin=Z,label='TL team walks between tents')
add(2.6, clip='N20',a=4.4,b=7.4,look='mid',z=[(0,1.06),(1,1.12)],yaw=[(0,2),(1,-1)],tin=W,label='bags carried through the camp')
add(2.8, clip='N23',a=2.4,b=5.4,look='mid',ramp=[(0,0),(0.35,0.55),(1,1)],z=[(0,1.04),(1,1.12)],tin=WL,label='bag handed into the tent (ramp)')
add(2.8, clip='N21',a=6.0,b=9.4,look='mid',z=[(0,1.04),(1,1.18)],label='walks into the tent')
# ---------- 6. THE MEETING (warm) ----------
mark('meeting')
add(2.8, clip='N33',a=0.6,b=3.4,look='warm',z=[(0,1.04),(1,1.12)],tin=Z,label='boy receives his bag')
add(3.6, clip='N34',a=0.6,b=4.6,look='warm',z=[(0,1.04),(1,1.12)],label='girl hugs her bag')
add(2.4, clip='IMG_0066',a=0.0,b=2.4,look='warm',z=[(0,1.04),(1,1.10)],tin=W,label='receives + hugs')
add(3.2, clip='IMG_0078',a=0.2,b=2.8,look='warm',ramp=[(0,0),(0.5,0.38),(1,1)],z=[(0,1.04),(1,1.12)],label='LAUGH (ramp)')
add(4.0, clip='N06',a=4.6,b=7.0,look='warm',z=[(0,1.04),(1,1.12)],tin=B,label='SLOW-MO 240: girl waves')
thanks('T4',tin=W)
mark('vo6')
add(3.4, clip='N11',a=31.9,b=35.3,look='warm',z=[(0,1.04),(1,1.14)],tin=B,label='shoes tied -> stands up proud (ramp)')
add(2.8, clip='N07',a=23.6,b=26.4,look='warm',z=[(0,1.04),(1,1.12)],tin=W,label='red vest girl ready, waves')
add(3.6, clip='IMG_0280',a=6.0,b=10.0,look='warm',z=[(0,1.04),(1,1.14)],label='hood girl smiles')
add(3.1, clip='IMG_9936',a=30.0,b=33.1,look='warm',z=[(0,1.04),(1,1.16)],label='ICON big smile')
thanks('T8',tin=B)
# ---------- 7. BEFORE / AFTER ----------
mark('beforeafter')
mark('after1')
add(3.2, clip='IMG_0267',a=6.4,b=10.0,look='warm',z=[(0,1.14),(1,1.20)],tin=Zs,label='AFTER boy')
mark('after2')
add(4.2, clip='IMG_9989',a=0.6,b=4.8,mute=True,look='warm',z=[(0,1.10),(1,1.18)],tin=Zs,label='AFTER girl thumbs')
add(3.0, clip='N04',a=0.8,b=5.2,look='warm',z=[(0,1.04),(1,1.12)],tin=W,label='thumbs up, new hoodie')
add(2.0, clip='IMG_0259',a=7.4,b=9.4,look='warm',z=[(0,1.04),(1,1.08)],tin=WL,label='turns around')
add(2.6, clip='IMG_0278',a=13.1,b=15.7,look='warm',z=[(0,1.04),(1,1.08)],tin=W,label='turns + proud')
add(2.6, clip='N01',a=0.3,b=3.3,look='warm',z=[(0,1.04),(1,1.12)],tin=WL,label='butterfly girl, white coat')
thanks('T9',tin=B)
# ---------- 8. THANK YOU VAYNAH + CLOSE ----------
mark('thanksmontage')
thanks('T1',tin=W); thanks('T3',tin=WL); thanks('T7',tin=W)
mark('close')
mark('vo8')
add(9.75, clip='N31',a=1.6,b=8.82,hold=2.5,look='warm',z=[(0,1.02),(0.8,1.12),(1,1.16)],label='CLOSE: small girl runs to lens, waves, says thanks; freeze')
LIVE.append(('N31',7.55,8.82,S[-1]['start']+(7.55-1.6),0))
add(7.0, clip='ENDCARD',a=0.0,b=7.0,raw=True,look='warm',z=[(0,1.0),(1,1.0)],tin=dict(type='dissolve',dur=0.8),label='END CARD: textless seal')
# calm pass (v3, client): no whips, no yaw/roll/pitch wobble; soft dissolves; zoom-through only where a chapter opens;
# thanks shots always open on a clean cut so the child's word is never under a transition
CHAPTER_STARTS={M[k] for k in ('arrival','pieces','delivery','meeting','beforeafter')}
LEAK_AT={M[k] for k in ('pieces','interview','delivery','beforeafter','close')}   # warm light-leak on chapter turns
JOY=set()
for d in S:
    for k in ('yaw','roll','pitch'): d.pop(k,None)
    if d['look']=='warm' and not d['label'].startswith('THANKS'): d['bloom']=[(0,0.10),(1,0.10)]
    if d['start'] in LEAK_AT and not d['label'].startswith('THANKS'): d['tin']=dict(type='leak',dur=0.9); continue
    t=d.get('tin')
    if not t: continue
    if d['label'].startswith('THANKS'): d.pop('tin'); continue
    if t['type']=='zoom' and d['start'] not in CHAPTER_STARTS: d['tin']=dict(type='dissolve',dur=0.4)
    elif t['type']=='whip': d.pop('tin')
    elif t['type']=='blur': d['tin']=dict(type='dissolve',dur=0.4)
END=round(_c[0],3)
# VO line -> video time
VO_AT={1:M['open']+3.2, 2:M['cold']+0.6, 3:M['arrival']+7.2, 4:M['stopmo']+0.2, 5:M['laying']+1.0,
       6:M['vo6']+0.3, 7:M['beforeafter']+0.2, 8:M['vo8']+0.1}
if VLANG=='en':   # English lines run longer: open earlier so none overlaps the next line or a kid's voice
    VO_AT[1]=M['open']+2.6; VO_AT[2]=M['cold']+0.9; VO_AT[6]=M['vo6']
