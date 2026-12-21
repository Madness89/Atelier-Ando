/* Service worker d'Atelier Ando : l'app s'ouvre même hors connexion.
   Réseau d'abord (les mises à jour arrivent dès qu'on est en ligne), copie locale sinon.
   Il ne touche qu'aux fichiers du site : la mesure d'audience et le reste passent sans lui.
   « Partager vers Atelier Ando » : il reçoit les fichiers envoyés par une autre app (Google Photos, galerie),
   les pose dans un cache local, puis ouvre l'app, qui les ajoute au montage. Rien ne sort de l'appareil. */
const CACHE = 'atelier-ando-4506afa72bfc', SHARE = 'atelier-ando-partage';
const FILES = ['./', './index.html', './manifest.webmanifest', './icons/icon-192.png', './icons/icon-512.png', './icons/icon-maskable-512.png', './icons/apple-touch-icon.png', './icons/favicon-48.png'];
self.addEventListener('install', e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES)).then(() => self.skipWaiting())); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE && k !== SHARE).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
async function receive(req) {
  try {
    const fd = await req.formData(), files = fd.getAll('media').filter(f => f && typeof f !== 'string' && /^(image|video|audio)\//.test(f.type || '')).slice(0, 20), c = await caches.open(SHARE);
    for (const k of await c.keys()) await c.delete(k);
    let i = 0;
    for (const f of files) await c.put('./partage/' + i++, new Response(f, { headers: { 'Content-Type': f.type || 'application/octet-stream', 'X-Nom': encodeURIComponent(f.name || '') } }));
  } catch {}
  return Response.redirect(new URL('./?utm_source=app&utm_medium=partage&partage=1', self.registration.scope).href, 303);
}
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url);
  if (u.origin !== self.location.origin) return;
  if (e.request.method === 'POST' && u.pathname.endsWith('/partage')) { e.respondWith(receive(e.request)); return; }
  if (e.request.method !== 'GET') return;
  e.respondWith(fetch(e.request).then(r => { if (r.ok) { const copy = r.clone(); caches.open(CACHE).then(c => c.put(e.request, copy)); } return r; })
    .catch(() => caches.match(e.request, { ignoreSearch: true, cacheName: CACHE }).then(r => r || caches.match('./index.html', { cacheName: CACHE }))));
});
