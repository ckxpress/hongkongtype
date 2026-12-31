# sheet.py glyphs.pkl out.png [chars|@N worst] : glyph sheets straight from outlines, numbered, sorted by match
import sys,pickle;sys.path.insert(0,'s')
from PIL import Image,ImageDraw,ImageFont
import numpy as np,cv2
G,_=pickle.load(open(sys.argv[1],'rb'));I=pickle.load(open(sys.argv[1]+'.info','rb'))
L=sorted(G,key=lambda c:I[c][2]['v'])
if len(sys.argv)>3:
    if sys.argv[3][0]=='@':a,b=map(int,sys.argv[3][1:].split(','));L=L[a:b]
    else:L=[c for c in sys.argv[3] if c in G]
N=25;W,h=78,98;im=np.full(((len(L)+N-1)//N*h,N*W),255,np.uint8);k=68/1000
for i,c in enumerate(L):
    P=[]
    for s in G[c]:
        p=[]
        for o in s:
            if o[0] in 'ML':p.append(o[1])
            else:
                a=np.array(p[-1]);q=[np.array(x) for x in o[1:]]
                p+=[tuple((1-t)**3*a+3*(1-t)**2*t*q[0]+3*(1-t)*t*t*q[1]+t**3*q[2]) for t in np.linspace(0,1,7)[1:]]
        p=np.array(p,float);P.append(np.round(np.stack([(p[:,0]*k+i%N*W+5),((880-p[:,1])*k+i//N*h+25)],1)*16).astype(np.int32))
    cv2.fillPoly(im,P,0,cv2.LINE_AA,4)
im=Image.fromarray(im);d=ImageDraw.Draw(im);f=ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',18);g=ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',11)
for i,c in enumerate(L):d.text((i%N*W+4,i//N*h),c,font=f,fill=0);d.text((i%N*W+28,i//N*h+5),'%.2f'%I[c][2]['v'],font=g,fill=0)
im.save(sys.argv[2])
