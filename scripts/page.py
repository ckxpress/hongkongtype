import sys,re,pickle,numpy as np,cv2,shutil;sys.path.insert(0,'s')
from trace2 import *
from stack import shift
from PIL import Image,ImageDraw,ImageFont
from fontTools.ttLib import TTFont
O='/home/user/site/';W='香港活字英華書院';I=pickle.load(open('g10.pkl.info','rb'));A=np.load('crops_all.npz')['A']
f=TTFont('HongKongType-0.2.1.otf');C=[chr(x) for x in sorted(f.getBestCmap()) if x>0x3100];n=f"{len(C):,}"
S=270;a=np.full((S,S*8),255,np.uint8);b=Image.new('L',(S*8,S),255);d=ImageDraw.Draw(b);F=ImageFont.truetype('HongKongType-0.2.1.otf',int(S*.9))
for i,c in enumerate(W):
    x=I[c];r=255-shift(norm(A[x[0]]),x[2]['dx'],x[2]['dy']).clip(0,255);h=S/.9/55*55/ (S*.9/55) if 0 else 0
    k=S*.9/55;m=cv2.resize(r.astype(np.float32),None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC).clip(0,255);o=int(40*k-S/2);a[:,i*S:(i+1)*S]=m[o:o+S,o:o+S]
    g=d.textbbox((0,0),c,font=F);d.text((i*S+S/2-(g[0]+g[2])/2,S/2-(g[1]+g[3])/2),c,font=F,fill=0)
Image.fromarray(a).save(O+'print.png',optimize=True);b.save(O+'font.png',optimize=True);shutil.copy('HongKongType-0.2.1.woff2',O+'font.woff2')
s=open('site/index.html').read()
def R(p,q):
    global s
    assert s.count(p)==1,(p,s.count(p));s=s.replace(p,q)
R('<h1>Hong Kong Type trial</h1><p>1,941 characters traced from the pages of 英華字典. Type below to try them. Characters not in the trial yet show in grey.',f'<h1>Hong Kong Type 0.2.1</h1><p>{n} characters traced from the pages of 英華字典, each from one real printing with its wear kept. Type below to try them. Characters not in the font yet show in grey.')
R('The font, drawn from several impressions of each character','The font, traced from that same impression')
R('A single printed impression in the scan','One printed impression of each character in the scan')
R('Eight characters as printed in the dictionary','香港活字英華書院 as printed in the dictionary');R('The same eight characters in the trial font','The same eight characters in the font')
R('The averaging fills in worn or faint strokes. The scan is about 52 pixels per character, so corners look soft at large sizes.','Nicks, ink spread and thin strokes come from the page and are not smoothed. The scan is about 52 pixels per character, so the densest characters fill in and corners look soft at large sizes.')
R('One printing against the traced font','The printed page against the font')
R('Not in the trial yet: ','Not in the font yet: ');R('Every character here is in the trial.','Every character here is in the font.')
s=re.sub(r'<h2>All 1,941 characters</h2><div id="all">[^<]*',lambda _:f'<h2>All {n} characters</h2><div id="all">'+''.join(C),s)
open(O+'index.html','w').write(s);print(n,s.count('1,941'))
