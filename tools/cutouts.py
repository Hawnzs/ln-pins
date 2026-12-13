import csv, sys, re, io, urllib.request, json
from PIL import Image, ImageDraw, ImageFilter
cat, out = sys.argv[1], sys.argv[2]
rows=[r for r in csv.DictReader(open(cat,encoding='utf-8'),delimiter='\t') if r['type']=='Pin' and r['img']]
want=[('r35',r'GTR R35|R35 '),('s15',r'S15'),('a90',r'A90|Supra'),('eg6',r'EG6'),('rx7',r'RX-?7|FD3S|FC3S'),('hako',r'Hako'),('ae86',r'AE86|Trueno|Levin'),('nsx',r'NSX'),('r34',r'R34'),('964',r'964|911'),('golf',r'Golf|MK4'),('e30',r'E30|M3'),('shelby',r'Shelby|GT350'),('c10',r'C-?10|C/K'),('510',r'510'),('evo',r'Evo|Lancer'),('wrx',r'WRX|Impreza|GC8'),('kei',r'Kei')]
UA={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131.0 Safari/537.36'}
meta=[]
for key,pat in want:
    for r in rows:
        if not re.search(pat,r['title'],re.I): continue
        try:
            b=urllib.request.urlopen(urllib.request.Request(r['img']+('&' if '?' in r['img'] else '?')+'width=600',headers=UA),timeout=20).read()
            im=Image.open(io.BytesIO(b)).convert('RGB')
        except Exception as e: continue
        w,h=im.size; px=im.load()
        if min(px[0,0])<235 or min(px[w-1,h-1])<235: continue   # need white bg
        work=im.copy(); S=(255,0,255)
        for xy in [(0,0),(w-1,0),(0,h-1),(w-1,h-1),(w//2,0),(w//2,h-1),(0,h//2),(w-1,h//2)]:
            if work.getpixel(xy)!=S: ImageDraw.floodfill(work,xy,S,thresh=75)
        a=Image.new('L',(w,h),255); ap=a.load(); wp=work.load()
        for y in range(h):
            for x in range(w):
                if wp[x,y]==S: ap[x,y]=0
        a=a.filter(ImageFilter.GaussianBlur(0.8))
        rgba=im.convert('RGBA'); rgba.putalpha(a)
        bb=a.point(lambda v:255 if v>40 else 0).getbbox()
        if not bb: continue
        rgba=rgba.crop(bb)
        if rgba.width/rgba.height<1.4: continue   # want side profiles
        rgba.thumbnail((420,420)); rgba.save(f"{out}/{key}.png",optimize=True)
        meta.append({'key':key,'title':r['title'],'tags':r['tags'],'pub':r['published'],'price':r['min_price'],'body':r['body_start'][:300],'w':rgba.width,'h':rgba.height})
        print(key,'|',r['title'],'|',rgba.size); break
json.dump(meta,open(f"{out}/meta.json",'w',encoding='utf-8'),indent=1)
