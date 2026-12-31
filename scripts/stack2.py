import os,sys;sys.path.insert(0,'s')
from stack import *
V=z['v'] if 'v' in z else np.full(len(Q),3)
def grp(ids,q,cid):
    X=[]
    for i in ids:
        a=A[i].astype(np.float32);X.append(np.clip(a/max(90,np.percentile(a[14:66,14:66],93)),0,1).astype(np.float32))
    if len(X)>1:
        k=min(len(X),12);pick=np.linspace(0,len(X)-1,k).astype(int);S=np.array([[align(X[a],X[b])[2] if a!=b else 1 for b in pick] for a in pick])
        ref=X[pick[int(np.median(S,1).argmax())]]
    else:ref=X[0]
    for it in range(3):
        al=[align(ref,x) for x in X];s=np.array([a[2] for a in al]);good=s>=(.62 if it<2 else .7)
        if good.sum()>3:good&=s>=np.median(s[good])-.15
        if not good.any():good[s.argmax()]=True
        Y=np.array([shift(X[j],al[j][0],al[j][1]) for j in np.where(good)[0]]);ref=(np.median(Y,0) if len(Y)>=5 else Y.mean(0)).astype(np.float32)
    kp=np.where(good)[0];H=np.sort(np.array([cv2.warpAffine(X[j],np.float32([[U,0,al[j][0]*U+1.5],[0,U,al[j][1]*U+1.5]]),(N,N),flags=cv2.INTER_CUBIC) for j in kp[:40]]),0)
    c=len(H)//5 if len(H)>=5 else 0;hi=H[c:len(H)-c].mean(0)
    return (cid,len(ids),len(kp),float(np.median(s[kp])),float(max(Pp[i] for i in ids)),float(np.median([-al[j][1] for j in kp])),(np.clip(hi,0,1)*255).astype(np.uint8)),[ids[j] for j in range(len(ids)) if not good[j]],[ids[j] for j in kp]
def cls(q):
    ids=sorted(idx[q],key=lambda i:(V[i]==1,-Pp[i]))[:110];out=[];mem={}
    for r in range(4):
        cid=q if r==0 else f'{q}#{r+1}'
        g,rest,kp=grp(ids,q,cid)
        if r==0 or g[2]>=3:out.append(g);mem[cid]=kp
        if len(rest)<3 or (r and g[2]<2):break
        ids=rest
    return out,mem
if __name__=='__main__':
    import json;t=time.time()
    with Pool(4) as po:R=po.map(cls,list(idx),chunksize=10)
    r=[g for a,_ in R for g in a];m={str(k):[int(i) for i in v] for _,d in R for k,v in d.items()}
    np.savez(sys.argv[1],q=[x[0] for x in r],n=[x[1] for x in r],k=[x[2] for x in r],s=[x[3] for x in r],p=[x[4] for x in r],dy=[x[5] for x in r],H=np.array([x[6] for x in r]))
    json.dump(m,open(sys.argv[1]+'.mem','w'),ensure_ascii=False);print(len(r),sum('#' in x[0] for x in r),time.time()-t)
