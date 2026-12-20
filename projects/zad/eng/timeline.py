# Zad Al-Bait (Home Provisions) lite v2: 5 s slow-mo intro plate + film + 5 s outro plate. NO text (template comes later).
# v2 (fdel 18:41): lip-safe receiving shots only (mediapipe mouth analysis), faces grid instead of banner, no stroke cut-out,
# single shot instead of split x3, stronger 3D/parallax/ramps/transitions.
import math,numpy as np,cv2
S=[]
OFF=5.0
def add(start,end,film=True,**d):
    o=OFF if film else 0
    d['start']=round(start+o,3); d['dur']=round(end-start,3); S.append(d)
P='IMG_'
# ---------- INTRO PLATE (0-5 s): child waiting, slow motion; the D.R.F intro is laid on it later ----------
add(0.0,5.0,film=False,clip=P+'8450',a=0.0,b=0.75,look='ice',z=[(0,1.24),(1,1.32)],fx=[(0,0.46)],fy=[(0,0.66)],label='INTRO plate: boy waits by the tent (slow-mo, parallax)')
# ---------- ACT 1: the wait (cold) ----------
add(0.00,2.40, clip=P+'8435',a=0.0,b=1.9,look='ice',z=[(0,1.0),(1,1.10)],roll=[(0,-1.2),(1,0.4)],tin={'type':'dissolve','dur':0.5},label='S1 closed tent flap')
add(2.40,4.60, clip=P+'8426',a=0.0,b=1.5,look='ice',z=[(0,1.18),(1,1.04)],yaw=[(0,4),(1,-2)],reveal={'dur':0.95,'col':(200,218,255)},label='S2 grandma waits (cold light reveal + parallax)')
add(4.60,6.80, clip=P+'8428',a=0.0,b=0.9,look='ice',z=[(0,1.7),(1,1.12)],fy=[(0,0.80),(1,0.42)],pitch=[(0,5),(1,0)],tin={'type':'whip','dur':0.28,'dir':-1},label='S3 barefoot girl: 3D tilt from the feet')
add(6.80,10.00,clip=P+'8451',a=0.0,b=1.25,look='ice',z=[(0,1.02),(1,1.20)],fx=[(0,0.42)],fy=[(0,0.36)],yaw=[(0,-3),(1,2)],desat=[(0,0),(1,0.35)],label='S4 barefoot man waits')
add(10.00,12.60,clip=P+'8452',a=0.0,b=0.65,look='ice',z=[(0,1.05),(1,1.22)],fy=[(0,0.34)],desat=[(0,0.3),(1,0.55)],fade_out=0.5,label='S4b man waits, hands in pockets')
# 12.60-13.10 black + total silence
# ---------- ACT 2: the provisions ----------
add(13.10,16.70,clip=P+'8262',a=0.0,b=3.3,ramp=[(0,0),(0.66,0.36),(0.80,0.66),(1,0.97)],mfps=120,look='mid',z=[(0,1.14),(0.66,1.18),(0.80,1.0),(1,1.04)],roll=[(0,4),(0.66,2),(0.8,0),(1,0)],yaw=[(0,-4),(0.66,-2),(0.8,0)],fade_in=0.2,label='S5 banner -> zoom-out snap (strong ramp)')
add(16.70,18.00,clip=P+'8257',a=0.0,b=1.04,heb=True,look='mid',z=[(0,1.10),(1,1.16)],yaw=[(0,3),(1,-2)],tin={'type':'whip','dur':0.26,'dir':1},label='S6 roll on the items')
add(18.00,19.20,clip=P+'8257',a=1.6,b=3.2,look='mid',z=[(0,1.06),(1,1.14)],roll=[(0,0),(1,-6)],label='S7 roll continues into spin')
add(19.20,21.40,clip=P+'8260',a=0.0,b=6.0,tl=2.7,stab=True,key='tl8260',look='mid',z=[(0,1.08),(1,1.12)],yaw=[(0,-3),(1,3)],tin={'type':'spin','dur':0.40},label='S8 hyperlapse along the items')
SM=[0.3,3.5,7.5,11.2,15.9,23.4,29.6,32.7,39.5,50.7]
smk=[];tt=0.0
for k,v in enumerate(SM):
    smk.append((tt,v)); tt+=0.30
add(21.40,24.60,clip=P+'8314',a=0.0,b=51.5,heb=True,tmap=smk,step=True,look='mid',z=[(0,2.0),(0.10,2.0),(0.40,1.6),(0.75,1.25),(0.92,1.15),(1,1.2)],fy=[(0,0.43),(1,0.42)],fx=[(0,0.55),(1,0.5)],tin={'type':'whip','dur':0.26,'dir':1},label='S9 stop-motion parcel build')
add(24.60,26.30,clip='copy_9ABD051',a=0.0,b=10.0,tl=6.0,key='tl9abd',look='mid',z=[(0,1.04),(1,1.12)],roll=[(0,-3),(1,2)],tin={'type':'zoom','dur':0.34},label='S10 TL team fills the rows')
add(26.30,27.70,clip=P+'8334',a=7.6,b=8.6,look='mid',z=[(0,1.06),(1,1.12)],roll=[(0,-3),(1,0)],label='S11 places the item')
add(27.70,29.20,clip=P+'8334',a=1.2,b=2.2,look='mid',z=[(0,1.06),(1,1.12)],yaw=[(0,3),(1,-2)],label='S12 another hand completes')
add(29.20,34.20,clip=P+'8359',a=0.0,b=6.0,tl=1.2,key='tl8359b',look=('mid','warm'),z=[(0,1.0),(1,1.08)],tin={'type':'whip','dur':0.26,'dir':-1},label='S13 rush to the banner -> grid of waiting families')
add(34.20,36.00,clip=P+'8360',a=0.0,b=38.0,tl=21.0,key='tl8360',look='warm',z=[(0,1.10),(1,1.16)],fx=[(0,0.40)],tin={'type':'zoom','dur':0.34},label='S14 TL volunteer packs')
add(36.00,37.80,clip=P+'8365',a=2.82,b=4.7,tmap=[(0,0),(0.81,0.81),(1.15,0.81),(1.8,1.46)],look='warm',z=[(0,1.05),(0.81,1.10),(0.84,1.16),(1,1.22)],jolt=0.81,jamp=9,label='S15 DRF seal + freeze on "trust"')
# ---------- ACT 3: the road ----------
add(37.80,39.90,clip=P+'8430',a=4.2,b=6.6,ramp=[(0,0),(0.6,0.45),(1,1)],mfps=120,look='warm',z=[(0,1.02),(1,1.08)],tin={'type':'zoom','dur':0.40},label='S16 team walks out, ramps into the body wipe')
add(39.90,42.00,clip=P+'8407',a=0.0,b=2.1,look='warm',z=[(0,1.12),(1,1.02)],yaw=[(0,-4),(1,2)],roll=[(0,1.5),(1,-0.5)],label='S17 volunteer walks into the camp alley')
add(42.00,42.60,clip=P+'8430',a=9.8,b=10.4,look='warm',z=[(0,1.04)],label='S18 body wipe 2')
add(42.60,44.60,clip=P+'8432',a=0.0,b=2.0,look='warm',z=[(0,1.0),(1,1.10)],roll=[(0,2),(1,-1)],yaw=[(0,2),(1,-2)],label='S19 into the camp')
# ---------- ACT 4: the arrival (lip-safe ranges only) ----------
add(44.60,47.00,clip=P+'8404',a=1.6,b=4.4,ramp=[(0,0),(0.15,0.143),(0.58,0.29),(1,1)],mfps=120,look='warm',z=[(0,1.04),(0.58,1.12),(1,1.08)],tin={'type':'light','dur':0.5},label='S20 hand out of the tent, slow handshake')
add(47.00,48.40,clip=P+'8435',a=1.8,b=2.6,look='warm',z=[(0,1.0),(1,1.06)],label='S21 MATCH CUT same flap opens')
add(48.40,50.20,clip=P+'8426',a=3.2,b=4.4,look='warm',z=[(0,1.06),(1,1.12)],fx=[(0,0.43)],yaw=[(0,2),(1,-1)],label='S22 grandma receives (before she speaks)')
add(50.20,52.80,clip=P+'8455',a=2.0,b=4.6,look='warm',z=[(0,1.12),(1,1.05)],fx=[(0,0.46)],yaw=[(0,-3),(1,1)],tin={'type':'whip','dur':0.28,'dir':1},label='S23 volunteer reaches the girl and her brother (parallax)')
add(52.80,55.20,clip=P+'8407',a=8.5,b=10.4,look='warm',z=[(0,1.18),(1,1.06)],fy=[(0,0.40)],yaw=[(0,4),(1,-2)],bloom=[(0,0.3),(1,0.1)],tin={'type':'light','dur':0.5},label='S24 girl with her parcel: rack-focus parallax')
add(55.20,57.40,clip=P+'8405',a=5.0,b=6.4,look='warm',z=[(0,1.04),(1,1.12)],fy=[(0,0.42)],yaw=[(0,-3),(1,2)],tin={'type':'whip','dur':0.26,'dir':-1},label='S25 boy holds the parcel (parallax)')
add(57.40,59.20,clip=P+'8452',a=0.6,b=2.0,look='warm',z=[(0,1.0),(1,1.07)],label='S26 man receives, smiles')
# ---------- ACT 5: the chain ----------
add(59.20,61.40,clip=P+'8403',a=5.0,b=7.2,look='warm',z=[(0,1.02),(1,1.08)],yaw=[(0,-2),(1,2)],tin={'type':'zoom','dur':0.34},label='S27a team')
add(61.40,63.60,clip=P+'8402',a=3.6,b=5.8,look='warm',z=[(0,1.02),(1,1.08)],roll=[(0,1),(1,-1)],label='S27b team walks between the tents')
add(63.60,66.60,clip=P+'8450',a=6.45,b=8.4,look='warm',z=[(0,1.04),(1,1.10)],fy=[(0,0.40)],label='S28 boy looks, turns home (ends before the tent)')
# ---------- OUTRO PLATE (5 s): the girl's smile in slow motion; the D.R.F outro is laid on it later ----------
add(66.60,71.60,clip=P+'8428',a=5.8,b=6.9,look='warm',z=[(0,1.0),(1,1.12)],fx=[(0,0.48)],fy=[(0,0.36)],tin={'type':'dissolve','dur':0.4},label='OUTRO plate: girl smiles with her parcel (slow-mo)')
END=71.6+OFF
BLACK=(12.6+OFF,13.1+OFF)
# ---------- VO placement (raw phrase start -> video time) ----------
VO_RAW=[1.20,3.54,8.09,14.55,18.05,23.34,25.73,31.09,36.13,39.94,44.87,49.0,53.06,58.59]
VO_END=[2.79,7.11,13.64,17.30,23.0,24.86,30.02,35.20,38.87,44.07,48.04,52.09,57.35,64.44]
VO_AT =[x+OFF for x in [0.5,2.6,6.8,13.4,17.0,22.3,24.8,29.6,34.6,38.3,44.9,49.6,54.4,60.4]]
def vo_t(raw):
    for i in range(len(VO_RAW)-1,-1,-1):
        if raw>=VO_RAW[i]-0.05: return VO_AT[i]+raw-VO_RAW[i]
    return raw
T_HOME=vo_t(16.27); T_OIL,T_SUG,T_OLV,T_CHE=vo_t(18.06),vo_t(18.84),vo_t(19.87),vo_t(20.43)
T_100A,T_100B=vo_t(31.09),vo_t(33.34)
# ---------- overlay: NO text. Only the black gap and the families grid ----------
from render import face_grid,zoom_about,W,H,cl,eio,ss
from look import grade
PERS=[[0],[1,2,16],[3,15],[4,14],[5,6],[7,8],[9,10],[11,12],[13]]   # pool entries grouped by person
A=[[PERS[(2*c+4*r)%9][(r+c)%len(PERS[(2*c+4*r)%9])] for c in range(10)] for r in range(10)]
GRID_END=34.2+OFF
def overlay(fr,t):
    if BLACK[0]<=t<BLACK[1]: return fr*0
    g0=T_100B; stages=[(g0,2),(g0+0.55,4),(g0+1.10,10)]
    if g0<=t<GRID_END:
        prev,n,ts=1,1,g0
        for k,(tt_,nn) in enumerate(stages):
            if t>=tt_: prev=stages[k-1][1] if k else 1; n=nn; ts=tt_
        e=eio((t-ts)/0.38)
        G=face_grid(fr,n,int(t*30),A)
        G=grade(np.clip(G,0,255).astype(np.uint8),'warm',np.ones(3,np.float32),1.0,int(t*30))
        s=(n/prev)*(1-e)+e                       # pull back anchored on the top-left tile (= the shot itself)
        if s>1.001:
            M=np.float32([[s,0,0],[0,s,0]]); G=cv2.warpAffine(G,M,(W,H),flags=cv2.INTER_LINEAR)
        if t>=stages[-1][0]: G=zoom_about(G,1+0.06*eio((t-stages[-1][0])/1.1))
        fl=math.exp(-((t-ts)/0.06)**2)*0.25
        fr=G*(1+fl)
    return fr
