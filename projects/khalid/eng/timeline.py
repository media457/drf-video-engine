# Khalid bin Al-Waleed school (orphans winter clothing) v2 timeline
# user notes v1: hook ok; full tent entry with ramp; only best dressing shots; no "thank you" talking shots;
# fewer match cuts; more variety; show more of the frame (less zoom); end on the kiss boy (0564).
END=0
BLACK=(13.6,14.4)          # hard silence
S=[]
def add(start,end,**d):
    d['start']=start; d['dur']=round(end-start,3); S.append(d)
P='IMG_0'
Z0=[(0,1.0),(1,1.05)]      # default gentle push, full frame
# ---- HOOK (approved v1) ----
add(0.00,2.40, clip=P+'549',a=0.0,b=2.0,look='ice',z=[(0,1.02),(1,1.14)],fy=[(0,0.55)],fade_in=0.35,label='torn shoe')
add(2.40,3.60, clip=P+'544',a=1.6,b=3.0,look='ice',z=[(0,1.15),(1,1.19)],fy=[(0,0.55)],label='muddy boots')
add(3.60,6.00, clip=P+'606',a=64.0,b=66.4,look='ice',ramp=[(0,0),(0.333,0.30),(0.375,0.30),(1,1)],
    z=[(0,1.9),(0.333,1.9),(0.36,1.98),(1,1.6)],fy=[(0,0.74),(0.333,0.72),(1,0.62)],jolt=0.8,jamp=12,label='barefoot')
# ---- WORLD ----
add(6.00,8.25, clip=P+'541',a=2.8,b=4.6,look='cold',z=[(0,1.0),(1,1.07)],yaw=[(0,-3),(1,2)],roll=[(0,0.8),(1,-0.8)],label='girl + ruins 3D')
add(8.25,10.75,clip=P+'608',a=0.0,b=5.0,tl=2.0,key='tl0608',look='cold',z=Z0,label='TL kids running')
add(10.75,13.60,clip=P+'609',a=0.5,b=3.4,look='cold',z=[(0,1.0),(1,1.06)],fade_out=0.2,label='crowd')
# ---- SILENCE -> FULL TENT ENTRY (one shot, ramped; slows on the team at the table) ----
_t=[14.40]
def nxt(dur,**d):
    add(_t[0],round(_t[0]+dur,3),**d); _t[0]=round(_t[0]+dur,3)
nxt(6.8,clip=P+'530',a=0.0,b=19.6,look=('cold','mid'),ramp=[(0,0),(0.22,0.077),(0.294,0.179),(0.53,0.321),(0.735,0.842),(1,1)],z=[(0,1.0),(0.73,1.02),(1,1.10)],mfps=30,label='tent entry full ramp')
nxt(1.1,clip=P+'588',a=1.0,b=2.3,look='mid',z=Z0,label='staff writing')
nxt(1.1,clip=P+'592',a=0.4,b=1.5,look='mid',z=Z0,label='registration girl')
# ---- TEAM HANDS ----
nxt(2.0,clip=P+'598',a=40.0,b=42.6,look='mid',ramp=[(0,0),(0.5,0.769),(1,1)],z=Z0,label='kneels, holds foot')
nxt(2.2,clip=P+'600',a=42.5,b=45.5,look='mid',z=[(0,1.0),(1,1.06)],fy=[(0,0.55)],label='hands put shoe on girl')
nxt(2.6,clip=P+'597',a=7.2,b=10.8,look='mid',z=[(0,1.0),(1,1.05)],label='volunteer puts jacket on')
nxt(2.6,clip=P+'600',a=65.0,b=67.6,look=('mid','warm'),z=[(0,1.0),(1,1.08)],fy=[(0,0.48),(1,0.42)],label='hands on shoulders, smile')
nxt(1.6,clip=P+'545',a=8.6,b=10.2,look='warm',z=[(0,1.0),(1,1.05)],label='volunteer kisses boy head')
# ---- SOCK / SHOE / COAT ----
nxt(1.2,clip=P+'606',a=92.0,b=95.0,look='warm',z=Z0,label='sock')
nxt(1.5,clip=P+'598',a=47.0,b=50.0,look='warm',z=Z0,label='shoe slid on')
nxt(2.4,clip=P+'597',a=12.6,b=15.6,look='warm',z=[(0,1.0),(1,1.06)],label='volunteer zips jacket')
# ---- COLD LEFT ON THE FLOOR ----
nxt(1.8,clip=P+'600',a=31.0,b=35.0,look='warm',z=[(0,1.3),(1,1.34)],fy=[(0,0.65)],jolt=0.5,jamp=6,label='old shoes on floor')
nxt(1.6,clip=P+'598',a=108.3,b=110.4,look='warm',z=[(0,1.5),(0.35,1.5),(1,1.0)],fy=[(0,0.70),(0.35,0.70),(1,0.5)],label='stands in new shoes')
# ---- BEFORE / AFTER (one pair only) ----
nxt(1.2,clip=P+'532',a=0.3,b=1.5,look='cold',z=[(0,1.0),(1,1.02)],label='before')
nxt(1.6,clip=P+'536',a=2.4,b=4.0,look='warm',z=[(0,1.0),(1,1.04)],tin={'type':'light','dur':0.5},label='after')
# ---- TEAM GIVES, KIDS RECEIVE ----
nxt(1.8,clip=P+'546',a=6.0,b=8.6,look='warm',z=Z0,label='volunteer hands bag')
nxt(1.8,clip=P+'546',a=22.6,b=25.0,look='warm',z=Z0,label='volunteer gives bag to boy')
nxt(1.6,clip=P+'581',a=0.2,b=1.8,look='warm',z=[(0,1.0),(1,1.05)],label='laughing boy')
nxt(2.0,clip=P+'561',a=10.0,b=13.6,look='warm',z=Z0,label='girls with bags')
nxt(1.8,clip=P+'540',a=13.6,b=17.2,look='warm',z=Z0,label='boys with bags')
nxt(1.8,clip=P+'606',a=190.0,b=196.0,look='warm',z=Z0,label='volunteer ties shoes')
# ---- CLOSE ----
nxt(3.4,clip=P+'606',a=202.6,b=206.0,look='warm',z=[(0,1.06),(1,1.0)],label='barefoot boy now stands, thumbs up')
nxt(3.4,clip=P+'564',a=1.4,b=4.8,look='warm',z=[(0,1.0),(1,1.06)],fade_out=0.4,label='KISS')
END=_t[0]
def T(label): return next(d['start'] for d in S if d['label']==label)
