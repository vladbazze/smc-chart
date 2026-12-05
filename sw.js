// Makes the chart installable as an app. Pages always come from the network first (so updates show at once);
// the last copy is kept only to open something when there is no connection.
// It also shows alert notifications: the alert server sends an empty push, and the texts are fetched from it here
// (server address and key are put into the 'smc-cfg' cache by the page).
const CACHE = 'smc-chart-v1';
self.addEventListener('install', e => { self.skipWaiting(); });
self.addEventListener('activate', e => { e.waitUntil(self.clients.claim()); });
self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET' || new URL(req.url).origin !== self.location.origin) return;
  e.respondWith(
    fetch(req).then(res => {
      if (res.ok) { const copy = res.clone(); caches.open(CACHE).then(c => c.put(req, copy)); }
      return res;
    }).catch(() => caches.match(req))
  );
});

async function readJson(name, fallback) {
  try { const r = await (await caches.open('smc-cfg')).match(name); return r ? await r.json() : fallback; } catch { return fallback; }
}
async function writeJson(name, v) {
  try { await (await caches.open('smc-cfg')).put(name, new Response(JSON.stringify(v))); } catch {}
}
async function onPush() {
  const cfg = await readJson('/__alert_cfg', null);
  const seen = await readJson('/__alert_seen', []);
  let items = null;
  if (cfg) {
    try {
      const r = await fetch(`${cfg.url}/recent?key=${encodeURIComponent(cfg.key)}&since=${Date.now() - 6 * 3600e3}`);
      if (r.ok) items = (await r.json()).items || [];
    } catch {}
  }
  if (!items) return self.registration.showNotification('🔔 SMC Chart', { body: 'Сработал алёрт — откройте приложение', tag: 'smc-alert', icon: 'icon-192.png', badge: 'icon-192.png' });
  const fresh = items.filter(x => !seen.includes(x.id));
  // every push must show something: a repeat only refreshes the last notification quietly
  const show = fresh.length ? fresh.slice(-4) : items.slice(-1);
  for (const x of show) {
    await self.registration.showNotification('🔔 ' + (x.title || 'SMC Chart'), {
      body: x.body || '', tag: x.id, renotify: fresh.length > 0, icon: 'icon-192.png', badge: 'icon-192.png',
      vibrate: [200, 100, 200], timestamp: x.t, data: { sym: x.sym || '' },
    });
  }
  await writeJson('/__alert_seen', seen.concat(fresh.map(x => x.id)).slice(-200));
}
self.addEventListener('push', e => e.waitUntil(onPush()));
self.addEventListener('notificationclick', e => {
  e.notification.close();
  const sym = e.notification.data && e.notification.data.sym;
  e.waitUntil((async () => {
    const wins = await self.clients.matchAll({ type: 'window', includeUncontrolled: true });
    const w = wins.find(c => new URL(c.url).pathname.startsWith(new URL(self.registration.scope).pathname));
    if (w) { await w.focus(); if (sym) w.postMessage({ smc: 'go', s: sym }); return; }
    await self.clients.openWindow(sym ? `./?go=${encodeURIComponent(sym)}` : './');
  })());
});
