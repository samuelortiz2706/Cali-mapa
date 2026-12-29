import numpy as np, json, sys, os, re, time
from PIL import Image
from scipy.optimize import lsq_linear
from medir import puntos
S='../mh/'; V=[];F=[];gr=[];g=''
for l in open(S+'base.obj',encoding='utf8'):
    a=l.split()
    if not a: continue
    if a[0]=='v': V.append([float(x) for x in a[1:4]])
    elif a[0]=='g': g=a[1]
    elif a[0]=='f': F.append([int(x.split('/')[0])-1 for x in a[1:]]); gr.append(g)
V=np.array(V)
def T(n):
    D=np.zeros_like(V)
    for l in open(S+n+'.target',encoding='utf8'):
        a=l.split()
        if len(a)==4 and a[0]!='#': D[int(a[0])]=[float(x) for x in a[1:]]
    return D
CU={'caucasian-male-young': .72,'african-male-young': .08,'asian-male-young': .20,'universal-male-young-averagemuscle-averageweight': .45,'universal-male-young-averagemuscle-maxweight': .25,'universal-male-young-maxmuscle-averageweight': .30}
V0=V+sum(w*T(n) for n,w in CU.items())
top=V0[:13380,1].max(); cab=lambda i:V0[i,1]>top-3.3
K=[];Tz=[]
for f,q in zip(F,gr):
    k=0 if q=='body' else 1 if q in('helper-l-eye','helper-r-eye') else -1
    if k<0 or not all(cab(i) for i in f): continue
    K.append((f[0],f[1],f[2]));Tz.append(k)
    if len(f)==4: K.append((f[0],f[2],f[3]));Tz.append(k)
K=np.array(K);Tz=np.array(Tz); usa=np.unique(K)
MAC=r'(eyebrows|nose-(trans|curve|greek|septum)|[lr]-eye-push|head-scale-depth|head-(triang|inverted|diamond|oval|rect)|caucasian|african|asian|universal|neck|eye-(left|right)|default|base|mouth-(corner|parling|open|retraction|part|upward))'
nom=sorted(f[:-7] for f in os.listdir(S) if f.endswith('.target') and not re.match(MAC,f) and 'head-age' not in f)
par={}
for n in nom: par.setdefault(re.sub('^[lr]-','',n),[]).append(n)
ND=list(par); D=[sum(T(n) for n in par[k]) for k in ND]; D=np.array(D)[:,:,:]
DIST=6.2 # dm de la camara a la cara
def rend(X,pitch,N=640):
    c=X[usa]; cy=(top-1.25); o=np.array([0,cy,X[:13380][:,2][[i for i in usa if i<13380]].max()-.6]); a=np.radians(pitch); R=np.array([[1,0,0],[0,np.cos(a),-np.sin(a)],[0,np.sin(a),np.cos(a)]])
    Y=(X-o)@R.T; f=N*2.0; z=DIST-Y[:,2]; P=np.stack([N/2+f*Y[:,0]/z,N/2-f*Y[:,1]/z,z],1)
    n=np.zeros_like(X); q=np.cross(X[K[:,1]]-X[K[:,0]],X[K[:,2]]-X[K[:,0]])
    for j in range(3): np.add.at(n,K[:,j],q)
    n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12; ze=np.full((N,N),1e9); id_=np.full((N,N),-1); ba=np.zeros((N,N,3))
    for t,(i,j,k) in enumerate(K):
        A,B,C=P[i],P[j],P[k]; x0,x1=int(max(0,min(A[0],B[0],C[0]))),int(min(N-1,max(A[0],B[0],C[0])+1)); y0,y1=int(max(0,min(A[1],B[1],C[1]))),int(min(N-1,max(A[1],B[1],C[1])+1))
        de=(B[1]-C[1])*(A[0]-C[0])+(C[0]-B[0])*(A[1]-C[1])
        if x1<x0 or y1<y0 or de>=-1e-9: continue
        yy,xx=np.mgrid[y0:y1+1,x0:x1+1]; u=((B[1]-C[1])*(xx-C[0])+(C[0]-B[0])*(yy-C[1]))/de; v=((C[1]-A[1])*(xx-C[0])+(A[0]-C[0])*(yy-C[1]))/de; w=1-u-v; zz=u*A[2]+v*B[2]+w*C[2]; m=(u>=-1e-6)&(v>=-1e-6)&(w>=-1e-6)&(zz<ze[y0:y1+1,x0:x1+1])
        if m.any(): ze[y0:y1+1,x0:x1+1][m]=zz[m]; id_[y0:y1+1,x0:x1+1][m]=t; ba[y0:y1+1,x0:x1+1][m]=np.stack([u,v,w],-1)[m]
    h=id_>=0; nn=(n[K[id_[h]]]*ba[h][...,None]).sum(1); pp=(X[K[id_[h]]]*ba[h][...,None]).sum(1); l=np.array([.25,.5,.8]);l/=np.linalg.norm(l); s=.38+.62*np.clip(nn@l,0,1); col=np.tile([205,152,122.],(len(s),1)); e=Tz[id_[h]]==1
    for sg in(1,-1):
        oi=np.unique(K[Tz==1]); oi=oi[X[oi,0]*sg>0]; c0=X[oi].mean(0); m=e&(pp[:,0]*sg>0); r=np.hypot(pp[m][:,0]-c0[0],pp[m][:,1]-c0[1]); col[m]=np.where((r<.062)[:,None],[35,22,16.],[225,218,212.])
        d=~e&(((pp[:,0]-c0[0]*1.05)/.26)**2+((pp[:,1]-c0[1]-.215)/.05)**2<1); col[d]=[50,35,28]
    im=np.full((N,N,3),190.); im[h]=col*np.clip(s,0,1)[:,None]*1.15; return Image.fromarray(np.clip(im,0,255).astype('u1')),P,id_,ba,o,R,f
BROW=set([70,63,105,66,107,55,65,52,53,46,300,293,334,296,336,285,295,282,283,276])
def alinea(a,b,w): # semejanza a->b
    ca=(a*w[:,None]).sum(0)/w.sum(); cb=(b*w[:,None]).sum(0)/w.sum(); A=a-ca;B=b-cb; s=((A*B).sum(1)*w).sum()/((A*A).sum(1)*w).sum(); return s,cb-s*ca
if __name__=='__main__':
    ph,MP=puntos(Image.open(sys.argv[1])); pit=lambda M:np.degrees(np.arcsin(M[2,1])); yaw=lambda M:np.degrees(np.arctan2(-M[2,0],M[0,0])); W=np.zeros(len(ND)); p=0.
    for it in range(6):
        X=V0+np.tensordot(W,D,1); im,P,id_,ba,o,R,f=rend(X,p); L,ML=puntos(im)
        if L is None: im.save('falla.png'); sys.exit('sin cara')
        xy=L[:,:2].round().astype(int).clip(0,639); hy,hx=np.nonzero(id_>=0); tr=np.zeros(len(L),int); bc=np.zeros((len(L),3))
        for i,(x,y) in enumerate(xy):
            if id_[y,x]<0: j=((hx-x)**2+(hy-y)**2).argmin(); y,x=hy[j],hx[j]
            tr[i]=id_[y,x]; bc[i]=ba[y,x]
        p3=(X[K[tr]]*bc[...,None]).sum(1); d=((p3[None,:,:]*[-1,1,1]-p3[:,None,:])**2).sum(-1); mir=d.argmin(1)
        w=np.ones(len(L)); w[list(BROW)]=.0; w[468:]=.5
        for i in list(range(0,17+1))+[33,133,362,263,61,291,4,1,2,98,327,152,148,377,172,397,58,288,132,361,93,323,159,145,386,374,64,294,129,358,48,278,102,331]: w[i]=4 if i not in range(5,17) or i in(13,14) else w[i]
        c=ph[1,0]; a=np.radians(-(np.degrees(np.arctan2(ph[263,1]-ph[33,1],ph[263,0]-ph[33,0])))); Q=ph.copy(); q=Q[:,:2]-Q[1,:2]; Q[:,:2]=q@np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]])
        eje=(Q[[33,133,61,152,10],0]+Q[[263,362,291,152,10],0]).mean()/2; Q[:,0]-=eje; Qm=Q[mir]*[-1,1,1]; Q=(Q+Qm)/2
        s,t=alinea(Q[:,:2],L[:,:2],w); G=np.c_[Q[:,:2]*s+t,Q[:,2]*s]; dz=G[:,2]-L[:,2]; dz-=(dz*w).sum()/w.sum(); r=G[:,:2]-L[:,:2]; e=np.hypot(*r.T)*DIST/f*10
        print(it,'error medio mm(cabeza real) %.2f'%(e[w>0].mean()*1.0),'max %.1f'%e[w>0].max(),'pitch',round(p,1),'dif',round(pit(MP)-pit(ML),1),flush=True); im.save(f'it{it}.png')
        if it==5: break
        p-=0; dp=(pit(MP)-pit(ML)); p+=np.clip(dp,-4,4)*(it<3)*.7
        z=(P[K[tr]][:,:,2]*bc).sum(1); Dl=(D[:,K[tr]]*bc[None,...,None]).sum(2)@R.T; J=np.stack([f*Dl[:,:,0]/z,-f*Dl[:,:,1]/z,-f*Dl[:,:,2]/z*.0+(-Dl[:,:,2]*f/z)],-1)
        pu=(p3-o)@R.T; b2=np.stack([f*pu[:,0]/z,-f*pu[:,1]/z],1); k=np.sqrt(w)
        # columnas extra: escala y traslacion libres
        A=np.concatenate([J[:,:,0].T*k[:,None],J[:,:,1].T*k[:,None],J[:,:,2].T*k[:,None]*.22]); ex=np.zeros((len(A),4)); n=len(w); ex[:n,0]=b2[:,0]*k; ex[n:2*n,0]=b2[:,1]*k; ex[:n,1]=k; ex[n:2*n,2]=k; ex[2*n:,3]=k*.22
        y=np.concatenate([r[:,0]*k,r[:,1]*k,-dz*k*.22]); lam=20.; reg=np.c_[np.eye(len(W))*lam,np.zeros((len(W),4))]
        sol=lsq_linear(np.r_[np.c_[A,ex],reg],np.r_[y,-W*lam],bounds=(np.r_[-W,[-.5,-99,-99,-99]],np.r_[np.maximum(.9-W,1e-6),[.5,99,99,99]])); W=np.clip(W+sol.x[:-4]*.8,0,.9)
    for i,k in enumerate(ND):
        if k in('nose-width3-incr','nose-nostrils-width-incr','nose-scale-horiz-incr'): W[i]*=.7
    p3=((V0+np.tensordot(W,D,1))[K[tr]]*bc[...,None]).sum(1); out={}
    for k,v in zip(ND,W):
        if v>.015:
            for n in par[k]: out[n]=round(float(v),3)
    json.dump(out,open('rasgos.json','w')); np.savez('final.npz',W=W,p=p,L=L,p3=p3,mir=mir); print(len(out),{k:round(float(v),2) for k,v in sorted(zip(ND,W),key=lambda q:-q[1])[:40]})
