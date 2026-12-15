# Bisan v1 timeline (video seconds). VO = vo-bisan-ar-raw.mp3 (60.68s, 26 phrases)
# VO segments: (vo_a, vo_b, video_at)
VO_SEGS=[(0.0,15.84,2.2),(16.77,27.08,19.2),(27.79,36.18,36.2),(36.73,41.86,46.0),
         (42.62,47.26,55.0),(47.97,51.79,61.0),(52.36,54.75,71.6),(55.56,60.68,79.8)]
LIVE=[('IMG_0415',3.3,8.8,74.0)]      # live cheer audio (src a,b, at) -- ramp-aware handled in mix
BOMB=30.2
END=86.6
S=[]
def add(start,end,**d):
    d['start']=start; d['dur']=end-start; S.append(d)
# ---- 0 OPEN + 1 WAITING (cold) ----
add(0.0,2.6,  clip='IMG_0323',a=0.0,b=1.8,look='cold',z=[(0,1.18),(1,1.06)],yaw=[(0,4),(1,0)],fade_in=0.8,label='open wide')
add(2.6,4.3,  clip='IMG_0249',a=5.6,b=7.3,look='cold',z=[(0,1.06),(1,1.14)],label='benches')
add(4.3,5.6,  clip='IMG_0249',a=2.2,b=3.2,look='cold',z=[(0,1.10),(1,1.16)],label='girls look')
add(5.6,7.3,  clip='IMG_0239',a=1.7,b=2.9,look='cold',z=[(0,1.08),(1,1.22)],y=[(0,0),(1,-30)],label='hoodie boy')
add(7.3,9.1,  clip='IMG_0247',a=0.3,b=2.0,look='cold',z=[(0,1.06),(1,1.12)],yaw=[(0,-3),(1,2)],label='cap boy')
add(9.1,10.6, clip='IMG_0391',a=0.0,b=1.5,look='cold',z=[(0,1.12),(1,1.06)],label='barefoot door')
add(10.6,12.4,clip='IMG_0388',a=0.3,b=1.9,look='cold',z=[(0,1.10),(1,1.18)],label='barefoot')
add(12.4,15.0,clip='IMG_0243',a=0.4,b=2.5,look='cold',z=[(0,1.06),(1,1.20)],label='crying')
add(15.0,16.6,clip='IMG_0277',a=0.3,b=1.9,look='cold',z=[(0,1.06),(1,1.14)],label='wheelchair')
add(16.6,18.6,clip='IMG_0319',a=0.3,b=1.6,look='cold',z=[(0,1.06),(1,1.14)],fade_out=0.25,label='crutches')
# ---- 2 TEAM (cold->mid) ----
add(18.6,21.0,clip='IMG_0380',a=0.0,b=3.6,look=('cold','mid'),ramp=[(0,0),(0.4,0.62),(1,1)],z=[(0,1.04),(1,1.12)],fade_in=0.3,label='team walk')
add(21.0,22.2,clip='IMG_0323',a=14.0,b=16.0,look='mid',z=[(0,1.06),(1,1.18)],label='enter tent')
add(22.2,24.4,clip='IMG_0336',a=0.5,b=2.7,look='mid',z=[(0,1.06),(1,1.12)],yaw=[(0,3),(1,-2)],label='measure')
add(24.4,26.9,clip='IMG_0341',a=4.0,b=6.5,look='mid',z=[(0,1.08),(1,1.16)],label='jacket')
add(26.9,28.7,clip='IMG_0324',a=4.4,b=6.4,look='mid',z=[(0,1.06),(1,1.12)],label='hoodie on head')
add(28.7,30.2,clip='IMG_0287',a=5.0,b=6.5,look='mid',z=[(0,1.06),(1,1.14)],label='new shoe')
# ---- BOMB ----
add(30.2,35.0,clip='IMG_0378',a=1.0,b=5.8,look='bomb',shake=1,z=[(0,1.03),(0.08,1.03),(0.72,3.0),(1,3.12)],fx=[(0,0.5),(0.08,0.5),(0.72,0.565),(1,0.565)],fy=[(0,0.5),(0.08,0.5),(0.72,0.445),(1,0.442)],label='bomb smoke')
add(35.0,35.8,clip='IMG_0378',a=8.4,b=9.6,look='bomb',z=[(0,1.06),(1,1.06)],label='whip')
add(35.8,37.9,clip='IMG_0378',a=9.6,b=11.7,look='bomb',z=[(0,1.06),(1,1.12)],label='people')
add(37.9,40.4,clip='IMG_0373',a=0.0,b=58.0,tl=23.2,stab=True,key='tl0373',look='mid',z=[(0,1.08),(1,1.14)],label='TL station')
add(40.4,41.9,clip='IMG_0403',a=1.5,b=3.0,look='mid',z=[(0,1.06),(1,1.12)],label='alley')
add(41.9,43.0,clip='IMG_0382',a=4.6,b=6.2,look='mid',z=[(0,1.06),(1,1.10)],label='behind team')
add(43.0,44.4,clip='IMG_0390',a=8.0,b=9.5,look='mid',z=[(0,1.06),(1,1.12)],label='salute')
add(44.4,45.6,clip='IMG_0385',a=7.4,b=8.6,look='mid',z=[(0,1.06),(1,1.10)],label='enters tent')
# ---- 3 BEFORE/AFTER ----
add(45.6,46.9,clip='IMG_0237',a=0.3,b=1.6,look='cold',z=[(0,1.08),(1,1.10)],label='W before')
add(46.9,49.2,clip='IMG_0292',a=0.4,b=2.7,look='warm',z=[(0,1.08),(1,1.14)],tin={'type':'light','dur':0.5},label='W after')
add(49.2,50.2,clip='IMG_0307',a=0.3,b=1.3,look='cold',z=[(0,1.08),(1,1.10)],label='C before')
add(50.2,52.6,clip='IMG_0315',a=6.8,b=9.2,look='warm',z=[(0,1.08),(1,1.14)],tin={'type':'light','dur':0.5},label='C after')
add(52.6,53.5,clip='IMG_0349',a=0.4,b=1.3,look='cold',z=[(0,1.08),(1,1.10)],label='M before')
add(53.5,55.0,clip='IMG_0357',a=0.4,b=1.9,look='warm',z=[(0,1.08),(1,1.14)],tin={'type':'light','dur':0.5},label='M after')
add(55.0,56.3,clip='IMG_0281',a=0.2,b=1.5,look='cold',z=[(0,1.08),(1,1.10)],label='A before')
add(56.3,58.6,clip='IMG_0289',a=0.4,b=2.7,look='warm',z=[(0,1.08),(1,1.14)],tin={'type':'light','dur':0.5},label='A after')
add(58.6,59.4,clip='IMG_0319',a=1.0,b=1.8,look='cold',z=[(0,1.08),(1,1.10)],label='B before')
add(59.4,61.4,clip='IMG_0332',a=1.4,b=3.4,look='warm',z=[(0,1.08),(1,1.14)],tin={'type':'light','dur':0.5},label='B after')
# ---- 4 SMILES ----
add(61.4,63.0,clip='IMG_0366',a=3.0,b=4.4,look='warm',z=[(0,1.06),(1,1.12)],label='laughs')
add(63.0,64.4,clip='IMG_0402',a=1.5,b=2.9,look='warm',z=[(0,1.06),(1,1.12)],label='barefoot laughs')
add(64.4,66.0,clip='IMG_0373',a=11.9,b=13.2,look='warm',z=[(0,1.10),(1,1.18)],label='hoodie boy receives')
add(66.0,67.4,clip='IMG_0391',a=5.6,b=7.0,look='warm',z=[(0,1.06),(1,1.12)],label='hugs bag')
add(67.4,69.0,clip='IMG_0375',a=1.0,b=2.6,look='warm',z=[(0,1.06),(1,1.12)],label='golden')
add(69.0,71.4,clip='IMG_0356',a=0.0,b=45.0,tl=18.75,stab=True,key='tl0356',look='warm',z=[(0,1.08),(1,1.14)],label='TL dressing')
# ---- 5 CLIMAX ----
add(71.4,74.0,clip='IMG_0417',a=0.5,b=2.4,look='warm',z=[(0,1.04),(1,1.14)],label='group calm')
add(74.0,79.2,clip='IMG_0415',a=3.3,b=8.8,look='warm',ramp=[(0,0),(0.154,0.182),(0.577,0.40),(1,1)],z=[(0,1.04),(0.4,1.06),(1,1.18)],bloom=[(0,0),(0.3,0.0),(0.5,0.55),(0.75,0.25),(1,0.1)],label='CHEER')
add(79.2,81.0,clip='IMG_0422',a=0.8,b=2.4,look='warm',z=[(0,1.06),(1,1.12)],label='faces+hashtag')
add(81.0,END, clip='IMG_0412',a=4.5,b=9.6,look='warm',z=[(0,1.04),(1,1.22)],fade_out=0.0,label='logo push')
