import cv2,numpy as np,pickle,sys,collections
sys.path.insert(0,'s');from lines import split
from multiprocessing import Pool
R=40
def job(a):
    f,rows=a;c,cols=split(f);res=[]
    for r in rows:
        _,ci,y,x,q,p=r;g,_=cols[ci]
        G=cv2.copyMakeBorder(g,60,60,80,80,cv2.BORDER_CONSTANT,value=255)
        d=255-G.astype(np.float32);x0=int(round(x))-20+80;y0=y+60
        b=d[y0-30:y0+30,x0-60:x0+60];pr=np.clip(b-90,0,None).sum(0)/165; cs=np.r_[0,np.cumsum(pr)]
        best=None
        for w in(50,):
            for s in range(60-w//2-14,60-w//2+15):
                ink=cs[s+w]-cs[s]; edge=pr[s-4:s+1].sum()+pr[s+w:s+w+4].sum()
                v=ink-2.0*edge-.25*abs(s+w/2-60)
                if best is None or v>best[0]:best=(v,s+w//2,ink)
        cx=x0-60+best[1]
        res.append((r,d[y0-R:y0+R,cx-R:cx+R].astype(np.uint8),cx-80))
    return res
if __name__=='__main__':
    O=[]
    for g in __import__('glob').glob(sys.argv[1]):O+=pickle.load(open(g,'rb'))[0]
    rng=np.random.default_rng(0);cl=collections.defaultdict(list)
    for o in O:cl[o[4]].append(o)
    vol=lambda f:1 if f.startswith('p1') else 2 if f.startswith('q2') else 3
    O=[o for l in cl.values() for o in sorted(l,key=lambda o:(vol(o[0])==1,o[5]<.8,rng.random()))[:160]]
    by=collections.defaultdict(list)
    for r in O:by[r[0]].append(r)
    C=collections.Counter(o[4] for o in O);print(len(O),len(C),[sum(v>=n for v in C.values()) for n in(1,2,3,5,10,30)])
    with Pool(4) as po:R_=[x for l in po.imap_unordered(job,sorted(by.items())) for x in l]
    np.savez(sys.argv[2],A=np.array([x[1] for x in R_]),q=np.array([x[0][4] for x in R_]),p=np.array([x[0][5] for x in R_]),ln=np.array([f'{x[0][0]}|{x[0][1]}|{x[0][2]}' for x in R_]),cx=np.array([x[2] for x in R_]),v=np.array([vol(x[0][0]) for x in R_]))
