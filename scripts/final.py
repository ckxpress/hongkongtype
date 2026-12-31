import pickle
G,s=pickle.load(open('g9.pkl','rb'));I=pickle.load(open('g9.pkl.info','rb'))
mv={'撼':'搣','嘛':'痲','幅':'煏'}
if '憭' not in G:mv['燎']='憭'
for a,b in mv.items():G[b]=G.pop(a);I[b]=I.pop(a);s[b]=s.pop(a)
for c in '俞弍羕酉棒楂葫晗燎':G.pop(c,None)
def bb(c):
    P=[p for o in c for p in o[1:]];x=[p[0] for p in P];y=[p[1] for p in P];return min(x),min(y),max(x),max(y)
hit=''
def trim(ch,lo=None,hi=None):   # bits of the next line cut off by the crop edge
    G[ch]=[c for c in G[ch] if not((lo and bb(c)[3]<lo) or (hi and bb(c)[1]>hi))]
Y=lambda ch:(min(bb(c)[1] for c in G[ch]),max(bb(c)[3] for c in G[ch]))
T='噪吱'
x0=min(bb(c)[0] for c in G['噪']);G['噪']=[c for c in G['噪'] if bb(c)[2]>x0+130]
b=max(bb(c)[3] for c in G['吱']);G['吱']=[c for c in G['吱'] if bb(c)[1]<b-60]
for ch in '晞熨凱撩騫瑰':a,b=Y(ch);trim(ch,lo=a+110);T+=ch
for ch in '負凱晞':a,b=Y(ch);trim(ch,hi=b-60)
LIST='葫晞熨負凱鋼撩杉疲伍騫萎篇掌鵰遏恭捺苺曦盔絕伍'
for ch in G:
    while True:
        B=[bb(c) for c in G[ch]]
        if len(B)<2:break
        X0,Y0,X1,Y1=min(b[0] for b in B),min(b[1] for b in B),max(b[2] for b in B),max(b[3] for b in B);e=None
        for i,b in enumerate(B):
            if (b[2]-b[0])*(b[3]-b[1])>26000:continue
            R=[q for j,q in enumerate(B) if j!=i];x0,y0,x1,y1=min(q[0] for q in R),min(q[1] for q in R),max(q[2] for q in R),max(q[3] for q in R)
            gy=max(y0-Y0,0)+max(Y1-y1,0);gx=max(x0-X0,0)+max(X1-x1,0)
            out=b[3]<=y0 or b[1]>=y1 or b[2]<=x0 or b[0]>=x1
            if out and ((gy>15 and (Y1-Y0>975 or ch in LIST)) or (gx>15 and (X1-X0>975 or ch in LIST))):e=i;break
        if e is None:break
        G[ch].pop(e);hit+=ch
    # recentre
    B=[bb(c) for c in G[ch]];x=(min(b[0] for b in B)+max(b[2] for b in B))/2;w=max(b[2] for b in B)-min(b[0] for b in B);y=(min(b[1] for b in B)+max(b[3] for b in B))/2;h=max(b[3] for b in B)-min(b[1] for b in B)
    if ch in hit+T:
        dx=round(500-x) if w>550 else 0;dy=round(380-y) if h>670 else 0
        G[ch]=[[(o[0],)+tuple((p[0]+dx,p[1]+dy) for p in o[1:]) for o in c] for c in G[ch]]
print(len(G),hit);pickle.dump((G,s),open('g10.pkl','wb'));pickle.dump(I,open('g10.pkl.info','wb'))
open('hit.txt','w').write(hit+T)
