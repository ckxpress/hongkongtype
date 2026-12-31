import json,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
z=np.load('stack.npz');q=list(z['q']);H=z['H'];R=json.load(open('ver.json'))
F=ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',64)
def norm(a):
    ys,xs=np.where(a>110);y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    b=cv2.resize(a[y0:y1,x0:x1],(56,56),interpolation=cv2.INTER_AREA).astype(np.float32)/255
    gx=cv2.Sobel(b,5,1,0);gy=cv2.Sobel(b,5,0,1);v=np.concatenate([cv2.resize(cv2.GaussianBlur(np.abs(t),(0,0),2.2),(18,18)).ravel() for t in(gx,gy,)]+[cv2.resize(cv2.GaussianBlur(b,(0,0),2),(18,18)).ravel()*2]);v-=v.mean();return v/np.linalg.norm(v)
C=[chr(c) for c in range(0x4e00,0x9fa6)];import os
if not os.path.exists('ref.npy'):
    M=[]
    for c in C:
        im=Image.new('L',(80,80));ImageDraw.Draw(im).text((8,4),c,font=F,fill=255);M.append(norm(np.array(im)))
    np.save('ref.npy',np.array(M))
M=np.load('ref.npy');ix={c:i for i,c in enumerate(C)};bad=[]
use=[r for r in R if r[3]>=3 and r[0]==r[1] and r[0] in ix]
for r in use:
    h=H[q.index(r[0])].copy();m=np.zeros_like(h);m[40:280,40:280]=1;s=M@norm(h*m);k=int((s>s[ix[r[0]]]).sum())
    if k>25:bad.append((k,r[0],C[int(s.argmax())],r[3]))
bad.sort(reverse=True);print(len(use),len(bad));print(' '.join(f'{b}>{c}({k},{n})' for k,b,c,n in bad))
Z=Image.new('L',(14*140,(len(bad[:112])+13)//14*150),255);d=ImageDraw.Draw(Z);f=ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',26)
L=[b[1] for b in bad[:98]]+list('鳥裹即汚個為卻説說為顏')
for i,c in enumerate(L[:112]):
    x,y=i%14*140,i//14*150;d.text((x+3,y+2),c,font=f,fill=0)
    if c in q:Z.paste(Image.fromarray(255-H[q.index(c)][30:290,30:290]).resize((112,112)),(x+5,y+34))
Z.save('j3.png')
