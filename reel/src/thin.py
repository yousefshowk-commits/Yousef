import cv2,numpy as np
from multiprocessing import Pool
Y0,Y1,X0,X1=270,380,555,690
def go(sh):
    a,b,s=sh;F={n:cv2.imread(f'f/{n:04d}.png')[Y0:Y1,X0:X1] for n in range(a,b)}
    m=np.min(np.stack([F[n].min(2) for n in list(F)[::3]]),0).astype(np.float32);bg=cv2.medianBlur(m.astype(np.uint8),31).astype(np.float32)
    g=((m-bg)>14).astype(np.uint8);g[:, :3]=0;g=cv2.dilate(g,np.ones((3,3),np.uint8),iterations=1);box=cv2.dilate(g,np.ones((9,9),np.uint8));w=cv2.GaussianBlur(box.astype(np.float32),(0,0),2)[...,None];w=np.clip(w*1.6,0,1)
    for n,x in F.items():
        r=cv2.inpaint(x,g,4,cv2.INPAINT_TELEA);k=cv2.GaussianBlur(g.astype(np.float32),(0,0),.8)[...,None];r=r*(1-k)+cv2.GaussianBlur(r,(0,0),1.1)*k
        c=cv2.imread(f'c/{n:04d}.png');q=c[Y0:Y1,X0:X1];c[Y0:Y1,X0:X1]=np.clip(q*(1-w)+r*w,0,255).astype(np.uint8)
        if s:cv2.imwrite(f'c/{n:04d}.png',c)
        if n in(1255,1270,1285,1300,960,1030):cv2.imwrite(f'prev/th{n}.png',cv2.resize(np.hstack([x,c[Y0:Y1,X0:X1]]),None,fx=4,fy=4))
    return int(g.sum())
if __name__=='__main__':
    import shutil,os
    if not os.path.isdir('c_bak'):
        os.makedirs('c_bak');[shutil.copy(f'c/{n:04d}.png','c_bak/') for r in((948,1045),(1229,1320)) for n in range(*r)]
    print([go(s) for s in((948,1045,1),(1229,1320,1))])
    o=[cv2.imread(f'prev/th{n}.png') for n in(960,1030,1255,1270,1285,1300)];cv2.imwrite('prev/z.png',np.vstack([np.hstack(o[:3]),np.hstack(o[3:])])[::2,::2])
