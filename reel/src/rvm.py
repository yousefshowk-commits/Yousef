import onnxruntime as ort,numpy as np,cv2,sys,os,time
os.makedirs('m',exist_ok=True);so=ort.SessionOptions();so.intra_op_num_threads=4
s=ort.InferenceSession('models/rvm/rvm_resnet50_fp32.onnx',so,providers=['CPUExecutionProvider'])
a,b=int(sys.argv[1]),int(sys.argv[2]);z=lambda:[np.zeros((1,1,1,1),np.float32)]*4
rec=z();t=time.time()
order=list(range(min(b-1,a+8),a,-1))+list(range(a,b))   # warm up the recurrent state
for n,i in enumerate(order):
    x=cv2.cvtColor(cv2.imread(f'c/{i:04d}.png'),4).astype(np.float32).transpose(2,0,1)[None]/255
    f,p,*rec=s.run(None,{'src':x,'r1i':rec[0],'r2i':rec[1],'r3i':rec[2],'r4i':rec[3],'downsample_ratio':np.array([.375],np.float32)})
    if n>=len(order)-(b-a):
        o=np.concatenate([cv2.cvtColor((f[0].transpose(1,2,0)*255).round().astype(np.uint8),4),(p[0,0]*255).round().astype(np.uint8)[...,None]],2)
        cv2.imwrite(f'm/{i:04d}.png',o,[cv2.IMWRITE_PNG_COMPRESSION,1])
print(a,b,time.time()-t)
