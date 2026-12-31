# one real printing per character: choose, clean, trace. usage: build2.py crops.npz stack.npz ver.json out.pkl [chars]
import sys;sys.path.insert(0,'s')
from pick import *
import json,pickle,time,os
from multiprocessing import Pool
cr,st,mapf,outf=sys.argv[1:5];only=set(sys.argv[5]) if len(sys.argv)>5 else None
if only and os.path.exists(sys.argv[5]):only=set(open(sys.argv[5]).read())
z=np.load(cr);A=z['A'];Q=z['q'];Pp=z['p'];Vv=z['v'] if 'v' in z else np.full(len(Q),3)
K=np.load(st);kq={c:i for i,c in enumerate(K['q'])};H=K['H'];kdy=K['dy']
src=json.load(open(mapf))   # char -> stack class
if only:src={c:s for c,s in src.items() if c in only}
idx={}
for i,q in enumerate(Q):idx.setdefault(q,[]).append(i)
import os
MEM=json.load(open(st+'.mem')) if os.path.exists(st+'.mem') else {}
E=55*U;SC=1000/E
def center(i):
    m=H[i][44:276,60:260]>128;y=np.where(m.any(1))[0]
    return None if not len(y) else (44+(y[-1]+y[0])/2-160+kdy[i]*4,y[-1]-y[0])
BASE=float(np.median([c[0] for c in (center(i) for i in range(len(H)) if K['k'][i]>=8) if c and c[1]>165]))
import label
from PIL import Image,ImageDraw,ImageFont
_F=ImageFont.truetype(label.FN,72);_F2=ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',72);_c={}
from fontTools.ttLib import TTFont
_CM=TTFont(label.FN).getBestCmap()
def ref(ch):
    if ch not in _c:_c.clear();im=Image.new('L',(100,110));ImageDraw.Draw(im).text((14,8),ch,font=_F if ord(ch) in _CM else _F2,fill=255);_c[ch]=label.norm(np.array(im))
    return _c[ch]
def tidy(m,ch):
    """try several ways of dropping neighbour bits; keep the least cut one that best matches the character's structure"""
    n,l,s_,ce=cv2.connectedComponentsWithStats(m.astype(np.uint8),connectivity=8);tot=m.sum()
    if tot==0:return m,0
    q=cv2.resize(l.astype(np.float32),None,fx=.4,fy=.4,interpolation=cv2.INTER_NEAREST).astype(int);r=ref(ch);best=None;seen={}
    def cut(al,lim,k):
        al=list(al)
        while len(al)>1:
            a=min(s_[j][k] for j in al);b=max(s_[j][k]+s_[j][k+2] for j in al)
            if b-a<=lim*U:break
            e=[j for j in al if s_[j][k]==a or s_[j][k]+s_[j][k+2]==b];al.remove(max(e,key=lambda j:abs(ce[j][k]-40*U)-s_[j][4]/tot*20*U))
        return al
    yy,xx=np.where(m);ey=(yy.max()-yy.min())/U;ex=(xx.max()-xx.min())/U
    for ly in(99,58,55,52,48) if ey>54.5 else(99,):
        for lx in(99,58,55,52) if ex>54.5 else(99,):
            al=tuple(cut(cut(range(1,n),ly,1),lx,0))
            for bx in((0,1) if ey>54.5 or ex>54.5 else (0,)):
                if (al,bx) in seen:continue
                seen[al,bx]=1;o=np.isin(q,al)
                if bx:
                    if ly<99:continue
                    
                    if ey>54.5:o[:int(12*4)]=0;o[int(68*4):]=0
                    if ex>54.5:o[:,:int(12*4)]=0;o[:,int(68*4):]=0
                if not o.any():continue
                v=float(label.norm(o.astype(np.uint8)*255)@r)-.02*(n-1-len(al))**.5-.25*(1-o.sum()/max(1,(q>0).sum()))-.04*bx
                if best is None or v>best[0]+.004:best=(v,al,bx)
    v,al,bx=best;o=np.isin(l,al)
    if bx:
        h=12*U
        if ey>54.5:o[:h]=0;o[-h:]=0
        if ex>54.5:o[:,:h]=0;o[:,-h:]=0
    return o,v
def glyph(a):
    ch,cl=a;i=kq[cl];T=cv2.resize(H[i].astype(np.float32)/255,(80,80),interpolation=cv2.INTER_AREA)
    M=MEM.get(cl) or idx[cl.split('#')[0]];ids=[j for j in M if Vv[j]!=1];ids=ids if len(ids)>=2 else M
    ids=sorted(ids,key=lambda j:-Pp[j])[:60]
    F=[feat(A[j],T) for j in ids];S=rank(F)
    if any(f['s']>.7 for f in F):S=np.where([f['s']>.7 for f in F],S,-9)
    t=cv2.resize(T,None,fx=U,fy=U,interpolation=cv2.INTER_CUBIC);near=nd.binary_dilation(t>.42,iterations=int(1.6*U));res=None
    for r_,b_ in enumerate(np.argsort(-S)[:6]):
        b_=int(b_)
        if r_ and S[b_]<S.max()-.6:break
        f=F[b_];b=shift(norm(A[ids[b_]]),f['dx'],f['dy']);m=up(b)>.57
        for wide in(0,1):
            if wide:   # template itself may be cut: trust the print alone, inside its own cell
                if res[0]>.8:break
                N=np.zeros_like(m);N[11*U:69*U,11*U:69*U]=1
            else:N=near
            n,l,s_,ce=cv2.connectedComponentsWithStats(m.astype(np.uint8),connectivity=8);keep=np.zeros_like(m)
            for j in range(1,n):
                ar=s_[j][4]
                if ar<U*U*1.6:continue
                c=l==j
                if (c&N).sum()/ar<.75:
                    if (c&N&((t>.5)|(wide==1))).sum()>U*U*6:keep|=c&N
                    continue
                keep|=c
            keep,v=tidy(keep,ch)
            if res is None or v>res[0]+.03+.02*(r_>0):res=(v,b_,keep,f,wide)
        if res[0]>.8:break
    v,b_,keep,f,wide=res
    for _ in range(12):   # specks and rules hanging outside the body
        n,l,s_,ce=cv2.connectedComponentsWithStats(keep.astype(np.uint8),connectivity=8);tot=keep.sum();hit=0
        for j in range(1,n):
            if n<3 or s_[j][4]>.05*tot:continue
            for k in(0,1):
                O=[i_ for i_ in range(1,n) if i_!=j];a=min(s_[i_][k] for i_ in O);b=max(s_[i_][k]+s_[i_][k+2] for i_ in O);A_=min(a,s_[j][k]);B_=max(b,s_[j][k]+s_[j][k+2])
                if B_-A_>53.5*U and (B_-A_)-(b-a)>1.5*U:hit=j
            if hit:break
        if not hit:break
        keep&=l!=hit
    if keep.sum()<800:return ch,None
    ys,xs=np.where(nd.binary_opening(keep,iterations=3));hh=(ys.max()-ys.min())/U;ww=(xs.max()-xs.min())/U
    ox=(xs.max()+xs.min())/2 if ww>30 else 40*U
    oy=(ys.max()+ys.min())/2 if hh>37 else 40*U-(kdy[i]*4-BASE)*U/4
    f=dict(f,v=v,hh=hh,ww=ww,wide=wide)
    P=paths(keep,.75,.25,turd=int(U*U*.35));fm=lambda p:(round((p.x-ox)*SC+500),round((oy-p.y)*SC+380));out=[]
    for c_ in P:
        s=[('M',fm(c_.start_point))]
        for g in c_.segments:s+=[('L',fm(g.c)),('L',fm(g.end_point))] if g.is_corner else [('C',fm(g.c1),fm(g.c2),fm(g.end_point))]
        out.append(s)
    return ch,(out,int(ids[b_]),float(S[b_]),f)
if __name__=='__main__':
    t=time.time()
    with Pool(4) as po:R=dict(po.map(glyph,sorted(src.items()),chunksize=8))
    G={c:r[0] for c,r in R.items() if r};info={c:r[1:] for c,r in R.items() if r}
    pickle.dump((G,src),open(outf,'wb'));pickle.dump(info,open(outf+'.info','wb'));print(len(G),'empty',[c for c,r in R.items() if not r],'low',''.join(c for c,v in sorted(info.items(),key=lambda x:x[1][1])[:60]),time.time()-t)
