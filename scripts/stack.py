import cv2,numpy as np,collections,sys,time
from multiprocessing import Pool
import os
z=np.load(os.environ.get('CROPS','crops.npz'));A=z['A'];Q=z['q'];Pp=z['p']
U=4;N=80*U
w1=cv2.getGaussianKernel(80,19)@cv2.getGaussianKernel(80,19).T; w1/=w1.max()
idx=collections.defaultdict(list)
for i,q in enumerate(Q):idx[q].append(i)
def ncc(a,b):
    a=a-a.mean();b=b-b.mean();return float((a*b).sum()/np.sqrt((a*a).sum()*(b*b).sum()+1e-6))
def shift(a,dx,dy):return cv2.warpAffine(a,np.float32([[1,0,dx],[0,1,dy]]),(80,80),flags=cv2.INTER_CUBIC)
def align(ref,b):   # shift b to ref; +-8px search with subpixel
    t=ref[14:66,14:66];r=cv2.matchTemplate(b,t,cv2.TM_CCOEFF_NORMED)[6:23,6:23]
    y,x=np.unravel_index(r.argmax(),r.shape);s=r[y,x];fx=fy=0
    if 0<x<16:
        l,m,h=r[y,x-1:x+2];fx=.5*(l-h)/(l-2*m+h-1e-9)
    if 0<y<16:
        l,m,h=r[y-1:y+2,x];fy=.5*(l-h)/(l-2*m+h-1e-9)
    return 8-(x+fx),8-(y+fy),s
def one(q):
    ids=sorted(idx[q],key=lambda i:-Pp[i])[:60]
    X=[]
    for i in ids:
        a=A[i].astype(np.float32);X.append(np.clip(a/max(90,np.percentile(a[14:66,14:66],93)),0,1))
    if len(X)>1:
        k=min(len(X),9);S=np.zeros((k,k))
        for a in range(k):
            for b in range(k):
                if a!=b:S[a,b]=align(X[a],X[b])[2]
        ref=X[int(np.median(S+np.eye(k)*0,1).argmax())]
    else: ref=X[0]
    for it in range(3):
        al=[align(ref,x) for x in X];s=np.array([a[2] for a in al]);th=.6 if it<2 else .68
        keep=[j for j in range(len(X)) if s[j]>=max(th,np.median(s)-.15)] or [int(s.argmax())]
        Y=np.array([shift(X[j],al[j][0],al[j][1]) for j in keep]);ref=(np.median(Y,0) if len(Y)>=5 else Y.mean(0)).astype(np.float32)
    # high-res stack
    H=[cv2.warpAffine(X[j],np.float32([[U,0,al[j][0]*U+1.5],[0,U,al[j][1]*U+1.5]]),(N,N),flags=cv2.INTER_CUBIC) for j in keep]
    H=np.sort(np.array(H),0);c=len(H)//5 if len(H)>=5 else 0;hi=H[c:len(H)-c].mean(0)
    dy=float(np.median([-al[j][1] for j in keep]))
    return q,len(X),len(keep),float(np.median(s)),float(max(Pp[i] for i in ids)),dy,(np.clip(hi,0,1)*255).astype(np.uint8)
if __name__=='__main__':
    ln=z['ln'];cx=z['cx'];g=[]
    for a in range(len(ln)-1):
        if ln[a]==ln[a+1]:g.append(cx[a+1]-cx[a])
    g=np.array(g);print(np.histogram(g,bins=np.arange(44,80,2)))
    t=time.time()
    with Pool(4) as po:r=po.map(one,list(idx),chunksize=20)
    np.savez('stack.npz',q=[x[0] for x in r],n=[x[1] for x in r],k=[x[2] for x in r],s=[x[3] for x in r],p=[x[4] for x in r],dy=[x[5] for x in r],H=np.array([x[6] for x in r]));print(time.time()-t,len(r))
