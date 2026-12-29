import numpy as np,subprocess,glob
SR=48000
def rd(p,ch=2,af=None):
    c=['ffmpeg','-v','error','-i',p,'-vn']+(['-af',af] if af else [])+['-ac',str(ch),'-ar',str(SR),'-f','f32le','-'];return np.frombuffer(subprocess.run(c,capture_output=True,check=True).stdout,np.float32).reshape(-1,ch).copy()
v=rd(glob.glob('/root/.claude/uploads/*/*.mp4')[0],af='highpass=f=70,equalizer=f=3200:t=q:w=1.2:g=1.5')
S=lambda t:int(round(t*SR));N=S(5.45+1/30);o=np.zeros((N,2),np.float32)
def put(x,t,g):
    a=S(t);b0=max(0,-a);a=max(a,0);n=min(len(x)-b0,N-a);o[a:a+n]+=x[b0:b0+n]*g
def fade(x,i,u):
    x=x.copy();n,m=S(i),S(u)
    if n:x[:n]*=np.sin(np.linspace(0,np.pi/2,n))[:,None]
    if m:x[-m:]*=np.cos(np.linspace(0,np.pi/2,m))[:,None]
    return x
X=.05
put(fade(v[S(.12):S(3.02+X)],.01,2*X),0,1);put(fade(v[S(13.70-X):S(16.25+1/30)],2*X,.03),2.90-X,1)
voice=o.copy()
def sfx(f,s,e,t,peak,fi=.01,fo=.05):
    x=rd(f'sfx/{f}.wav')[S(s):S(e)];x=x/max(1e-4,np.abs(x).max())*10**(peak/20);put(fade(x,fi,fo),t,1)
w=rd('sfx/831393_3248005.wav');k=np.abs(w[S(2):,0]).argmax()/SR+2
w2=rd('sfx/121193_2147722.wav');k2=np.abs(w2[:,0]).argmax()/SR
sfx('676988_2578040',.0,1.0,.92,-21,.05,.05)
sfx('831393_3248005',k-.02,k+.35,1.83,-9)
sfx('121193_2147722',k2-.02,.857,2.80,-13)
sfx('465397_9786444',4.2,7.0,3.02,-15,.5,1.0)
sfx('861827_71257',.75,1.9,4.52,-24,.1,.3)
o=np.tanh(o*.98)/np.tanh(1)*.94
print('peak',np.abs(o).max(),'transients',k,k2)
o.astype(np.float32).tofile('a5.f32');subprocess.run('ffmpeg -v error -y -f f32le -ar 48000 -ac 2 -i a5.f32 a5.wav',shell=True,check=True)
