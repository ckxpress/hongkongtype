import cv2,numpy as np,onnxruntime as ort,sys,glob,pickle
sys.path.insert(0,'s');from lines import split
k,n=int(sys.argv[1]),int(sys.argv[2]);N=int(sys.argv[3]) if len(sys.argv)>3 else 999
cv2.setNumThreads(1);o=ort.SessionOptions();o.intra_op_num_threads=1
S=ort.InferenceSession('m/rapidocr/models/PP-OCRv6_rec_small.onnx',o)
ch=['']+S.get_modelmeta().custom_metadata_map['character'].splitlines()+[' ']
def cjk(c): return len(c)==1 and ('\u3400'<=c<='\u9fff' or '\U00020000'<=c<='\U0003ffff')
out=[];txt=[]
for f in sorted(glob.glob('v3/*'))[:N][k::n]:
    c,cols=split(f)
    for ci,(g,pk) in enumerate(cols):
        G=cv2.copyMakeBorder(g,0,0,20,20,cv2.BORDER_CONSTANT,value=255)
        crops=[cv2.resize(G[y-36:y+36],None,fx=48/72,fy=48/72,interpolation=cv2.INTER_AREA) for y in pk]
        for i in range(0,len(crops),8):
            B=np.stack(crops[i:i+8]).astype(np.float32)/127.5-1
            P=S.run(None,{'x' if S.get_inputs()[0].name=='x' else S.get_inputs()[0].name:np.repeat(B[:,None],3,1)})[0]
            T=P.shape[1];W=G.shape[1]
            for y,p in zip(pk[i:i+8],P):
                a=p.argmax(1);m=p.max(1);t=0;line=''
                while t<T:
                    u=t
                    while u+1<T and a[u+1]==a[t]:u+=1
                    if a[t]:
                        q=ch[a[t]] if a[t]<len(ch) else '?';line+=q
                        if cjk(q): out.append((f,ci,y,(t+u+1)/2*W/T,q,float(m[t:u+1].max())))
                    t=u+1
                txt.append(line)
pickle.dump((out,txt),open(f'ocr{k}.pkl','wb'));print(len(out),len({o[4] for o in out}));print('\n'.join(txt[:14]) if k==0 else '')
