# Khalid bin Al-Waleed school (orphans winter clothing) v1 timeline — follows edit-decoupage-v1.md
# «مَن يُلبِسُ اليتيمَ معطفَه؟»  60.0s edit (+ end card appended later)
END=60.0
BLACK=(13.6,14.6)          # hard silence
S=[]
def add(start,end,**d):
    d['start']=start; d['dur']=round(end-start,3); S.append(d)
P='IMG_0'
# ---- ACT 1 HOOK (ice) ----
add(0.00,2.40, clip=P+'549',a=0.0,b=2.0,look='ice',z=[(0,1.02),(1,1.14)],fy=[(0,0.55)],fade_in=0.35,label='#1 torn shoe')
add(2.40,3.60, clip=P+'544',a=1.6,b=3.0,look='ice',z=[(0,1.15),(1,1.19)],fy=[(0,0.55)],label='#2 muddy boots')
# barefoot: crop on feet, tilt up; 3-frame freeze + punch-in + jolt on «اليتيم» (~4.4s = u 0.333)
add(3.60,6.00, clip=P+'606',a=64.0,b=66.4,look='ice',ramp=[(0,0),(0.333,0.30),(0.375,0.30),(1,1)],
    z=[(0,1.9),(0.333,1.9),(0.36,1.98),(1,1.6)],fy=[(0,0.74),(0.333,0.72),(1,0.62)],jolt=0.8,jamp=12,label='#3 barefoot')
# ---- ACT 2 WORLD (cold) ----
add(6.00,8.25, clip=P+'541',a=2.8,b=4.6,look='cold',z=[(0,1.06),(1,1.14)],yaw=[(0,-3),(1,2)],roll=[(0,0.8),(1,-0.8)],label='#4 girl + ruins 3D')
add(8.25,10.75,clip=P+'608',a=0.0,b=5.0,tl=2.0,key='tl0608',look='cold',z=[(0,1.04),(1,1.08)],label='#5 TL kids running')
add(10.75,13.60,clip=P+'609',a=0.5,b=3.4,look='cold',z=[(0,1.02),(1,1.10)],fade_out=0.2,label='#6 crowd')
# ---- ACT 3 SILENCE -> ARRIVAL ----
add(14.60,15.70,clip=P+'530',a=1.4,b=3.5,look=('cold','mid'),ramp=[(0,0),(0.636,0.333),(1,1)],z=[(0,1.04),(0.6,1.06),(1,1.30)],label='#8 into tent')
add(15.70,16.90,clip=P+'530',a=16.8,b=19.5,look='mid',z=[(0,1.06),(1,1.20)],fy=[(0,0.45),(1,0.40)],label='#9 banner')
add(16.90,17.70,clip=P+'589',a=0.4,b=1.6,look='mid',z=[(0,1.06),(1,1.10)],label='#10 pen list')
add(17.70,18.60,clip=P+'588',a=1.0,b=2.3,look='mid',z=[(0,1.06),(1,1.10)],label='#11 writing')
# ---- ACT 4 HAND FOR HAND (mid->warm) ----
add(18.60,20.60,clip=P+'598',a=40.0,b=42.6,look='mid',ramp=[(0,0),(0.5,0.769),(1,1)],z=[(0,1.04),(0.5,1.04),(1,1.08)],label='#12 kneels, holds foot')
add(20.60,22.80,clip=P+'600',a=42.5,b=45.5,look='mid',z=[(0,1.22),(1,1.30)],fy=[(0,0.60)],label='#13 hands put shoe on girl')
add(22.80,25.00,clip=P+'533',a=27.0,b=30.1,look='mid',ramp=[(0,0),(0.59,0.839),(1,1)],z=[(0,1.04),(1,1.10)],yaw=[(0,2),(1,-2)],label='#14 arm into sleeve')
add(25.00,27.60,clip=P+'600',a=65.0,b=67.6,look=('mid','warm'),z=[(0,1.06),(1,1.18)],fy=[(0,0.45),(1,0.36)],label='#15 hands on shoulders, smile')
add(27.60,28.40,clip=P+'598',a=103.4,b=104.2,look='warm',z=[(0,1.40),(1,1.44)],fy=[(0,0.64)],tin={'type':'dissolve','dur':0.2},label='#16 tying lace')
# ---- ACT 5 TRANSFORMATION ----
add(28.40,30.00,clip=P+'606',a=90.0,b=130.0,tl=25.0,stab=True,key='tl0606s',look='warm',z=[(0,1.06),(1,1.10)],label='#17 TL socks')
add(30.00,31.80,clip=P+'606',a=138.0,b=170.0,tl=17.78,stab=True,key='tl0606h',look='warm',z=[(0,1.06),(1,1.10)],label='#18 TL shoes')
add(31.80,33.80,clip=P+'533',a=33.0,b=36.3,look='warm',ramp=[(0,0),(0.5,0.758),(1,1)],z=[(0,1.04),(0.5,1.04),(0.62,1.08),(1,1.10)],label='#19 zip to top')
add(33.80,35.60,clip=P+'600',a=31.0,b=35.0,look='warm',z=[(0,1.5),(1,1.56)],fy=[(0,0.667)],jolt=0.5,jamp=6,label='#20 old shoes on floor')
add(35.60,37.20,clip=P+'598',a=108.3,b=110.4,look='warm',z=[(0,1.9),(0.35,1.9),(1,1.04)],fy=[(0,0.74),(0.35,0.74),(1,0.5)],label='#21 stands in new shoes')
# ---- ACT 6 THEY STOOD ----
add(37.20,38.40,clip=P+'532',a=0.3,b=1.5,look='cold',z=[(0,1.10),(1,1.12)],label='#22 before')
add(38.40,39.80,clip=P+'536',a=2.6,b=4.0,look='warm',z=[(0,1.10),(1,1.14)],tin={'type':'light','dur':0.5},label='#23 after')
PORT=[('559',3.0),('571',0.6),('574',1.0),('583',1.5),('585',2.0),('596',2.7),('569',1.0),('570',0.5)]
ZF={'571':(1.36,0.37),'585':(1.40,0.38),'583':(1.30,0.39),'570':(1.28,0.39)}
durs=[0.82,0.8,0.76,0.72,0.7,0.68,0.66,0.66]
t=39.80
for (c,a),dd in zip(PORT,durs):
    zz,ff=ZF.get(c,(1.22,0.40))
    add(t,t+dd,clip=P+c,a=a,b=a+dd,look='warm',z=[(0,zz),(1,zz+0.03)],fy=[(0,ff)],label='#24-31 portrait '+c); t=round(t+dd,3)
add(t,47.40,clip=P+'581',a=0.2,b=0.2+(47.40-t),look='warm',z=[(0,1.04),(1,1.10)],label='#32 laughing boy')
# ---- ACT 7 CLOSE ----
add(47.40,49.40,clip=P+'561',a=10.0,b=13.6,look='warm',z=[(0,1.04),(1,1.10)],label='#33 girls with bags')
add(49.40,51.20,clip=P+'540',a=13.6,b=17.2,look='warm',z=[(0,1.04),(1,1.12)],label='#34 boys with bags')
add(51.20,53.00,clip=P+'607',a=0.4,b=2.2,look='warm',z=[(0,1.04),(1,1.08)],label='#35 thumbs up')
add(53.00,54.60,clip=P+'601',a=0.4,b=2.0,look='warm',z=[(0,1.04),(1,1.08)],label='#36 girl smiles')
add(54.60,END, clip=P+'606',a=200.6,b=206.0,look='warm',z=[(0,1.12),(1,1.0)],fade_out=0.5,label='#37 stands, thumbs up')
