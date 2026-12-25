// Offline cache for Tam Quốc Tranh Hùng. Bump VERSION with every release so phones pick up the new game.
// v0.41 fetched the page network-first; v1.57 serves the copy stored by this worker version (see fetch handler).
const VERSION = 'tq-v1.69';
const ART = 'tqart-1';   // v0.86: officer pictures (art/) kept across releases, cache-first
const FILES = ['./', 'index.html', 'manifest.webmanifest', 'icon-180.png', 'icon-192.png', 'icon-512.png'];
self.addEventListener('install', e => {
  // cache: 'reload' skips the browser's HTTP cache; the page is fetched with ?sw=<VERSION> so a CDN copy of the
  // previous release cannot be stored, and it must carry this release's GAME_VER, else the install fails and retries later
  const ver = VERSION.replace('tq-v', '');
  e.waitUntil(caches.open(VERSION).then(async c => {
    const r = await fetch(new Request('index.html?sw=' + VERSION, { cache: 'reload' }));
    if (!r.ok) throw new Error('page ' + r.status);
    const txt = await r.clone().text();
    // v1.60: accept '1.60' and 'v1.60' (v1.58/v1.59 wrote the v, so their install always failed and phones stayed on v1.57)
    if (!txt.includes(`const GAME_VER = '${ver}'`) && !txt.includes(`const GAME_VER = 'v${ver}'`)) throw new Error('page is not ' + ver);
    await c.put('index.html', r.clone()); await c.put('./', r);
    await c.addAll(FILES.filter(f => f !== './' && f !== 'index.html').map(f => new Request(f, { cache: 'reload' })));
  }).then(() => self.skipWaiting()));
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
      // v1.57: the page is ~15 MB, so racing the network against a 4 s timeout on a phone often served an older
      // cached copy and sometimes the new one (Nam saw officers come and go in Danh sách tướng). Now each worker
      // version serves the copy it stored at install, which is always the matching release; a new release comes
      // with a new worker (VERSION bump) that downloads it in the background and reloads the title screen.
      const hit = (await c.match('index.html')) || (await c.match('./'));
      if (hit) return hit;
      return fetch(req, { cache: 'no-cache' }).then(r => { if (r.ok) c.put('index.html', r.clone()); return r; }).catch(() => new Response('Offline', { status: 503 }));
    }
    const hit = await c.match(req, { ignoreSearch: true });
    const net = fetch(req).then(r => { if (r.ok) c.put(req, r.clone()); return r; }).catch(() => null);
    return hit || (await net) || new Response('Offline', { status: 503 });
  }));
});
