import numpy as np,cv2,potrace
U=10
def sharpen(a,sig=1.1,it=12):
    # Richardson-Lucy on ink density: undoes scanner blur, keeps the grain
    x=np.clip(a.astype(np.float32)/255,0,1)+1e-3;y=x.copy()
    for _ in range(it):
        c=cv2.GaussianBlur(y,(0,0),sig);y=y*cv2.GaussianBlur(x/(c+1e-3),(0,0),sig)
    return np.clip(y,0,1.3)
def up(a,sig=1.1,it=12,u=U):
    p=cv2.resize(a.astype(np.float32),None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC)
    y=sharpen(np.clip(p,0,255),sig*2,it)
    return cv2.resize(y,None,fx=u/2,fy=u/2,interpolation=cv2.INTER_CUBIC)
def paths(m,alpha=.85,opt=.25,turd=12):return potrace.Bitmap(m==0).trace(turdsize=turd,alphamax=alpha,opttolerance=opt)
def norm(a):
    v=a[12:68,12:68];return np.clip(a.astype(np.float32)*np.float32(235/max(120,np.percentile(v,95))),0,255)
def poly(P,k=1.0):
    out=[]
    for c in P:
        pts=[(c.start_point.x,c.start_point.y)]
        for g in c.segments:
            if g.is_corner:pts+=[(g.c.x,g.c.y),(g.end_point.x,g.end_point.y)]
            else:
                p0=np.array(pts[-1]);p=[np.array((t.x,t.y)) for t in(g.c1,g.c2,g.end_point)]
                for t in np.linspace(0,1,9)[1:]:pts.append(tuple((1-t)**3*p0+3*(1-t)**2*t*p[0]+3*(1-t)*t*t*p[1]+t**3*p[2]))
        out.append(np.round(np.array(pts)*k*16).astype(np.int32))
    return out
def draw(P,n,k):
    im=np.full((n,n),255,np.uint8);cv2.fillPoly(im,poly(P,k),0,cv2.LINE_AA,4);return im
