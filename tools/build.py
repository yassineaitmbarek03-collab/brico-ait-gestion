"""Build the installable phone/PC app (PWA) from src/app.html.
Writes the same app to the repo root and to docs/, so GitHub Pages works
whether it serves "/ (root)" or "/docs".
Run: python3 tools/build.py   then commit and push."""
import pathlib, hashlib, json
root = pathlib.Path(__file__).resolve().parent.parent
src = (root / 'src' / 'app.html').read_text(encoding='utf-8')
head, body = src.split('<header class="top">', 1)
body = '<header class="top">' + body
ver = hashlib.sha1(src.encode()).hexdigest()[:10]
page = f'''<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#141210">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" href="icon-192.png">
<link rel="apple-touch-icon" href="icon-192.png">
{head}</head>
<body>
{body}
<script>
if('serviceWorker' in navigator)addEventListener('load',()=>navigator.serviceWorker.register('sw.js'));
try{{navigator.storage&&navigator.storage.persist&&navigator.storage.persist()}}catch(e){{}}
</script>
</body>
</html>
'''
import shutil
out = root / 'docs'
out.mkdir(exist_ok=True)
(out / 'index.html').write_text(page, encoding='utf-8')
(out / 'manifest.webmanifest').write_text(json.dumps({
  "name": "BRICO AIT Gestion", "short_name": "BRICO AIT", "lang": "ar", "dir": "rtl",
  "start_url": "./", "scope": "./", "display": "standalone",
  "background_color": "#e7e4df", "theme_color": "#141210",
  "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png"},
            {"src": "icon-512.png", "sizes": "512x512", "type": "image/png"},
            {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}]
}, ensure_ascii=False, indent=1), encoding='utf-8')
(out / 'sw.js').write_text(f'''const C='bricoait-{ver}';
const CORE=['./','index.html','manifest.webmanifest','icon-192.png','icon-512.png'];
self.addEventListener('install',e=>{{e.waitUntil(caches.open(C).then(c=>c.addAll(CORE)));self.skipWaiting()}});
self.addEventListener('activate',e=>{{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==C).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))}});
self.addEventListener('fetch',e=>{{
  const r=e.request;if(r.method!=='GET')return;
  if(new URL(r.url).pathname.includes('/devis/'))return;
  if(r.mode==='navigate'){{e.respondWith(fetch(r).then(res=>{{const cp=res.clone();caches.open(C).then(c=>c.put('index.html',cp));return res}}).catch(()=>caches.match('index.html')));return}}
  e.respondWith(caches.match(r).then(m=>m||fetch(r).then(res=>{{if(res.ok||res.type==='opaque'){{const cp=res.clone();caches.open(C).then(c=>c.put(r,cp))}}return res}})));
}});
''', encoding='utf-8')
for f in ['index.html','manifest.webmanifest','sw.js','icon-192.png','icon-512.png']:
    shutil.copyfile(out / f, root / f)
print('built root + docs/ version', ver)

# ---- Devis Cuisine (app des artisans) : src/devis.html -> docs/devis/ ----
dsrc = (root / 'src' / 'devis.html').read_text(encoding='utf-8')
dver = hashlib.sha1(dsrc.encode()).hexdigest()[:10]
dpage = dsrc.replace('<meta name="viewport" content="width=device-width,initial-scale=1">',
 '<meta name="viewport" content="width=device-width,initial-scale=1">\n<meta name="theme-color" content="#1d2125">\n'
 '<meta name="mobile-web-app-capable" content="yes">\n<meta name="apple-mobile-web-app-capable" content="yes">\n'
 '<link rel="manifest" href="manifest.webmanifest">\n<link rel="icon" href="../icon-192.png">\n<link rel="apple-touch-icon" href="../icon-192.png">', 1)
dpage = dpage.replace('</body>', "<script>if('serviceWorker' in navigator)addEventListener('load',()=>navigator.serviceWorker.register('sw.js',{scope:'./'}));"
 "try{navigator.storage&&navigator.storage.persist&&navigator.storage.persist()}catch(e){}</script>\n</body>", 1)
dmani = json.dumps({"name": "BRICO AIT Devis Cuisine", "short_name": "Devis Cuisine", "lang": "ar", "dir": "rtl",
  "start_url": "./", "scope": "./", "display": "standalone", "background_color": "#f3f1ed", "theme_color": "#1d2125",
  "icons": [{"src": "../icon-192.png", "sizes": "192x192", "type": "image/png"},
            {"src": "../icon-512.png", "sizes": "512x512", "type": "image/png"},
            {"src": "../icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}]}, ensure_ascii=False, indent=1)
dsw = f'''const C='bricodevis-{dver}';
const CORE=['./','index.html','manifest.webmanifest','../icon-192.png','../icon-512.png'];
self.addEventListener('install',e=>{{e.waitUntil(caches.open(C).then(c=>c.addAll(CORE)));self.skipWaiting()}});
self.addEventListener('activate',e=>{{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith('bricodevis-')&&x!==C).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))}});
self.addEventListener('fetch',e=>{{
  const r=e.request;if(r.method!=='GET')return;
  if(r.mode==='navigate'){{e.respondWith(fetch(r).then(res=>{{const cp=res.clone();caches.open(C).then(c=>c.put('index.html',cp));return res}}).catch(()=>caches.match('index.html')));return}}
  e.respondWith(caches.match(r).then(m=>m||fetch(r).then(res=>{{if(res.ok||res.type==='opaque'){{const cp=res.clone();caches.open(C).then(c=>c.put(r,cp))}}return res}})));
}});
'''
for base in [root / 'docs' / 'devis', root / 'devis']:
    base.mkdir(parents=True, exist_ok=True)
    (base / 'index.html').write_text(dpage, encoding='utf-8')
    (base / 'manifest.webmanifest').write_text(dmani, encoding='utf-8')
    (base / 'sw.js').write_text(dsw, encoding='utf-8')
print('built devis version', dver)
