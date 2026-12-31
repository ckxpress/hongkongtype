import pickle,sys
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.ttLib import TTFont
G,src=pickle.load(open(sys.argv[2],'rb'));out=sys.argv[1]
alias={'僞':'偽','決':'决','強':'强','麼':'麽','毀':'毁','鬧':'閙','歷':'歴','眾':'衆','卻':'却','場':'塲','淨':'凈','净':'凈','別':'别','説':'說','内':'內','為':'爲','為':'爲','偽':'僞','顏':'顔','汙':'污','卽':'即'}
alias=list(alias.items())+[('爲','為'),('污','汚'),('汙','汚')]
def pt(p):return tuple(p)
cs={};adv={};cm={}
def notdef():
    p=T2CharStringPen(1000,None);p.moveTo((100,-60));p.lineTo((900,-60));p.lineTo((900,820));p.lineTo((100,820));p.closePath();p.moveTo((140,-20));p.lineTo((140,780));p.lineTo((860,780));p.lineTo((860,-20));p.closePath();return p.getCharString()
order=['.notdef','space','ideospace'];cs['.notdef']=notdef()
for n,w in(('space',500),('ideospace',1000)):cs[n]=T2CharStringPen(w,None).getCharString();adv[n]=(w,0)
adv['.notdef']=(1000,100);cm={0x20:'space',0x3000:'ideospace'}
for c in sorted(G):
    n='uni%04X'%ord(c) if ord(c)<65536 else 'u%X'%ord(c);p=T2CharStringPen(1000,None);xs=[]
    for s in G[c]:
        p.moveTo(pt(s[0][1]));xs.append(s[0][1][0])
        for g in s[1:]:
            (p.lineTo if g[0]=='L' else p.curveTo)(*[pt(a) for a in g[1:]]);xs+=[a[0] for a in g[1:]]
        p.closePath()
    order.append(n);cs[n]=p.getCharString();adv[n]=(1000,min(xs));cm[ord(c)]=n
for a,b in alias:
    if ord(a) not in cm and ord(b) in cm:cm[ord(a)]=cm[ord(b)]
fb=FontBuilder(1000,isTTF=False);fb.setupGlyphOrder(order);fb.setupCharacterMap(cm)
nm={'familyName':'Hong Kong Type','styleName':'Regular','uniqueFontIdentifier':'HongKongType-0.2.1','fullName':'Hong Kong Type','psName':'HongKongType-Regular','version':'Version 0.201','description':'Revival traced from single printings, wear kept, from the Hong Kong Type (香港字) as printed in Lobscheid, English and Chinese Dictionary, 1866-69.'}
fb.setupCFF(nm['psName'],{'FullName':nm['fullName'],'FamilyName':nm['familyName'],'Weight':'Regular'},cs,{})
fb.setupHorizontalMetrics(adv);fb.setupHorizontalHeader(ascent=880,descent=-120)
fb.setupNameTable({**nm,'familyName':{'en':nm['familyName'],'zh-Hant-HK':'香港字試作'}} if False else nm)
fb.setupOS2(sTypoAscender=880,sTypoDescender=-120,sTypoLineGap=0,usWinAscent=950,usWinDescent=200,sCapHeight=700,sxHeight=500,ulCodePageRange1=1|(1<<20),ulUnicodeRange2=(1<<27)|(1<<16),achVendID='HKTT')
fb.setupVerticalHeader(ascent=500,descent=-500,lineGap=0)
fb.setupPost();f=fb.font
from fontTools.pens.boundsPen import BoundsPen
gs=f.getGlyphSet();vm={}
for n in order:
    b=BoundsPen(gs);gs[n].draw(b);vm[n]=(1000,int(880-(b.bounds[3] if b.bounds else 880)))
fb.setupVerticalMetrics(vm);f.save(out+'.otf')
f=TTFont(out+'.otf');f.flavor='woff2';f.save(out+'.woff2');print(len(cm),len(order));open(sys.argv[1]+'.txt','w').write(''.join(sorted(chr(c) for c in cm if c>0x3000)))
