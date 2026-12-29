import onnxruntime as ort,numpy as np,wave,base64,json
p='models/w/sherpa-onnx-whisper-turbo/turbo-'
# expose cross-attention: append graph.output entries (protobuf messages merge on concatenation)
def vi(n):
    o=b''
    while True:
        b=n&127;n>>=7;o+=bytes([b|(128 if n else 0)])
        if not n:return o
f=lambda t,b:vi(t<<3|2)+vi(len(b))+b
names=[f'/Softmax_{i}_output_0' for i in(1,3,5,7)]
ttype=f(2,f(1,vi(1<<3)+vi(1)))            # TypeProto.tensor_type.elem_type=FLOAT
g=b''.join(f(12,f(1,n.encode())+ttype) for n in names)
raw=open(p+'decoder.int8.onnx','rb').read()+f(7,g)
so=ort.SessionOptions();so.intra_op_num_threads=4
enc=ort.InferenceSession(p+'encoder.int8.onnx',so,providers=['CPUExecutionProvider'])
dec=ort.InferenceSession(raw,so,providers=['CPUExecutionProvider'])
rank={base64.b64decode(l.split()[0]):int(l.split()[1]) for l in open(p+'tokens.txt') if len(l.split())==2}
def bpe(w):
    q=[bytes([c]) for c in w]
    while len(q)>1:
        k=[(rank.get(q[i]+q[i+1],1e9),i) for i in range(len(q)-1)];r,i=min(k)
        if r==1e9:break
        q[i:i+2]=[q[i]+q[i+1]]
    return [rank[x] for x in q]
w=wave.open('audio/16k.wav');a=np.frombuffer(w.readframes(-1),np.int16)/32768.
def mel(x):
    x=np.pad(x,(0,480000-len(x)));x=np.pad(x,200,mode='reflect')
    win=np.hanning(401)[:-1];fr=np.lib.stride_tricks.sliding_window_view(x,400)[::160]*win
    P=(np.abs(np.fft.rfft(fr,axis=1))**2)[:-1]
    h2m=lambda h:np.where(h<1000,h*3/200,15+np.log(np.maximum(h,1)/1000)/(np.log(6.4)/27))
    m2h=lambda m:np.where(m<15,m*200/3,1000*np.exp((np.log(6.4)/27)*(m-15)))
    pt=m2h(np.linspace(0,h2m(np.array(8000.)),130));fq=np.linspace(0,8000,201)
    F=np.stack([np.maximum(0,np.minimum((fq-pt[i])/(pt[i+1]-pt[i]),(pt[i+2]-fq)/(pt[i+2]-pt[i+1])))*2/(pt[i+2]-pt[i]) for i in range(128)])
    L=np.log10(np.maximum(F@P.T,1e-10));L=np.maximum(L,L.max()-8);return((L+4)/4)[None].astype(np.float32)
heads=[(2,4),(2,11),(3,3),(3,6),(3,11),(3,14)]
def align(s,e,text):
    ws=text.split();ids=[];own=[]
    for i,x in enumerate(ws):
        t=bpe((' '+x).encode());ids+=t;own+=[i]*len(t)
    pre=[50258,50272,50360,50364]  # sot, <|ar|>, transcribe, notimestamps
    k,v=enc.run(None,{'mel':mel(a[int(s*16000):int(e*16000)])})
    z=np.zeros((4,1,448,1280),np.float32);T=pre+ids+[50257]
    o=dec.run(names+['logits'],{'tokens':np.array([T],np.int64),'in_n_layer_self_k_cache':z,'in_n_layer_self_v_cache':z,'n_layer_cross_k':k,'n_layer_cross_v':v,'offset':np.array([0],np.int64)})
    lg=o[4][0];lp=lg-np.log(np.exp(lg-lg.max(-1,keepdims=True)).sum(-1,keepdims=True))-lg.max(-1,keepdims=True)
    n=int((e-s)*50);W=np.stack([o[l].reshape(-1,len(T),o[l].shape[-1])[h] for l,h in heads])[:,:,:n]
    pad=5
    W=W/np.linalg.norm(W,axis=1,keepdims=True)
    M=W.mean(0)[len(pre)-1:-1]; M=M[1:] if False else W.mean(0)[len(pre):]   # rows: tokens + eot
    C=-M;R,N=C.shape;D=np.full((R+1,N+1),np.inf);D[0,0]=0;tr=np.zeros((R+1,N+1),int)
    for j in range(1,N+1):
        for i in range(1,R+1):
            c=(D[i-1,j-1],D[i-1,j],D[i,j-1]);t=int(np.argmin(c));D[i,j]=C[i-1,j-1]+c[t];tr[i,j]=t
    i,j=R,N;st={}
    while i>0 and j>0:
        st[i-1]=j-1;t=tr[i,j]
        if t==0:i-=1;j-=1
        elif t==1:i-=1
        else:j-=1
    out=[]
    for q,x in enumerate(ws):
        ix=[r for r,o_ in enumerate(own) if o_==q]
        pr=float(np.exp(np.mean([lp[len(pre)-1+r,ids[r]] for r in ix])))
        out.append([x,round(s+st[ix[0]]/50,2),round(s+st[ix[-1]+1]/50,2),round(pr,2)])
    return out
segs=json.load(open('segs.json'));res=[]
for s,e,t in segs: res+=align(s,e,t)
json.dump(res,open('words.json','w'),ensure_ascii=False)
print(' | '.join(f'{x} {b}-{c} ({q})' for x,b,c,q in res))
