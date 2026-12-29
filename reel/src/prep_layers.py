import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
F='font/package/fonts/complete/woff/IBMPlexSansArabic-%s.woff'
def text(s,size,w='Bold',col=(222,236,243),pad=40):
    f=ImageFont.truetype(F%w,size,layout_engine=ImageFont.Layout.RAQM);b=f.getbbox(s,direction='rtl',language='ar')
    im=Image.new('L',(b[2]-b[0]+2*pad,b[3]-b[1]+2*pad),0);ImageDraw.Draw(im).text((pad-b[0],pad-b[1]),s,font=f,fill=255,direction='rtl',language='ar')
    a=np.array(im);o=np.empty(a.shape+(4,),np.uint8);o[...,:3]=col;o[...,3]=a;return o
def up(x,s):return cv2.resize(x,None,fx=s,fy=s,interpolation=cv2.INTER_LANCZOS4)
def sm(poly,shape,blur=2.0):
    m=np.zeros(shape,np.uint8);cv2.fillPoly(m,[np.array(poly,np.int32)],255,cv2.LINE_AA);return cv2.GaussianBlur(m,(0,0),blur)
if __name__=='__main__':
    # --- walnut (Pauline Mak) at 2.2x : shell with emptied cavity, kernel, closed nut
    w=cv2.imread('img/wal13.jpg');W=up(w[200:640,400:760],2.2);h,ww=W.shape[:2]
    outer=[(72,420),(74,330),(82,250),(108,185),(140,138),(190,92),(250,46),(330,38),(430,42),(470,66),(520,86),(600,128),(680,176),(716,250),(720,310),(702,400),(692,480),(655,575),(618,650),(572,728),(512,792),(440,848),(330,900),(300,905),(240,862),(170,762),(110,640),(85,520)]
    kern=[(150,420),(130,520),(136,600),(165,690),(225,728),(320,735),(380,690),(425,650),(440,712),(505,705),(612,612),(622,500),(668,330),(652,238),(570,202),(500,220),(480,178),(440,188),(415,148),(370,132),(310,165),(290,122),(240,126),(203,200),(208,230),(158,255),(172,340)]
    O=sm(outer,(h,ww));K=sm(kern,(h,ww),3)
    inner=[(122,300),(140,225),(185,150),(245,100),(300,78),(400,80),(450,80),(480,110),(560,140),(640,180),(690,250),(690,330),(672,430),(655,510),(610,610),(560,690),(480,770),(400,815),(330,850),(300,855),(250,815),(190,720),(140,610),(115,500),(118,400)]
    I=sm(inner,(h,ww),6)[...,None]/255.
    # cavity texture: the genuinely empty half from tuhfe's photo, fitted to this shell
    e=cv2.imread('img/wal54.jpg');src=np.float32([[497,572],[573,585],[509,672]]);dst=np.float32([[165,150],[675,235],[290,840]])
    C=cv2.warpAffine(e,cv2.getAffineTransform(src,dst),(ww,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    C=cv2.GaussianBlur(C,(0,0),2.2).astype(np.float32);g=C.mean(2,keepdims=True);C=(g-g.mean())*1.25+70;C=C*np.array([.55,.86,1.2])
    yy,xx=np.mgrid[:h,:ww];d=np.sqrt(((xx-400)/290)**2+((yy-450)/400)**2)[...,None]
    C*=np.clip(.42+.55*d**1.6+ .22*((xx-400)/300)[...,None],.2,1.15)
    rng=np.random.default_rng(1);C+=cv2.GaussianBlur(rng.normal(0,14,(h,ww)).astype(np.float32),(0,0),1.3)[...,None]
    E_=W*(1-I)+np.clip(C,0,255)*I
    cv2.imwrite('lay/shell.png',np.dstack([E_.astype(np.uint8),O]));cv2.imwrite('lay/kernel.png',np.dstack([W,K]))
    # closed nut, right one in the photo
    N=up(w[230:600,690:1010],3);m=np.full(N.shape[:2],cv2.GC_BGD,np.uint8);cv2.ellipse(m,(int(172*3),int(178*3)),(int(148*3),int(180*3)),0,0,360,int(cv2.GC_PR_FGD),-1);cv2.ellipse(m,(516,530),(330,420),0,0,360,int(cv2.GC_FGD),-1)
    cv2.grabCut(N,m,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK);a=((m==1)|(m==3)).astype(np.uint8)*255
    a=cv2.morphologyEx(a,cv2.MORPH_OPEN,np.ones((25,25)));cv2.imwrite('lay/nut.png',np.dstack([N,cv2.GaussianBlur(a,(0,0),3)]))
    # --- cable strip (Simon Yeo): straighten along its axis
    c=cv2.imread('img/cable.jpg');ax=np.float32([[262,553],[360,533],[440,522],[560,500],[640,484],[720,470],[800,452]])
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(ax,axis=0).T))];L=int(s[-1]);q=np.arange(L*2)/2
    px=np.interp(q,s,ax[:,0]);py=np.interp(q,s,ax[:,1]);px=cv2.GaussianBlur(px[None].astype(np.float32),(0,0),25,borderType=cv2.BORDER_REPLICATE)[0];py=cv2.GaussianBlur(py[None].astype(np.float32),(0,0),25,borderType=cv2.BORDER_REPLICATE)[0]
    tx,ty=np.gradient(px),np.gradient(py);n=np.hypot(tx,ty);nx,ny=-ty/n,tx/n;d=np.arange(-110,110)/2
    S=cv2.remap(c,(px[None]+nx[None]*d[:,None]).astype(np.float32),(py[None]+ny[None]*d[:,None]).astype(np.float32),cv2.INTER_CUBIC);cv2.imwrite('lay/strip_raw.png',S)
    # --- gantry sign (enteromorphe): blank panels
    t=cv2.imread('img/tunis.jpg');z=3;T=up(t[320:650,100:775],z);off=np.array([100,320])
    P=lambda p:[((x-100)*z,(y-320)*z) for x,y in p]
    pl=P([(286,331),(538,332),(538,444),(283,443)]);pr=P([(543,348),(757,347),(760,444),(544,445)])
    parts=[pl,pr,P([(119,384),(284,383),(284,398),(139,399),(130,628),(110,628)]),P([(694,444),(709,444),(716,642),(701,642)])]
    M=np.zeros(T.shape[:2],np.uint8)
    for p in parts:cv2.fillPoly(M,[np.array(p,np.int32)],255,cv2.LINE_AA)
    for box,frame in((P([(290,335),(534,336),(534,439),(287,438)]),1),(P([(548,352),(753,351),(755,439),(549,440)]),1)):
        q=np.zeros(T.shape[:2],np.uint8);cv2.fillPoly(q,[np.array(box,np.int32)],255);b=q>0;col=np.median(T[b].reshape(-1,3),0) if frame else 0
        r=T.astype(np.float32);lum=np.linalg.norm(r-col,axis=2);keep=(lum<38)&b
        wgt=cv2.GaussianBlur((keep*1.).astype(np.float32),(0,0),26);bl=cv2.GaussianBlur((r*keep[...,None]).astype(np.float32),(0,0),26)/np.maximum(wgt,1e-3)[...,None]
        ns=cv2.GaussianBlur(np.random.default_rng(3).normal(0,9,T.shape[:2]).astype(np.float32),(0,0),2.5)[...,None]
        f=cv2.GaussianBlur(q,(0,0),1.5)[...,None]/255.;T=np.clip(r*(1-f)+(bl+ns)*f,0,255).astype(np.uint8)
    cv2.imwrite('lay/sign.png',np.dstack([T,cv2.GaussianBlur(M,(0,0),1.2)]))
    for n,s,sz,wt in [('w_ajhiza','الأجهزة',92,'Regular'),('w_thakiya','الذكية',92,'Regular'),('w_zadatna','زادتنا',92,'Regular'),('w_ghabaa','غباء',330,'Bold'),('w_admanna','أدمنا',100,'Regular'),('w_sura','السرعة',250,'Bold'),('w_faqadna','ففقدنا',120,'Regular'),('w_wijha','الوجهة',210,'Bold')]:
        cv2.imwrite(f'lay/{n}.png',text(s,sz,wt))
