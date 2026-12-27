# Vaynah video 2 (EN, 720x1280 @ 60 fps): North Gaza camp, 100 winter kits for 100 children.
# Hook (approved Genjutsu/Seedance shots) -> camp & cold -> preparation -> Tasneem's speech (her voice, cut-out +
# big type behind her) -> dressing -> 15 children say thank you -> group -> textless seal end card.
import os
LIVE=[]; S=[]; M={}
_c=[0.0]
def add(dur,**d):
    d['start']=round(_c[0],3); d['dur']=round(dur,3); S.append(d); _c[0]+=dur
    if 'live' in d: LIVE.append((d['clip'],d['a'],d['b'],d['start'],d['live']))
    return d['start']
def mark(name): M[name]=round(_c[0],3)
W=dict(type='whip',dur=0.36); WL=dict(type='whip',dur=0.36,dir=-1)
Z=dict(type='zoom',dur=0.5); B=dict(type='blur',dur=0.6); D=dict(type='dissolve',dur=0.5); LK=dict(type='leak',dur=0.7)

# ---------- 1. HOOK: banner close-up -> whip -> kits appear on the empty courtyard; kits at golden hour ----------
mark('open')
add(5.583, clip='REVEAL',a=0.0,b=5.583,look='mid',z=[(0,1.0),(1,1.0)],raw=True,live=0,label='banner -> kits reveal (approved)')
add(4.30, clip='KITS',a=0.0,b=4.30,look='warm',z=[(0,1.0),(1,1.04)],tin=W,raw=True,label='kits at golden hour (approved)')
# ---------- 2. THE CAMP, THE COLD ----------
mark('camp')
add(3.6, clip='IMG_7877',a=1.0,b=4.6,look='cold',z=[(0,1.04),(1,1.12)],tin=LK,label='camp wide')
add(3.9, clip='IMG_7854',a=2.2,b=6.1,look='cold',z=[(0,1.06),(1,1.14)],tin=W,label='crowd of children')
add(3.4, clip='IMG_7900',a=0.8,b=4.2,look='cold',z=[(0,1.08),(1,1.16)],tin=WL,label='children faces')
add(3.0, clip='IMG_7932',a=1.0,b=4.0,look='cold',z=[(0,1.04),(1,1.10)],tin=W,label='camp distribution wide 2')
add(3.0, clip='IMG_7892',a=5.0,b=8.0,look='cold',z=[(0,1.04),(1,1.10)],tin=B,label='distribution wide')
# ---------- 3. FROM NORWAY: PREPARATION ----------
mark('prep')
add(3.6, clip='IMG_7891',a=0.0,b=3.6,look=('cold','mid'),z=[(0,1.02),(1,1.10)],tin=LK,label='Vaynah banner close -> camp')
add(4.4, clip='IMG_7856',a=0.0,b=4.4,look=('cold','mid'),z=[(0,1.02),(1,1.14)],tin=Z,label='Vaynah banner + kits push')
add(3.4, clip='IMG_7855',a=3.0,b=6.4,look='mid',z=[(0,1.04),(1,1.12)],yaw=[(0,-2),(1,2)],tin=W,label='kits rows')
add(3.2, clip='IMG_7853',a=2.0,b=5.2,look='mid',z=[(0,1.04),(1,1.10)],tin=WL,label='team lays the bags')
add(3.0, clip='IMG_7931',a=5.0,b=8.0,look='mid',z=[(0,1.04),(1,1.10)],tin=W,label='team hands out')
add(3.2, clip='IMG_7886',a=3.0,b=6.2,look='mid',z=[(0,1.06),(1,1.12)],tin=B,label='registration table')
add(3.4, clip='IMG_7887',a=0.6,b=4.0,look='mid',z=[(0,1.06),(1,1.16)],label='names written down')
# ---------- 4. TASNEEM (her own voice runs continuously from TAS_AT; src 0.40 .. 45.60) ----------
mark('tasneem'); TAS_AT=M['tasneem']; TAS_A=0.40; TAS_B=45.60
def tas(a,b,**k): return add(b-a, clip='TAS',a=a,b=b,look='mid',z=[(0,1.00),(1,1.05)],**k)
tas(0.40,22.30,tin=D,label='Tasneem A')
add(4.6, clip='IMG_7872',a=30.0,b=34.6,look='mid',z=[(0,1.04),(1,1.12)],mute=True,label='cutaway: she zips the girl')
tas(26.90,36.30,label='Tasneem B')
add(4.0, clip='IMG_7872',a=7.0,b=11.0,look='mid',z=[(0,1.04),(1,1.10)],mute=True,label='cutaway: Tasneem helps the girl choose')
tas(40.30,45.60,label='Tasneem C')
# ---------- 5. THE MOMENT: DRESSING ----------
mark('dress')
add(4.0, clip='IMG_7873',a=19.0,b=23.0,look='warm',z=[(0,1.04),(1,1.12)],tin=LK,label='jacket zipped')
add(3.6, clip='IMG_7878',a=4.6,b=8.2,look='warm',z=[(0,1.06),(1,1.14)],tin=W,label='girl shoes')
add(3.0, clip='IMG_7878',a=8.6,b=11.6,look='warm',z=[(0,1.06),(1,1.12)],tin=B,label='girl shoes, done')
add(4.0, clip='IMG_7881',a=22.0,b=26.0,look='warm',z=[(0,1.04),(1,1.10)],tin=WL,label='man ties boy shoes')
add(4.4, clip='IMG_7866',a=12.0,b=16.4,look='warm',z=[(0,1.04),(1,1.12)],tin=B,label='wheelchair girl shoes')
add(3.6, clip='IMG_7871',a=15.6,b=19.2,look='warm',z=[(0,1.06),(1,1.12)],tin=W,label='boy shoes (after the logo)')
add(3.0, clip='IMG_7871',a=21.0,b=24.0,look='warm',z=[(0,1.06),(1,1.12)],label='boy shoes 2')
add(3.2, clip='IMG_7913',a=3.6,b=6.8,look='warm',z=[(0,1.06),(1,1.12)],tin=WL,label='girl shoes 2')
add(3.0, clip='IMG_7928',a=0.4,b=3.4,look='warm',z=[(0,1.04),(1,1.10)],tin=B,label='jacket ready')
add(4.4, clip='IMG_7872',a=42.0,b=46.4,look='warm',z=[(0,1.04),(1,1.10)],tin=D,label='she adjusts the jacket')
add(3.4, clip='IMG_7866',a=20.4,b=23.8,look='warm',z=[(0,1.04),(1,1.10)],tin=W,label='wheelchair girl dressed')
add(3.6, clip='IMG_7881',a=52.0,b=55.6,look='warm',z=[(0,1.04),(1,1.10)],tin=WL,label='boy stands up')
add(3.5, clip='IMG_7881',a=36.0,b=39.5,look='warm',z=[(0,1.04),(1,1.10)],tin=B,label='second shoe')
add(3.4, clip='IMG_7873',a=26.6,b=30.0,look='warm',z=[(0,1.04),(1,1.10)],tin=B,label='girl shows her jacket')
# ---------- 6. FIFTEEN THANK-YOUS (own voices, real time) ----------
mark('thanks')
TH=[('IMG_7874',0.00,2.75),('IMG_7875',0.00,1.50),('IMG_7869',0.90,2.50),('IMG_7918',0.00,2.10),('IMG_7894',0.10,4.05),
    ('IMG_7924',0.00,1.62),('IMG_7916',3.20,5.80),('IMG_7919',0.00,1.47),('IMG_7921',4.45,6.70),('IMG_7879',1.40,3.95),
    ('IMG_7901',0.00,1.81),('IMG_7893',0.00,3.10),('IMG_7904',0.10,2.13),('IMG_7930',0.00,1.95),('IMG_7911',9.70,11.15)]
for j,(k,a,b) in enumerate(TH):
    add(b-a, clip=k,a=a,b=b,look='warm',z=[(0,1.04),(1,1.10)],live=0,tin=(W if j%2==0 else WL) if j else LK,label='THANKS '+k)
# ---------- 7. ALL TOGETHER, END CARD ----------
mark('group')
add(5.0, clip='IMG_7933',a=11.25,b=16.25,look='warm',z=[(0,1.02),(1,1.12)],tin=Z,live=-3,label='all the children wave')
add(4.2, clip='IMG_7898',a=1.6,b=5.8,look='warm',z=[(0,1.04),(1,1.12)],tin=D,mute=True,label='girl walks in new clothes')
mark('endcard'); END=M['endcard']
add(7.0, clip='ENDCARD',a=0.0,b=7.0,look='mid',raw=True,tin=D,label='textless seal end card')
TOTAL=_c[0]
VO_AT={1:M['camp']+0.35, 2:M['camp']+6.9, 3:M['prep']+0.25, 4:M['prep']+11.2,
       5:M['dress']+0.45, 6:M['dress']+4.3, 7:M['dress']+13.2, 8:M['group']+0.9, 9:M['group']+4.6}
if __name__=='__main__':
    for d in S: print(f"{d['start']:7.2f} {d['dur']:5.2f} {d['clip']:9s} {d.get('label','')}")
    print('marks',M); print('VO',VO_AT); print('total',TOTAL)
