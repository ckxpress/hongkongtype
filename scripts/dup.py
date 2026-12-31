# find characters whose glyph matches another character's glyph (possible mix-ups)
import sys;sys.path.insert(0,'s')
import label,pickle,numpy as np,cv2,json
from multiprocessing import Pool
G=pickle.load(open(sys.argv[1],'rb'))[0]
def r(c):
    im=np.zeros((256,256),np.uint8);P=[]
    for s in G[c]:
        p=[]
        for o in s:
            if o[0] in 'ML':p.append(o[1])
            else:
                a=np.array(p[-1]);q=[np.array(x) for x in o[1:]]
                p+=[tuple((1-t)**3*a+3*(1-t)**2*t*q[0]+3*(1-t)*t*t*q[1]+t**3*q[2]) for t in (.25,.5,.75,1)]
        p=np.array(p,float);P.append(np.round(np.stack([p[:,0]*.23+13,(880-p[:,1])*.23+13],1)).astype(np.int32))
    cv2.fillPoly(im,P,255);return label.norm(im)
if __name__=='__main__':
    K=sorted(G)
    with Pool(4) as po:M=np.array(po.map(r,K,chunksize=50))
    S=M@M.T;np.fill_diagonal(S,0);iu=np.argwhere(np.triu(S)>float(sys.argv[2]));iu=sorted(iu.tolist(),key=lambda t:-S[t[0],t[1]])
    print(len(iu),' '.join(f'{K[a]}{K[b]}{S[a,b]:.2f}' for a,b in iu[:260]))
    json.dump([(K[a],K[b],float(S[a,b])) for a,b in iu],open('dup.json','w'),ensure_ascii=False)
