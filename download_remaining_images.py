import csv, json, re, time
from pathlib import Path
from urllib.request import urlopen, Request
from urllib.error import HTTPError

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'frontend' / 'public' / 'product-images'
OUT.mkdir(parents=True, exist_ok=True)
CSV = ROOT / 'products.csv'
if not CSV.exists(): CSV = ROOT / 'products(1).csv'

def fetch(url):
    with urlopen(Request(url, headers={'User-Agent':'SalesSavvyDemo/1.0'}), timeout=25) as r:
        return r.read(), r.headers.get_content_type()

catalog = json.loads(fetch('https://dummyjson.com/products?limit=0')[0])['products']
with CSV.open(encoding='utf-8-sig', newline='') as f:
    rows = list(csv.DictReader(f))

aliases = {
 'wallet':['wallet'], 'sunglasses':['sunglasses'], 'wrist watch':['watch'],
 'backpack':['backpack'], 'belt':['belt'], 'cap':['cap','hat'], 'bracelet':['bracelet','bangle'],
 'perfume':['perfume','fragrance'], 'travel bag':['travel bag','luggage','suitcase'], 'keychain':['keychain','key chain'],
 'fast charger':['charger','power adapter'], 'usb cable':['usb cable','charging cable'],
 'power bank':['power bank','powerbank'], 'wireless earbuds':['earbuds','airpods'],
 'bluetooth headphones':['headphones','headset'], 'mobile case':['phone case','mobile case','iphone case'],
 'screen protector':['screen protector'], 'bluetooth speaker':['speaker'],
 'mobile stand':['phone stand','mobile stand'], 'wireless charging pad':['wireless charger','charging pad']}

def match(row):
    name = row['name'].lower().split(' - ')[0]
    if row['category_name']=='Mobiles':
        phones = [p for p in catalog if p.get('category')=='smartphones']
        exact = [p for p in phones if name in p['title'].lower()]
        brand = name.split()[0]
        similar = [p for p in phones if brand in p['title'].lower()]
        return (exact or similar or phones or [None])[0]
    terms = aliases.get(name, [name])
    for term in terms:
        for p in catalog:
            if re.search(r'\b'+re.escape(term)+r'\b',p['title'].lower()): return p
    return None

sql=['USE salessavvy;', 'START TRANSACTION;']
report=[]; cache={}; stopped=False
for row in rows:
    if row['category_name'] in ('Shirts','Pants'): continue
    pid=int(row['product_id']); p=match(row)
    if not p or stopped:
        report.append([pid,row['name'],'','No match or download stopped']); continue
    url=p['thumbnail']
    try:
        if url not in cache:
            data, mime=fetch(url)
            ext={'image/png':'png','image/jpeg':'jpg','image/webp':'webp'}.get(mime)
            if not ext: raise ValueError('Unexpected image type: '+mime)
            filename=f'demo-{p["id"]}.{ext}'
            (OUT/filename).write_bytes(data)
            cache[url]=filename
            time.sleep(0.5)
        filename=cache[url]
        sql.append(f"UPDATE productimages SET image_url = '/product-images/{filename}' WHERE product_id = {pid} AND image_url LIKE 'https://placehold.co/%';")
        report.append([pid,row['name'],p['title'],url])
        print(pid,row['name'],'->',p['title'])
    except Exception as e:
        print('Download failed:',e)
        report.append([pid,row['name'],p['title'],str(e)])
        if isinstance(e,HTTPError) and e.code==429: stopped=True
sql.append('COMMIT;')
(ROOT/'update_remaining_images.sql').write_text('\n'.join(sql),encoding='utf-8')
with (ROOT/'remaining_image_report.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f); w.writerow(['product_id','product_name','demo_image_product','source_or_error']); w.writerows(report)
print('Prepared',len(sql)-3,'updates out of 150. Review remaining_image_report.csv and images before running SQL.')
