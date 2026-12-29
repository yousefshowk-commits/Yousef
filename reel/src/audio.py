import numpy as np,subprocess,glob,os
exec(open('audio5.py').read().split("S=lambda t")[0])
S=lambda t:int(round(t*SR));N=S(1026/30);o=np.zeros((N,2),np.float32)
exec(open('audio5.py').read().split("N=S(5.45+1/30);o=np.zeros((N,2),np.float32)\n")[1].split("X=.05")[0])
X=.05
put(fade(v[S(.12):S(3.02+X)],.01,2*X),0,1);put(fade(v[S(13.70-X):S(41.15)],2*X,.10),2.90-X,1)          # his words, in order, untouched
put(fade(v[S(41.15-.02):S(43.95)],.02,.45),30.80-.02,1)
voice=o.copy();o[:]=0
def pk(f,a=0,b=None):x=rd(f'sfx/{f}.wav')[S(a):S(b) if b else None,0];return a+np.abs(x).argmax()/SR
def sfx(f,s,e,t,peak,fi=.01,fo=.05,lp=None,hp=60,pan=0,sp=1.):
    af=f'highpass=f={hp}'+(f',lowpass=f={lp}' if lp else '')+(f',asetrate={int(SR*sp)},aresample={SR}' if sp!=1 else '');x=rd(f'sfx/{f}.wav',af=af)[S(s/sp):S(e/sp)].copy();x=x/max(1e-4,np.abs(x).max())*10**(peak/20)
    x[:,0]*=min(1,1-pan);x[:,1]*=min(1,1+pan);put(fade(x,fi,fo),t,1)
G=lambda p:os.path.splitext(os.path.basename(sorted(glob.glob(f'sfx/{p}_*.wav'))[0]))[0]
def hit(p,t,peak,a=0,b=None,pre=.02,post=.4,**k):f=G(p);q=pk(f,a,b);sfx(f,q-min(pre,q),q+post,t-min(pre,q),peak,min(pre,.01),min(.2,post/2),**k)
# 1-3 as approved
sfx('676988_2578040',.0,1.0,.92,-21,.05,.05);hit('831393',1.85,-9,2,post=.35);f=G('121193');k2=pk(f);sfx(f,k2-.02,.857,2.80,-13)
sfx('465397_9786444',4.2,7.0,3.02,-15,.5,1.0);sfx('861827_71257',.75,1.9,4.52,-24,.1,.3)
exec(open('cues.py').read())
bed=o;o=voice+bed
def lufs(x):
    r=subprocess.run(['ffmpeg','-hide_banner','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','ebur128=peak=true','-f','null','-'],input=x.astype(np.float32).tobytes(),capture_output=True).stderr.decode().split('Summary')[1];g=lambda k:float(r.split(k)[1].split()[0]);return g('I:'),g('Peak:')
for _ in range(3):
    I,p=lufs(o);o=o*10**((-14-I)/20);m=np.abs(o).max(1);n=S(.005);env=np.maximum.reduce([np.roll(m,k) for k in range(-n,n+1,12)]);g=np.minimum(1,.80/np.maximum(env,1e-6));w=np.hanning(2*n+1);g=np.convolve(np.pad(g,n,mode='edge'),w/w.sum(),'valid');o=o*np.minimum(g,1)[:,None]
print('final',lufs(o))
# voice vs effects, per effect window
for t in np.arange(0,34,.5):
    a,b=S(t),S(t+.5);r=lambda x:20*np.log10(np.sqrt((x[a:b]**2).mean())+1e-6);print('%.1f:%d/%d'%(t,r(voice),r(bed)),end='  ')
o.astype(np.float32).tofile('a.f32');subprocess.run('ffmpeg -v error -y -f f32le -ar 48000 -ac 2 -i a.f32 a.wav',shell=True,check=True)
