import json,numpy as np,opencc
from PIL import Image,ImageDraw,ImageFont
L=json.load(open('label.json'));old=set(open('chars.txt').read());cv=opencc.OpenCC('s2t')
A={x['id']:x for x in L if x['re']==x['id'] and (x['k']>=3 or (x['rq']<=30 and x['rp']>.9))}
good={c for c,x in A.items() if x['rq']<=50}
chk=[(c,'',x['top'],x['id']) for c,x in A.items() if x['rq']>50]
simp=[(c,cv.convert(c),'',c) for c in good if cv.convert(c)!=c]
new={}
for x in L:
    if x['re']==x['id'] or (x['k']<3):continue
    b=x['id'].split('#')[0]
    for c,r in ((x['re'],x['rr']),(b,x['rq']),(x['top'][0],0)):
        if len(c)==1 and c not in good and r<=40:
            if c not in new or new[c]['k']<x['k']:new[c]=x
            break
nl=[(c,x['re'],x['top'],x['id']) for c,x in new.items()]
print(len(good),len(chk),len(simp),len(nl),'k2',sum(A[c]['k']==2 for c in good))
json.dump(dict(good=sorted(good),chk=chk,simp=simp,new=nl),open('dec.json','w'),ensure_ascii=False)
Z=np.load('stack_all.npz');q=[str(t) for t in Z['q']];H=Z['H'];ix={c:i for i,c in enumerate(q)}
F=ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',22);f=ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',12)
def sh(L,fn,c=20):
    W=96;h=122;im=Image.new('L',(c*W,(len(L)+c-1)//c*h),255);d=ImageDraw.Draw(im)
    for i,r in enumerate(L):
        x,y=i%c*W,i//c*h;im.paste(Image.fromarray(255-H[ix[r[3]]][36:284,36:284]).resize((90,90)),(x+3,y+28));d.text((x+2,y+1),r[0]+r[1],font=F,fill=0);d.text((x+66,y+2),str(i),font=f,fill=0)
    im.save(fn)
sh(chk,'c1.png');sh(simp,'c2.png')
for j in range(0,len(nl),220):sh(nl[j:j+220],f'c3_{j//220}.png')
