# find glyphs whose extreme edge is a long, exactly straight cut
import pickle,sys
G=pickle.load(open(sys.argv[1],'rb'))[0];out=[]
for ch,g in G.items():
    P=[];S=[]
    for c in g:
        p=None
        for o in c:
            q=o[-1]
            if p and o[0]=='L':S.append((p,q))
            p=q;P.append(q)
        S.append((p,c[0][1]))
    e=[(1,min(p[1] for p in P)),(1,max(p[1] for p in P)),(0,min(p[0] for p in P)),(0,max(p[0] for p in P))];t=0
    for k,v in e:t=max(t,sum(abs(a[1-k]-b[1-k]) for a,b in S if abs(a[k]-v)<=3 and abs(b[k]-v)<=3))
    if t>=45:out.append((t,ch))
out.sort(reverse=True);print(len(out),''.join(c for _,c in out[:120]));open('flat.txt','w').write(''.join(c for _,c in out))
