import sys,re,html,urllib.request as U,urllib.parse as P,time
for q in sys.argv[1:]:
    u='https://freesound.org/search/?'+P.urlencode({'q':q,'f':'license:"Creative Commons 0"','s':'Rating (highest first)'})
    t=U.urlopen(U.Request(u,headers={'User-Agent':'reel-builder/1.0'}),timeout=25).read().decode()
    print('##',q)
    for m in list(re.finditer(r'data-sound-id="(\d+)"(.*?)>',t,re.S))[:7]:
        a=m.group(2);g=lambda k:(re.search(k+r'="([^"]*)"',a) or [0,''])[1]
        s=t[m.start():m.start()+6000];un=re.search(r'/people/([^/"]+)/',s)
        print(m[1],html.unescape(g('data-title')),g('data-duration')[:5],un and un[1],g('data-mp3'))
    time.sleep(1.5)
