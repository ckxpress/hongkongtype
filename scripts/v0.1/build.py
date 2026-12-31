import json,numpy as np,cv2,potrace,time,pickle
from multiprocessing import Pool
z=np.load('stack.npz');q=list(z['q']);H=z['H'];dy=z['dy'];K=z['k'];R=json.load(open('ver.json'));r={x[0]:x for x in R}
drop=set('烏很让响慨噌扫悝惶掉啥晗寻脸妮忐瞧剖废脍宽弟戈喉籠啤蹼哈観籤標参篇泽楂屡壮残癫雑类虑爱数银静视寛黄虚嘔彀檀簿剩')-set('簿剩嘔')
keep=set('無乎恤爲簿别揸誚污凶卜即僞攔勻枳綉揚牽嘔剩净')
rel={'噜':'嘅','柴':'榮','佰':'佢','也':'乜','雨':'兩','黄':'黃','内':'內','产':'產','産':'產','靓':'靚','盗':'盜','韧':'刧','横':'橫','争':'爭','聨':'聯','绑':'綁','装':'裝','毁':'毀','寛':'寬'}
src={}
for c,x in r.items():
    if x[3]<3:continue
    if c in rel:
        t=rel[c]
        if not(t in r and r[t][3]>=x[3] and r[t][0]==r[t][1]):src[t]=c
    elif c in drop:continue
    elif x[0]==x[1] or c in keep:src.setdefault(c,c)
E=55*4;SC=1000/E;DES=-120
def tr(a):
    t,c=a;i=q.index(c);h=H[i].astype(np.float32)/255
    h=h+.45*(h-cv2.GaussianBlur(h,(0,0),4));h=cv2.GaussianBlur(h,(0,0),1.2);b=(h>.52).astype(np.uint8)
    n,l,st,ce=cv2.connectedComponentsWithStats(b,connectivity=8)
    m=np.zeros_like(b)
    for j in range(1,n):
        x,y,w,hh,ar=st[j];cx,cy=ce[j]
        if ar<45:continue
        ins=max(0,min(x+w,280)-max(x,40))*max(0,min(y+hh,276)-max(y,44))/(w*hh)
        if ins<.8 or not(52<cy<268 and 46<cx<274):continue
        m[l==j]=1
    if m.sum()<300:return t,None
    ys,xs=np.where(m);w=xs.max()-xs.min();hh=ys.max()-ys.min()
    ox=(xs.max()+xs.min())/2; oy=(ys.max()+ys.min())/2 if hh>150 else 160+dyc(i)
    P=potrace.Bitmap(m==0).trace(turdsize=30,alphamax=1.0,opttolerance=.3)
    f=lambda p:(round((p.x-ox)*SC+500),round((oy-p.y)*SC+380))
    out=[]
    for c_ in P:
        s=[('M',f(c_.start_point))]
        for g in c_.segments:
            s+= [('L',f(g.c)),('L',f(g.end_point))] if g.is_corner else [('C',f(g.c1),f(g.c2),f(g.end_point))]
        out.append(s)
    return t,out
tall=[]
for i in range(len(q)):
    if K[i]>=8:
        b=H[i][44:276,60:260]>128;y=np.where(b.any(1))[0]
        if len(y) and y[-1]-y[0]>165:tall.append(44+(y[-1]+y[0])/2-160+dy[i]*4)
base=float(np.median(tall))
def dyc(i):return base-dy[i]*4
if __name__=='__main__':
    t=time.time();print(len(src),'base',base,np.std(tall))
    with Pool(4) as po:G=dict(po.map(tr,sorted(src.items()),chunksize=16))
    print('empty',[k for k,v in G.items() if not v]);G={k:v for k,v in G.items() if v}
    pickle.dump((G,src),open('glyphs.pkl','wb'));print(len(G),time.time()-t)
