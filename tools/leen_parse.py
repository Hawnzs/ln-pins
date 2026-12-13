import json, sys, os, re, glob, html, collections, random
from html.parser import HTMLParser

D = sys.argv[1]; OUT = sys.argv[2]
os.makedirs(OUT, exist_ok=True)

class Text(HTMLParser):
    def __init__(s):
        super().__init__(); s.out=[]; s.skip=0
    def handle_starttag(s,t,a):
        if t in ('script','style','noscript','svg'): s.skip+=1
        if t in ('p','br','div','li','h1','h2','h3','h4','tr','section'): s.out.append('\n')
    def handle_endtag(s,t):
        if t in ('script','style','noscript','svg') and s.skip: s.skip-=1
    def handle_data(s,d):
        if not s.skip: s.out.append(d)
def to_text(h):
    p=Text(); p.feed(h or ''); t=''.join(p.out)
    t=re.sub(r'[ \t\r\f\v]+',' ',t); t=re.sub(r'\n\s*\n+','\n',t)
    return t.strip()

prods=[]
for f in sorted(glob.glob(os.path.join(D,'products-*.json')), key=lambda x:int(re.findall(r'(\d+)\.json',x)[0])):
    prods += json.load(open(f,encoding='utf-8'))['products']
print('products:', len(prods))

rows=[]; ptype=collections.Counter(); tags=collections.Counter(); years=collections.Counter()
kw=collections.Counter(); sizes=collections.Counter(); les=[]; prices=[]
KW=['spinner','slider','glow','glitter','hinge','dangler','stained glass','mystery','blind','keychain','sticker','shirt','tee','hoodie','hat','set','bundle','patch','lanyard','pin board','banner','display','frame','backpack','bag','case','cork','felt','magnet','hard enamel','soft enamel','rubber clutch','locking','backstamp','numbered','limited','restock','pre-order','preorder','sema','collab',' x ','hot wheels','die-cast','diecast','gold','silver','black nickel','dyed','sandblast','epoxy','acrylic','screen print','uv print','glow in the dark']
for p in prods:
    body=to_text(p.get('body_html',''))
    vs=p.get('variants',[]) or []
    pr=[float(v['price']) for v in vs if v.get('price')]
    avail=any(v.get('available') for v in vs)
    imgs=p.get('images',[]) or []
    t=p.get('title',''); low=(t+' '+body).lower()
    for k in KW:
        if k in low: kw[k]+=1
    for m in re.findall(r'(\d(?:\.\d+)?)\s*(?:"|”|in\b|inch)', body): sizes[m]+=1
    for m in re.findall(r'(?:LE|limited(?: edition)?(?: of)?|only)\s*(\d{2,5})', t+' '+body, re.I): les.append(int(m))
    pt=p.get('product_type') or '(none)'; ptype[pt]+=1
    for tg in p.get('tags',[]) or []: tags[tg]+=1
    y=(p.get('published_at') or p.get('created_at') or '')[:4]; years[y]+=1
    if pr: prices.append(min(pr))
    im=imgs[0] if imgs else {}
    rows.append([p.get('handle',''), t, pt, p.get('vendor',''), ';'.join(p.get('tags',[]) or []),
                 (p.get('created_at') or '')[:10], (p.get('published_at') or '')[:10],
                 f"{min(pr):.2f}" if pr else '', f"{max(pr):.2f}" if pr else '', 'Y' if avail else 'N',
                 str(len(imgs)), im.get('src',''), str(im.get('width','')), str(im.get('height','')), body[:400].replace('\n',' | ')])

with open(os.path.join(OUT,'catalog.tsv'),'w',encoding='utf-8') as f:
    f.write('\t'.join(['handle','title','type','vendor','tags','created','published','min_price','max_price','available','n_images','img','img_w','img_h','body_start'])+'\n')
    for r in rows: f.write('\t'.join(x.replace('\t',' ') for x in r)+'\n')

def q(a,pc):
    a=sorted(a); return a[int(len(a)*pc)] if a else None
with open(os.path.join(OUT,'stats.txt'),'w',encoding='utf-8') as f:
    f.write(f'products {len(prods)}\n')
    f.write('product_type: '+repr(ptype.most_common(40))+'\n')
    f.write('years(published): '+repr(sorted(years.items()))+'\n')
    f.write('available now: %d\n' % sum(1 for r in rows if r[9]=='Y'))
    f.write(f'price min/p25/median/p75/max: {q(prices,0)} {q(prices,.25)} {q(prices,.5)} {q(prices,.75)} {q(prices,.999)}\n')
    f.write('keywords (title+body): '+repr(kw.most_common())+'\n')
    f.write('size mentions: '+repr(sizes.most_common(15))+'\n')
    f.write(f'LE numbers found: {len(les)} median {q(les,.5)} p10 {q(les,.1)} p90 {q(les,.9)}\n')
    f.write('top tags: '+repr(tags.most_common(120))+'\n')
    vend=collections.Counter(r[3] for r in rows); f.write('vendors: '+repr(vend.most_common(10))+'\n')
    ws=collections.Counter(); hs=collections.Counter()
    for r in rows:
        if r[12]: ws[r[12]+'x'+r[13]]+=1
    f.write('first-image sizes: '+repr(ws.most_common(8))+'\n')

c=json.load(open(os.path.join(D,'collections.json'),encoding='utf-8')).get('collections',[])
with open(os.path.join(OUT,'collections.txt'),'w',encoding='utf-8') as f:
    for x in c: f.write(f"{x.get('title')}\t{x.get('products_count','?')}\t{x.get('handle')}\n")
print('collections:', len(c))

# sample of full product bodies for Flash
random.seed(7); samp=random.sample(prods, 120)
with open(os.path.join(OUT,'sample_bodies.txt'),'w',encoding='utf-8') as f:
    for p in samp:
        f.write(f"### {p.get('title')} | type={p.get('product_type')} | tags={','.join(p.get('tags',[]))} | published={(p.get('published_at') or '')[:10]} | price={[v.get('price') for v in p.get('variants',[])][:3]}\n{to_text(p.get('body_html',''))[:900]}\n\n")
for name in ('home','avants'):
    t=to_text(open(os.path.join(D,name+'.html'),encoding='utf-8',errors='replace').read())
    open(os.path.join(OUT,name+'.txt'),'w',encoding='utf-8').write(t)
    print(name, len(t), 'chars')
