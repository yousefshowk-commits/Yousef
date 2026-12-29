import onnxruntime as ort,numpy as np,cv2,sys,os,time
os.makedirs('b',exist_ok=True);so=ort.SessionOptions();so.intra_op_num_threads=3;so.enable_cpu_mem_arena=False;so.enable_mem_pattern=False
s=ort.InferenceSession('models/bi/BiRefNet-portrait.onnx',so,providers=['CPUExecutionProvider'])
def mask(im):
    x=cv2.cvtColor(cv2.resize(im,(1024,1024),interpolation=3),4).astype(np.float32)/255
    x=((x-[.485,.456,.406])/[.229,.224,.225]).astype(np.float32).transpose(2,0,1)[None]
    y=s.run(None,{'input_image':x})[0][0,0];
    if y.min()<0 or y.max()>1:y=1/(1+np.exp(-y))
    return cv2.resize((y*255).astype(np.uint8),(im.shape[1],im.shape[0]),interpolation=3)
if __name__=='__main__':
    for i in range(int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3])):
        t=time.time();cv2.imwrite(f'b/{i:04d}.png',mask(cv2.imread(f'c/{i:04d}.png')));print(i,round(time.time()-t,1),flush=True)
