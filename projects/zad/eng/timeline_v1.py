# Zad Al-Bait (Home Provisions) lite v1 timeline: film time 0 = first frame after the intro.
import math,numpy as np
S=[]
def add(start,end,**d):
    d['start']=round(start,3); d['dur']=round(end-start,3); S.append(d)
P='IMG_'
# ---------- ACT 1: the wait (cold) ----------
add(0.00,2.40, clip=P+'8435',a=0.0,b=2.2,tmap=[(0,0),(0.5,0),(2.4,1.9)],look='ice',z=[(0,1.0),(1,1.06)],label='S1 closed tent flap: freeze -> thaw')
add(2.40,4.40, clip=P+'8426',a=0.2,b=1.4,look='ice',z=[(0,1.10),(1,1.02)],yaw=[(0,2.5),(1,-1.5)],reveal={'dur':0.95,'col':(200,218,255)},label='S2 grandma (cold light reveal)')
add(4.40,6.60, clip=P+'8428',a=0.0,b=1.15,look='ice',z=[(0,1.6),(1,1.12)],fy=[(0,0.78),(1,0.45)],pitch=[(0,3),(1,0)],label='S3 barefoot girl tilt')
add(6.60,12.60,clip=P+'8451',a=0.0,b=2.7,look='ice',z=[(0,1.02),(1,1.16)],fy=[(0,0.45),(1,0.40)],desat=[(0,0),(1,0.45)],fade_out=0.45,label='S4 slow push')
# 12.60-13.10 black + total silence
# ---------- ACT 2: the provisions (clean) ----------
add(13.10,16.70,clip=P+'8262',a=0.0,b=3.3,ramp=[(0,0),(0.69,0.38),(0.80,0.64),(1,0.97)],mfps=60,look='mid',z=[(0,1.08),(0.69,1.10),(0.8,1.0),(1,1.04)],roll=[(0,2),(0.69,1),(1,0)],fade_in=0.25,label='S5 banner -> zoom-out snap')
add(16.70,18.00,clip=P+'8257',a=0.0,b=1.04,look='mid',z=[(0,1.06),(1,1.10)],label='S6 roll on the items')
add(18.00,19.20,clip=P+'8257',a=1.6,b=3.2,look='mid',z=[(0,1.06),(1,1.12)],roll=[(0,0),(1,-4)],label='S7 roll continues')
add(19.20,21.40,clip=P+'8260',a=0.0,b=6.0,tl=2.7,stab=True,key='tl8260',look='mid',z=[(0,1.06),(1,1.10)],tin={'type':'spin','dur':0.36},label='S8 hyperlapse along the items')
SM=[0.3,3.5,7.5,11.2,15.9,23.4,29.6,32.7,39.5,50.7]
smk=[];tt=0.0
for k,v in enumerate(SM):
    smk.append((tt,v)); tt+=0.30 if k<len(SM)-1 else 0
add(21.40,24.60,clip=P+'8314',a=0.0,b=51.5,tmap=smk,step=True,look='mid',z=[(0,2.0),(0.10,2.0),(0.40,1.6),(0.75,1.25),(0.92,1.15),(1,1.2)],fy=[(0,0.43),(1,0.42)],fx=[(0,0.55),(1,0.5)],label='S9 stop-motion parcel build')
add(24.60,26.30,clip='copy_9ABD051',a=0.0,b=10.0,tl=6.0,key='tl9abd',look='mid',z=[(0,1.04),(1,1.10)],label='S10 TL team fills the rows')
add(26.30,27.70,clip=P+'8334',a=7.6,b=8.6,look='mid',z=[(0,1.04),(1,1.08)],roll=[(0,-2),(1,0)],label='S11 places the item')
add(27.70,29.20,clip=P+'8334',a=1.2,b=2.2,look='mid',z=[(0,1.04),(1,1.08)],label='S12 another hand completes')
add(29.20,34.20,clip=P+'8359',a=0.0,b=8.5,tl=1.7,key='tl8359',look=('mid','warm'),z=[(0,1.0),(1,1.06)],label='S13 rush to the banner + counter + grid')
add(34.20,36.00,clip=P+'8360',a=0.0,b=38.0,tl=21.0,key='tl8360',look='warm',z=[(0,1.02),(1,1.06)],label='S14 TL volunteer packs')
add(36.00,37.80,clip=P+'8365',a=2.82,b=4.7,tmap=[(0,0),(0.81,0.81),(1.15,0.81),(1.8,1.46)],look='warm',z=[(0,1.05),(0.81,1.10),(0.84,1.15),(1,1.20)],jolt=0.81,jamp=9,label='S15 DRF seal + freeze on "trust"')
# ---------- ACT 3: the road (gold) ----------
add(37.80,39.90,clip=P+'8430',a=4.2,b=6.3,look='warm',z=[(0,1.02),(1,1.06)],tin={'type':'zoom','dur':0.40},label='S16 team walks out (body wipe)')
add(39.90,42.00,clip=P+'8402',a=1.8,b=3.9,look='warm',z=[(0,1.02),(1,1.07)],yaw=[(0,-2),(1,2)],label='S17 between the tents')
add(42.00,42.60,clip=P+'8430',a=9.8,b=10.4,look='warm',z=[(0,1.04)],label='S18 body wipe 2')
add(42.60,44.60,clip=P+'8432',a=0.0,b=2.0,look='warm',z=[(0,1.0),(1,1.07)],roll=[(0,1.2),(1,-0.6)],label='S19 into the camp')
# ---------- ACT 4: the arrival (warm) ----------
add(44.60,47.20,clip=P+'8404',a=1.6,b=4.4,ramp=[(0,0),(0.15,0.143),(0.55,0.29),(1,1)],mfps=60,look='warm',z=[(0,1.02),(1,1.07)],label='S20 hand out of the tent, slow handshake')
add(47.20,49.40,clip=P+'8435',a=1.8,b=4.0,look='warm',z=[(0,1.0),(1,1.05)],label='S21 MATCH CUT same flap opens')
add(49.40,51.30,clip=P+'8426',a=3.4,b=5.3,look='warm',z=[(0,1.0),(1,1.06)],label='S22 grandma receives')
add(51.30,54.00,clip=P+'8428',a=4.6,b=7.1,tmap=[(0,0),(1.2,1.2),(1.95,1.2),(2.7,1.95)],look='warm',z=[(0,1.06),(1,1.12)],fy=[(0,0.42)],cutout=(1.2,1.95),label='S23 smile freeze cut-out')
add(54.00,56.20,split=[dict(clip=P+'8407',a=8.5,b=10.5,band=0.36),dict(clip=P+'8451',a=1.6,b=3.6,band=0.45),dict(clip=P+'8405',a=4.8,b=6.8,band=0.45)],look='warm',label='S24 split x3')
add(56.20,59.40,clip=P+'8455',a=8.4,b=11.6,look='warm',z=[(0,1.08),(1,1.0)],reveal={'dur':0.9,'col':(255,206,150)},bloom=[(0,0.25),(1,0.1)],label='S25 girl + little brother (warm light reveal)')
add(59.40,61.00,clip=P+'8452',a=1.2,b=2.8,look='warm',z=[(0,1.0),(1,1.05)],label='S26 man smiles')
# ---------- ACT 5: home ----------
add(61.00,64.60,clip=P+'8450',a=2.0,b=8.6,ramp=[(0,0),(0.555,0.303),(1,1)],mfps=60,look='warm',z=[(0,1.0),(1,1.05)],label='S27 boy carries it home')
add(64.60,68.20,clip=P+'8450',a=8.6,b=12.2,look='warm',z=[(0,1.05),(1,1.08)],label='S28 curtain closes -> freeze')
END=68.2
BLACK=(12.6,13.1)
# ---------- VO placement (raw phrase start -> film time) ----------
VO_RAW=[1.20,3.54,8.09,14.55,18.05,23.34,25.73,31.09,36.13,39.94,44.87,49.0,53.06,58.59]
VO_END=[2.79,7.11,13.64,17.30,23.0,24.86,30.02,35.20,38.87,44.07,48.04,52.09,57.35,64.44]
VO_AT =[0.5,2.6,6.8,13.4,17.0,22.3,24.8,29.6,34.6,38.3,44.9,49.6,54.4,60.4]
def vo_t(raw):
    for i in range(len(VO_RAW)-1,-1,-1):
        if raw>=VO_RAW[i]-0.05: return VO_AT[i]+raw-VO_RAW[i]
    return raw
T_HOME=vo_t(16.27); T_OIL,T_SUG,T_OLV,T_CHE=vo_t(18.06),vo_t(18.84),vo_t(19.87),vo_t(20.43)
T_100A,T_100B=vo_t(31.09),vo_t(33.34)
# ---------- overlays (no template: only story graphics = labels, title, numbers, grid) ----------
from render import F,THM,THMB,CAIRO,text_layer,paste,grid,W,H,SCL,cl,eo,eback,ss
import cv2
_L={}
def L(key,txt,font,track=0,direction=None):
    if key not in _L: _L[key]=text_layer(txt,font,track,direction)
    return _L[key]
IV=(250,245,236); RED=(226,36,48)
def pop(fr,m,col,cx,cy,t,t0,t1,glow=None):
    if t<t0 or t>t1: return fr
    a=eback((t-t0)/0.28,2.2); out=ss((t-t1+0.22)/0.22)
    return paste(fr,m,col,cx,cy+(1-cl((t-t0)/0.28))*14*SCL*2,alpha=min(1,(t-t0)/0.12)*(1-out),scale=max(0.05,0.6+0.4*a),glow=glow)
def overlay(fr,t):
    # black + silence gap
    if BLACK[0]<=t<BLACK[1]: return fr*0
    # title on the zoom-out snap: «زاد البيت» + HOME PROVISIONS
    if T_HOME-0.15<=t<16.70:
        k=ss((t-T_HOME+0.15)/0.3)
        pl=np.clip((np.arange(H)[:,None]-H*0.52)/(H*0.2),0,1)*np.ones((1,W)); fr=fr*(1-0.62*k*pl[...,None])
        fr=pop(fr,L('t_ar','زاد البيت',F(THMB,190),direction='rtl'),IV,W/2,H*0.70,t,T_HOME-0.15,16.70,glow=RED)
        fr=pop(fr,L('t_en','HOME PROVISIONS',F(CAIRO,52,'Bold'),track=10),(255,214,170),W/2,H*0.70+135*SCL,t,T_HOME+0.05,16.70)
    # items pop on the spoken words
    for key,txt,t0,y in (('oil','Oil',T_OIL,0.30),('sug','Sugar',T_SUG,0.40),('olv','Olives',T_OLV,0.50),('che','Cheese',T_CHE,0.60)):
        fr=pop(fr,L('i_'+key,txt,F(THM,104)),IV,W/2,H*y,t,t0,21.35,glow=(210,160,90))
    # stop-motion end: "complete"
    # counter 0 -> 100 on "one hundred food parcels", grid 1->4->16->100 on "one hundred displaced families"
    if 29.2<=t<34.2:
        st=[(T_100B,2),(T_100B+0.55,4),(T_100B+1.1,10)]
        n=1
        for ts,nn in st:
            if t>=ts: n=nn
        if n>1:
            fr=grid(fr,n)
            for ts,nn in st:
                if 0<=t-ts<0.12: fr=fr*1.18
        if t>=T_100A-0.05:
            v=int(round(100*eo((t-T_100A)/0.95,3)))
            num=L('n%d'%v,str(v),F(THMB,250))
            k=1+0.10*math.exp(-((t-T_100A-1.0)/0.12)**2)+0.08*math.exp(-((t-T_100B)/0.12)**2)
            # dark plate for legibility over the grid
            plate=np.exp(-(((np.arange(H)[:,None]-H*0.42)/(230*SCL))**2))*np.ones((1,W))
            fr=fr*(1-0.45*plate[...,None]*ss((t-T_100A+0.05)/0.2))
            fr=paste(fr,num,IV,W/2,H*0.40,scale=k,glow=RED)
            lab1=L('lab1','FOOD PARCELS',F(CAIRO,52,'Bold'),track=8); lab2=L('lab2','DISPLACED FAMILIES',F(CAIRO,52,'Bold'),track=8)
            if t<T_100B-0.05: fr=pop(fr,lab1,IV,W/2,H*0.40+150*SCL,t,T_100A+0.35,T_100B-0.05)
            else: fr=pop(fr,lab2,(255,214,170),W/2,H*0.40+150*SCL,t,T_100B,34.15)
    return fr
