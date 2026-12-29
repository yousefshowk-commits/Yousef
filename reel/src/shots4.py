from shots3 import *
# ===== 14 وبالتالي فقدنا  20.80-22.00 : his face, almost nothing else =====
def shot14(t,n):
    sx,sy=sway(t,4);u=seg(t,20.8,22.0);im=backdrop(t,23,540,760,.85)
    h=him(t,540+sx,lerp(-190,-250,u)+sy,lerp(1.80,1.86,u),True);im=puthim(im,h,.3)
    ed=np.clip((np.abs(xx-540)-380)/170,0,1)[...,None]**2;lo=np.clip((yy-1380)/360,0,1)[...,None];im=im*(1-.55*ed)*(1-.72*lo)
    im=line(im,[('وبالتالي',20.82)],540,1520,92,t,21.44)
    im=big(im,'فقدنا',200,540,1560+22*seg(t,21.5,22.0),t,21.55,21.90,fi=.16)
    return im*(1-.9*ease(seg(t,21.86,22.0)))
# ===== 15 تزكيتنا  22.00-23.98 : clear water going murky =====
@functools.lru_cache(None)
def glassbg():
    g=L('glass')[...,:3];x=cv2.resize(g,None,fx=.80,fy=.80,interpolation=cv2.INTER_AREA);h,w=x.shape[:2]                     # 1074x1557
    up_=cv2.GaussianBlur(np.repeat(x[:14].mean(0,keepdims=True),700,0),(0,0),20);x=np.vstack([up_,x]);x=np.hstack([np.repeat(cv2.GaussianBlur(x[:,:6].mean(1,keepdims=True),(0,0),12),120,1),x,np.repeat(cv2.GaussianBlur(x[:,-6:].mean(1,keepdims=True),(0,0),12),120,1)])
    a=cv2.GaussianBlur(x,(0,0),18);m=np.zeros(x.shape[:2],np.float32);
    for X0 in(120,120+w):m[:,max(X0-26,0):X0+26]=1
    m[676:724]=np.where(np.abs(np.arange(x.shape[1])-660)<560,1,1);gl=np.zeros_like(m);m=cv2.GaussianBlur(m,(0,0),12)[...,None];x=x*(1-m)+a*m
    return g1(x,.22,.66,1.55)
def murk(t,s,x0,y0,x1,y1):
    "ink-like clouds that sink and spread"
    k=seg(t,22.35,23.70);n1,n2,n3=cloud(61,6),cloud(62,6),cloud(63,4);sh=int(t*46)
    dx=cv2.remap(n1,(xx+80).astype(np.float32),(yy+80-t*30%200).astype(np.float32),1,borderMode=cv2.BORDER_REFLECT);v=cv2.remap(n2,(xx*1.15+dx*85+60).astype(np.float32),((yy-t*110)*.7+n3[:H,:W]*110+260).astype(np.float32),1,borderMode=cv2.BORDER_REFLECT)
    fr=(yy-y0)/(y1-y0);return ease((k*2.5-fr*1.15-.30+v*.26)*1.25),v
def shot15(t,n):
    sx,sy=sway(t,4);u=seg(t,22.0,23.98);z=1.0+.07*u;bg=glassbg();M=mat(540+sx,1150+sy,z,120+552,700+760);im=cv2.warpAffine(bg,M,(W,H),borderMode=cv2.BORDER_REPLICATE)*(1.02-.35*np.clip(np.hypot((xx-560)/760,(yy-1050)/1150),0,1)**2)[...,None]
    P=lambda a,b:tuple((M[:,:2]@np.float32([120+a*.80,700+b*.80])+M[:,2]).tolist())
    im=big(im,'تزكيتنا',285,540+sx*.5,330+sy*.5,t,22.07,23.04,fi=.14)
    # seen through the empty half of the glass
    im=line(im,[('لأنفسنا',23.15)],P(675,0)[0],P(0,470)[1],112,t,23.72,sh=.3)
    w=np.zeros((H,W),np.float32);cv2.fillPoly(w,[np.int32([P(262,868),P(1108,868),P(1096,1290),P(1085,1520),P(1020,1690),P(960,1712),P(420,1712),P(360,1690),P(285,1520),P(272,1290)])],1.,cv2.LINE_AA);el=np.zeros((H,W),np.float32);c=P(685,868);cv2.ellipse(el,(int(c[0]),int(c[1])),(int(423*.8*z),int(9*z)),0,0,360,1.,-1,cv2.LINE_AA);w=cv2.GaussianBlur(np.maximum(w,el),(0,0),1.6)
    a,v=murk(t,1,0,P(0,868)[1],0,P(0,1712)[1]);a=a*w;im=im*(1-.90*a[...,None])+(np.float32([.055,.085,.115])*(1+.30*np.clip(v,-1.5,1.5))[...,None])*.90*a[...,None]
    q=ease(seg(t,23.48,23.98));r=np.hypot((xx-c[0])/1.0,(yy-c[1]-330)/1.35);b=ease((q*1750-r)/420+v*.10*(q>0));return im*(1-b[...,None])+np.float32([.030,.045,.062])*b[...,None]
# ===== 16 آلامنا  23.98-25.40 : a palm pressed on thorns =====
def shot16(t,n):
    sx,sy=sway(t,5);u=seg(t,23.98,25.4);z=1+.05*u;pr=ease(seg(t,24.0,24.75));im=backdrop(t,26,640,760,.85);tr=np.sin(t*70)*2.2*seg(t,24.7,25.0)
    c=TL('cact2',.16,.62,1.35);g=blur(warp(c,mat(110+sx*.6,1240+sy,.86*z,650,600,-24)),5);im=over(im,g)
    c=TL('cactus',.20,.95,1.18);g=warp(c,mat(610+sx,1230+sy,.90*z,560,900,9));im=shadow(im,g,40,26,50,.55);im=over(im,g)
    im=line(im,[('ما',24.10),('عاد',24.30),('نسمع',24.46)],500,150,98,t,25.20,dx=sx*.5,dy=sy*.5)
    im=big(im,'آلامنا',320,500+sx*.5,350+sy*.5,t,24.94,25.22,sc=1+.05*seg(t,24.94,25.3))
    h=TL('hand',.34,.80,1.2);hs=lerp(1.02,.93,pr)*z;g=warp(h,mat(560+sx*1.4+tr,lerp(1560,1440,pr)+sy*1.4,hs,560,560,-6))
    cy=int(1440);g=np.where((yy>1925)[...,None],0,g).astype(np.float32);im=shadow(im,g,lerp(60,16,pr),lerp(70,18,pr),lerp(60,16,pr),.7);im=over(im,g)
    im=im*ease(seg(t,23.98,24.16))
    q=seg(t,25.12,25.40)
    if q>0:im=wires(im,t,op=ease(q),th=lerp(1,1,q),grow=ease(q))                                     # thorns stretch into wires
    return im
# ===== 17 أحلامنا  25.40-26.66 : a kite caught on the lines behind him =====
WR=[(205,262),(258,325),(314,390),(380,470)]
def wires(im,t,op=1.,th=1,grow=1.,bl=.8):
    sx,sy=sway(t,6);m=np.zeros((H,W),np.float32)
    for k,(a,b) in enumerate(WR):
        x=np.linspace(-20,-20+1140*grow,40);u=(x+20)/1140;y=lerp(a,b,u)+np.sin(u*np.pi)*(58+k*9)+sy*.8+4*np.sin(t*2.3+k)*np.sin(u*np.pi);cv2.polylines(m,[np.int32(np.stack([x+sx*.8,y],1)*8)],False,1.,7,cv2.LINE_AA,3)
    m=cv2.GaussianBlur(m,(0,0),bl)*op;return im*(1-m[...,None])+np.float32([.030,.038,.045])*m[...,None]
def wy(k,x,t):a,b=WR[k];u=(x+20)/1140;return lerp(a,b,u)+np.sin(u*np.pi)*(58+k*9)+sway(t,6)[1]*.8
def skybg(t,g=1.):
    s=road_t()[3];k=cv2.warpAffine(s,mat(540-20*(t-25),700,1.25,1500,560),(W,H),borderMode=cv2.BORDER_REFLECT);return k*(.62+.55*np.clip(yy/1700,0,1))[...,None]*1.45*g+np.float32([.035,.05,.062])
@functools.lru_cache(None)
def kitel():
    l=TL('kite',.42,.92,1.05).copy();k=np.clip((l[...,2]-l[...,1]*1.35)/.08,0,1)[...,None];g=l[...,:3].mean(2,keepdims=True)*np.float32([.55,.72,.85]);l[...,:3]=l[...,:3]*(1-k)+g*k;return l
def kite(t):
    f=seg(t,26.36,26.80);k=in3(f)*.6+f*.4;return 852+sway(t,6)[0]-40*k,lerp(372,2150,k),k
def shot17(t,n):
    sx,sy=sway(t,6);u=seg(t,25.4,26.66);im=skybg(t);im=wires(im,t)
    l=kitel();x,y,k=kite(t);r=-24+7*np.sin(t*5.5)*(1-k)-95*k;g=warp(l,mat(x,y,.92,435,170,r));g=mblur(g,0,k*90*(k<1)) if k>.02 else g;im=shadow(im,g,30,46,40,.35);im=over(im,g)
    if k<.05:   # its line, looped over the wire
        m=np.zeros((H,W),np.float32);cv2.polylines(m,[np.int32([(x+44,wy(0,x+44,t)-3),(x+58,wy(1,x+58,t)+3),(x+84,y+58)])],False,1.,3,cv2.LINE_AA);im=over(im,solid(cv2.GaussianBlur(m,(0,0),.7)*.8,(.62,.74,.80)))
    im=line(im,[('ما',25.40),('عاد',25.58),('نسمع',25.76)],470,138,92,t,26.52,dx=sx*.4,dy=sy*.4,sh=.6)
    im=big(im,'أحلامنا',228,410+sx*.5,512+sy*.5+7*np.sin(t*4.5),t,26.20,26.54,rot=4+1.4*np.sin(t*4.5),sh=.65)
    h=him(t,548+sx*.5,lerp(510,494,u)+sy,1.55);im=puthim(im,h,.35)
    im=im*(1-.45*np.clip((yy-1500)/420,0,1)[...,None])
    q=ease(seg(t,26.50,26.68))
    if q>0:b=ease((q*2300-(H-yy)+120*cloud(41,3)[100:100+H,100:100+W]*.3)/500);im=im*(1-b[...,None])+np.float32([.030,.040,.050])*b[...,None]                 # its shadow comes up over us
    return im
# ===== 18 أفعالنا  26.66-28.76 : steps set in wet cement, nobody watching =====
def heal2(f,box,seed=1):
    x0,y0,x1,y1=box;m=np.zeros(f.shape[:2],np.float32);cv2.ellipse(m,((x0+x1)//2,(y0+y1)//2),((x1-x0)//2,(y1-y0)//2),0,0,360,1.,-1);return m
@functools.lru_cache(None)
def cement():
    "clean slab + the two real prints as separate layers (1500x2500)"
    f=L('foot')[...,:3].copy();h,w=f.shape[:2];l=f@np.float32([.114,.587,.299])
    A=l[560:1500,60:1200];A=A/cv2.GaussianBlur(A,(0,0),130)*.52;A=np.clip(A,.30,.80);A=cv2.resize(A,(1500,1300),interpolation=3);S=np.vstack([A,A[::-1,::-1]])[:2500]
    sl=.52+(S-.52)*.62;c=cloud(71,5);c=cv2.resize(c,(1500,2500));sl=sl*(1+.05*c)
    P=[]
    for poly in ([(1335,790),(1325,1180),(1330,1400),(1400,1525),(1500,1520),(1590,1400),(1660,1160),(1680,1050),(1770,860),(1770,740),(1680,670),(1560,690),(1540,800),(1420,960)],[(1900,980),(1925,1120),(2010,1210),(2130,1200),(2210,1090),(2280,920),(2400,760),(2430,560),(2370,450),(2240,440),(2140,500),(2080,680),(2060,820),(1960,900)]):
        m=np.zeros((h,w),np.float32);cv2.fillPoly(m,[np.int32(poly)],1.);m=cv2.GaussianBlur(m,(0,0),26);x0,y0=np.min(poly,0)-60;x1,y1=np.max(poly,0)+60;P.append((l[y0:y1,x0:x1]/.58,m[y0:y1,x0:x1],((x0+x1)/2,(y0+y1)/2)))
    return sl.astype(np.float32),P
PP=[(430,1400,27.02),(752,1085,27.54)]                                                                        # where / when each foot lands
def slab(t,cam=None):
    sl,P=cement();sl=sl.copy()
    for (l,m,c),(X,Y,a) in zip(P,PP):
        p=out3(seg(t,a-.05,a+.10))
        if p<=0:continue
        s=.66;L2=cv2.resize(l,None,fx=s,fy=s,interpolation=3);M2=cv2.resize(m,None,fx=s,fy=s)*p;hh,ww=L2.shape;y0,x0=int(Y+290-hh/2),int(X+210-ww/2);r=sl[y0:y0+hh,x0:x0+ww];sl[y0:y0+hh,x0:x0+ww]=r*(1-M2)+np.clip(L2*.56,0,1)*M2
    w=T('أفعالنا',330,True)[...,3];p=out3(seg(t,27.97,28.09))*(1-ease(seg(t,28.44,28.62)))
    if p>0:                                                                                                    # the word is pressed in, not printed
        hh,ww=w.shape;y0,x0=560+290-hh//2,540+210-ww//2;a=w*p;b=cv2.GaussianBlur(a,(0,0),2.2);d=np.roll(b,(7,5),(0,1))-np.roll(b,(-7,-5),(0,1));r=sl[y0:y0+hh,x0:x0+ww];sl[y0:y0+hh,x0:x0+ww]=np.clip(r*(1-.70*a)+(-d)*.0+np.clip(-d,0,1)*(1-a)*.0-np.clip(np.roll(b,(9,6),(0,1))*-1+a,0,1)*.16+np.clip(np.roll(b,(5,4),(0,1))-a,0,1)*.24,0,1)
    return sl
def slabmat(t):
    sx,sy=sway(t,5);u=seg(t,26.66,28.5);q=ease(seg(t,28.44,28.78));z=1+.05*u;M=mat(540+sx,960+sy,z,750,1250,lerp(-1.5,1.0,u));return M,q
def shot18(t,n):
    M,q=slabmat(t);sl=slab(t);im=cv2.warpAffine(sl,M,(W,H),borderMode=cv2.BORDER_REFLECT)[...,None]*np.float32([.72,.88,1.0])*.80
    im=im*(1.10-.75*np.clip(np.hypot((xx-420)/900,(yy-820)/1250),0,1.2)**1.6)[...,None]
    k=seg(t,26.62,27.25);x=lerp(-200,1900,k);l=TL('kite',.4,1,1);sh=warp(l,mat(x,lerp(1500,700,k),1.5,435,300,-60+40*k))[...,3];sh=cv2.GaussianBlur(sh,(0,0),16);im=im*(1-.5*sh[...,None])       # the kite's shadow crosses the ground
    im=line(im,[('ما',26.70),('عاد',26.86),('نفكر',27.02),('في',27.54)],540,205,104,t,28.42,sh=.7)
    im=im*lerp(.25,1,ease(seg(t,26.66,26.84)))
    for X,Y,a in PP:   # a passing weight darkens the slab for an instant
        w=np.exp(-((t-a)/.07)**2);im=im*(1-.30*w*np.exp(-(((xx-X)/330)**2+((yy-Y)/380)**2)))[...,None]
    return im
# ===== 19 أقوالنا  28.76-30.35 : a tape that runs, tangles and stops =====
HUB=((476,384),(1043,476))
@functools.lru_cache(None)
def cassl():
    x=tint(L('cass'),sat=.0,gain=1.,gam=1.).copy();c=L('cass');g=np.clip((c[...,1]-np.maximum(c[...,0],c[...,2])*1.02)*4,0,1);l=x[...,:3].mean(2);x[...,:3]=x[...,:3]*1.25*(1-g[...,None])+(l*1.25)[...,None]*np.float32([.50,.72,.88])*g[...,None]
    for hx,hy in HUB:cv2.circle(x,(hx,hy),86,(.02,.025,.03,1.),-1,cv2.LINE_AA)
    return np.clip(x,0,1)
def tapeang(t):                                                                                                 # runs, drags, stops
    q=np.interp(t,[28.5,28.8,29.4,29.95,30.12],[0,2.4,8.2,11.6,11.9]);return q
def cass(t):
    x=cassl().copy();a=tapeang(t)
    for k,(hx,hy) in enumerate(HUB):
        r=np.zeros(x.shape[:2],np.float32);cv2.circle(r,(hx,hy),74,1.,9,cv2.LINE_AA)
        for j in range(6):
            th=a*(1 if k else 1.25)+j*np.pi/3;c,s=np.cos(th),np.sin(th);cv2.line(r,(int(hx+c*72),int(hy+s*72)),(int(hx+c*44),int(hy+s*44)),1.,17,cv2.LINE_AA)
        r=cv2.GaussianBlur(r,(0,0),1.6)[...,None];sh=.80+.12*np.roll(r,5,0)[...,0:1];x[...,:3]=x[...,:3]*(1-r)+np.float32([.62,.74,.80])*sh*r
    return x
def ribbon(im,P,w,t,sd=0,op=1.):
    "loose tape: brown, thin, catching light where it twists"
    from scipy.interpolate import CubicSpline
    P=np.float32(P);u=np.linspace(0,1,len(P));n=220;q=np.linspace(0,1,n);C=CubicSpline(u,P)(q);tw=w*(.28+.72*np.abs(np.sin(q*9+sd+t*.9)));d=np.gradient(C,axis=0);d/=np.hypot(d[:,0],d[:,1])[:,None]+1e-6;N=np.stack([-d[:,1],d[:,0]],1);A,B=C-N*tw[:,None]/2,C+N*tw[:,None]/2;f=np.zeros((H,W,4),np.float32)
    for i in range(n-1):
        s=.22+.78*np.exp(-((np.abs(np.sin(q[i]*9+sd+t*.9))-.86)/.10)**2)+.22*np.abs(np.sin(q[i]*23+sd));c=np.float32([.085,.135,.20])*s*1.5;cv2.fillConvexPoly(f,np.int32(np.float32([A[i],A[i+1],B[i+1],B[i]])*8),(float(c[0]),float(c[1]),float(c[2]),1.),cv2.LINE_AA,3)
    f=blur(f,.8)*op;im=shadow(im,f,12,22,14,.55);return over(im,f)
def shot19(t,n):
    sx,sy=sway(t,5);u=seg(t,28.76,30.35);im=backdrop(t,29,540,780,1.0);st=1-seg(t,29.8,30.12)
    im=line(im,[('وما',28.80),('عاد',29.10),('نراجع',29.26)],540,172,98,t,30.08,dx=sx*.5,dy=sy*.5)
    im=big(im,'أقوالنا',285,540+sx*.6,398+sy*.6,t,29.68,30.10)
    h=place_him(min(int(round((t+10.80)*30)),1228),False,540-360*1.52+sx*.6,lerp(505,492,u)+sy,1.52);im=puthim(im,h)
    w=lambda k:9*np.sin(t*2.1*st+k)
    im=ribbon(im,[(140,1960),(60,1700+w(1)),(180,1530+w(2)),(330,1640),(250,1790),(420,1880),(560,1800)],22,t*st,0)
    im=ribbon(im,[(260,1830),(70,1680+w(1)),(34,1430+w(2)),(150,1330),(205,1450+w(3)),(80,1560),(230,1730)],22,t*st,.7);im=ribbon(im,[(820,1800),(1010,1690+w(0)),(1050,1450+w(4)),(960,1340),(900,1440+w(2)),(1020,1590),(880,1740)],22,t*st,2.1)
    c=cass(t);M=mat(545+sx*1.6,1610+sy*1.6,.70*(1+.03*u),736,491,-9.2+1.2*np.sin(t*1.4));g=warp(c,M);im=shadow(im,g,20,30,44,.62);im=over(im,g)
    im=ribbon(im,[(470,1850),(600,1935+w(0)),(760,1850),(900,1905+w(1)),(1010,1760+w(2)),(930,1640+w(3)),(820,1720),(900,1850),(1090,1880)],24,t*st,1.4)
    im=ribbon(im,[(-30,1840),(110,1760+w(4)),(240,1850+w(5)),(360,1780),(300,1900),(470,1960)],20,t*st,2.6)
    if t<28.98:                                                                                                     # the two footprints turn into the two reels
        sl=slab(28.65);M0,_=slabmat(28.5);A=np.float32([[PP[0][0]+210,PP[0][1]+290],[PP[1][0]+210,PP[1][1]+290]]);B=np.float32([M[:,:2]@np.float32(p)+M[:,2] for p in HUB]);p0=(M0[:,:2]@A.T).T+M0[:,2];p1=lerp(p0,B,ease(seg(t,28.70,28.90)));d0,d1=A[1]-A[0],p1[1]-p1[0];s=np.hypot(*d1)/np.hypot(*d0);r=np.arctan2(d1[1],d1[0])-np.arctan2(d0[1],d0[0]);c_,s_=np.cos(r)*s,np.sin(r)*s;R_=np.float32([[c_,-s_],[s_,c_]]);tt=p1[0]-R_@A[0]
        g=cv2.warpAffine(sl,np.float32(np.column_stack([R_,tt])),(W,H),borderMode=cv2.BORDER_REFLECT)[...,None]*np.float32([.72,.88,1.0])*.80*(1.10-.75*np.clip(np.hypot((xx-420)/900,(yy-820)/1250),0,1.2)**1.6)[...,None];o=ease((yy-lerp(-260,2100,seg(t,28.79,28.97)))/240)[...,None];im=im*(1-o)+g*o
    return im*(1-ease(seg(t,30.08,30.32)))
# ===== 20 أصبحنا لوحدنا لكننا مع غيرنا  30.80-34.2 : only him, and the saffron =====
def shot20(t,n):
    sx,sy=sway(t*.7,4);u=seg(t,30.8,33.9);i=min(t+10.35,1318/30);r=ease(seg(t,30.85,32.9));out=ease(seg(t,33.36,33.86))
    g=np.exp(-(((xx-540)/lerp(430,760,r))**2+((yy-lerp(1750,820,r))/lerp(500,1000,r))**2));nz=1+.06*cv2.warpAffine(cloud(31),np.float32([[1,0,-100+8*(t-32)],[0,1,-100+14*(t-32)]]),(W,H),borderMode=cv2.BORDER_REFLECT)
    bg=(g*nz)[...,None]*np.float32([.035,.52,.93])*lerp(.06,.98,r)+np.float32([.010,.022,.034])
    hs=lerp(1.51,1.57,u);h=place_him(int(round(i*30)),True,540-358*hs+sx,lerp(175,130,u)+sy,hs)
    a=h[...,3];e=np.clip(a-cv2.GaussianBlur(a,(0,0),26),0,1)*np.clip((np.abs(xx-540)-250)/160,0,1);im=over(bg,h)                      # light only wraps the cloth edges, never the face
    im=im+(e*.55*r)[...,None]*np.float32([.05,.55,.95]);lo=np.clip((yy-1420)/480,0,1)[...,None];im=im*(1-.45*lo*(1-.3*r))
    return im*ease(seg(t,30.78,31.0))*(1-out)
