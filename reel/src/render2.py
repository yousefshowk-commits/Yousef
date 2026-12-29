import sys,cv2,os
from multiprocessing import Pool
def f(n):
    import frames as shots;cv2.setNumThreads(1);cv2.imwrite(f'r/t{n:04d}.png',shots.frame(n),[cv2.IMWRITE_PNG_COMPRESSION,1]);os.replace(f'r/t{n:04d}.png',f'r/{n:04d}.png')
if __name__=='__main__':
    L=[n for a in sys.argv[1:] for n in range(*map(int,a.split('-')))]+[n for n in range(160,1026) if not os.path.exists(f'r/{n:04d}.png')];L=sorted(set(L));print(len(L),flush=True)
    with Pool(4,maxtasksperchild=3) as p:
        for _ in p.imap_unordered(f,L,chunksize=14):pass
    print('done',flush=True)
