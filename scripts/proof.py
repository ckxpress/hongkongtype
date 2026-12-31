import sys
from PIL import Image,ImageDraw,ImageFont
C=open(sys.argv[1]+'.txt').read().replace('\u3000','');f=ImageFont.truetype(sys.argv[1]+'.otf',56);n=32;p=32*17
for k in range(0,len(C),p):
    im=Image.new('L',(n*61+6,17*66+6),255);d=ImageDraw.Draw(im)
    for i,c in enumerate(C[k:k+p]):d.text((4+i%n*61,i//n*66),c,font=f,fill=0)
    im.save(f'pf{k//p}.png')
print(len(C))
