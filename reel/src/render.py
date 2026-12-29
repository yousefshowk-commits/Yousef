import sys,cv2,os
from multiprocessing import Pool
def f(n):
    import shots;cv2.setNumThreads(1);cv2.imwrite(f'r/{n:04d}.png',shots.frame(n),[cv2.IMWRITE_PNG_COMPRESSION,1])
if __name__=='__main__':
    os.makedirs('r',exist_ok=True)
    with Pool(4) as p:
        for k,_ in enumerate(p.imap_unordered(f,range(int(sys.argv[1]),int(sys.argv[2])))):pass
    print('done')
