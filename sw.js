// Offline cache for Tam Quốc Tranh Hùng. Bump VERSION with every release so phones pick up the new game.
// v0.41: the game page is fetched network-first (new version as soon as there is signal), cached copy when offline.
const VERSION = 'tq-v1.01';
const ART = 'tqart-1';   // v0.86: officer pictures (art/) kept across releases, cache-first
const FILES = ['./', 'index.html', 'manifest.webmanifest', 'icon-180.png', 'icon-192.png', 'icon-512.png'];
const PAGE_TIMEOUT = 4000; // weak signal: fall back to the cached game after 4 s
self.addEventListener('install', e => {
  // cache: 'reload' skips the browser's HTTP cache so a new release never stores the old page
  e.waitUntil(caches.open(VERSION).then(c => c.addAll(FILES.map(f => new Request(f, { cache: 'reload' })))).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('tq-') && k !== VERSION).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  const req = e.request;
  const url = new URL(req.url);
  if (req.method !== 'GET' || url.origin !== location.origin) return;
  // only the game's own page is cached as the offline page; other pages (e.g. the trial in thu/) pass through
  const base = new URL('./', self.registration.scope).pathname;
  const isPage = url.pathname === base || url.pathname === base + 'index.html';
  if (url.pathname.includes('/art/')) {
    e.respondWith(caches.open(ART).then(async c => (await c.match(req)) || fetch(req).then(r => { if (r.ok) c.put(req, r.clone()); return r; }).catch(() => new Response('', { status: 503 }))));
    return;
  }
  e.respondWith(caches.open(VERSION).then(async c => {
    if (isPage) {
      const net = fetch(req, { cache: 'no-cache' }).then(r => { if (r.ok) { c.put('index.html', r.clone()); } return r; });
      const timeout = new Promise(res => setTimeout(() => res(null), PAGE_TIMEOUT));
      try {
        const r = await Promise.race([net, timeout]);
        if (r && r.ok) return r;
      } catch (err) { /* offline */ }
      return (await c.match('index.html')) || (await c.match('./')) || (await net.catch(() => null)) || new Response('Offline', { status: 503 });
    }
    const hit = await c.match(req, { ignoreSearch: true });
    const net = fetch(req).then(r => { if (r.ok) c.put(req, r.clone()); return r; }).catch(() => null);
    return hit || (await net) || new Response('Offline', { status: 503 });
  }));
});
