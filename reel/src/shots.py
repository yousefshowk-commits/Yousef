from eng import *
IV=(.80,.90,.95)
def word(im,n,cx,cy,s,op=1.,sh=.55,rot=0,layer=None,b=0,mv=(0,0)):
    w=L(n) if layer is None else layer;f=warp(w,mat(cx,cy,s,w.shape[1]/2,w.shape[0]/2,rot));f=blur(f,b)
    if mv!=(0,0):f=mblur(f,*mv)
    if op<=0:return im
    f=f*op;return over(shadow(im,f,8,14,26,sh),f)
def backdrop(t,sd=11,lx=560,ly=760,g=1.):
    dx,dy=sway(t*.6,14);n=np.roll(cloud(sd),(int(dy),int(dx)),(0,1))[100:100+H,100:100+W]
    l=np.exp(-(((xx-lx)/620)**2+((yy-ly)/800)**2));v=(.045+.185*l)*(1+.09*n)*g
    return v[...,None]*np.float32([.62,.92,1.30])
@functools.lru_cache(None)
def nutlay():
    S,K,N=(tint(L(n),sat=.55,gain=g,gam=1.12) for n,g in(('shell',1.12),('kernel',1.10),('nut',.95)));return S,K,N
def shot1(t,n):
    """0.00-2.90  the charger cable drags the 'brain' out of the shell"""
    sx,sy=sway(t,4);z=1+.035*t/2.9
    im=backdrop(t,lx=470)
    # far cables, out of focus
    for k,(x,sc,b,le) in enumerate([(150,.30,9,560),(985,.36,12,760),(700,.22,8,300)]):
        q=np.sin(t*1.1+k*2)*14
        im=over(im,cable([(x+q+sx*.3,le+40*k),(x+q*.8+14,le-160),(x+q*.4-10,le-420),(x,-90)],sc,b)*.55)
    # words that lead up to it
    for w,cx,a in(('w_ajhiza',775,.05),('w_thakiya',540,.84),('w_zadatna',330,1.42)):
        o=ease(seg(t,a,a+.10))*(1-ease(seg(t,2.62,2.78)));im=word(im,w,cx+sx*.5,252+sy*.5+(1-o)*8,1.0,o*.92,.4)
    # the word itself, behind his head: it drains hollow
    if t>=1.89:
        w=L('w_ghabaa');a=w[...,3];ed=np.clip((cv2.dilate(a,np.ones((5,5)))-cv2.erode(a,np.ones((5,5))))*1.,0,1);h=a.shape[0]
        lv=lerp(20,h-20,ease(seg(t,2.12,2.55)));f=np.clip((np.arange(h)[:,None]-lv)/6+.5,0,1);aa=np.maximum(a*f,ed*.95)
        lay=np.dstack([aa*.86,aa*.93,aa*.97,aa]).astype(np.float32)
        o=ease(seg(t,1.87,1.95))*(1-ease(seg(t,2.66,2.80)));p=1+.05*(1-out3(seg(t,1.92,2.2)))
        im=word(im,None,548+sx*.6,454+sy*.6,.80*p,o,.6,layer=lay)
    hs=1.27*z;hx,hy=392-345*hs+sx,360-20*seg(t,0,2.9)+sy
    him=place_him(int(round((t+.12)*30)),False,hx,hy+42,hs);im=shadow(im,him,26,30,60,.6);im=over(im,him)
    # foreground nut
    S,K,N=nutlay();ks=.93*(1+.05*t/2.9);x=782+sx*2.2;y=1490+sy*2.2
    trem=seg(t,1.0,1.8);jit=trem*np.sin(t*95)*3.2;pull=in3(seg(t,1.80,2.06));rock=np.exp(-max(t-2.0,0)*5)*np.sin((t-2.0)*26)*5 if t>2.0 else 0
    rot=-13+rock-trem*3*(t<2.0);ax,ay=400,470
    sh=warp(S,mat(x+jit,y,ks,ax,ay,rot));im=shadow(im,sh,-30,34,70,.75);im=over(im,sh)
    kx,ky=x+jit*1.6+250*pull**.55,y-lerp(0,1,trem)*26-pull*1950
    if t<2.09:
        kl=warp(K,mat(kx,ky,ks*(1+.04*trem),ax,ay,rot-trem*4+pull*30))
        if pull>.02:kl=mblur(kl,0,min(150,pull*260))
        im=shadow(im,kl,-8,22,24,.7);im=over(im,kl)
    px,py=kx+30,ky-150
    if t<2.12:
        sl=1-trem;c=cable([(px-10,py+30),(px+70,py-190),(1012-40*sl,py-560+60*sl),(1000+30*sl,py-1000),(960,py-1700)],.60)
        if pull>.02:c=mblur(c,0,min(120,pull*200))
        im=shadow(im,c,-22,26,22,.45);im=over(im,c)
    # the closed half shuts over the lens
    c=seg(t,2.58,2.84)
    if c>0:
        e=in3(c)*.55+c*.45;s=lerp(.9,4.6,e**1.5);l=warp(N,mat(lerp(1500,560,out3(c)),lerp(1950,960,out3(c)),s,500,540,lerp(40,8,c)));l=np.dstack([l[...,:3]*lerp(.8,.42,c),l[...,3]])
        l=blur(l,lerp(3,9,c));im=shadow(im,l,-40,-30,90,.8);im=over(im,l)
    return im
SPEED=lambda t:np.interp(t,[2.9,3.1,4.2,4.45,5.6],[30,46,60,34,9])
_ts=np.arange(2.8,6.2,1/240);_sc=np.r_[0,np.cumsum(SPEED(_ts)[:-1]/240)]
SCR=lambda t:float(np.interp(t,_ts,_sc))
def sky(t,dx=0,dy=0,g=1.):
    s=road_t()[3];M=np.float32([[1,0,-900-14*(t-2.9)+dx],[0,1.12,-40+dy]]);k=cv2.warpAffine(s,M,(W,H),borderMode=cv2.BORDER_REFLECT)
    v=np.clip(yy/1400,0,1)[...,None];return k*(.30+.62*v)*g+np.float32([.02,.03,.04])
def mountains(yh,dx,s=1.7,g=1.):
    m=road_t()[4];f=warp(m,mat(540+dx,yh+4,s,503,95));return np.dstack([f[...,:3]*g,f[...,3]])
def shot2(t,n):
    """2.90-4.45  he rises behind the horizon while the road races under him"""
    sx,sy=sway(t,5);yh=1442+sy*.6;u=(t-2.9)/1.55
    im=sky(t,sx*.3,sy*.3,1.1);snk=in3(seg(t,4.18,4.47))
    if snk<1:
        hs=lerp(1.44,1.49,u);i=int(round((t+10.8)*30));him=place_him(i,True,540-358*hs+sx,-4-30*u+sy+snk*1750,hs,46)
        if snk>.02:him=mblur(him,0,snk*110)
        im=shadow(im,him,0,20,80,.2);im=over(im,him)
        ed=np.clip((np.abs(xx-540)-400)/150,0,1)[...,None]**2;im=im*(1-.55*ed)
    hz=np.exp(-((yy-yh)/110)**2)[...,None]*.5*(yy<yh)[...,None];im=im*(1-hz)+np.float32([.13,.19,.24])*hz
    im=over(im,mountains(yh,sx*1.2))
    v=SPEED(t);y0,g=ground(yh,SCR(t),v/30*.55,540+sx*1.2);im[y0:]=g
    # painted words on the tarmac
    a=seg(t,3.0,3.10)
    if 3.0<=t<3.56:
        q=in3(seg(t,3.38,3.54));w=L('w_admanna');s=lerp(.25,1.25,out3(a))+q*4;im=road_word(im,w,540,lerp(1465,1556,out3(a))+q*900,s,min(1,a*2)*(1-q**.5*.6),q)
    if 3.62<=t<4.36:
        a=out3(seg(t,3.60,3.73));q=in3(seg(t,4.10,4.33));d=seg(t,3.73,4.10);w=L('w_sura')
        im=road_word(im,w,540,lerp(1455,1556,a)+14*d+q*1100,lerp(.18,.94,a)+.08*d+q*3.2,1-q**.5*.5,max(q,(1-a)*.35))
    return im
def road_word(im,w,cx,cy,s,op,mv):
    h,ww=w.shape[:2];hw=ww*s/2;hh=h*s/2*.92;k=.86
    M=cv2.getPerspectiveTransform(np.float32([[0,0],[ww,0],[ww,h],[0,h]]),np.float32([[cx-hw*k,cy-hh],[cx+hw*k,cy-hh],[cx+hw,cy+hh],[cx-hw,cy+hh]]))
    f=cv2.warpPerspective(w,M,(W,H),flags=cv2.INTER_AREA if s<.6 else cv2.INTER_LINEAR)
    wear=np.clip(1.02+.10*cloud(21)[100:100+H,100:100+W],.72,1)[...,None];f=f*wear*op*np.float32([.93,.96,.98,1])
    if mv>.02:f=mblur(f,0,mv*170)
    return over(shadow(im,f,0,10,16,.5),f)
def signlay():
    s=L('sign').copy();return s
@functools.lru_cache(None)
def sign_t():
    s=L('sign');r=s[930:950].mean(0);d=np.zeros((420,)+s.shape[1:],np.float32)
    for k in range(420):d[k]=np.roll(r,int(k*.022),0)*np.float32([.9,.9,.9,1])
    s=np.vstack([s[:940],d]);s=tint(s,sat=.10,gain=1.0,gam=1.);h,w=s.shape[:2];s[-60:]*=np.linspace(1,.0,60)[:,None,None]**.5
    g=np.zeros((h,w),np.float32);cv2.fillPoly(g,[np.int32([(562,46),(1305,49),(1305,358),(560,354)])],1);g=cv2.GaussianBlur(g,(0,0),1.5)[...,None]
    s=s.copy();s[...,:3]=s[...,:3]*(1-g)+s[...,:3]*np.float32([.60,.80,.98])*g*1.0;return s,g
def shot3(t,n):
    """4.45-5.45  same road, he is gone: the signs carry the words, then lose them"""
    sx,sy=sway(t,5);yh=1442+sy*.6;u=(t-4.45)/1.0
    im=sky(t,sx*.3,sy*.3,1.25);im=over(im,mountains(yh,sx*1.2,1.7+.03*u))
    v=SPEED(t);y0,g=ground(yh,SCR(t),v/30*.55,540+sx*1.2);im[y0:]=g
    s,gm=sign_t();s=s.copy();h,w=s.shape[:2]
    def paint(name,cx,cy,sc,a0,b0,b1,col):
        o=ease(seg(t,a0,a0+.07))
        if o<=0:return
        k=L(name);f=cv2.warpAffine(k,mat(cx,cy,sc,k.shape[1]/2,k.shape[0]/2),(w,h),flags=cv2.INTER_AREA);A=f[...,3]*o
        e=seg(t,b0,b1)
        if e>0:   # weather away: rub off in patches
            nz=cv2.resize(cloud(33)[200:900,200:1700],(w,h));A=A*np.clip((nz+2.4-e*5.2)*2.2,0,1)
        s[...,:3]=s[...,:3]*(1-A[...,None])+np.float32(col)*A[...,None]
    paint('w_faqadna',1655,228,1.22,4.55,5.18,5.40,(.10,.13,.17));paint('w_wijha',934,190,1.12,4.94,5.22,5.45,(.80,.90,.96))
    f=warp(s,signmat(t));o=ease(seg(t,4.47,4.54))
    fx,fy=signmat(t)@np.float32([1836,1325,1]);cs=np.exp(-(((xx-fx-30)/95)**2+((yy-fy)/13)**2))[...,None];im=im*(1-.6*cs*o)
    im=shadow(im,f*o,16,26,46,.42);im=over(im,f*o)
    # dust crossing the lens
    c=cloud(41,5);c=np.vstack([np.hstack([c,c[:,::-1]]),np.hstack([c,c[:,::-1]])[::-1]]);q=np.take(np.take(c,(np.arange(H)+int(t*160))%c.shape[0],0),(np.arange(W)+int(t*1500))%c.shape[1],1);q=np.clip(q-.35,0,1.6)*np.exp(-((yy-1500)/330)**2);im=im+(q*.055)[...,None]*np.float32([.62,.82,1.])
    return im
def signmat(t):
    sx,sy=sway(t,5);u=(t-4.45)/1.0;a=out3(seg(t,4.40,4.66));return mat(540+sx*1.6,lerp(880,800,a)-78*u+sy*1.6,lerp(.38,.615,a)+.085*u,1268,205)
def dash_panel(im,t):
    "a road dash lifts off the tarmac and settles as the sign's panel (cut 2|3)"
    if not 4.33<=t<4.66:return im
    a=ease(seg(t,4.33,4.54));q0=np.float32([[530,1500],[550,1500],[566,1610],[514,1610]]);M=signmat(t)
    q1=np.float32([M[:,:2]@np.float32(p)+M[:,2] for p in((562,46),(1305,49),(1305,358),(560,354))]);q=lerp(q0,q1,a)
    m=np.zeros((H,W),np.float32);cv2.fillPoly(m,[np.int32(np.round(q*16))],1.,cv2.LINE_AA,4);m=cv2.GaussianBlur(m,(0,0),1.2)
    m=mblur(m,0,60*np.sin(a*np.pi))*(1-ease(seg(t,4.55,4.62)))*ease(seg(t,4.33,4.37));m=m[...,None]
    col=lerp(np.float32([.20,.42,.56]),np.float32([.13,.20,.27]),a**1.5);return im*(1-m)+col*(1+.07*cloud(9)[100:100+H,100:100+W][...,None])*m
def frame(n):
    t=n/FPS
    if t<2.90-1e-6:im=shot1(t,n)
    elif t<4.45-1e-6:
        im=shot2(t,n)
        c=seg(t,2.83,3.02)
        if c<1:   # the nut slides off the lens and leaves the road
            N=nutlay()[2];e=in3(c)*.6+c*.4;l=warp(N,mat(lerp(560,300,e),lerp(960,-2300,e),lerp(4.6,5.0,e),500,540,8));l=np.dstack([l[...,:3]*.42,l[...,3]]);im=over(im,mblur(blur(l,8),0,90))
    else:im=shot3(t,n)
    return finish(dash_panel(im,t),n)
