import cv2,numpy as np,glob,os,subprocess,sys
from multiprocessing import Pool
cv2.setNumThreads(1);P=sys.argv[1]
def two(f):
    b=cv2.imread(f,0)
    if b is None or b.shape[0]<3000:return
    s=cv2.resize(b,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA);bg=cv2.resize(cv2.GaussianBlur(cv2.medianBlur(cv2.dilate(s,np.ones((5,5),np.uint8)),21),(0,0),4),b.shape[::-1])
    n=cv2.divide(b,bg,scale=255).astype(np.float32);cv2.imwrite('q2/'+os.path.basename(f),np.clip((n-90)*255/140,0,255).astype(np.uint8),[1,94])
def one(i):
    r=f't1/{i}';subprocess.run(['pdfimages','-png','-f',str(i),'-l',str(i),P,r],check=True)
    for g in glob.glob(r+'-*.png'):
        m=cv2.imread(g,0)
        if g.endswith('-002.png') and m.shape[0]>3000:
            if m.mean()<128:m=255-m
            cv2.imwrite(f'p1/v1-{i:03d}.png',cv2.GaussianBlur(m,(0,0),.8))
        os.remove(g)
with Pool(3) as po:
    po.map(two,glob.glob('p2/*'),chunksize=8)
    po.map(one,range(1,603),chunksize=8)
