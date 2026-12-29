import json,sys,urllib.request as U
R=json.load(open('picked.json'))
for a in sys.argv[1:]:
    k,i=a.split(':');e=json.load(open(f'prev/o_{k}.json'))[int(i)]
    open(f'img/{k}{i}.jpg','wb').write(U.urlopen(f'https://open-images-dataset.s3.amazonaws.com/{e[1]}/{e[0]}.jpg',timeout=20).read());R.append([k,int(i),e[0],e[1]])
json.dump(R,open('picked.json','w'))
