import numpy as np, cv2, sys
from PIL import Image
from scipy.interpolate import LinearNDInterpolator
from medir import puntos
import ajusta as A
from scipy.optimize import linear_sum_assignment
d=np.load('final.npz'); X=A.V0+np.tensordot(d['W'],A.D,1); p3=d['p3']; Lr=d['L']; _c=(Lr[[33,133,61],0].sum()+Lr[[263,362,291],0].sum())/6; _u=np.c_[Lr[:,0]-_c,Lr[:,1],Lr[:,2]*.7]; mir=linear_sum_assignment(((_u[:,None]*[-1,1,1]-_u[None])**2).sum(-1))[1]
cu=[i for f,q in zip(A.F,A.gr) if q=='body' for i in f]; piso=X[cu][:,1].min(); esc=1.76/(X[cu][:,1].max()-piso)
pm=np.c_[p3[:,0]*esc,(p3[:,1]-piso)*esc]; _a=pm.copy(); pm=(pm+pm[mir]*[-1,1])/2; pm[[13,14]]=_a[[13,14]]*[0,1]; INT=[78,191,80,81,82,312,311,310,415,308,324,318,402,317,87,178,88,95]; VAL=np.array([i for i in range(468) if i not in INT])
W_,H_=512,640; x0,x1,y1,y0=-.088,.088,1.735,1.515 # marco en metros
gx,gy=np.meshgrid(np.linspace(x0,x1,W_),np.linspace(y1,y0,H_)); px=lambda q:np.c_[(q[:,0]-x0)/(x1-x0)*W_,(y1-q[:,1])/(y1-y0)*H_]
Q=px(pm).astype(np.float32); OV=[10,338,297,332,284,251,389,356,454,323,361,288,397,365,379,378,400,377,152,148,176,149,150,136,172,58,132,93,234,127,162,21,54,103,67,109]
OJO=[[33,246,161,160,159,158,157,173,133,155,154,153,145,144,163,7],[362,398,384,385,386,387,388,466,263,249,390,373,374,380,381,382]]; CEJA=[[70,63,105,66,107,55,65,52,53,46],[300,293,334,296,336,285,295,282,283,276]]; _A=np.c_[Lr[:,:2],np.ones(len(Lr))]; mal=[]
for i in range(468):
    j=np.argsort(((Lr[:,:2]-Lr[i,:2])**2).sum(1))[1:15]; M=np.linalg.lstsq(_A[VAL[:0].tolist()+j.tolist()],np.median(np.stack([Q[j]]),0),rcond=None)[0]; mal.append(np.hypot(*(_A[i]@M-Q[i])))
print('doblados',[i for i in VAL if mal[i]>5]); VAL=np.array([i for i in VAL if mal[i]<=5])
LAB=[61,185,40,39,37,0,267,269,270,409,291,375,321,405,314,17,84,181,91,146]
def masc(l,gr=0,bl=0):
    m=np.zeros((H_,W_),np.uint8); cv2.fillPoly(m,[Q[l].round().astype(np.int32)],255)
    if gr: m=(cv2.dilate if gr>0 else cv2.erode)(m,np.ones((abs(gr),)*2,np.uint8))
    m=m/255.; return cv2.GaussianBlur(m,(0,0),bl) if bl else m
oval=masc(OV); feat=np.clip(sum(masc(c,17) for c in OJO)+sum(masc(c,17) for c in CEJA)+masc(LAB,13),0,1)
def hoja(f,sg):
    im=np.array(Image.open(f).convert('RGB')); L,_=puntos(Image.fromarray(im)); I=LinearNDInterpolator(Q[VAL],L[VAL,:2],fill_value=-1); m=I(np.c_[np.arange(W_*H_)%W_,np.arange(W_*H_)//W_]).reshape(H_,W_,2).astype(np.float32)
    w=cv2.remap(im,m[...,0],m[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(float); v=(m[...,0]>=0)*1.; lin=(w/255)**2.2
    k=v*(1-feat)*cv2.erode(oval,np.ones((9,9))); lo=np.stack([cv2.GaussianBlur(lin[...,c]*k,(0,0),sg)/(cv2.GaussianBlur(k,(0,0),sg)+1e-4) for c in range(3)],-1); return w,lin/(lo+1e-3),v,np.median(lin[k>.5],0)
R=[hoja(f,s) for f,s in ((sys.argv[1],26),(sys.argv[2],15))]; print('tonos',[np.round(r[3],3) for r in R])
sim=lambda a:(a+a[:,::-1])/2
rel=sim(R[0][1])*.6+sim(R[1][1])*.4; v=np.minimum(R[0][2],R[1][2]); v=v*v[:,::-1]
# piel fuera de rasgos: sin manchas, solo textura suave
suav=np.stack([cv2.bilateralFilter(rel[...,c].astype(np.float32),13,.12,9) for c in range(3)],-1); fm=np.clip(cv2.GaussianBlur(feat,(0,0),5),0,1)[...,None]; rel=suav*(1-fm)+rel*fm
lum=rel.mean(-1,keepdims=True); col=1+(rel/(lum+1e-4)-1)*.7*1.; rel=np.where(fm>.5,rel,lum*col)
ce=cv2.GaussianBlur(sum(masc(c,9) for c in CEJA).clip(0,1),(0,0),3)[...,None]; rel=rel*(1-ce)+ce*np.minimum(rel,1)**1.7*np.array([1.05,.95,.88]); lb=masc(LAB,0,2)[...,None]; rel=rel*(1-.20*lb)
oj=sum(masc(c,3,1.2) for c in OJO).clip(0,1)[...,None]; rel=rel*(1-oj)+.16*oj
al=cv2.GaussianBlur(cv2.erode(oval*v,np.ones((61,61))),(0,0),17); al=np.maximum(al,cv2.GaussianBlur(np.maximum(sum(masc(c,25) for c in CEJA),sum(masc(c,31) for c in OJO)).clip(0,1),(0,0),6)*(v>0)); al[al<.02]=0
# la frente bajo el cachumbo no sirve: se corta sobre las cejas
yt=Q[[66,105,296,334],1].min(); yy=np.arange(H_)[:,None]; al=al*np.clip((yy-(yt-26))/22,0,1)
rel=1+(rel-1)*al[...,None]; out=(np.clip(rel/1.6,0,1)**(1/2.2)*255).round().astype(np.uint8); Image.fromarray(out).save('cara.webp',quality=88); Image.fromarray(out).save('cara.png')
import os; print('KB',os.path.getsize('cara.webp')/1024); Image.fromarray(np.hstack([R[0][0],R[1][0],np.clip(rel*np.array([.52,.30,.20]),0,1)**(1/2.2)*255]).clip(0,255).astype(np.uint8)).save('tex.jpg')
