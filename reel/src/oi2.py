# denser sheet: only images that exist in the public bucket. name "A+B[-C]" count offset
import sys,csv,io,json,collections,random,urllib.request as U
from concurrent.futures import ThreadPoolExecutor as T
from PIL import Image,ImageDraw
D={r[1].lower():r[0] for r in csv.reader(open('oi/oidv7-class-descriptions.csv')) if len(r)>1}
jobs=[a.split('|') for a in sys.argv[1:]];allneed=set()
for j in jobs:
    j.append([D[x.lower()] for x in j[1].split('+')]);allneed|=set(j[-1])
hit=collections.defaultdict(set);spl={}
for s,n in(('val','validation'),('test','test'),('train','train')):
    for l in open(f'oi/{s}.csv'):
        p=l.rstrip().split(',')
        if len(p)==4 and p[2] in allneed and p[3][:1]=='1':hit[p[0]].add(p[2]);spl[p[0]]=n
def g(i):
    try:
        im=Image.open(io.BytesIO(U.urlopen(f'https://open-images-dataset.s3.amazonaws.com/{spl[i]}/{i}.jpg',timeout=15).read())).convert('RGB');sz=im.size;im.thumbnail((157,157));return im
    except Exception:return None
for j in jobs:
    name,_,cnt=j[:3];cnt=int(cnt);need=set(j[-1]);I=sorted(i for i in hit if need<=hit[i]);random.Random(int(j[3]) if len(j)>4 else 1).shuffle(I);tot=len(I)
    I.sort(key=lambda i:spl[i]=='train')
    keep=[]
    with T(24) as x:
        for k in range(0,min(len(I),cnt*5),48):
            keep+=[(i,m) for i,m in zip(I[k:k+48],x.map(g,I[k:k+48])) if m]
            if len(keep)>=cnt:break
    keep=keep[:cnt];W=160;s=Image.new('RGB',(W*12,max(1,(len(keep)+11)//12)*W),'gray');d=ImageDraw.Draw(s)
    for k,(i,m) in enumerate(keep):s.paste(m,(k%12*W,k//12*W));d.text((k%12*W+3,k//12*W+3),str(k),fill='red',font_size=20)
    s.save(f'prev/o_{name}.jpg');json.dump([(i,spl[i]) for i,_ in keep],open(f'prev/o_{name}.json','w'));print(name,tot,len(keep),flush=True)
