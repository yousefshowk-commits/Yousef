from eng import *
from shots import word,backdrop
from prep_layers import text
IVB=(222,236,243);INK=(22,30,40)
@functools.lru_cache(None)
def T(s,size,bold=False,col=IVB):
    x=text(s,size,'Bold' if bold else 'Regular',col).astype(np.float32)/255;x[...,:3]*=x[...,3:];return x
@functools.lru_cache(None)
def TL(n,sat=.3,gain=1.,gam=1.,flip=False):
    x=tint(L(n),sat=sat,gain=gain,gam=gam);return x[:,::-1].copy() if flip else x
def line(im,ws,cx,cy,size,t,out,sp=.30,sh=.45,op=.92,dx=0,dy=0,col=IVB):
    "small words, right to left, each one appears on its own onset"
    L_=[T(s,size,False,col) for s,_ in ws];w=[l.shape[1]-80 for l in L_];tot=sum(w)+sp*size*(len(w)-1);x=cx+tot/2;fo=1-ease(seg(t,out,out+.12))
    base=max(l.shape[0] for l in L_)
    from PIL import ImageFont
    f=ImageFont.truetype('font/package/fonts/complete/woff/IBMPlexSansArabic-Regular.woff',size,layout_engine=ImageFont.Layout.RAQM)
    for (s,a),l,ww in zip(ws,L_,w):
        o=ease(seg(t,a-.02,a+.08))*fo*op;top=f.getbbox(s,direction='rtl',language='ar')[1]
        if o>0:
            c=(x-ww/2+dx,cy+dy+(1-ease(seg(t,a-.02,a+.12)))*8+top+(l.shape[0]-80)/2-size*.95)
            g=warp(l,mat(c[0],c[1],1,l.shape[1]/2,l.shape[0]/2))*o;im=over(shadow(im,g,5,9,18,sh),g)
        x-=ww+sp*size
    return im
def big(im,s,size,cx,cy,t,a,out,sc=1.,rot=0,op=1.,sh=.55,mv=(0,0),fi=.08,fo=.12,layer=None):
    o=ease(seg(t,a-.03,a-.03+fi))*(1-ease(seg(t,out,out+fo)))*op
    if o<=0:return im
    l=T(s,size,True) if layer is None else layer;g=warp(l,mat(cx,cy,sc,l.shape[1]/2,l.shape[0]/2,rot))
    if mv!=(0,0):g=mblur(g,*mv)
    g=g*o;return over(shadow(im,g,8,14,26,sh),g)
def mesh(tex,X,Y,shade=None,blurry=.6):
    "warp a texture through a grid of screen points"
    nv,nu=X.shape;h,w=tex.shape[:2]
    if shade is not None:
        k=cv2.resize(np.pad(shade.astype(np.float32),0),(w,h),interpolation=cv2.INTER_CUBIC);tex=np.dstack([tex[...,:3]*k[...,None],tex[...,3]]);shade=None
    o=np.zeros((H,W,4),np.float32);us=np.linspace(0,w-1,nu);vs=np.linspace(0,h-1,nv)
    for j in range(nv-1):
        for i in range(nu-1):
            d=np.float32([[X[j,i],Y[j,i]],[X[j,i+1],Y[j,i+1]],[X[j+1,i+1],Y[j+1,i+1]],[X[j+1,i],Y[j+1,i]]])
            x0,y0=np.floor(d.min(0)-1).astype(int);x1,y1=np.ceil(d.max(0)+2).astype(int);x0,y0=max(x0,0),max(y0,0);x1,y1=min(x1,W),min(y1,H)
            if x1-x0<2 or y1-y0<2:continue
            e=d[2]-d[0];g=d[3]-d[1]
            if abs(e[0]*g[1]-e[1]*g[0])<2:continue
            s0,s1=int(us[i]),int(np.ceil(us[i+1]))+1;r0,r1=int(vs[j]),int(np.ceil(vs[j+1]))+1
            pa,pb=max(s0-2,0),max(r0-2,0);src=tex[pb:min(r1+2,h),pa:min(s1+2,w)]
            q=np.float32([[us[i]-pa,vs[j]-pb],[us[i+1]-pa,vs[j]-pb],[us[i+1]-pa,vs[j+1]-pb],[us[i]-pa,vs[j+1]-pb]])
            M=cv2.getPerspectiveTransform(q,d-np.float32([x0,y0]));f=cv2.warpPerspective(src,M,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
            m=np.zeros((y1-y0,x1-x0),np.uint8);cv2.fillConvexPoly(m,np.int32(np.round(d-np.float32([x0,y0]))),1);m=m[...,None]
            if shade is not None:
                k=shade[j:j+2,i:i+2].mean();f=np.dstack([f[...,:3]*k,f[...,3]])
            r=o[y0:y1,x0:x1];r[:]=r*(1-m)+(f*m+r*(1-f[...,3:])*m)
    return blur(o,blurry)
def opaque(n):return L(n)
def him(t,cx,y0,hs,close=False,off=10.80):
    return place_him(int(round((t+off)*30)),close,cx-(360 if not close else 358)*hs,y0,hs,40 if close else 0)
def puthim(im,h,op=.55):
    return over(shadow(im,h,24,28,60,op),h)
def solid(m,c):m=m[...,None] if m.ndim==2 else m;return np.dstack([np.float32(c)*m,m]).astype(np.float32)
def darken(im,k):return im*(1-k)
def scr(im,a,col=(.80,.90,.96)):return im+a[...,None]*np.float32(col)*(1-np.clip(im,0,1))
def dust(t,seed,vx,vy,n=160,r=(1,3.2)):
    R=np.random.default_rng(seed);p=R.random((n,4));m=np.zeros((H,W),np.float32)
    for x,y,z,q in p:
        X=(x*W*1.2+vx*(.4+z)*t)%(W*1.2)-W*.1;Y=(y*H*1.2+vy*(.4+z)*t)%(H*1.2)-H*.1+10*np.sin(t*1.7+q*9);cv2.circle(m,(int(X*8),int(Y*8)),int(lerp(*r,z)*8),.25+.5*q,-1,cv2.LINE_AA,3)
    return cv2.GaussianBlur(m,(0,0),1.5)

def fblur(im,dx,dy):
    n=int(max(abs(dx),abs(dy)))
    if n<3:return im
    p=min(n,80);q=cv2.copyMakeBorder(im,p,p,p,p,cv2.BORDER_REPLICATE);return mblur(q,dx,dy)[p:-p,p:-p]
