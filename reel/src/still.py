import sys,cv2,numpy as np
from multiprocessing import Pool
def f(t):
    import frames as shots;cv2.setNumThreads(1);return shots.frame(int(round(float(t)*30)))
if __name__=='__main__':
    with Pool(4) as p:r=p.map(f,sys.argv[2:],chunksize=1)
    k=[cv2.resize(x,(405,720),interpolation=cv2.INTER_AREA) for x in r]
    for x,t in zip(k,sys.argv[2:]):cv2.putText(x,t,(8,24),0,.7,(0,255,255),2)
    while len(k)%5:k.append(k[0]*0)
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(k[i:i+5]) for i in range(0,len(k),5)]))
