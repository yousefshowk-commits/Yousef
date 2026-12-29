# an old Arabic dictionary page: real aged paper (paper10) + set type
import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
F='/usr/share/fonts/truetype/freefont/FreeSerif%s.ttf'
E=[('بحث','بَحَثَ عن الشيء بحثًا: طلبه وفتّش عنه، وبحث في الأمر: اجتهد فيه ليعرف حقيقته، فهو باحث.'),('بصر','البَصَر: حاسة الرؤية، وبصُر بالشيء: علمه، والبصيرة: نور القلب والفطنة.'),('حلم','الحُلم: ما يراه النائم، والجمع أحلام، والحِلم: الأناة وضبط النفس.'),('سكن','سكن الشيء سكونًا: ذهبت حركته، والسكينة: الطمأنينة والوقار.'),('صدق','صدق في قوله صدقًا: أخبر بالواقع، والصديق: الصاحب الصادق الود.'),('طرق','الطريق: السبيل، يذكّر ويؤنّث، والجمع طرق.'),('عقل','عقل الشيء عقلًا: فهمه وتدبّره، والعقل: ما يميّز به الإنسان.'),('فكر','فكّر في الأمر: أعمل العقل فيه ورتّب ما يعلم ليصل إلى ما يجهل.'),('قول','القول: الكلام، والجمع أقوال، والمقال مثله.'),('نفس','النفس: الروح والذات، والجمع أنفس ونفوس، وحاسب نفسه: راجعها.'),('هدي','الهُدى: الرشاد والدلالة، وهداه الطريق: عرّفه إياه.'),('وجه','الوجهة: الجهة التي يقصدها المرء، ووجه الشيء: مستقبله.'),('سمع','سمع الصوت سمعًا: أدركه بأذنه، واستمع إليه: أصغى.')]
def page(seed,w=1000,h=1420,fs=31,cols=2,ink=.80,skip=None):
    p=cv2.imread('lay/paper.png');p=cv2.rotate(p,cv2.ROTATE_90_CLOCKWISE);p=cv2.resize(p,(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)/255
    r=np.random.default_rng(seed)
    if seed%2:p=p[::-1]
    im=Image.new('L',(w,h),0);d=ImageDraw.Draw(im);f,b=ImageFont.truetype(F%'',fs),ImageFont.truetype(F%'Bold',int(fs*1.12));k=dict(direction='rtl',language='ar')
    m=int(w*.085);cw=(w-2*m-(cols-1)*w*.05)/cols;order=[]
    while len(order)<200:order+=list(r.permutation(len(E)))
    i=0
    d.line((m,h*.075,w-m,h*.075),fill=190,width=max(1,fs//16));d.text((w/2,h*.055),'— %d —'%(180+seed*7),font=f,fill=200,anchor='mm')
    for c in range(cols):
        x1=w-m-c*(cw+w*.05);y=h*.10
        if c:d.line((x1+w*.025,h*.09,x1+w*.025,h*.94),fill=120,width=1)
        while y<h*.92:
            hd,tx=E[order[i]];i+=1;x=x1;first=True
            for word in [hd+':']+tx.split():
                g=b if first else f;L=g.getlength(word,**k)
                if x-L<x1-cw:x=x1;y+=fs*1.42
                if y>h*.93:break
                d.text((x,y),word,font=g,fill=int(215+r.integers(0,40)),anchor='rs',**k);x-=L+fs*.28;first=False
            y+=fs*1.75
    a=np.array(im).astype(np.float32)/255;a=cv2.GaussianBlur(a,(0,0),.7);n=cv2.resize(r.normal(0,1,(h//24,w//24)).astype(np.float32),(w,h),interpolation=3);a=np.clip(a*(ink+.13*n),0,1)[...,None]
    x=np.linspace(-1,1,w)[None,:,None];p=p*(1-.16*np.abs(x)**3);return (np.clip(p*(1-a)+np.float32([.10,.13,.17])*a,0,1)*255).astype(np.uint8)
if __name__=='__main__':
    for s in range(1,6):cv2.imwrite(f'lay/page{s}.png',page(s))
    cv2.imwrite('lay/pagebig.png',page(6,1500,2500,60,2))
