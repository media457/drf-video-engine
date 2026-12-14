import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) if '__file__' in dir() else '.')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','engine'))
from paths import *
from PIL import Image, ImageFilter
import numpy as np
S=Image.open(BRAND+'end-logo.png').convert('RGBA')
a=np.array(S,float)/255; R,G,B,A=a[...,0],a[...,1],a[...,2],a[...,3]
h,w=A.shape; print(w,h)
def M(m): return Image.fromarray((np.clip(m,0,1)*255).astype(np.uint8))
def arr(im): return np.array(im,float)/255
minc=np.minimum(np.minimum(R,G),B)
white=np.clip((minc-0.45)/0.35,0,1)*A          # soft whiteness
sil=(A>0.5).astype(float)
inner=arr(M(sil).filter(ImageFilter.MinFilter(25)))
sila=arr(M(A).filter(ImageFilter.GaussianBlur(0.8)))
outer=sila*(1-arr(M(inner).filter(ImageFilter.GaussianBlur(1.0))))
outline=outer
hands=white*inner
# remove tiny specks: keep pixels whose local neighbourhood has hand mass
dens=arr(M(hands).filter(ImageFilter.BoxBlur(6)))
hands=hands*(dens>0.12)
# split hands by diagonal line
yy,xx=np.mgrid[0:h,0:w]
left=(xx < w*0.47)
hL=hands*left; hR=hands*(~left)
# fill: inpaint white zones (dilated) with surrounding red
bad=arr(M((white>0.03).astype(float)).filter(ImageFilter.MaxFilter(31)))
good=(1-bad)*sil
col=a[...,:3]
out=col.copy()
acc=np.zeros_like(col); wacc=np.zeros((h,w))
filled=good.copy(); cur=col*good[...,None]
for r in [3,6,12,24,48,96]:
    num=np.stack([arr(M(cur[...,c]).filter(ImageFilter.GaussianBlur(r))) for c in range(3)],-1)
    den=arr(M(filled).filter(ImageFilter.GaussianBlur(r)))
    est=num/np.maximum(den,1e-4)[...,None]
    need=(filled<0.5)&(den>0.02)
    cur[need]=est[need]; filled=np.where(need,1.0,filled)
fillc=np.where(good[...,None]>0.5,col,cur)
sm=np.stack([arr(M(fillc[...,c]).filter(ImageFilter.GaussianBlur(22))) for c in range(3)],-1)
bw=arr(M(bad).filter(ImageFilter.GaussianBlur(10)))[...,None]
fillc=fillc*(1-bw)+sm*bw
# soften the seam
fa=arr(M(sil).filter(ImageFilter.MinFilter(9)).filter(ImageFilter.GaussianBlur(1.5)))
F=np.dstack([fillc,fa])
def save(rgba,name):
    im=Image.fromarray((np.clip(rgba,0,1)*255).astype(np.uint8),'RGBA').crop((206,72,1079,828)).resize((495,428),Image.LANCZOS)
    im.save(BUILD+'mo/'+''+name)
ones=np.ones((h,w,3))
save(F,'N_fill.png')
save(np.dstack([ones,outline]),'N_outline.png')
save(np.dstack([ones,hL]),'N_handL.png')
save(np.dstack([ones,hR]),'N_handR.png')

save(a,'N_orig.png')
