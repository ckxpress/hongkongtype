import cv2,numpy as np,glob
def split(f):
    im=cv2.imread(f,0);H,W=im.shape
    ink=(im<130).astype(np.uint8)
    n=cv2.morphologyEx(ink,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    # centre rule: long vertical
    v=cv2.morphologyEx(ink,cv2.MORPH_OPEN,np.ones((35,1),np.uint8))
    cs=v[H//5:4*H//5,int(W*.44):int(W*.55)].sum(0); cs=np.convolve(cs.astype(float),np.ones(9),"same"); c=int(cs.argmax())+int(W*.44)
    cols=v[H//5:4*H//5].sum(0)
    out=[]
    for x0,x1 in((max(60,c-1130),c-8),(c+8,min(W-60,c+1130))):
        s=n[:,x0:x1].copy();s[:,v[H//5:4*H//5,x0:x1].sum(0)>200]=0
        best=None
        for sk in np.arange(-.012,.0121,.002):
            M=np.float32([[1,0,0],[sk,1,-sk*(x1-x0)/2]]);p=cv2.warpAffine(s,M,(x1-x0,H)).sum(1).astype(float)
            q=np.square(np.diff(p)).sum()
            if best is None or q>best[0]:best=(q,sk,M,p)
        _,sk,M,p=best
        g=cv2.warpAffine(im[:,x0:x1],M,(x1-x0,H),flags=cv2.INTER_CUBIC,borderValue=255)
        ps=cv2.GaussianBlur(p[:,None],(1,41),9).ravel()
        pk=[y for y in range(200,H-150) if ps[y]==ps[max(0,y-22):y+23].max() and ps[y]>25]
        out.append((g,pk))
    return c,out
if __name__=='__main__':
    for f in sorted(glob.glob('v3/*'))[10:148:30]:
        c,o=split(f);print(f,c,[(g.shape,len(p),np.median(np.diff(p)),np.diff(p).min(),np.diff(p).max()) for g,p in o])
