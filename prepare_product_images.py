import csv, json, time, urllib.request, urllib.parse, urllib.error, pathlib, hashlib
from collections import defaultdict
from email.utils import parsedate_to_datetime
from datetime import datetime, timezone

ROOT = pathlib.Path(__file__).resolve().parent
DEST = ROOT / 'frontend' / 'public' / 'product-images'
UA = 'SalesSavvyDemo/1.0 (local educational product catalogue)'
SEARCH_INTERVAL = 20
last_search = 0

class RateLimited(Exception):
    pass

def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=25) as r:
        return r.read(), r.headers.get_content_type()

def search(q):
    global last_search
    params = urllib.parse.urlencode({'q': q, 'page_size': 20, 'mature': 'false', 'license_type': 'commercial,modification'})
    for attempt in range(3):
        time.sleep(max(0, SEARCH_INTERVAL - (time.monotonic() - last_search)))
        last_search = time.monotonic()
        try:
            return json.loads(get('https://api.openverse.org/v1/images/?' + params)[0])['results']
        except urllib.error.HTTPError as e:
            if e.code != 429:
                raise
            if attempt == 2:
                raise RateLimited('Still rate limited. Resume later.') from e
            wait = 120 * (2 ** attempt)
            retry = e.headers.get('Retry-After', '')
            try:
                wait = max(wait, int(retry))
            except ValueError:
                try:
                    wait = max(wait, (parsedate_to_datetime(retry) - datetime.now(timezone.utc)).total_seconds())
                except (ValueError, TypeError, OverflowError):
                    pass
            if wait > 900:
                raise RateLimited('Server requests a long wait. Resume later.') from e
            print(f'  Rate limited. Waiting {int(wait)} seconds...', flush=True)
            time.sleep(wait)

def queries(p):
    n,c=p['name'],p['category_name']
    if c=='Shirts': return [n, n.split()[-2]+' formal shirt product',n.split()[-2]+' shirt']
    if c=='Pants':
        kind=next((k for k in ['Relaxed Fit Pants','Formal Trousers','Cotton Chinos','Cargo Pants','Slim Fit Jeans'] if n.endswith(k)), 'pants')
        return [n,kind+' product',kind]
    kind=n.split(' - ')[0]
    if c=='Mobiles': return [n.replace(' - ',' '),kind]
    return [kind+' product photo',kind]

def atomic_write(path, content):
    temp = path.with_suffix(path.suffix + '.tmp')
    temp.write_text(content, encoding='utf-8')
    temp.replace(path)

def main():
    if not (ROOT / 'frontend').is_dir() or not (ROOT / 'products.csv').is_file():
        raise SystemExit('Save this script inside SalesSavvy, next to products.csv and frontend.')
    DEST.mkdir(parents=True, exist_ok=True)
    with (ROOT / 'products.csv').open(encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    groups = defaultdict(list)
    for p in rows:
        qs = queries(p)
        groups[tuple(qs if p['category_name']=='Mobiles' else qs[-2:] if p['category_name'] in ('Shirts','Pants') else qs)].append(p)
    cache_path = ROOT / 'image_download_cache.json'
    cache = json.loads(cache_path.read_text(encoding='utf-8')) if cache_path.exists() else {}
    hashes = {hashlib.sha256(f.read_bytes()).hexdigest() for f in DEST.glob('product-*') if f.is_file() and f.suffix in ('.jpg','.png','.webp')}
    sql = ['USE salessavvy;', 'START TRANSACTION;']
    report = []
    count = 0
    def save_progress():
        atomic_write(cache_path, json.dumps(cache, ensure_ascii=False, indent=2))
        atomic_write(ROOT / 'update_product_images.sql', '\n'.join(sql + ['COMMIT;', "SELECT COUNT(*) AS local_images FROM productimages WHERE image_url LIKE 'http://localhost:5174/product-images/%';"]))
        with (ROOT / 'image_sources.csv').open('w', newline='', encoding='utf-8-sig') as f:
            w = csv.writer(f)
            w.writerow(['product_id','name','search','file','image_title','creator','license','license_url','source'])
            w.writerows(report)
    try:
        for i, (qs, ps) in enumerate(groups.items(), 1):
            print(f'[{i}/{len(groups)}] {qs[0]}', flush=True)
            key = str(ps[0]['product_id'])
            found = None
            for ext in ('jpg','png','webp'):
                filename = f'product-{key}.{ext}'
                path = DEST / filename
                if path.is_file() and path.stat().st_size >= 1000:
                    meta = cache.get(key, {})
                    found = (filename, meta.get('item', {}), meta.get('query', 'EXISTING - source not recorded'))
                    print('  Already downloaded; skipping search.', flush=True)
                    break
            if not found:
                for q in qs:
                    try:
                        results = search(q)
                    except RateLimited:
                        raise
                    except Exception as e:
                        print('  Search failed:', e, flush=True)
                        continue
                    for item in results[:8]:
                        try:
                            data, mime = get(item.get('thumbnail') or item['url'])
                            ext = {'image/jpeg':'jpg','image/png':'png','image/webp':'webp'}.get(mime)
                            digest = hashlib.sha256(data).hexdigest()
                            if not ext or len(data) < 1000 or digest in hashes:
                                continue
                            filename = f'product-{key}.{ext}'
                            temp = DEST / (filename + '.tmp')
                            temp.write_bytes(data)
                            temp.replace(DEST / filename)
                            hashes.add(digest)
                            cache[key] = {'item': item, 'query': q}
                            atomic_write(cache_path, json.dumps(cache, ensure_ascii=False, indent=2))
                            found = (filename, item, q)
                            print('  Saved:', filename, flush=True)
                            break
                        except Exception:
                            continue
                    if found:
                        break
            for p in ps:
                if found:
                    filename, item, q = found
                    pid = int(p['product_id'])
                    name = p['name'].replace("'", "''")
                    sql.append(f"UPDATE productimages SET image_url = 'http://localhost:5174/product-images/{filename}' WHERE product_id = {pid} AND EXISTS (SELECT 1 FROM products WHERE products.product_id = {pid} AND products.name = '{name}');")
                    report.append([pid,p['name'],q,filename,item.get('title'),item.get('creator'),item.get('license'),item.get('license_url'),item.get('foreign_landing_url')])
                    count += 1
                else:
                    report.append([p['product_id'],p['name'],'NOT FOUND','','','','','',''])
            save_progress()
    except (KeyboardInterrupt, RateLimited) as e:
        print('\nStopped safely.', str(e), flush=True)
    finally:
        save_progress()
        print(f'Prepared {count}/{len(rows)} product updates. Review images and image_sources.csv before running SQL. Resume using the same command. Unmatched products are unchanged.', flush=True)

if __name__ == '__main__':
    main()
