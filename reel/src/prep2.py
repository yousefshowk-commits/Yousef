import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
from prep_layers import text,up,sm
R=lambda n:cv2.imread(f'img/{n}.jpg');A=lambda n:cv2.imread(f'img/a_{n}.png',0)
def crop(m,a,pad=6):
    ys,xs=np.where(a>20);y0,y1,x0,x1=max(ys.min()-pad,0),ys.max()+pad,max(xs.min()-pad,0),xs.max()+pad;return np.dstack([m,a])[y0:y1,x0:x1]
def save(n,x):cv2.imwrite(f'lay/{n}.png',x);print(n,x.shape)
def heal(m,poly,s=22,seed=1):
    "cover a label with the cardboard around it"
    h,w=m.shape[:2];q=np.zeros((h,w),np.uint8);cv2.fillPoly(q,[np.int32(p) for p in poly],255);q=cv2.dilate(q,np.ones((9,9)));k=(q==0).astype(np.float32);f=m.astype(np.float32)
    wt=cv2.GaussianBlur(k,(0,0),s)+1e-4;b=cv2.GaussianBlur(f*k[...,None],(0,0),s)/wt[...,None]
    wt2=cv2.GaussianBlur(k,(0,0),s*4)+1e-4;b2=cv2.GaussianBlur(f*k[...,None],(0,0),s*4)/wt2[...,None];u=np.clip(wt*6,0,1)[...,None];b=b*u+b2*(1-u)
    r=np.random.default_rng(seed);b+=(cv2.GaussianBlur(r.normal(0,14,(h,w)).astype(np.float32),(0,0),1.2)+cv2.GaussianBlur(r.normal(0,60,(h,w)).astype(np.float32),(0,0),9))[...,None]
    e=cv2.GaussianBlur(q,(0,0),2)[...,None]/255.;return np.clip(f*(1-e)+b*e,0,255).astype(np.uint8)
if __name__=='__main__':
    # boxes: other people's labels and brands removed
    m=R('sbox16');o=np.array([230,60]);s=530/530
    P=[[(82,40),(242,52),(226,270),(48,262)],[(346,44),(470,50),(470,82),(344,78)],[(276,220),(354,226),(350,330),(262,322)],[(140,462),(420,462),(420,488),(140,490)]]
    save('box1',up(crop(heal(m,[np.array(p)+o for p in P]),A('sbox16')),1.6))
    m=R('sbox9');save('box2',up(crop(heal(m,[[(640,455),(860,390),(870,520),(690,570)],[(620,250),(800,190),(800,240),(640,300)],[(590,410),(660,395),(660,430),(590,440)],[(800,330),(870,300),(870,372),(800,392)],[(355,50),(500,15),(520,60),(380,100)],[(240,330),(340,380),(360,510),(240,440)]],14),A('sbox9')),1.7))
    m=R('sbox18');z=400/473;o=np.array([400,120]);P=[(25,36),(200,50),(350,45),(440,230),(372,470),(365,495),(38,500),(22,300)];g=np.zeros(m.shape[:2],np.uint8);poly=np.int32([np.array(p)*z+o for p in P])
    m2=heal(m,[np.array(p)*z+o for p in ([(30,50),(170,48),(180,86),(40,96)],[(305,125),(355,130),(355,152),(306,148)])],12);cv2.fillPoly(g,[poly],255,cv2.LINE_AA);save('box3',up(crop(m2,cv2.GaussianBlur(g,(0,0),1.3)),2.2))
    save('jar',up(crop(R('earth0'),A('earth0')),1.5));save('steth',up(crop(R('steth43'),A('steth43')),1.6));save('hand',up(crop(R('hand86'),A('hand86')),1.7))
    save('chair',up(crop(R('chair56'),A('chair56')),1.35));save('cactus',up(crop(R('cactus48'),A('cactus48')),1.9));save('cact2',up(crop(R('cactus26'),A('cactus26')),1.6))
    save('glass',up(R('tumbler0'),1.9))
    # kite, keyed off its flat blue sky
    k=R('kite24')[14:1008,14:676].astype(np.float32);d=(k[...,0]-np.maximum(k[...,2],k[...,1]*.98)-0);bl=np.median(k[100:900,20:60].reshape(-1,3),0);a=1-np.clip((d-10)/( (bl[0]-max(bl[2],bl[1]))-25),0,1);a=np.clip((a-.12)/.7,0,1)
    k=k-(1-a[...,None])*bl;k=np.clip(k/np.maximum(a[...,None],.15),0,255);a[:150,:230]=0;a[:130,:]=0;save('kite',up(np.dstack([k,a*255]).astype(np.uint8),1.5))
    # rope: straighten the top strand
    r=R('rope214');h,w=r.shape[:2];c=np.float32([(0,78),(120,86),(230,92),(350,97),(460,99),(580,94),(700,93)])*w/700
    from scipy.interpolate import CubicSpline
    x=np.arange(0,w,.5);cy=CubicSpline(c[:,0],c[:,1])(x);d=np.arange(-46,46,.5);S=cv2.remap(r,np.repeat(x[None],len(d),0).astype(np.float32),(cy[None]+d[:,None]).astype(np.float32),cv2.INTER_CUBIC)
    v=np.abs(np.arange(len(d))-len(d)/2)/(len(d)/2);al=np.clip((.80-v)/.10,0,1);al=np.repeat(al[:,None],len(x),1);save('rope',np.dstack([S,(al*255).astype(np.uint8)]))
    # tent canvas + toggle
    cv=up(R('rope239')[330:760,20:560],3);q=np.zeros(cv.shape[:2],np.uint8);cv2.fillPoly(q,[np.int32([(795,122),(1100,108),(1490,97),(1490,250),(1100,280),(800,302)])],255,cv2.LINE_AA);cv2.ellipse(q,(797,212),(38,90),0,0,360,255,-1,cv2.LINE_AA);save('peg',crop(cv,cv2.GaussianBlur(q,(0,0),1.6)))
    save('tarp',up(R('tarp13')[0:400,0:560],2.6))
    p=R('paper10');save('paper',up(p[40:755,40:985],1.9))
    c=R('tcof57');q=np.full(c.shape[:2],0,np.uint8);cv2.ellipse(q,(556,376),(232,206),0,0,360,255,-1,cv2.LINE_AA);z=550/463
    a57=cv2.imread('img/a_tcof57.png',0);save('cup',up(crop(c,a57),1.7))
    save('cass',up(crop(R('cass5'),A('cass5')),1.5));save('foot',up(R('foot41'),2.6))
    save('phone',R('phone22'));rc=R('receipt32');save('receipt',rc)
    W=[('w_wa','وأدمنا',100,0),('w_bahth','البحث',300,1),('w_faq','ففقدنا',100,0),('w_mana','المعنى',300,1),('w_jadid','الجديد',300,1),('w_fatar','فتركنا',100,0),('w_mufid','المفيد',300,1),('w_tanaqol','التنقل',300,1),('w_thawabit','الثوابت',300,1),('w_wahid','الواحد ما عاد',100,0),('w_maa','ما عاد',100,0),('w_wamaa','وما عاد',100,0),('w_nafsah','نفسه',120,0),('w_manafsah','مع نفسه',110,0),('w_yajlis','يجلس',320,1),('w_yasma','يسمع',320,1),('w_yunaqish','يناقش',300,1),('w_yuhasib','يحاسب',300,1),('w_wabil','وبالتالي',100,0),('w_faqadna2','فقدنا',230,1),('w_tazkiya','تزكيتنا',280,1),('w_lianf','لأنفسنا',120,0),('w_nasma','ما عاد نسمع',100,0),('w_alam','آلامنا',300,1),('w_ahlam','أحلامنا',280,1),('w_nufakkir','ما عاد نفكر في',100,0),('w_afal','أفعالنا',300,1),('w_nuraji','وما عاد نراجع',100,0),('w_aqwal','أقوالنا',280,1)]
    for n,s,z,b in W:save(n,text(s,z,'Bold' if b else 'Regular'))
