from shots2 import *
# ===== 8-9  التنقل / الثوابت  10.65-14.05 : a tent that will not stay =====
@functools.lru_cache(None)
def desert():
    p=cv2.imread('img/sandd17.jpg');p=cv2.resize(p[:,100:900],None,fx=3.4,fy=3.4,interpolation=cv2.INTER_CUBIC).astype(np.float32)/255   # 2720x2312, horizon ~ y 1155
    p=np.hstack([p,p[:,::-1]]);return g1(p,.22,.70,1.35)
@functools.lru_cache(None)
def tarp():
    "woven tent wall: real canvas weave + real soft creases, dyed in the dark bands of a desert tent"
    h,w=1100,1500;Y,X=np.mgrid[:h,:w].astype(np.float32);k=cv2.imread('lay/canvas.png').astype(np.float32).mean(2)/255;k=k[560:1000,20:520];k=k/cv2.GaussianBlur(k,(0,0),14);k=np.vstack([k,k[::-1]]);k=np.hstack([k,k[:,::-1]]);k=np.tile(k,(2,2))[:h,:w]
    c=L('tarp')[:,:680,:3].mean(2);c=cv2.resize(c,(w,h));c=c/cv2.GaussianBlur(c,(0,0),160);c=cv2.GaussianBlur(c,(0,0),9)
    n=cv2.GaussianBlur(np.random.default_rng(5).normal(0,1,(1,w)).astype(np.float32),(0,0),42)[0];n/=n.std();n2=cv2.GaussianBlur(np.random.default_rng(6).normal(0,1,(1,w)).astype(np.float32),(0,0),17)[0];n2/=n2.std()
    xf=(X+30*np.sin(Y/330+X/500)).clip(0,w-1).astype(np.int32);v=Y/h;f=.86+.13*n[xf]*(.45+.55*v)+.05*n2[xf]*(1-.5*v)                       # hanging folds
    f=f*(1+.45*(c-1))*(1+1.5*(k-1));b=np.zeros((1,w),np.float32)
    for a,z in((70,190),(214,232),(430,448),(472,700),(724,742),(980,998),(1022,1160),(1184,1202),(1390,1500)):b[0,a:z]=1
    b=cv2.GaussianBlur(b,(0,0),1.6)*(.93+.07*np.sign(np.sin(Y*1.05)));col=np.float32([.56,.70,.80])*(1-b[...,None])+np.float32([.085,.115,.150])*b[...,None]
    for sx_ in(331,860,1290):                                                                          # sewn seams
        d=np.exp(-((X-sx_)/3.0)**2)*.45+np.exp(-((X-sx_-16)/1.8)**2)*.35*(np.sin(Y/4.2)>-.2);f=f*(1-d)
    return np.dstack([col*np.clip(f,.2,1.4)[...,None],np.ones((h,w),np.float32)]).astype(np.float32)
def flap(t,x0,y0,x1,y1,amp,ph=0,nu=15,nv=11,edge=0,sp=1.):
    "cloth pinned at its right side, free at the left"
    u,v=np.meshgrid(np.linspace(0,1,nu),np.linspace(0,1,nv));f=(1-u)**1.0;w=t*sp
    a=np.sin(u*7+w*11+v*2.2+ph);b=np.sin(u*4.2+w*7.3-v*3.1+ph*2)
    X=lerp(x0,x1,u)+amp*.35*f*b;Y=lerp(y0,y1,v)+amp*f*(.75*a+.5*b)+(1-u)*60*np.sin(w*3.1+ph)
    return X,Y,np.clip(.82+.30*np.cos(u*7+w*11+v*2.2+ph)*(.25+f)+.12*np.cos(u*4.2+w*7.3-v*3.1),.35,1.25)
@functools.lru_cache(None)
def ropet():
    r=tint(L('rope'),sat=.45,gain=.95,gam=1.1);return np.hstack([r,r[:,::-1]])
def rope(p0,p1,th,t,slack=0,b=0):
    n=22;u=np.linspace(0,1,n);d=np.float32(p1)-np.float32(p0);Ln=np.hypot(*d);nx,ny=-d[1]/Ln,d[0]/Ln;off=slack*np.sin(u*np.pi)+np.sin(u*np.pi*3+t*31)*3*np.sin(u*np.pi)
    cx=p0[0]+d[0]*u+nx*off;cy=p0[1]+d[1]*u+ny*off+abs(slack)*.4*np.sin(u*np.pi)
    X=np.stack([cx-nx*th/2,cx+nx*th/2]);Y=np.stack([cy-ny*th/2,cy+ny*th/2]);tx=ropet();w=min(int(Ln/th*tx.shape[0]),tx.shape[1]);return blur(mesh(tx[:,:w],X,Y),b)
def sand_mound(im,x,y,w,h,t,op=1.):
    r=((xx-x)/w);top=y-h*np.exp(-r*r*2.2)+5*cloud(23,6)[100:100+H,100:100+W];m=np.clip((yy-top)/7,0,1)*np.exp(-np.clip(np.abs(r)-1.15,0,9)*7)*np.clip((y+h*.9-yy)/(h*.7),0,1);k=.80+.28*np.clip(-r,-1,1)+.09*cloud(24,6)[100:100+H,100:100+W]
    return im*(1-m[...,None]*op)+np.float32([.25,.345,.44])*k[...,None]*m[...,None]*op
def cam89(t):
    a=ease(seg(t,12.38,12.72));return a
def shot89(t,n):
    sx,sy=sway(t,6);a=cam89(t);v=np.sin(a*np.pi)*(0<a<1);u=seg(t,10.65,14.05);pull=in3(seg(t,13.66,13.92))
    if t>=13.66:sx+=np.sin(t*90)*4*np.exp(-(t-13.66)*6)
    dx=lerp(0,430,a)+sx;dy=lerp(0,-250,a)+sy                     # the camera slides along the rope down to the peg
    z=1+.05*u
    im=cv2.warpAffine(desert(),mat(540+dx*.45-60*u,1240+dy*.55,z*.86,1700,1155),(W,H),borderMode=cv2.BORDER_REFLECT)*(1.02-.30*np.clip((900-yy)/900,0,1))[...,None]
    # the tent wall behind him
    fr=seg(t,13.72,14.05);X,Y,S=flap(t,-250+dx*.8,90+dy*.8,1230+dx*.8+in3(fr)*300,1330+dy*.8-in3(fr)*700,lerp(46,90,pull))
    c=mesh(tarp(),X,Y,S*.60);im=over(shadow(im,c,20,40,60,.45),c)
    im=line(im,[('وأدمنا',10.70)],560,250,100,t,11.24,dx=sx*.5,dy=sy*.5)
    # the word wanders with the wind and never settles
    w=seg(t,11.30,12.40);wx=lerp(640,470,w)+16*np.sin(t*5.2);wy=420+15*np.sin(t*7.7);im=big(im,'التنقل',290,wx+dx,wy+dy*1.2,t,11.36,12.34,rot=3.2*np.sin(t*6.1),mv=(24*(1-seg(t,11.33,11.5)),0))
    im=line(im,[('ففقدنا',12.70)],330,285,104,t,13.30,dx=sx*.5,dy=sy*.5)
    # the word that should stand: planted, then torn up with the peg
    if t>13.36:im=big(im,'الثوابت',292,560+sx-140*pull,470+sy-pull*330,t,13.40,13.86,rot=-15*pull,mv=(0,60*np.sin(min(pull,1)*np.pi)),fo=.10)
    h=him(t,lerp(538,588,a)+sx*.6,lerp(455,425,a)+sy,lerp(1.52,1.66,a));im=puthim(im,h)
    px,py=300+(dx-430)*1.35,1560+(dy+250)*1.3                     # peg head
    if t>12.30:
        gx=np.clip((yy-(1610+(dy+250)*1.3))/90,0,1)[...,None];sd=np.float32([.225,.315,.405])*(.80+.10*cloud(27,6)[100:100+H,100:100+W]+.25*np.clip((yy-1500)/420,0,1))[...,None];im=im*(1-gx)+sd*gx
    qx,qy=px-pull*70,py-pull*270;rot=-62-pull*55+(np.sin(t*60)*1.2 if 13.3<t<13.66 else 0)
    p=TL('peg',.45,1.25,.85);s=.80
    q=mat(qx,qy,s,70,110,rot-60+0);                               # rounded head up, body into the sand
    q=mat(qx,qy,s,70,110,68+pull*34+(np.sin(t*60)*1.0 if 13.3<t<13.66 else 0),1);g=warp(p,q)
    if pull>0:g=mblur(g,30*np.sin(pull*np.pi)+4,110*np.sin(pull*np.pi)+4)
    r0=(1180+dx*.9,560+dy*.9) if a<.5 else (1180+(dx-430)*.9+60,640+(dy+250)*.9);r0=(1190+sx,lerp(1190,1330,a)+sy);r1=(lerp(-60,qx+44,a),lerp(1660,qy+96,a)) if a<1 else (qx+44,qy+96)
    im=shadow(im,g,40,30,30,.55)if t>12.3 else im;im=over(im,g) if t>12.3 else im
    rp=rope(r0,r1,lerp(46,52,a),t,slack=-140*pull,b=.6);rp=mblur(rp,70*v,40*v+60*np.sin(pull*np.pi));im=shadow(im,rp,14,46,26,.5);im=over(im,rp)
    if t>12.3:im=sand_mound(im,px+95,py+(1960-py)*0+300,330,170,t)
    if pull>0:                                                    # torn sand
        R=np.random.default_rng(8);T_=t-13.70;m=np.zeros((H,W),np.float32)
        for _ in range(240):
            x0,vx,vy,r=px+80+R.normal(0,60),R.normal(160,330),-abs(R.normal(1000,430)),R.uniform(1.5,6);X_=x0+vx*T_;Y_=py+190+vy*T_+2300*T_*T_
            if T_>0:cv2.line(m,(int(X_),int(Y_)),(int(X_-vx*.016),int(Y_-(vy+4600*T_)*.016)),1.,int(r),cv2.LINE_AA)
        m=np.clip(cv2.GaussianBlur(m,(0,0),1.3),0,1);im=over(im,solid(m*.9,(.30,.41,.52)))
    if v>.02:im=fblur(im,34*v,18*v)
    if t>13.80:im=flycloth(im,t)
    return im
def flycloth(im,t):
    "the loose tent wall flies over the lens: covers at 14.05, gone at 14.33"
    k=seg(t,13.80,14.35)
    if not 0<k<1:return im
    c=lerp(2500,-1500,ease(k)*.55+k*.45);X,Y,S=flap(t,c-1150,-420,c+1150,2340,120,1.3,nu=17,nv=11,sp=1.2);yo=lerp(260,-260,k)
    g=mesh(tarp(),X,Y+yo+np.linspace(-160,160,X.shape[1])[None],S*.62);g=mblur(g,46,10);return over(shadow(im,g,-60,30,90,.6),g)
# ===== 10 يجلس  14.05-15.75 : two chairs; the phone took the seat =====
@functools.lru_cache(None)
def chair(f):
    c=tint(L('chair'),hue=(.50,.72,.92),sat=.0,gain=.66,gam=1.4);return c[:,::-1].copy() if f else c
@functools.lru_cache(None)
def phonel():
    p=L('phone').copy()[0:1024,60:600,:];h,w=p.shape[:2];m=np.zeros((h,w),np.float32);cv2.fillPoly(m,[np.int32([(24,40),(60,14),(480,2),(516,40),(518,975),(490,1005),(70,1014),(38,985)])],1.,cv2.LINE_AA);m=cv2.GaussianBlur(m,(0,0),2)
    sc=np.zeros((h,w),np.float32);cv2.fillPoly(sc,[np.int32([(62,184),(484,178),(490,838),(66,842)])],1.,cv2.LINE_AA);p=p[...,:3];l=cv2.GaussianBlur(p,(0,0),3).mean(2)
    return np.dstack([p*np.float32([.55,.6,.65])*m[...,None],m]).astype(np.float32),sc,l
def room(t,lx,ly,yh,g=1.):
    im=backdrop(t,16,lx,ly,.80*g);return floor(im,yh,t,np.float32([.085,.128,.18])*g,lx)
def cshadow(im,x,y,w,h,op=.7):return im*(1-op*np.exp(-(((xx-x)/w)**2+((yy-y)/h)**2)))[...,None]
def shot10(t,n):
    sx,sy=sway(t,5);u=seg(t,14.05,15.75);z=1+.06*u;on=1-ease(seg(t,15.46,15.60));lit=1-.80*ease(seg(t,15.50,15.72))
    im=room(t,540,1050,1490+sy)
    im=line(im,[('الواحد',14.15),('ما',14.52),('عاد',14.60)],540,262,100,t,15.42,dx=sx*.5,dy=sy*.5)
    p=in3(seg(t,14.66,14.79));q=max(t-14.79,0);bn=np.exp(-q*15)*np.sin(q*38)*14
    im=big(im,'يجلس',310,540+sx*.6,480-(1-p)*230+bn+sy*.6,t,14.74,15.44,mv=(0,80*(1-p)))
    im=line(im,[('مع',15.04),('نفسه',15.18)],540,690,104,t,15.44,dx=sx*.6,dy=sy*.6)
    s=.70*z
    for f,x in((0,270),(1,812)):
        X,Y=540+(x-540)*z+sx,1690+sy;im=cshadow(im,X,Y-34,250,46,.75);g=warp(chair(f),mat(X,Y,s,368,1310));im=shadow(im,g,30,14,30,.35);im=over(im,g)
        if not f:
            P,sc,l=phonel();M=mat(X+22*z,Y-508*s-150*z+0,.30*z,270,1000,-9);M=mat(X+30*z,Y-600*s,.29*z,270,1010,-10)
            glow=np.exp(-(((xx-X-20)/260)**2+((yy-(Y-600*s-150))/300)**2))*on;im=im+glow[...,None]*np.float32([.26,.31,.33])*.55
            g=warp(P,M);im=shadow(im,g,-14,10,14,.6);im=over(im,g);k=warp(np.dstack([sc]*3+[sc]),M)[...,0];ll=warp(np.dstack([l]*4),M)[...,0]
            fl=.92+.08*np.sin(t*23)*np.sin(t*9);im=im*(1-k[...,None])+k[...,None]*((.62+.9*ll)[...,None]*np.float32([.92,.98,1.0])*fl*on+np.float32([.02,.03,.035])*(1-on))
    return im*lit
# ===== 11 يسمع  15.75-17.50 : a stethoscope listening to an empty chair =====
def tube(im,P,w,t=0):
    from scipy.interpolate import CubicSpline
    P=np.float32(P);u=np.linspace(0,1,len(P));C=CubicSpline(u,P)(np.linspace(0,1,160));a=np.zeros((H,W),np.float32);h=np.zeros((H,W),np.float32)
    cv2.polylines(a,[np.int32(C*8)],False,1.,int(w),cv2.LINE_AA,3);cv2.polylines(h,[np.int32((C+[-w*.20,-w*.10])*8)],False,1.,max(1,int(w*.16)),cv2.LINE_AA,3);h=cv2.GaussianBlur(h,(0,0),w*.07);a=cv2.GaussianBlur(a,(0,0),1.)
    f=np.dstack([a[...,None]*np.float32([.030,.042,.055])+(h*a)[...,None]*np.float32([.30,.36,.40])*.7,a]).astype(np.float32);im=shadow(im,f,34,20,26,.5);return over(im,f)
@functools.lru_cache(None)
def stethl():
    x=TL('steth',.0,.95,1.05).copy();h,w=x.shape[:2];Y,X=np.mgrid[:h,:w];x*=np.clip((X+Y*.8-430)/110,0,1)[...,None].astype(np.float32);return x
def steth_pose(t):
    A=np.exp(-(t-15.75)*.55)*17;th=A*np.sin((t-15.75)*3.9+.9);q=ease(seg(t,17.18,17.50));return th,q
def shot11(t,n):
    sx,sy=sway(t,5);u=seg(t,15.75,17.5);z=1+.05*u;th,q=steth_pose(t);dk=.2+.8*ease(seg(t,15.72,15.98))
    im=room(t,560,900,1840+sy,1.0);X,Y=600+sx,2360+sy;s=1.36*z;c=chair(1);g=warp(c,mat(X,Y,s,368,1310));g=blur(g,1.0);im=shadow(im,g,40,24,50,.5);im=over(im,g)
    bt=lambda a:np.exp(-((t-a)/.055)**2)
    pulse=1+.045*(bt(16.24)+.6*bt(16.42)+bt(16.92)+.6*bt(17.10))
    im=line(im,[('ما',15.80),('عاد',16.02)],540,140,96,t,17.02,dx=sx*.5,dy=sy*.5)
    im=big(im,'يسمع',285,540+sx*.6,345+sy*.6,t,16.18,17.04,sc=pulse,sh=.7);im=line(im,[('نفسه',16.48)],300,520,100,t,17.04,dx=sx*.6,dy=sy*.6,sh=.8)
    # hangs from the top rail, swinging
    px,py=X-20*s,Y-1270*s;Ln=690;r=np.deg2rad(th);ex,ey=px-np.sin(r)*Ln,py+np.cos(r)*Ln
    im=im*(1-ease(seg(t,17.16,17.42)))
    S=stethl();ds=.60*z;rt=np.deg2rad(th+52);off=np.float32([376,311]);Q=lambda d,o:np.float32([np.cos(o)*376*d-np.sin(o)*311*d,np.sin(o)*376*d+np.cos(o)*311*d])
    D=np.float32([ex,ey])+Q(ds,rt);D=lerp(D,np.float32([236,1588]),q);ds=lerp(ds,.92,q);ex,ey=D-Q(ds,rt)      # the disc glides to where the first cup will be
    i0=im;im=tube(im,[(px+34,py+300),(px+42,py+60),(px+10,py-26),(px-22,py+40),(lerp(px,ex,.5)-6,lerp(py,ey,.5)),(ex+4,ey+30)],70*ds);k=ease(seg(t,17.18,17.40));im=im*(1-k)+i0*k
    if k>0:
        yy_,xx_=np.mgrid[:S.shape[0],:S.shape[1]];R_=lerp(1100,330,k);S=S*np.clip((R_-np.hypot(xx_-770,yy_-560))/60,0,1)[...,None].astype(np.float32)
    g=warp(S,mat(ex,ey,ds,390,300,th+52));im=shadow(im,g,36,24,30,.55);im=over(im,g)
    return im*dk
# ===== 12 يناقش  17.50-19.25 : two cups face to face, nobody drinks =====
@functools.lru_cache(None)
def smk():
    s=cv2.imread('img/smoke12.jpg').astype(np.float32)/255;l=np.clip(s.max(2)-.06,0,1)[20:760,0:640];l=cv2.resize(l,None,fx=1.2,fy=1.2);e=np.clip(np.minimum.reduce([np.arange(l.shape[1])[None]*np.ones((l.shape[0],1)),np.arange(l.shape[1])[::-1][None]*np.ones((l.shape[0],1))])/90,0,1);return (l*e).astype(np.float32)
def steam(t,cx,yb,s,seed,flip=1):
    "real smoke, drifting upwards"
    l=smk();h,w=l.shape;hh=int(760*s);yy_,xx_=np.mgrid[:hh,:int(420*s)].astype(np.float32);v=yy_/hh;U=(xx_/(420*s)-.5)
    a=0
    for k,(sp,am) in enumerate(((.16,1.),(.11,.7))):
        X_=(U*(1.5-v*.4)+.10*np.sin(v*6+t*1.6+seed+k))*w*.62*flip+w*.45;Y_=((v*.75+t*sp+seed*.37+k*.4)%1.0)*(h-2);fade=np.clip(np.minimum(((v*.75+t*sp+seed*.37+k*.4)%1.0),1-((v*.75+t*sp+seed*.37+k*.4)%1.0))*6,0,1)
        a=a+cv2.remap(l,X_.astype(np.float32),Y_.astype(np.float32),cv2.INTER_LINEAR)*am*fade
    a=a*np.exp(-(U/(.16+.30*(1-v)))**2)*np.clip((1-v)*9,0,1)*np.clip(v*2.2,0,1);o=np.zeros((H,W),np.float32);x0,y0=int(cx-210*s),int(yb-hh);X0,Y0=max(x0,0),max(y0,0);X1,Y1=min(x0+a.shape[1],W),min(y0+hh,H);o[Y0:Y1,X0:X1]=a[Y0-y0:Y1-y0,X0-x0:X1-x0];return cv2.GaussianBlur(o,(0,0),1.6)
@functools.lru_cache(None)
def cupl(f):
    x=tint(L('cup'),sat=.45,gain=.88,gam=1.12);x=x.copy();return x[:,::-1].copy() if f else x
def table(im,yh,t):
    p=cv2.imread('img/tcof57.jpg').astype(np.float32)/255;w=p[520:768,0:300];w=cv2.resize(w,(1400,620),interpolation=3);w=np.hstack([w,w[:,::-1]])[:,300:300+W+200]
    y0=int(yh);k=g1(w,.35,.62,1.25);k=cv2.warpPerspective(k,cv2.getPerspectiveTransform(np.float32([[0,0],[1280,0],[1280,620],[0,620]]),np.float32([[60,yh],[1020,yh],[1500,1960],[-420,1960]])),(W,H),borderMode=cv2.BORDER_REFLECT)
    m=np.clip((yy-yh)/5,0,1)[...,None];k=k*(.55+.75*np.exp(-(((xx-540)/560)**2+((yy-1650)/230)**2)))[...,None];im=im*(1-.45*np.exp(-np.clip(yh-yy,0,999)/40))[...,None];return im*(1-m)+k*m
def cups_pose(t):
    e=out3(seg(t,17.46,17.85));u=seg(t,17.5,19.25);return e,u
def shot12(t,n):
    sx,sy=sway(t,4);e,u=cups_pose(t);im=backdrop(t,19,540,860,1.0);z=1+.04*u
    im=line(im,[('ما',17.62),('عاد',17.93)],540,160,96,t,18.98,dx=sx*.5,dy=sy*.5)
    # the word comes from two sides, meets, and stays silent
    k=1-out3(seg(t,18.18,18.36))
    if t>18.17:
        for sd in(-1,1):im=big(im,'يناقش',280,540+sx*.6+sd*k*230,372+sy*.6,t,18.21,18.98,op=1 if sd>0 or k>.02 else 0)if k>.01 or sd>0 else im
    im=line(im,[('نفسه',18.71)],540,566,96,t,18.98,dx=sx*.6,dy=sy*.6)
    h=him(t,540+sx*.6,lerp(500,484,u)+sy,1.51*z);im=puthim(im,h);im=table(im,1545+sy,t)
    for f,x in((0,262),(1,818)):
        s=.58*z;X,Y=540+(x-540)*z+sx*1.6,1690+sy*1.6
        if f:X+=(1-e)*120
        im=cshadow(im,X+8,Y+150,270,60,.6);g=warp(cupl(f),mat(X,Y,s,404,410));im=shadow(im,g,16,18,26,.5);im=over(im,g)
    st=steam(t,250+sx*1.6,1610,1.0,1.)+steam(t,830+sx*1.6,1610,1.0,2.3,-1);m=np.ones((H,W),np.float32)
    fx,fy=540+sx,lerp(500,484,u)+350*1.51*z;m-=.92*np.exp(-(((xx-fx)/270)**4+((yy-fy)/400)**4))                       # keep his face clear of steam
    g=ease(seg(t,18.95,19.25));im=scr(im,np.clip(st*(.50+.8*g),0,1)*np.maximum(m,0))
    return im
# ===== 13 يحاسب  19.25-20.80 : every riyal counted, the last line empty =====
@functools.lru_cache(None)
def bill():
    from PIL import Image,ImageDraw,ImageFont
    p=cv2.imread('img/receipt32.jpg');src=np.float32([[238,72],[624,72],[722,936],[118,928]]);w,h=460,1000;r=cv2.warpPerspective(p,cv2.getPerspectiveTransform(src,np.float32([[0,0],[w,0],[w,h],[0,h]])),(w,h)).astype(np.float32)
    k=(cv2.morphologyEx(cv2.GaussianBlur(r.mean(2),(0,0),1),cv2.MORPH_BLACKHAT,np.ones((31,31)))<9).astype(np.float32);k=cv2.erode(k,np.ones((5,5)));wt=cv2.GaussianBlur(k,(0,0),22)+1e-3;b=cv2.GaussianBlur(r*k[...,None],(0,0),22)/wt[...,None]     # the real paper, its own print lifted off
    b=np.vstack([b,b[::-1],b])[:2300];b+=cv2.GaussianBlur(np.random.default_rng(5).normal(0,9,b.shape[:2]).astype(np.float32),(0,0),1.1)[...,None]
    im=Image.new('L',(w,2300),0);d=ImageDraw.Draw(im);F='font/package/fonts/complete/woff/IBMPlexSansArabic-%s.woff';f=ImageFont.truetype(F%'Regular',31,layout_engine=ImageFont.Layout.RAQM);B=ImageFont.truetype(F%'Bold',46,layout_engine=ImageFont.Layout.RAQM);kw=dict(direction='rtl',language='ar')
    it=['قهوة','بنزين','توصيل','اشتراك','عشاء','فاتورة جوال','غسيل سيارة','بقالة','شاحن','عطر','مطعم','اشتراك','تذكرة','مغسلة','حذاء','قهوة','توصيل','هدية','صيانة','بقالة','تطبيق','موقف','سماعة','قهوة','مطعم','بنزين'];R=np.random.default_rng(2);y=60
    for s in it:
        d.text((w-34,y),s,font=f,fill=215,anchor='rs',**kw);d.text((34,y),f'{R.integers(4,480)}.{R.choice(["00","50","75","25"])}',font=f,fill=205,anchor='ls');y+=66
        if R.random()<.18:d.line((34,y-40,w-34,y-40),fill=150,width=2)
    d.line((30,y-14,w-30,y-14),fill=230,width=5);y+=66;Y=y;d.text((w-34,y),'المجموع',font=B,fill=245,anchor='rs',**kw);d.rounded_rectangle((34,y-58,205,y+22),6,outline=235,width=4)
    a=(np.array(im).astype(np.float32)/255)[...,None];x=np.clip(b/255*(1-a*.95)+np.float32([.12,.14,.17])*a*.95,0,1)[:y+130];x=tint(np.dstack([x,np.ones(x.shape[:2],np.float32)]).astype(np.float32),sat=.3,gain=1.0,gam=1.05);h=x.shape[0]
    for i in range(0,w,16):cv2.fillPoly(x,[np.int32([(i,h),(i+8,h-11),(i+16,h)])],(0,0,0,0))
    return x,Y
def paperstrip(t,cx,top,yo,s,sw=1.):
    x,Y=bill();h,w=x.shape[:2];v=np.linspace(0,1,26);yv=top+yo+(v*h)*s;b=np.sin(yv/210+t*1.7)*13*sw+np.sin(yv/520-t*1.1)*18*sw;X=np.stack([cx-w*s/2+b,cx+w*s/2+b],1);Yv=np.stack([yv+10,yv-10],1);S=np.repeat((.80+.17*np.cos(yv/210+t*1.7+.8))[:,None],2,1);return mesh(x,X,Yv,S)
def shot13(t,n):
    sx,sy=sway(t,5);u=seg(t,19.25,20.8);im=backdrop(t,21,680,800,1.0)
    im=line(im,[('وما',19.30),('عاد',19.62)],560,160,96,t,20.56,dx=sx*.5,dy=sy*.5)
    c=int(max(0,min((t-19.72)*60,12)))                                  # ticks up like a till, then locks
    im=big(im,'يحاسب',280,560+sx*.6,372+sy*.6+(max(0,1-seg(t,19.77,19.90))*np.sin(t*120)*12),t,19.80,20.56)
    im=line(im,[('نفسه',20.34)],770,582,100,t,20.60,dx=sx*.6,dy=sy*.6,sp=.3)
    h=him(t,745+sx,lerp(505,490,u)+sy,1.40+.03*u);im=puthim(im,h)
    x,Y=bill();s=.92;H_=x.shape[0]*s;y0=lerp(690,1625-Y*s,ease(seg(t,19.1,20.22))*.85+seg(t,19.1,20.22)*.15);v=abs(np.gradient([lerp(690,1625-Y*s,ease(seg(q,19.1,20.22))*.85+seg(q,19.1,20.22)*.15) for q in(t-1/30,t,t+1/30)])[1])
    f=paperstrip(t,232+sx*1.7,0,y0+sy*1.7,s);cut=ease(seg(t,19.25,19.45));tp=lerp(1500,655,cut)+7*np.sin(xx/90);k=np.clip((yy-tp)/130,0,1);f=f*np.clip((yy-tp)/3,0,1)[...,None];f=np.dstack([f[...,:3]*(.30+.70*np.sin(k*np.pi/2))[...,None],f[...,3]]);f=mblur(f,0,v*.35);im=im*(1-.6*np.clip((yy-1560)/300,0,1)*np.clip((620-xx)/300,0,1))[...,None];im=shadow(im,f,26,22,34,.55);im=over(im,f)
    q=seg(t,20.52,20.80)
    if q>0:im=tear(im,t)
    return im
@functools.lru_cache(None)
def tearl():
    p=tint(np.dstack([cv2.resize(cv2.imread('lay/paper.png'),(1500,2100)).astype(np.float32)/255,np.ones((2100,1500),np.float32)]),sat=.3,gain=.95,gam=1.0);r=np.random.default_rng(12);e=750+cv2.GaussianBlur(np.cumsum(r.normal(0,5.5,2100)).astype(np.float32)[:,None],(0,0),5)[:,0]+cv2.GaussianBlur(r.normal(0,6,(2100,1)).astype(np.float32),(0,0),1.3)[:,0];e=e-np.linspace(e[0]-750,e[-1]-750,2100)
    X=np.arange(1500)[None];Lm=np.clip((e[:,None]-X)/2+.5,0,1).astype(np.float32);f=np.clip((e[:,None]+13+6*np.sin(np.arange(2100)/37.)[:,None]-X)/2+.5,0,1).astype(np.float32);A=p*Lm[...,None];w=np.dstack([np.ones((2100,1500,3),np.float32)*np.float32([.86,.93,.97]),np.ones((2100,1500),np.float32)])*(f-Lm)[...,None].clip(0,1);return A+w,p*(1-Lm)[...,None]
def tear(im,t):
    "the paper comes to the lens (20.52-20.72), then rips open on his face (20.78-21.10)"
    a,b=tearl();c=seg(t,20.52,20.74);o=seg(t,20.78,21.12);o=in3(o)*.5+o*.5;s=lerp(.30,1.0,out3(c));cx,cy=lerp(232,540,out3(c)),lerp(1500,960,out3(c))
    sp=o*760
    for l,sd in((b,1),(a,-1)):
        g=warp(l,mat(cx+sd*sp,cy+sd*o*60,s,750,1050,sd*o*9+lerp(-7,0,c)));g=fblur(g,40*np.sin(o*np.pi),40*(1-c)) if c<1 or o>0 else g
        g=g*ease(seg(t,20.52,20.57));im=shadow(im,g,0,16,46,.6);im=over(im,g)
    return im
