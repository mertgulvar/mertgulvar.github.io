"""court1907.pages.dev yayınını (GitHub runner'dan erişilebilir) bu depoya, GitHub Pages için _site/ klasörüne kopyalar.
Türkiye'de pages.dev bazı operatörlerde engelli olduğu için site ayrıca mertgulvar.github.io adresinden yayınlanır.
Kaynak site her 2 saatte resmî EuroLeague verisiyle güncellenir; bu kopya da 2 saatte bir yenilenir."""
import os, re, sys, urllib.request
SRC = 'https://court1907.pages.dev'
DST = 'https://mertgulvar.github.io'
OUT = '_site'
STATIC = ['icon.svg', 'icon-maskable.svg', 'favicon-32.png', 'apple-touch-icon.png', 'icon-192.png', 'icon-512.png',
          'manifest.webmanifest', 'arena-acilis.mp4', 'court1907-tek-dosya.html']
def get(path):
    req = urllib.request.Request(f'{SRC}/{path.lstrip("/")}', headers={'user-agent': 'COURT1907-mirror/1.0'})
    with urllib.request.urlopen(req, timeout=60) as r:
        if r.status != 200: raise RuntimeError(f'{path}: HTTP {r.status}')
        return r.read()
def put(path, data):
    p = os.path.join(OUT, path.lstrip('/')); os.makedirs(os.path.dirname(p) or OUT, exist_ok=True)
    open(p, 'wb').write(data)
os.makedirs(OUT, exist_ok=True)
html = get('/').decode('utf-8')
if '<title>COURT 1907' not in html: sys.exit('beklenmeyen ana sayfa')
refs = set(re.findall(r'(?:href|src|content)="(/[^"#?]+)"', html))
og = re.search(r'og:image" content="https://court1907\.pages\.dev(/[^"]+)"', html)
if og: refs.add(og.group(1))
assets = [r for r in refs if r.startswith('/assets/') or r.endswith(('.jpg', '.png', '.svg', '.webmanifest'))]
for a in assets:
    data = get(a); put(a, data)
    if a.endswith(('.css', '.js')):
        for u in set(re.findall(r'[("\'](/assets/[^)"\'\s]+\.(?:webp|woff2|png|jpg|svg|mp4))', data.decode('utf-8', 'ignore'))): put(u, get(u))
for s in STATIC:
    try: put(s, get(s))
    except Exception as e: print(f'uyarı: {s} alınamadı: {e}')
put('index.html', html.replace(SRC, DST).encode('utf-8'))
put('robots.txt', f'User-agent: *\nAllow: /\nSitemap: {DST}/sitemap.xml\n'.encode())
put('sitemap.xml', f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>{DST}/</loc><changefreq>daily</changefreq></url></urlset>\n'.encode())
put('.nojekyll', b'')
missing = []
for f in os.listdir(os.path.join(OUT, 'assets')):
    if f.endswith('.css'):
        for u in re.findall(r'[("\'](/assets/[^)"\'\s]+)', open(os.path.join(OUT, 'assets', f), encoding='utf-8').read()):
            if not os.path.exists(os.path.join(OUT, u.lstrip('/'))): missing.append(u)
if missing: sys.exit(f'eksik dosyalar: {missing}')
print(f'kopyalandı: {len(assets)} dosya + {len(STATIC)} sabit dosya')
