// Erst das Netz fragen (damit Updates sofort ankommen), ohne Netz aus dem Speicher
const CACHE = 'tischflitzer';
// Frühstückstisch und Kart sofort speichern; die anderen Strecken, sobald man sie einmal geöffnet hat
const FILES = ['./', 'index.html', 'three.module.min.js', 'firebase.min.js', 'manifest.webmanifest', 'icon-192.png', 'icon-512.png', 'apple-touch-icon.png',
  ...['kart.webp', 'netze.json', 'netze.bin.gz'].map(n => 'assets/kart/'+n),
  'assets/gegner/netze.json', 'assets/gegner/netze.bin.gz',
  ...['atlas.webp', 'raum.webp', 'tisch.webp', 'strasse.webp', 'cloth.webp', 'road.webp', 'garden.webp', 'umgebung.webp', 'rand.webp', 'randlicht.webp', 'netze.json', 'netze.bin.gz'].map(n => 'assets/kueche/'+n)];
self.addEventListener('install', e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES))); self.skipWaiting(); });
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET' || new URL(e.request.url).origin !== self.location.origin) return;
  e.respondWith(fetch(e.request, { cache: 'no-cache' }).then(r => { if (r.ok) { const c = r.clone(); caches.open(CACHE).then(s => s.put(e.request, c)); } return r; })
    .catch(() => caches.open(CACHE).then(c => c.match(e.request, { ignoreSearch: true }))));
});
