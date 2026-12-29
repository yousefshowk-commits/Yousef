from kit import *
# ===== 4 البحث  5.45-6.75 : dictionary pages race past under him =====
FL=[5.16]
while FL[-1]<6.42:FL.append(FL[-1]+np.interp(FL[-1],[5.3,5.9,6.35],[.075,.085,.21]))
@functools.lru_cache(None)
def pg(k,back=False):
    x=tint(L(f'page{1+k%5}'),sat=.45,gain=.80,gam=1.2);w=x.shape[1];s=np.linspace(0,1,w)[None,:,None];s=s if back else 1-s   # gutter shadow at the spine
    x=x.copy();x[...,:3]*=1-.55*np.exp(-s*9);return x
def leaf(th,cx,yt,yb,ht,hb,bend=.5):
    u=np.linspace(0,1,9);ph=th+bend*(u-.4)*np.sin(th);du=1/8;c=np.r_[0,np.cumsum((np.cos(ph[1:])+np.cos(ph[:-1]))/2*du)];s=np.r_[0,np.cumsum((np.sin(ph[1:])+np.sin(ph[:-1]))/2*du)]
    X=np.stack([cx+c*ht*(1+.10*s),cx+c*hb*(1+.16*s)]);Y=np.stack([yt-s*ht*.62,yb-s*hb*.55]);v=np.linspace(0,1,3)[:,None];X=X[:1]*(1-v)+X[1:]*v;Y=Y[:1]*(1-v)+Y[1:]*v
    sh=np.repeat((.74+.30*np.cos(ph-.9))[None],3,0);return X,Y,np.clip(sh,.35,1.05)
def book(im,t):
    sx,sy=sway(t,4);cx,yt,yb,ht,hb=540+sx*1.4,1262+sy*1.4,1985+sy*1.4,452,640;n=sum(f<t for f in FL)
    base=np.zeros((H,W),np.float32);cv2.fillPoly(base,[np.int32([(cx-ht-14,yt+8),(cx+ht+14,yt+8),(cx+hb+30,yb+50),(cx-hb-30,yb+50)])],1,cv2.LINE_AA);b=solid(base,(.05,.07,.10));im=over(shadow(im,b,0,-10,70,.75),b)
    for th,k,back in((np.pi,n+1,True),(0.,n,False)):
        X,Y,S=leaf(th+(-.05 if back else .05),cx,yt,yb,ht,hb,.0);p=pg(k,back)
        if back:X,Y,S=X[:,::-1],Y[:,::-1],S[:,::-1]
        im=over(im,mesh(p,X,Y,S*.94))
    act=[(k,f) for k,f in enumerate(FL) if f<t<f+.30]
    for k,f in act:
        e=ease((t-f)/.30);v=6*((t-f)/.30)*(1-(t-f)/.30)/.30/30*np.pi;L0=None
        for q in((-.25,.25) if v>.2 else (0,)):
            th=np.pi*(1-np.clip(e,0,1))+q*v*.8;th=np.clip(th,.03,np.pi-.03);X,Y,S=leaf(th,cx,yt,yb,ht,hb,.27);back=th>np.pi/2;p=pg(k+(1 if back else 2),back)
            if back:X,Y,S=X[:,::-1],Y[:,::-1],S[:,::-1]
            l=mesh(p,X,Y,S);L0=l if L0 is None else (L0+l)/2
        L0=mblur(L0,min(60,v*70*np.sin(np.pi*e)+4),min(30,v*20))*np.clip((yy-(yt-104))/36,0,1)[...,None];im=over(shadow(im,L0,-10,22,30,.4),L0)
    return im
def him45(t):
    sx,sy=sway(t,4);z=1.20+.03*seg(t,5.45,7.95);return him(t,540+sx,lerp(430,322,ease(seg(t,6.45,6.95)))+sy,z)
def shot4(t,n):
    sx,sy=sway(t,4);im=backdrop(t,12,620,700)
    im=line(im,[('وأدمنا',5.50)],560,235,96,t,6.04,dx=sx*.5,dy=sy*.5)
    a=6.16
    if t>a-.05 and t<6.78:   # the word turns in like a page
        p=out3(seg(t,a-.03,a+.12));l=T('البحث',285,True);s=l.shape;g=warp(l,np.float32([[1,0,540-s[1]/2+sx*.6],[(1-p)*.10,max(p,.05),(400-(1-p)*70)-s[0]/2*max(p,.05)+sy*.6]]))
        g=g*ease(seg(t,a-.03,a+.03))*(1-ease(seg(t,6.62,6.74)));g=mblur(g,0,(1-p)*40);im=over(shadow(im,g,8,14,26,.55),g)
    h=him45(t);im=puthim(im,h);return book(im,t)
# ===== 5 المعنى  6.75-7.95 : the page with the meaning cut out =====
@functools.lru_cache(None)
def sheet():
    "1300x2200 sheet; face window + cut words"
    p=cv2.resize(cv2.imread('lay/pagebig.png'),(1300,2200),interpolation=cv2.INTER_AREA);q=cv2.resize(cv2.rotate(cv2.imread('lay/paper.png'),0),(1300,2200),interpolation=cv2.INTER_AREA)
    bl=np.zeros((2200,1300),np.float32);bl[1330:1770]=1;bl=cv2.GaussianBlur(bl,(0,0),3)[...,None];p=p*(1-bl)+q*bl*np.float32([.96,.97,.98])
    x=tint(np.dstack([p.astype(np.float32)/255,np.ones((2200,1300),np.float32)]),sat=.5,gain=.86,gam=1.15)
    r=np.random.default_rng(4);m=np.zeros((2200,1300),np.uint8);y=360
    while y<1235:
        k=np.clip((y-360)/110,0,1)*np.clip((1235-y)/70,.55,1);hw=lerp(170,338,k);x0,x1=650-hw+r.integers(-26,10),650+hw+r.integers(-10,26);cv2.fillPoly(m,[np.int32([(x0,y),(x1,y+r.integers(-5,5)),(x1+r.integers(-3,3),y+77),(x0,y+75)])],255,cv2.LINE_AA);y+=73
    for a,b,c in((880,250,150),(250,190,170),(610,265,120),(1090,520,130),(100,700,120),(1080,1010,120),(130,1130,130),(860,1860,190),(300,1945,150),(620,2030,180)):cv2.fillPoly(m,[np.int32([(a,b),(a+c,b+3),(a+c-2,b+58),(a+1,b+55)])],255,cv2.LINE_AA)
    return x,m.astype(np.float32)/255
@functools.lru_cache(None)
def mword():
    l=T('المعنى',330,True)[...,3];m=np.zeros((2200,1300),np.float32);h,w=l.shape;y,x=1590-h//2,650-w//2;m[y:y+h,x:x+w]=l;return m
def cut_sheet(t):
    x,m=sheet();o=ease(seg(t,7.22,7.30));mm=np.maximum(m,mword()*o);x=x.copy()
    e=np.clip(cv2.GaussianBlur(mm,(0,0),2)-mm,0,1);x[...,:3]*=(1+.55*np.clip(np.roll(mm,(3,3),(0,1))-mm,0,1)-.35*np.clip(np.roll(mm,(-3,-3),(0,1))-mm,0,1))[...,None]
    f=T('ففقدنا',104,False,INK);a=ease(seg(t,6.78,6.88));h,w=f.shape[:2];y0,x0=1385-h//2,650-w//2;r=x[y0:y0+h,x0:x0+w];x[y0:y0+h,x0:x0+w]=np.dstack([r[...,:3]*(1-f[...,3:]*a)+f[...,:3]*a,r[...,3]])
    x*=(1-mm)[...,None];return x
def sheetmat(t):
    a=ease(seg(t,6.44,6.80));sx,sy=sway(t,5);z=1+.05*seg(t,6.8,7.95);q=in3(seg(t,7.62,7.97));s=.94*z*(1+q*13)
    # camera dives into the loop of the letter
    fx,fy=652,1560;cx,cy=540+sx*1.6+(fx-650)*s,940+sy*1.6+(fy-1100)*.94*z;cy=lerp(cy,960,ease(seg(t,7.62,7.9)));cx=lerp(cx,540,q)
    M1=mat(cx,cy,s,fx,fy,lerp(0,5,q));P=np.float32([[0,0],[1300,0],[1300,2200],[0,2200]]);D=(M1[:,:2]@P.T).T+M1[:,2]
    S=np.float32([[80,1235],[540,1262],[540,1985],[-100,1985]]);D=lerp(S,D,a)
    lift=np.sin(a*np.pi)*90;D[:2]+=np.float32([0,-lift]);return cv2.getPerspectiveTransform(P,np.float32(D)),a,q
def shot5_front(im,t):
    M,a,q=sheetmat(t);f=cv2.warpPerspective(cut_sheet(t),M,(W,H),flags=cv2.INTER_LINEAR);f*=ease(seg(t,6.42,6.50))
    if a<1:f=mblur(f,0,70*np.sin(a*np.pi))
    im=shadow(im,f,16,22,30,.62);im=over(im,f);return im
def shot5(t,n):
    im=backdrop(t,12,620,700);im=puthim(im,him45(t));im=im*(1-ease(seg(t,7.60,7.74)))
    k=ease(seg(t,7.80,7.94));return shot5_front(im,t)*(1-k)
# ===== 6 الجديد  7.95-9.50 : boxes land one on another =====
BX=[(7.93,'box1',190,1735,.62,-2,0),(8.05,'box3',560,1700,.62,3,1),(8.18,'box1',925,1745,.60,2,1),(8.33,'box3',300,1330,.60,-4,0),(8.46,'box1',745,1345,.64,3,0),(8.60,'box3',1010,1130,.50,6,1),(8.68,'box1',470,985,.56,-3,1),(8.90,'box3',60,980,.55,-7,0),(9.02,'box3',820,820,.52,5,0),
    (9.10,'box1',180,660,.60,4,0),(9.16,'box3',620,560,.66,-4,1),(9.21,'box1',970,400,.66,-5,0),(9.26,'box3',260,280,.74,6,0),(9.30,'box1',690,150,.74,3,1),(9.33,'box3',1010,20,.70,-3,0)]
def boxes(im,t,part=0.):
    imp=0
    sx,sy=sway(t,4)
    for k,(a,n,x,y,s,r,f) in enumerate(BX):
        d=.17
        if t<a:continue
        q=min((t-a)/d,1);y1=y-(1-q*q)*(1500 if y>700 else 1100);b=0
        if q>=1:w=t-a-d;b=np.exp(-w*16)*np.sin(w*42)*16;y1-=abs(b)
        l=TL(n,.42,.86 if n=='box1' else .72,1.15,bool(f));sd=1 if x>540 else -1;X=x+sd*part*(900+130*(k%3))+sx*(.6+k*.12);R=r+(1-q)*9*sd+sd*part*14+b*.12
        g=warp(l,mat(X,y1+sy*(.6+k*.1)+part*part*160,s*1.06,l.shape[1]/2,l.shape[0]/2,R));v=q*2*1400/d/30 if q<1 else 0
        if v>4:g=mblur(g,0,v*.42)
        if part>0:g=mblur(g,60*np.sin(np.pi*min(part,1)),0)
        im=shadow(im,g,10,26,36,.62);im=over(im,g)
        if 8.93>a and k==6:im=yield_word(im,t)
    return im
def yield_word(im,t):
    # rides on top of the pile, knocked up by every landing
    k=sum(np.exp(-(t-a-.17)*13)*np.sin(max(t-a-.17,0)*30)*(26 if t>a+.17 else 0) for a,*_ in BX if t>a+.17 and a>8.6)
    p=in3(seg(t,8.62,8.75));sx,sy=sway(t,4)
    return big(im,'الجديد',285,540+sx,560-(1-p)*260-abs(k)+sy,t,8.70,9.40,rot=k*.05,mv=(0,(1-p)*90))
def shake(im,t):
    k=sum(np.exp(-(t-a-.17)*22)*np.sin((t-a-.17)*75)*7 for a,*_ in BX if t>a+.17)
    return im if abs(k)<.4 else cv2.warpAffine(im,np.float32([[1,0,0],[0,1,k]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
def floor(im,yh,t,c=(.10,.145,.20),lx=540):
    g=np.clip((yy-yh)/40,0,1);l=np.exp(-(((xx-lx)/560)**2+((yy-yh-230)/260)**2));f=(.30+1.0*l)*(1+.05*cloud(17)[100:100+H,100:100+W]);return im*(1-g[...,None])+f[...,None]*np.float32(c)*g[...,None]
def shot6(t,n):
    im=backdrop(t,14,540,900,.9);im=line(im,[('وأدمنا',8.03)],540,330,100,t,8.58)
    return shake(boxes(im,t),t)*ease(seg(t,7.93,8.05))
# ===== 7 المفيد  9.50-10.65 : the water jar nobody touched =====
@functools.lru_cache(None)
def webm():
    w=cv2.imread('img/web17.jpg').astype(np.float32)/255;g=w.mean(2);g=np.clip(g-cv2.GaussianBlur(g,(0,0),7),0,1)*5.5;m=np.zeros_like(g);cv2.fillPoly(m,[np.int32([(375,55),(470,100),(700,150),(1023,255),(1023,300),(900,400),(760,520),(640,590),(560,560),(470,480),(440,420),(400,250)])],1);m=cv2.GaussianBlur(m,(0,0),14)
    return cv2.resize(np.clip(g*m,0,1),None,fx=1.6,fy=1.6,interpolation=3)
def shot7(t,n):
    sx,sy=sway(t,4);u=seg(t,9.4,10.65);im=backdrop(t,15,640,820,.95);im=floor(im,1640,t,(.085,.125,.175),600)
    ray=np.exp(-(((xx-(980-(yy)*.42))/170)**2))*np.clip(1.15-yy/1900,0,1);im=scr(im,ray*.10)
    im=line(im,[('فتركنا',9.60)],560,250,100,t,10.03,dx=sx*.4)
    j=TL('jar',.40,.88,1.12);s=.745*(1+.05*u);cx,cy=540+sx*1.5,1235+sy*1.5
    sh=np.exp(-(((xx-cx-60)/420)**2+((yy-cy-s*690)/52)**2));im=im*(1-.75*sh[...,None])
    g=warp(j,mat(cx,cy,s,500,723));gy=np.clip((yy-560)/900,0,1);a=g[...,3]
    d=np.clip(cv2.GaussianBlur(a,(0,0),2)-np.roll(cv2.GaussianBlur(a,(0,0),12),46,0),0,1)*(.75+.25*cloud(18,6)[100:100+H,100:100+W]);g=np.dstack([g[...,:3]*(1-.62*d[...,None])+np.float32([.42,.52,.60])*.62*d[...,None]*a[...,None],a])   # settled dust
    # the word, uncovered from under dust
    p=seg(t,10.10,10.24)
    if p>0:
        l=T('المفيد',290,True);nz=cv2.resize(cloud(33)[200:900,200:1700],(l.shape[1],l.shape[0]));k=np.clip((nz+2.6-(1-p)*4.6)*2.2,0,1)[...,None]*(.94+.06*nz[...,None]);im=big(im,None,0,540+sx*.7,440+sy*.7,t,10.12,10.55,layer=np.clip(l*k,0,1),fi=.04)
    im=shadow(im,g,40,20,60,.5);im=over(im,g)
    w=webm();f=cv2.warpAffine(w,mat(cx-105,cy-420,s*.62,500,330,-14),(W,H));im=scr(im,f*.55)
    f=cv2.warpAffine(w,mat(cx+210,cy-300,s*.50,500,330,150),(W,H));im=scr(im,f*.35)
    im=scr(im,dust(t,3,14,-9)*.32*np.exp(-((xx-(980-yy*.42))/420)**2))
    return im
def storm(im,t,a,b,c,seed=44,col=(.36,.47,.57)):
    "sand sweeps over the lens: rises a..b, clears b..c"
    if not a<t<c:return im
    k=ease(seg(t,a,b))*(1-ease(seg(t,b,c)));x=np.linspace(0,1,W)[None];n_=cloud(seed,5);n_=np.hstack([n_,n_[:,::-1]]);z=np.take(n_,(np.arange(W)+int(t*2600))%n_.shape[1],1)[100:100+H];z=mblur(z,60,6)
    m=ease(k*1.9-.62+z*.26)
    return im*(1-m[...,None])+np.float32(col)*(.72+.10*z[...,None])*m[...,None]

def page_drop(im,t):
    "the sign's white panel is a page: it falls into the book (5.44-5.62)"
    a=in3(seg(t,5.44,5.62))*.4+seg(t,5.44,5.62)*.6
    if a>=1:return im
    P=np.float32([[0,0],[1000,0],[1000,1420],[0,1420]]);D0=np.float32([[-60,-120],[1140,-120],[1140,2060],[-60,2060]]);D1=np.float32([[540,1262],[992,1262],[1180,1985],[540,1985]])
    f=cv2.warpPerspective(pg(0),cv2.getPerspectiveTransform(P,np.float32(lerp(D0,D1,a))),(W,H));f=mblur(f,0,80*np.sin(a*np.pi));return over(shadow(im,f,0,20,50,.5),f)
