import sys,cv2,numpy as np
o=sys.argv[1];n=int(sys.argv[2]);w=int(sys.argv[3]);F=[int(round(float(a)*30)) for a in sys.argv[4:]];c=[]
for f in F:
    a=cv2.resize(cv2.imread(f'r/{f:04d}.png'),(w,w*16//9),interpolation=3);cv2.putText(a,f'{f/30:.2f}',(6,22),0,.6,(0,255,255),2);c.append(a)
while len(c)%n:c.append(np.zeros_like(c[0]))
cv2.imwrite(o,np.vstack([np.hstack(c[i:i+n]) for i in range(0,len(c),n)]))
