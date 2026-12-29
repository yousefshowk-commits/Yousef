import cv2,numpy as np,os
def aff(k,i):
    a,b=(cv2.resize(cv2.imread(f'f/{j:04d}.png',0),(360,640)) for j in(k,i));m=np.zeros_like(a);m[125:330,60:300]=255
    p=cv2.goodFeaturesToTrack(a,300,.01,5,mask=m);q,st,_=cv2.calcOpticalFlowPyrLK(a,b,p,None,winSize=(41,41),maxLevel=5)
    A,_=cv2.estimateAffinePartial2D(p[st>0],q[st>0],ransacReprojThreshold=2.);A[:,2]*=2;return A
for i in list(range(1229,1262))+list(range(1300,1320)):
    r=1264 if i<1280 else 1288
    m=np.zeros((1280,720),np.float32);m[178:242,22:min(292,262+(i-1290 if i>1280 else 0))]=1;m=cv2.GaussianBlur(m,(0,0),5)[...,None]
    w=cv2.warpAffine(cv2.imread(f'c/{r:04d}.png'),aff(r,i),(720,1280),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32);f=cv2.imread(f'f/{i:04d}.png').astype(np.float32);c=cv2.imread(f'c/{i:04d}.png').astype(np.float32)
    if i<1262:   # the fold tilts: slide the donor so its hem meets the hem that is visible either side of the name
        def dy(x0,x1):
            q=lambda z,o:cv2.GaussianBlur(z[178+o:290+o,x0:x1].mean(2),(0,0),2)
            return min(range(-45,46),key=lambda o:np.abs(q(f,0)-q(w,o)).mean()+abs(o)*.02)
        R=dy(236,275);Lm=dy(20,34) if False else R*.6;X=np.arange(720);sh=np.interp(X,[30,185,226,240],[R,R+6,R+2,R])
        YY,XX=np.mgrid[:1280,:720].astype(np.float32);w=cv2.remap(w,XX,(YY+sh[None]).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);print(i,R)
        z=np.zeros((1280,720),np.float32);z[178:242,30:236]=(f[178:242,30:236].min(2)-cv2.GaussianBlur(f[178:242,30:236].min(2),(0,0),14)*.6>26);mm=cv2.dilate(cv2.morphologyEx(z,cv2.MORPH_CLOSE,np.ones((7,7))),np.ones((9,9)));m=cv2.GaussianBlur(mm,(0,0),1.5)[...,None].clip(0,1)
    # match exposure on a ring around the name
    ring=np.zeros((1280,720),bool);ring[244:275,60:300]=1;g=np.median((f[ring]+3)/(w[ring]+3),0);w=w*np.clip(g,.8,1.25)
    c[165:268,:300]=f[165:268,:300]
    cv2.imwrite(f'c/{i:04d}.png',np.clip(c*(1-m)+w*m,0,255).astype(np.uint8))
