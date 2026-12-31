import cv2,numpy as np,onnxruntime as ort,json,opencc
z=np.load('stack.npz');q=z['q'];H=z['H'];k=z['k'];n=z['n'];s=z['s'];p=z['p']
S=ort.InferenceSession('m/rapidocr/models/PP-OCRv6_rec_small.onnx');ch=['']+S.get_modelmeta().custom_metadata_map['character'].splitlines()+[' ']
sel=np.where(k>=2)[0];im=[]
for i in sel:
    g=255-H[i][36:284,36:284];g=cv2.resize(g,(42,42),interpolation=cv2.INTER_AREA);c=np.full((48,96),255,np.uint8);c[3:45,27:69]=g;im.append(c)
B=np.array(im,np.float32)/127.5-1;P=np.concatenate([S.run(None,{S.get_inputs()[0].name:np.repeat(B[a:a+128][:,None],3,1)})[0] for a in range(0,len(B),128)])
conv=opencc.OpenCC('s2t');R=[]
for i,pp in zip(sel,P):
    a=pp.argmax(1);t=[j for j in range(len(a)) if a[j]];r=''
    for j in t:
        if j==0 or a[j]!=a[j-1]:r+=ch[a[j]] if a[j]<len(ch) else '?'
    R.append((q[i],r,int(n[i]),int(k[i]),float(s[i]),float(p[i])))
bad=[r for r in R if r[0]!=r[1]]
print(len(sel),'agree',len(R)-len(bad));print('disagree k>=3:',' '.join(f'{r[0]}>{r[1]}({r[3]})' for r in bad if r[3]>=3))
ok=[r for r in R if r[0]==r[1]]
print('simplified-looking:',' '.join(f'{r[0]}/{conv.convert(r[0])}({r[3]})' for r in ok if conv.convert(r[0])!=r[0]))
print('low ncc',''.join(r[0] for r in ok if r[4]<.75)); print({m:sum(r[3]>=m for r in ok) for m in(2,3,5)})
json.dump(R,open('ver.json','w'),ensure_ascii=False)
