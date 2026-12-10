import os as _os; _HERE=_os.path.dirname(_os.path.abspath(__file__)); _W=_os.environ.get('NASEEM_WORK','/home/user/naseem'); _F=_os.environ.get('NASEEM_FOOTAGE','/mnt/user-data/uploads/بركس-20261209T110546Z-1-001'); _FONT=_os.environ.get('THMANYAH_BOLD','/mnt/user-data/uploads/Fonts/thmanyahserifdisplay-Bold.otf')
# Al-Naseem v1 timeline (video seconds). VO placement: part1 vo[0:15.4]@0.8, part2 vo[15.4:38.6]@18.0, girl 9759 1.5-5.5 @42.4, part3 vo[38.6:]@48.8
VO_PARTS=[(0.0,15.4,0.8),(15.4,38.6,18.0),(38.6,54.0,48.8)]
GIRL=('IMG_9759',1.5,5.5,42.4)
END=64.6
S=[]
def add(start,end,**d):
    d['start']=start; d['dur']=end-start; S.append(d)
G='٢٠٢٦١٢٠٦_'
# ACT 1  cold
add(0.0,2.9, clip=G+'١٥٢٥٠٧',a=0.0,b=3.0,look='cold',z=[(0,1.08),(1,1.18)],y=[(0,0),(1,-10)],fade_in=0.7)
add(2.9,5.0, clip='IMG_9688',a=0.0,b=3.0,look='cold',z=[(0,1.2),(1,1.06)],yaw=[(0,-5),(1,4)],pitch=[(0,2),(1,-1)],tin={'type':'dissolve','dur':0.5})
add(5.0,7.6, clip=G+'١٥٣٦٤٧',a=1.1,b=3.0,look='cold',z=[(0,1.06),(1,1.16)],tin={'type':'dissolve','dur':0.4})
add(7.6,10.3, clip='IMG_9725',a=4.2,b=6.9,look='cold',z=[(0,1.05),(1,1.22)],y=[(0,0),(1,60)],yaw=[(0,2),(1,-2)])
add(10.3,12.8, clip='IMG_9701',a=0.3,b=2.8,look='cold',z=[(0,1.1),(1,1.04)],tin={'type':'dissolve','dur':0.4})
add(12.8,15.2, clip='IMG_9694',a=0.0,b=2.4,look='cold',z=[(0,1.04),(1,1.12)])      # position match-cut (child centred, same scale)
add(15.2,18.0, clip='IMG_9738',a=1.5,b=4.3,look='cold',z=[(0,1.12),(1,1.24)],y=[(0,0),(1,-40)],tin={'type':'dip','dur':0.6})
# ACT 2  work (cold -> mid)
add(18.0,20.0, clip=G+'١٤٢١٣٩',a=0.0,b=3.8,look=('cold','mid'),z=[(0,1.06),(1,1.14)],ramp=[(0,0),(0.45,0.7),(1,1)],tin={'type':'dip','dur':0.5})
add(20.0,21.4, clip=G+'١٤٢١٥٦',a=0.3,b=2.5,look='mid',z=[(0,1.05),(1,1.25)],ramp=[(0,0),(1,1)])   # bag covers lens = wipe
add(21.4,23.6, clip='IMG_9692',a=0.0,b=1.9,look='mid',z=[(0,1.18),(1,1.08)],yaw=[(0,4),(1,-3)])
add(23.6,26.0, clip='IMG_9738',a=17.0,b=19.4,look='mid',z=[(0,1.08),(1,1.16)])
add(26.0,29.9, clip='IMG_9738',a=22.0,b=71.0,tl=12.6,stab=True,key='tl9738',look=('mid','warm'),z=[(0,1.14),(1,1.2)])
add(29.9,32.5, clip='IMG_9698',a=1.0,b=3.6,look='mid',z=[(0,1.1),(1,1.22)],yaw=[(0,-5),(1,3)],pitch=[(0,3),(1,0)],tin={'type':'dissolve','dur':0.35})
add(32.5,34.0, clip=G+'١٥٥٣١٧',a=0.2,b=1.7,look='mid',z=[(0,1.12),(1,1.18)])
add(34.0,35.4, clip=G+'١٦٠٥٤١',a=0.8,b=2.2,look='mid',z=[(0,1.18),(1,1.12)])              # action match: sock -> sock
add(35.4,37.2, clip='IMG_9723',a=8.4,b=10.2,look=('mid','warm'),z=[(0,1.1),(1,1.18)],yaw=[(0,-3),(1,2)])  # -> shoe
add(37.2,38.2, clip='IMG_9713',a=0.5,b=1.5,look='mid',z=[(0,1.06),(1,1.1)])
add(38.2,40.6, clip='IMG_9713',a=6,b=120,tl=47.5,stab=True,key='tl9713b',look=('mid','warm'),z=[(0,1.1),(1,1.18)])
add(40.6,42.4, clip='IMG_9713',a=120.0,b=122.0,look='warm',z=[(0,1.18),(1,1.3)])
# girl speaks (live audio)
add(42.4,46.4, clip='IMG_9759',a=1.5,b=5.5,look='warm',z=[(0,1.06),(1,1.12)],tin={'type':'dissolve','dur':0.3})
add(46.4,48.6, clip='IMG_9710',a=3.6,b=5.9,look='warm',z=[(0,1.04),(1,1.14)])
# ACT 3 warm
add(48.6,51.0, clip='IMG_9780',a=11.0,b=14.6,look='warm',z=[(0,1.06),(1,1.12)],ramp=[(0,0),(0.3,0.45),(1,1)])
add(51.0,51.8, clip='IMG_9738',a=1.5,b=2.3,look='cold',z=[(0,1.14),(1,1.16)])               # before
add(51.8,54.3, clip='IMG_9739',a=30.8,b=33.3,look='warm',z=[(0,1.12),(1,1.2)])              # after (same girl)
add(54.3,56.0, clip='IMG_9757',a=5.6,b=7.3,look='warm',z=[(0,1.06),(1,1.1)],roll=[(0,0),(1,-2)])
add(56.0,58.4, clip='IMG_9759',a=12.4,b=13.7,look='warm',z=[(0,1.1),(1,1.18)],roll=[(0,2),(1,0)])   # match on twirl
add(58.4,END, clip=G+'١٦٠٥٤١',a=4.4,b=10.4,look='warm',z=[(0,1.05),(1,1.16)],ramp=[(0,0),(0.5,0.55),(1,1)],fade_out=1.2)
