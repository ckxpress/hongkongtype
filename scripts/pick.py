import sys;sys.path.insert(0,'s')
from trace2 import *
from stack import align,shift
from scipy import ndimage as nd
def feat(a,T,u=4):
    """a: raw 80x80 ink crop, T: 80x80 mean 0..1 -> (score, aligned mask info)"""
    n=norm(a);x=np.clip(n/235,0,1);dx,dy,s=align(T,x);b=shift(n,dx,dy)
    m=up(b,u=u)>.5; t=cv2.resize(T,None,fx=u,fy=u,interpolation=cv2.INTER_CUBIC)
    w=np.zeros_like(m);w[11*u:69*u,11*u:69*u]=1
    core=(t>.72)&w;out=(t<.08)&w
    miss=(core&~m).sum()/max(1,core.sum());ext=(out&m).sum()/max(1,core.sum())
    mm=m&nd.binary_dilation(t>.3,iterations=2*u)
    nc=nd.label(mm)[1];nh=nd.label(~mm)[1]
    g=np.abs(np.diff(b,axis=0))[10:70,10:70];sharp=np.percentile(g,97)/255
    dark=np.percentile(a[12:68,12:68],95)/255
    return dict(s=s,miss=miss,ext=ext,nc=nc,nh=nh,sharp=sharp,dark=dark,area=mm.sum(),dx=dx,dy=dy)
def rank(F,vol=None):
    nh=np.array([f['nh'] for f in F]);nc=np.array([f['nc'] for f in F]);H=np.percentile(nh,80);C=np.median(nc);ar=np.array([f['area'] for f in F]);am=np.percentile(ar,45)
    S=np.array([1.0*f['s']-3*f['miss']-2*f['ext']-.05*max(0,H-f['nh'])-.03*max(0,f['nc']-C)+.5*f['sharp']+.25*f['dark']-.4*abs(f['area']/am-1) for f in F])
    return S
