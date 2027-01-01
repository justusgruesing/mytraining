// mytraining – offline cache. Serves the saved copy first and refreshes it in the background,
// so a new version shows up the next time the app is opened.
// The voices of the guided workout have a cache of their own: a file is fetched when it is needed for the first time and stays there
// through all updates; its address changes (?v=…) only when it was spoken anew.
const CACHE = 'mytraining-v45';
const VOICE = 'mytraining-stimme';
const ASSETS = [
  './',
  './index.html',
  './manifest.webmanifest',
  './muskelmodell.bin',
  './icons/icon-192.png',
  './icons/icon-512.png',
  './icons/icon-maskable-512.png',
  './icons/apple-touch-icon.png',
  './icons/favicon-32.png'
];

self.addEventListener('install', event => {
  event.waitUntil(caches.open(CACHE)
    .then(c => c.addAll(ASSETS.map(u => new Request(u, {cache: 'reload'}))))
    .then(() => self.skipWaiting()));
});

self.addEventListener('activate', event => {
  event.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(k => k !== CACHE && k !== VOICE).map(k => caches.delete(k))))
      // up to version 38 there was one voice, its files were not in a folder of their own
      .then(() => caches.open(VOICE)).then(c => c.keys().then(l => Promise.all(l.filter(r => /\/stimme\/[^/]+\.mp3$/.test(new URL(r.url).pathname)).map(r => c.delete(r)))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', event => {
  const req = event.request;
  if (req.method !== 'GET' || new URL(req.url).origin !== self.location.origin) return;
  if (/\/stimme\/[a-z]+\/[^/]+\.mp3$/.test(new URL(req.url).pathname)){ event.respondWith(voice(req)); return; }
  event.respondWith(caches.open(CACHE).then(async cache => {
    const cached = await cache.match(req, {ignoreSearch: true});
    const fresh = fetch(req).then(res => {
      if (res && res.ok) cache.put(req, res.clone());
      return res;
    }).catch(() => null);
    if (cached) { event.waitUntil(fresh); return cached; }
    const res = await fresh;
    if (res) return res;
    if (req.mode === 'navigate') return (await cache.match('./index.html')) || Response.error();
    return Response.error();
  }));
});

async function voice(req){
  const cache = await caches.open(VOICE), cached = await cache.match(req);
  if (cached) return cached;
  try {
    const res = await fetch(req);
    if (res.status === 200){ const copy = res.clone(); await cache.delete(req, {ignoreSearch: true}); await cache.put(req, copy); }
    return res;
  } catch(e){ return (await cache.match(req, {ignoreSearch: true})) || Response.error(); }
}
