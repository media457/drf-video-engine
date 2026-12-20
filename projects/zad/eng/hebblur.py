import cv2,numpy as np
def heb_blur(img,scl=1.0,amt=1.0):
    """soft blur over red/pink product packaging (Hebrew labels): keeps colour, kills legibility"""
    hsv=cv2.cvtColor(img,cv2.COLOR_RGB2HSV)
    h,s,v=hsv[...,0],hsv[...,1],hsv[...,2]
    red=(((h<9)|(h>150))&(s>95)&(v>70)).astype(np.uint8)
    k=max(3,int(9*scl))|1
    reg=cv2.morphologyEx(red,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k*2+1,k*2+1)))
    n,lab,st,_=cv2.connectedComponentsWithStats(reg,8)
    keep=np.zeros_like(reg)
    A=img.shape[0]*img.shape[1]
    for i in range(1,n):
        a=st[i,cv2.CC_STAT_AREA]
        if a>A*0.0008: keep[lab==i]=1
    keep=cv2.dilate(keep,np.ones((k,k),np.uint8))
    m=cv2.GaussianBlur(keep.astype(np.float32),(0,0),3*scl)[...,None]*amt
    b=cv2.GaussianBlur(img,(0,0),5.5*scl)
    return (img*(1-m)+b*m).astype(np.uint8)
