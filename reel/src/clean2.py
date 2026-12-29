import cv2,numpy as np,sys,os
from multiprocessing import Pool
a,b=int(sys.argv[1]),int(sys.argv[2]);os.makedirs('c',exist_ok=True)
ROI=[(785,905,20,700),(110,150,25,235),(110,150,620,700),(178,242,12,285),(280,375,555,685),(755,845,40,225)]
roi=np.zeros((1280,720),np.uint8)
for y0,y1,x0,x1 in ROI:roi[y0:y1,x0:x1]=1
K=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17));E=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7))
def th(i):
    im=cv2.imread(f'f/{i:04d}.png');v=im.max(2);return cv2.morphologyEx(v,cv2.MORPH_TOPHAT,K)
def work(rng):
    s,e=rng;T={i:th(i) for i in range(max(a,s-6),min(b,e+6))}
    for i in range(s,e):
        P=np.zeros((1280,720),np.uint8)
        for o in(-5,-2,0):   # text is static: it stays bright through 6 neighbouring frames
            w=[T[j] for j in range(i+o,i+o+6) if j in T]
            if len(w)>=4:P=np.maximum(P,np.min(w,0))
        m=((P>13)&(roi>0)).astype(np.uint8)
        n,l,st,_=cv2.connectedComponentsWithStats(m,8)
        for k in range(1,n):
            if st[k,4]<5:m[l==k]=0
        m=cv2.dilate(m,E);im=cv2.imread(f'f/{i:04d}.png')
        out=cv2.inpaint(im,m*255,5,cv2.INPAINT_TELEA).astype(np.float32)
        g=np.random.default_rng(i).normal(0,1.6,im.shape[:2]).astype(np.float32);out+=(g*m)[...,None]
        cv2.imwrite(f'c/{i:04d}.png',np.clip(out,0,255).astype(np.uint8))
if __name__=='__main__':
    cv2.setNumThreads(1);r=[(s,min(b,s+12)) for s in range(a,b,12)]
    with Pool(4) as p:p.map(work,r)
