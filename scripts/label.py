import cv2,numpy as np,onnxruntime as ort,json,sys,glob,opencc
from PIL import Image,ImageDraw,ImageFont
from multiprocessing import Pool
Z=np.load('stack_all.npz');q=Z['q'];H=Z['H'];k=Z['k'];sel=np.where(k>=2)[0]
FN=(glob.glob('nf/**/*400*.ttf',recursive=True)+['/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'])[0]
def norm(a):
    ys,xs=np.where(a>110)
    if len(ys)<20:return np.zeros(972,np.float32)
    y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1;h,w=y1-y0,x1-x0
    if h<.45*w:c=(y0+y1)//2;y0=max(0,c-w//2);y1=y0+w
    elif w<.45*h:c=(x0+x1)//2;x0=max(0,c-h//2);x1=x0+h
    b=cv2.resize(a[y0:y1,x0:x1],(56,56),interpolation=cv2.INTER_AREA).astype(np.float32)/255
    v=np.concatenate([cv2.resize(cv2.GaussianBlur(np.abs(t),(0,0),2.2),(18,18)).ravel() for t in(cv2.Sobel(b,5,1,0),cv2.Sobel(b,5,0,1))]+[cv2.resize(cv2.GaussianBlur(b,(0,0),2),(18,18)).ravel()*2]);v-=v.mean();return v/(np.linalg.norm(v)+1e-9)
def inst(i):
    h=H[i].copy();m=np.zeros_like(h);m[38:282,38:282]=1;h=h*m
    n,l,s,c=cv2.connectedComponentsWithStats((h>100).astype(np.uint8))
    for j in range(1,n):
        x,y,w,hh,a=s[j]
        if (y<=39 or y+hh>=281 or x<=39 or x+w>=281) and a<900:h[l==j]=0
    return norm(h)
def ocr(a):
    o=ort.SessionOptions();o.intra_op_num_threads=1;S=ort.InferenceSession('m/rapidocr/models/PP-OCRv6_rec_small.onnx',o);ch=['']+S.get_modelmeta().custom_metadata_map['character'].splitlines()+[' '];out=[]
    for s in range(0,len(a),64):
        im=[]
        for i in a[s:s+64]:
            c=np.full((48,96),255,np.uint8);c[3:45,27:69]=cv2.resize(255-H[i][36:284,36:284],(42,42),interpolation=cv2.INTER_AREA);im.append(c)
        P=S.run(None,{S.get_inputs()[0].name:np.repeat((np.array(im,np.float32)/127.5-1)[:,None],3,1)})[0]
        for p in P:
            x=p.argmax(1);r=''.join(ch[x[j]] for j in range(len(x)) if x[j] and x[j]<len(ch) and(j==0 or x[j]!=x[j-1]));out.append((r,float(p.max(1)[x>0].max()) if (x>0).any() else 0))
    return out
def rr(c):
    im=Image.new('L',(100,110));ImageDraw.Draw(im).text((14,8),c,font=F,fill=255);return norm(np.array(im))
if __name__=='__main__':
    F=ImageFont.truetype(FN,72);print(FN,len(sel))
    from fontTools.ttLib import TTFont
    cm=TTFont(FN,fontNumber=0).getBestCmap();C=[chr(c) for c in cm if 0x3400<=c<=0x9fff or 0x20000<=c<0x30000]
    with Pool(4) as po:
        M=np.array(po.map(rr,C,chunksize=200));I=np.array(po.map(inst,sel,chunksize=100));O=[x for l in po.map(ocr,np.array_split(sel,4)) for x in l]
    ix={c:i for i,c in enumerate(C)};out=[]
    S=I@M.T
    def rk(row,c):return int((row>row[ix[c]]).sum()) if c in ix else 9999
    for n,i in enumerate(sel):
        o=np.argsort(-S[n])[:3];b=str(q[i]).split('#')[0]
        out.append(dict(id=str(q[i]),k=int(k[i]),s=float(Z['s'][i]),re=O[n][0],rp=O[n][1],rq=rk(S[n],b),rr=rk(S[n],O[n][0]) if len(O[n][0])==1 else 9999,top=''.join(C[j] for j in o)))
    json.dump(out,open('label.json','w'),ensure_ascii=False)
    a=[x for x in out if x['re']==x['id']];print('agree',len(a),'rank>50',sum(x['rq']>50 for x in a),'rank>300',sum(x['rq']>300 for x in a),'disagree',len(out)-len(a),'of which # groups',sum('#' in x['id'] for x in out))
