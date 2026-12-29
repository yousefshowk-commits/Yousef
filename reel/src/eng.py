import cv2,numpy as np,functools,os,glob
W,H,FPS=1080,1920,30
ease=lambda x:(lambda t:t*t*(3-2*t))(np.clip(x,0,1))
seg=lambda t,a,b:float(np.clip((t-a)/(b-a),0,1))
out3=lambda x:1-(1-np.clip(x,0,1))**3
in3=lambda x:np.clip(x,0,1)**3
lerp=lambda a,b,t:a+(b-a)*t
def load(p):
    x=cv2.imread(p,-1).astype(np.float32)/255
    if x.shape[2]==3:x=np.dstack([x,np.ones(x.shape[:2],np.float32)])
    x[...,:3]*=x[...,3:];return x          # premultiplied
@functools.lru_cache(None)
def L(n):return load(f'lay/{n}.png')
def tint(x,hue=(.66,.80,.92),sat=.35,gain=1.,gam=1.):
    "one photographer: same warm light, same low saturation"
    a=np.maximum(x[...,3:],1e-4);c=np.clip(x[...,:3]/a,0,1);l=(c@np.float32([.114,.587,.299]))[...,None]
    l2=np.clip(l,0,1)**gam*gain;h=np.float32(hue);h=h/(h@np.float32([.114,.587,.299]))
    o=(l2*h)*(1-sat)+(c*(l2/np.maximum(l,1e-3)))*sat
    return np.dstack([np.clip(o,0,1)*x[...,3:],x[...,3]]).astype(np.float32)
def warp(x,M,size=(W,H),interp=cv2.INTER_LINEAR):
    if M.shape[0]==3:return cv2.warpPerspective(x,M,size,flags=interp)
    s=np.sqrt(abs(np.linalg.det(M[:,:2])))
    if s<.55:x=cv2.GaussianBlur(x,(0,0),.42/s)
    return cv2.warpAffine(x,M,size,flags=interp)
def mat(cx,cy,s,ax,ay,rot=0,sx=1.):
    "anchor (ax,ay) in the layer lands on (cx,cy)"
    r=np.deg2rad(rot);c,n=np.cos(r)*s,np.sin(r)*s;A=np.array([[c*sx,-n],[n*sx,c]]);t=np.array([cx,cy])-A@np.array([ax,ay]);return np.float32(np.column_stack([A,t]))
def over(bg,fg,op=1.):
    if op<1:fg=fg*op
    return bg*(1-fg[...,3:])+fg[...,:3]
def shadow(bg,fg,dx,dy,b,op):
    a=cv2.resize(fg[...,3],(W//4,H//4),interpolation=cv2.INTER_AREA);a=cv2.GaussianBlur(a,(0,0),b/4)
    a=cv2.warpAffine(a,np.float32([[1,0,dx/4],[0,1,dy/4]]),(W//4,H//4));return bg*(1-op*cv2.resize(a,(W,H))[...,None])
def blur(x,s):return x if s<.3 else cv2.GaussianBlur(x,(0,0),s)
def mblur(x,dx,dy):
    n=int(max(abs(dx),abs(dy)))
    if n<3:return x
    n=min(n,161)|1;k=np.zeros((n,n),np.float32);m=max(abs(dx),abs(dy));c=n//2
    cv2.line(k,(int(round(c-dx/m*c)),int(round(c-dy/m*c))),(int(round(c+dx/m*c)),int(round(c+dy/m*c))),1.,1);return cv2.filter2D(x,-1,k/k.sum(),borderType=cv2.BORDER_CONSTANT)
def sway(t,a=6):return a*(np.sin(t*1.3)+.5*np.sin(t*2.17+1)),a*(np.cos(t*1.07)+.4*np.sin(t*1.9+2))
@functools.lru_cache(4)
def cloud(seed,oct=6):
    r=np.random.default_rng(seed);o=np.zeros((H+200,W+200),np.float32);amp=1
    for k in range(oct):
        n=3*2**k;o+=amp*cv2.resize(r.normal(0,1,(int(n*1.8)+2,n+2)).astype(np.float32),(W+200,H+200),interpolation=cv2.INTER_CUBIC);amp*=.55
    return (o-o.mean())/o.std()
yy,xx=np.mgrid[:H,:W].astype(np.float32)
# ---- him -------------------------------------------------------------
KEYS=sorted(int(os.path.basename(p)[:4]) for p in glob.glob('b/*.png'))
CUTS=[0,263,485,558,642,948,1045,1229,1322]
@functools.lru_cache(None)
def _aff(k,i):
    "head motion between key matte k and frame i"
    a,b=(cv2.resize(cv2.imread(f'c/{j:04d}.png',0),(360,640)) for j in(k,i));m=np.zeros_like(a);m[30:330,30:330]=255
    p=cv2.goodFeaturesToTrack(a,250,.01,5,mask=m);q,st,_=cv2.calcOpticalFlowPyrLK(a,b,p,None,winSize=(31,31),maxLevel=4)
    A,_=cv2.estimateAffinePartial2D(p[st>0],q[st>0],ransacReprojThreshold=2.);A=A.copy();A[:,2]*=2;return A
def person(i,close):
    x=cv2.imread(f'm/{i:04d}.png',-1);rgb=cv2.imread(f'c/{i:04d}.png').astype(np.float32)/255;a=x[...,3].astype(np.float32)/255
    if close:
        s=max(c for c in CUTS if c<=i);e=min(c for c in CUTS if c>i);ks=sorted([k for k in KEYS if s<=k<e],key=lambda k:abs(k-i))[:3]
        for k in ks:
            b=cv2.warpAffine(cv2.imread(f'b/{k:04d}.png',0),_aff(k,i),(720,1280),borderMode=cv2.BORDER_REPLICATE).astype(np.float32)/255
            w=np.clip((430-np.arange(1280))/90,0,1)[:,None].astype(np.float32);a=np.maximum(a,b*w)
        l=cv2.GaussianBlur(rgb.mean(2),(0,0),1.6);cm=np.maximum.accumulate(l[:180],0);top=cm[-1];thr=np.clip(cv2.GaussianBlur(l[178:,:].max(0)[None],(0,0),1)[0]*0+.20,.1,1);g=np.clip((cm-thr*.70)/(thr*.45),0,1)   # white cap: drop the dark halo above its real edge
        on=np.clip((top-.16)/.06,0,1);on=cv2.GaussianBlur(on[None],(0,0),3)[0]*on;g=1-on[None]*(1-g);a=a.copy();a[:180]*=cv2.GaussianBlur(g.astype(np.float32),(0,0),1.0)
        J=np.where(on>.5)[0]
        if len(J)>60:                                                                        # beside the cap nothing stands higher than the headband itself
            c0=int(np.median(J));L0=c0;R0=c0
            while L0>0 and top[L0-1]>.2:L0-=1
            while R0<719 and top[R0+1]>.2:R0+=1
            bot=lambda q:float(np.median([np.where(l[:180,x]>.2)[0].max() for x in q]));yl=bot(range(L0+4,L0+26))-5;yr=bot(range(R0-26,R0-4))-5;Yq=np.arange(215)[:,None];Xq=np.arange(720)[None]
            wl=np.clip((L0+10-Xq)/10,0,1);wr=np.clip((Xq-R0+10)/10,0,1);k=1-wl*(1-np.clip((Yq-yl)/7+.5,0,1))-wr*(1-np.clip((Yq-yr)/7+.5,0,1));a[:215]*=np.clip(k,0,1).astype(np.float32)
        hd=a[:215].astype(np.float32);a[:215]=np.minimum(hd,cv2.GaussianBlur(cv2.morphologyEx(cv2.copyMakeBorder(hd,0,0,60,60,cv2.BORDER_CONSTANT,value=0),cv2.MORPH_OPEN,np.ones((1,63),np.uint8)),(0,0),1.5)[:,60:-60]*1.05)   # and the thin spikes beside it
        f=rgb.copy();r=np.zeros((1280,720),np.float32);r[98:168,24:246]=1;r=cv2.GaussianBlur(r,(0,0),7)[...,None]   # soften caption residue on the headcloth
        f=f*(1-r)+cv2.GaussianBlur(cv2.medianBlur((rgb*255).astype(np.uint8),21).astype(np.float32)/255,(0,0),3)*r
    else:
        f=x[...,:3].astype(np.float32)/255;f=np.where(a[...,None]>.97,rgb,f)
    a=np.clip((a-.06)/.88,0,1)
    return np.dstack([grade_him(f)*a[...,None],a])
def grade_him(c):
    "smooth colour curves only: teal cast -> ivory and warm skin; features stay as filmed"
    l=cv2.cvtColor(np.clip(c,0,1).astype(np.float32),cv2.COLOR_BGR2Lab);L_=l[...,0];A=cv2.GaussianBlur(l[...,1],(0,0),2.5);B=cv2.GaussianBlur(l[...,2],(0,0),2.5)
    w=.30+.70*np.clip(L_/38,0,1)
    A2=np.interp(A,[-30,-16,-9,-4,0,5,15,30],[1.5,2.0,3.6,7.2,9.0,11.0,14.5,20.0])*w;B2=np.interp(B,[-30,-15,-5,0,8,18,30],[8.5,9.0,10.0,11.8,14.0,16.5,19.0])*w;A2=A2-5.2*w*np.clip((-B-3)/8,0,1)*np.clip((8-A)/6,0,1)
    x=np.clip(L_/100,0,1);L2=100*np.clip(1.46*x-.42*x*x,0,1);d=L2-cv2.GaussianBlur(L2,(0,0),1.6);L2=np.clip(L2+.55*d,0,100)
    return np.clip(cv2.cvtColor(np.dstack([L2,A2,B2]).astype(np.float32),cv2.COLOR_Lab2BGR),0,1)
def place_him(i,close,x0,y0,s,feather=0):
    p=person(i,close)
    if feather:
        X=np.arange(720);w=np.clip(np.minimum(X,719-X)/feather,0,1);w=(w*w*(3-2*w)).astype(np.float32)
        p=p*w[None,:,None]
    return warp(p,np.float32([[s,0,x0],[0,s,y0]]),interp=cv2.INTER_CUBIC).clip(0,1)
# ---- cable along a curve --------------------------------------------
@functools.lru_cache(None)
def strip():
    s=cv2.imread('lay/strip_raw.png').astype(np.float32)/255;h,w=s.shape[:2];m=np.zeros((h,w),np.float32)
    for x0,x1,a,b in((22,186,60,162),(184,508,40,194),(505,716,74,158),(712,w,87,148)):m[a:b,x0:x1]=1
    m=cv2.GaussianBlur(m,(0,0),2.5);s=tint(np.dstack([s*m[...,None],m]),sat=.12,gain=.92);body=s[:,760:w-60];return s[:,:w-60],body
def cable(P,sc,b=0,tip=True):
    "P: control points from the tip outward, sc: size of the strip"
    P=np.float32(P);t=np.linspace(0,1,len(P));u=np.linspace(0,1,400)
    from scipy.interpolate import CubicSpline
    C=CubicSpline(t,P)(u);S=np.r_[0,np.cumsum(np.hypot(*np.diff(C,axis=0).T))];n=int(S[-1]/.6);q=np.linspace(0,S[-1],n)
    cx,cy=np.interp(q,S,C[:,0]),np.interp(q,S,C[:,1]);tx,ty=np.gradient(cx),np.gradient(cy);m=np.hypot(tx,ty)+1e-6
    st,bd=strip();h=st.shape[0];col=q/sc;w1=st.shape[1];rows=np.arange(0,h,max(.5,.55/sc));
    k=col.astype(int);inb=k<w1 if tip else np.zeros(n,bool);kk=(k-w1)%(2*bd.shape[1]);kk=np.where(kk>=bd.shape[1],2*bd.shape[1]-1-kk,kk)
    smp=np.where(inb[None,:,None],st[rows.astype(int)][:,np.minimum(k,w1-1)],bd[rows.astype(int)][:,kk])
    d=(rows-h/2)*sc;X=cx[None]-ty/m*d[:,None];Y=cy[None]+tx/m*d[:,None]
    o=np.zeros((H,W,4),np.float32);wt=np.zeros((H,W),np.float32);xi,yi=np.floor(X).astype(int),np.floor(Y).astype(int)
    for ox in(0,1):
        for oy in(0,1):
            w=np.abs(1-ox-(X-xi))*np.abs(1-oy-(Y-yi));x,y=xi+ox,yi+oy;g=(x>=0)&(x<W)&(y>=0)&(y<H);idx=y[g]*W+x[g]
            wt+=np.bincount(idx,w[g],W*H).reshape(H,W).astype(np.float32)
            for c in range(4):o[...,c]+=np.bincount(idx,(w*smp[...,c])[g],W*H).reshape(H,W).astype(np.float32)
    o/=np.maximum(wt,1e-3)[...,None];return blur(o,max(b,.6))
# ---- the road world (r. nial bradshaw) ------------------------------
@functools.lru_cache(None)
def road():
    p=cv2.imread('img/road61.jpg').astype(np.float32)/255;K=1.46
    def rect(X,z):   # world -> photo
        return cv2.remap(p,(503+X*1000/z/K).astype(np.float32),(345+1000/z/K).astype(np.float32),cv2.INTER_CUBIC)
    X,Z=np.meshgrid(np.linspace(.27,1.37,440),np.linspace(5.6,2.05,900));t=rect(X,Z)
    lo=cv2.GaussianBlur(t,(0,0),60);t=np.clip(t-lo+lo.mean((0,1)),0,1);t=np.hstack([t,t[:,::-1]]);t=np.vstack([t,t[::-1]])
    X,Z=np.meshgrid(np.linspace(-.1,.3,160),np.linspace(4.05,2.05,800));d=rect(X,Z);yel=np.clip((d[...,2]-d[...,0]-.18)/.15,0,1);yel=cv2.GaussianBlur(yel,(0,0),1.5)
    sky=p[0:255,:];mt=p[250:348].copy()
    l=cv2.GaussianBlur(mt,(0,0),1).mean(2);a=np.zeros(mt.shape[:2],np.float32)
    for x in range(mt.shape[1]):      # ridge line: first dark pixel from the sky down
        col=np.where((l[:,x]<.42)|(np.arange(98)>70))[0];a[col[0]:,x]=1
    a[:, :]=cv2.GaussianBlur(cv2.medianBlur((a*255).astype(np.uint8),9),(0,0),.8)/255.
    return p,t.astype(np.float32),d,yel,sky,np.dstack([mt*a[...,None],a]).astype(np.float32)
def g1(c,sat=.35,gain=1.,gam=1.):return tint(np.dstack([c,np.ones(c.shape[:2],np.float32)]),sat=sat,gain=gain,gam=gam)[...,:3]
@functools.lru_cache(None)
def road_t():
    p,t,d,y,sky,mt=road()
    return g1(t,.2,.62,1.25),g1(d,.62,.74,1.1),y,g1(cv2.resize(sky[:,150:],None,fx=5,fy=5,interpolation=cv2.INTER_CUBIC),.12,.55,1.9),tint(mt,sat=.2,gain=.75,gam=1.15)
def ground(yh,scroll,smear,cx=540,n=7):
    ta,td,ya,_,_=road_t();y0=int(np.ceil(yh+3));Y=yy[y0:]+.5-yh;X=(xx[y0:]-cx);z=1000/Y;Xw=X*z/1000;o=0
    far=np.clip((z-14)/60,0,1)[...,None]
    for k in range(n):
        zw=z+scroll+smear*(k/n-.5)
        c=cv2.remap(ta,((Xw/1.1*440)%880).astype(np.float32),((-zw/3.55*900)%1800).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
        ph=zw%12.;u=((Xw+.1)/.4*159).astype(np.float32);v=((2.0-(ph))/2.0*799).astype(np.float32)
        m=cv2.remap(ya,u,v,cv2.INTER_LINEAR);dc=cv2.remap(td,u,v,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        c=c*(1-m[...,None])+dc*m[...,None];o=o+c
    o/=n
    e=np.exp(-((np.abs(Xw)-4.6)/.10)**2)[...,None];o=o*(1-e*.75)+np.float32([.50,.60,.68])*e*.75
    sand=np.clip((np.abs(Xw)-5.1)/.5,0,1)[...,None];sc=np.float32([.20,.265,.33])*(1+.16*cloud(5)[((z+scroll)*60%1800).astype(int),((Xw*70)%1000).astype(int)][...,None])*(.72+.28*np.clip(Y/60,0,1))[...,None];o=o*(1-sand)+sc*sand
    o=o*(1-far*.5)+np.float32([.24,.31,.37])*far*.5;return y0,o
# ---- finish ----------------------------------------------------------
VIG=1-.42*np.clip((((xx-540)/760)**2+((yy-930)/1250)**2)-.35,0,1)[...,None]
def finish(im,n):
    im=np.clip(im,0,None)*VIG*1.12;im=im/(1+.12*np.maximum(im-.6,0)*2)
    r=np.random.default_rng(1000+n);g=r.normal(0,1,(H,W)).astype(np.float32);g=cv2.GaussianBlur(g,(0,0),.75)*1.55
    l=im.mean(2);im=im+(g*(.017+.030*np.sqrt(np.clip(l,0,1))*(1-.5*l)))[...,None]+np.float32([.012,.010,.012])
    return (np.clip(im,0,1)*255+.5).astype(np.uint8)
