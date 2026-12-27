# Vaynah video 2 (EN, 720x1280 @ 60 fps): North Gaza camp, 100 winter kits for 100 children.
# v2 (fdel 15:47): cold hook -> warehouse (unloading, sorting, display, laying out) -> the two approved Vaynah-banner
# shots -> camp & registration -> Tasneem -> dressing with the 15 thank-yous spread in pairs -> group -> end card.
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

# ---------- 1. HOOK: the cold ----------
mark('open')
add(2.0, clip='IMG_7900',a=0.4,b=2.4,look='cold',z=[(0,1.10),(1,1.18)],fade_in=0.4,label='boy, hand on his cheek')
add(3.4, clip='IMG_7877',a=1.0,b=4.4,look='cold',z=[(0,1.04),(1,1.12)],tin=W,label='camp wide')
add(3.6, clip='IMG_7854',a=2.2,b=5.8,look='cold',z=[(0,1.06),(1,1.14)],tin=WL,label='crowd of children')
add(3.0, clip='IMG_7892',a=2.4,b=5.4,look='cold',z=[(0,1.04),(1,1.10)],tin=B,label='tents under the sky')
# ---------- 2. FROM NORWAY: THE WAREHOUSE (v3, fdel 20:24: footage from «ملحق فاينا», a stronger edit) ----------
PU=[(0,1.00),(0.18,1.07),(1,1.10)]          # punch-in on the cut: a quick push that settles
mark('warehouse')
add(2.4, clip='IMG_1290',a=0.4,b=3.6,tl=1.333,look='mid',z=[(0,1.02),(1,1.14)],tin=LK,label='box carried to the lens')
add(2.6, clip='IMG_1297',a=2.0,b=5.64,tl=1.4,look='mid',z=[(0,1.04),(1,1.12)],tin=W,label='sack on the shoulder')
add(2.4, clip='IMG_1293',a=0.3,b=3.3,tl=1.25,look='mid',z=[(0,1.04),(1,1.10)],tin=WL,label='team carries the boxes')
add(2.0, clip='IMG_1310',a=1.0,b=3.6,tl=1.3,look='mid',z=PU,label='bag of clothes')
mark('check')
add(2.8, clip='IMG_1312',a=5.2,b=8.0,look='mid',z=[(0,1.06),(1,1.14)],tin=Z,label='checking a jacket')
add(2.6, clip='IMG_1313',a=3.0,b=5.6,look='mid',z=[(0,1.04),(1,1.12)],tin=W,label='trousers held up')
add(2.6, clip='IMG_1311',a=15.0,b=17.6,look='mid',z=[(0,1.04),(1,1.10)],tin=WL,label='jacket checked against the light')
mark('flatlay')
add(2.3, clip='IMG_1406',a=3.4,b=8.0,tl=2.0,look='mid',z=PU,tin=B,label='kit built: pink coat')
add(2.0, clip='IMG_1410',a=1.7,b=5.7,tl=2.0,look='mid',z=PU,label='kit built: brown coat')
add(2.1, clip='IMG_1412',a=1.0,b=5.2,tl=2.0,look='mid',z=PU,label='kit built: beige coat')
add(2.5, clip='IMG_1426',a=1.3,b=6.3,tl=2.0,look='mid',z=PU,label='kit built: red jacket')
add(2.0, clip='IMG_1435',a=0.9,b=4.9,tl=2.0,look='mid',z=PU,label='kit built: grey set')
add(2.05,clip='IMG_1421',a=1.0,b=5.1,tl=2.0,look='mid',z=PU,label='kit built: black set')
add(2.2, clip='IMG_1408',a=0.0,b=2.2,look='mid',z=[(0,1.0),(1,1.18)],roll=[(0,-1.5),(1,1.0)],tin=D,label='one finished kit (hero)')
mark('shoes')
add(0.8, clip='IMG_1341',a=0.5,b=1.3,look='mid',z=[(0,1.10),(1,1.16)],tin=W,label='shoes black')
add(0.8, clip='IMG_1342',a=0.5,b=1.3,look='mid',z=[(0,1.10),(1,1.16)],tin=WL,label='shoes pink')
add(0.8, clip='IMG_1343',a=0.5,b=1.3,look='mid',z=[(0,1.10),(1,1.16)],tin=W,label='shoes brown')
add(0.8, clip='IMG_1344',a=0.5,b=1.3,look='mid',z=[(0,1.10),(1,1.16)],tin=WL,label='shoes white')
mark('laying')
add(2.6, clip='IMG_1369',a=2.4,b=7.2,tl=1.846,look='mid',z=[(0,1.04),(1,1.12)],tin=Z,label='team lays kits under the porch')
add(2.4, clip='IMG_1373',a=0.0,b=6.0,tl=2.5,look='mid',z=[(0,1.04),(1,1.10)],tin=W,label='team lays the rows')
add(2.5, clip='IMG_1359',a=0.5,b=5.0,tl=1.8,look='mid',z=[(0,1.04),(1,1.10)],tin=WL,label='bending over the kits')
add(4.1, clip='IMG_1395',a=0.0,b=32.8,tl=8.0,stab=True,look='mid',z=[(0,1.04),(1,1.10)],tin=B,label='HYPERLAPSE the floor fills')
add(3.0, clip='IMG_1394',a=5.5,b=11.5,tl=2.0,look=('mid','warm'),z=[(0,1.04),(1,1.10)],tin=D,label='shoes set on the kits (low)')
add(3.0, clip='IMG_1403',a=0.5,b=5.0,tl=1.5,look='warm',z=[(0,1.04),(1,1.12)],label='low glide over the rows')
add(3.0, clip='IMG_1363',a=0.3,b=5.1,tl=1.6,look='warm',z=[(0,1.02),(1,1.14)],tin=W,label='push to one kit')
# ---------- 3. THE TWO APPROVED VAYNAH-BANNER SHOTS ----------
mark('reveal')
add(5.583, clip='REVEAL',a=0.0,b=5.583,look='mid',z=[(0,1.0),(1,1.0)],raw=True,live=0,tin=LK,label='banner -> kits reveal (approved)')
add(4.30, clip='KITS',a=0.0,b=4.30,look='warm',z=[(0,1.0),(1,1.04)],tin=W,raw=True,label='kits at golden hour (approved)')
# ---------- 4. THE CAMP: REGISTRATION ----------
mark('camp')
add(3.0, clip='IMG_7931',a=5.0,b=8.0,look='mid',z=[(0,1.04),(1,1.10)],tin=Z,label='team hands out')
add(3.2, clip='IMG_7886',a=3.0,b=6.2,look='mid',z=[(0,1.06),(1,1.12)],tin=W,label='registration table')
add(3.4, clip='IMG_7887',a=0.6,b=4.0,look='mid',z=[(0,1.06),(1,1.16)],label='names written down')
# ---------- 5. TASNEEM (her own voice runs continuously from TAS_AT; src 0.40 .. 45.60) ----------
mark('tasneem'); TAS_AT=M['tasneem']; TAS_A=0.40; TAS_B=45.60
def tas(a,b,**k): return add(b-a, clip='TAS',a=a,b=b,look='mid',z=[(0,1.00),(1,1.05)],**k)
tas(0.40,22.30,tin=dict(type='subj',dur=1.0),label='Tasneem A (subject-first transition)')
add(4.6, clip='IMG_7872',a=30.0,b=34.6,look='mid',z=[(0,1.04),(1,1.12)],mute=True,label='cutaway: she zips the girl')
tas(26.90,36.30,label='Tasneem B')
add(4.0, clip='IMG_7872',a=7.0,b=11.0,look='mid',z=[(0,1.04),(1,1.10)],mute=True,label='cutaway: Tasneem helps the girl choose')
tas(40.30,45.60,label='Tasneem C')
# ---------- 6. DRESSING, the thank-yous spread through it in pairs ----------
_tj=[0]
def th(k,a,b):
    add(b-a, clip=k,a=a,b=b,look='warm',z=[(0,1.04),(1,1.10)],live=0,tin=(W if _tj[0]%2==0 else WL),label='THANKS '+k); _tj[0]+=1
mark('thanks1'); th('IMG_7874',0.00,2.75); th('IMG_7875',0.00,1.50)
mark('dress')
DR=[('IMG_7873',19.0,23.0,LK,'jacket zipped'),('IMG_7878',4.6,8.2,W,'girl shoes'),
    ('IMG_7881',22.0,26.0,WL,'man ties boy shoes'),('IMG_7866',12.0,16.4,B,'wheelchair girl shoes'),
    ('IMG_7878',8.6,11.6,B,'girl shoes, done'),('IMG_7871',15.6,19.2,W,'boy shoes (after the logo)'),
    ('IMG_7913',3.6,6.8,WL,'girl shoes 2'),('IMG_7928',0.4,3.4,B,'jacket ready'),
    ('IMG_7871',21.0,24.0,W,'boy shoes 2'),('IMG_7872',42.0,46.4,D,'she adjusts the jacket'),
    ('IMG_7866',20.4,23.8,W,'wheelchair girl dressed'),('IMG_7881',36.0,39.5,B,'second shoe'),
    ('IMG_7881',52.0,55.6,WL,'boy stands up'),('IMG_7873',26.6,30.0,B,'girl shows her jacket')]
PAIRS=[[('IMG_7869',0.90,2.50),('IMG_7918',2.45,4.25)],[('IMG_7894',0.10,4.05),('IMG_7924',0.00,1.62)],
       [('IMG_7916',3.20,5.80),('IMG_7919',0.00,1.47)],[('IMG_7921',4.45,6.70),('IMG_7912',1.85,2.98)],
       [('IMG_7901',0.00,1.81),('IMG_7893',0.00,3.10)],[('IMG_7904',0.10,2.13),('IMG_7930',0.00,1.95)]]
for i,(k,a,b,t,l) in enumerate(DR):
    if i%2==0: mark('db%d'%(i//2))
    add(b-a, clip=k,a=a,b=b,look='warm',z=[(0,1.04),(1,1.12)],tin=t,label=l)
    if i%2==1 and i//2<len(PAIRS):
        for k2,a2,b2 in PAIRS[i//2]: th(k2,a2,b2)
th('IMG_7911',11.55,13.00)
# ---------- 7. ALL TOGETHER, END CARD ----------
mark('group')
add(5.0, clip='IMG_7933',a=11.25,b=16.25,look='warm',z=[(0,1.02),(1,1.12)],tin=Z,live=-3,label='all the children wave')
add(4.4, clip='IMG_7898',a=1.4,b=5.8,look='warm',z=[(0,1.04),(1,1.12)],tin=D,mute=True,label='girl walks in new clothes')
mark('endcard'); END=M['endcard']
add(7.0, clip='ENDCARD',a=0.0,b=7.0,look='mid',raw=True,tin=D,label='textless seal end card')
TOTAL=_c[0]
VO_AT={1:M['open']+0.45, 2:M['open']+7.0, 3:M['warehouse']+0.8, 4:M['check']+4.5, 5:M['reveal']+1.25,
       6:M['camp']+2.6, 7:M['db0']+0.4, 8:M['db1']+0.5, 9:M['db5']+0.4, 10:M['group']+0.9, 11:M['group']+4.6}
if __name__=='__main__':
    for d in S: print(f"{d['start']:7.2f} {d['dur']:5.2f} {d['clip']:9s} {d.get('label','')}")
    print('marks',M); print('VO',VO_AT); print('total',TOTAL)
