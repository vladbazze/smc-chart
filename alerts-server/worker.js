// SMC Chart alert server (Cloudflare Worker + one Durable Object).
// The app sends its armed alerts here; every ~15 s the object reads Binance 1-minute candles for those coins and,
// when a level, line, zone or position leg is crossed, keeps the event and sends an empty Web Push to every
// subscribed device. The app's service worker then fetches /recent and shows the notification, so no payload
// encryption is needed. Nothing secret lives in the code: the access key is set by the app on its first call
// (/claim), the VAPID keys are made here on first use and kept in the object's storage.

const CORS = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
  'Access-Control-Allow-Headers': 'content-type, x-key',
  'Access-Control-Max-Age': '86400',
};
const json = (data, status = 200) => new Response(JSON.stringify(data), { status, headers: { 'content-type': 'application/json', ...CORS } });
const TICK_MS = 15000;          // how often prices are checked while alerts are armed
const KEEP_EVENTS = 60;         // fired events kept for the service worker and the app
const KEEP_FIRED_IDS = 800;     // ids of fired legs, so an app that has not heard yet cannot re-arm them by resending

export default {
  async fetch(req, env) {
    if (req.method === 'OPTIONS') return new Response(null, { headers: CORS });
    return hubOf(env).fetch(req);
  },
  // the minute cron only makes sure the price loop is running (an alarm can be lost on a deploy)
  async scheduled(ev, env, ctx) {
    ctx.waitUntil(hubOf(env).fetch('https://hub/tick', { method: 'POST' }));
  },
};

// One hub, placed in western Europe: from US data centres Binance answers 403 (country block).
const hubOf = env => env.HUB.get(env.HUB.idFromName('eu'), { locationHint: 'weur' });

// ---------- small helpers ----------
const b64u = buf => btoa(String.fromCharCode(...new Uint8Array(buf))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
const b64uStr = s => b64u(new TextEncoder().encode(s));
const MIN = 60000;

// price of a leg at a moment: a flat level/zone, or a line through two points (extended both ways)
function legRange(a, tMs) {
  if (a.line) {
    const { t1, p1, t2, p2 } = a.line;
    const v = t2 === t1 ? p1 : p1 + (p2 - p1) * (tMs - t1) / (t2 - t1);
    return [v, v];
  }
  return [a.lo, a.hi];
}

export class Hub {
  constructor(state, env) {
    this.state = state;
    this.s = state.storage;
    this.env = env;
  }

  async fetch(req) {
    const url = new URL(req.url);
    const path = url.pathname.replace(/\/+$/, '') || '/';
    try {
      if (path === '/tick') { await this.ensureAlarm(); return json({ ok: true }); }
      if (path === '/' || path === '/health') return json({ ok: true, name: 'smc-alerts' });
      if (path === '/vapid') return json({ pub: (await this.vapid()).pub });
      if (path === '/pub') {           // counts only, for checking the server from outside
        const subs = (await this.s.get('subs')) || [];
        return json({ claimed: !!(await this.s.get('key')), subs: subs.length, devs: subs.map(x => x.dev), alerts: ((await this.s.get('alerts')) || []).length,
          lastCheck: (await this.s.get('lastCheck')) || 0, lastErr: (await this.s.get('lastErr')) || null, events: ((await this.s.get('events')) || []).length });
      }
      if (path === '/mkt') return this.market(url);
      if (path === '/cmc') return this.cmc(url);
      if (path === '/diag') {          // can this server reach Binance? (no data of the user here)
        const t = async u => { try { const r = await fetch(u); return r.status; } catch (e) { return String(e); } };
        const tp = async (u, b) => { try { const r = await fetch(u, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(b) }); return r.status + ' ' + (await r.text()).slice(0, 80); } catch (e) { return String(e); } };
        const tt = async u => { try { const r = await fetch(u); return r.status + ' ' + (await r.text()).slice(0, 80); } catch (e) { return String(e); } };
        return json({
          fapi: await t('https://fapi.binance.com/fapi/v1/ping'), spot: await t('https://data-api.binance.vision/api/v3/ping'),
          okx: await tt('https://www.okx.com/api/v5/market/candles?instId=BTC-USDT-SWAP&bar=1m&limit=2'),
          bybit: await tt('https://api.bybit.com/v5/market/kline?category=linear&symbol=BTCUSDT&interval=1&limit=2'),
          bitget: await tt('https://api.bitget.com/api/v2/mix/market/candles?symbol=BTCUSDT&productType=usdt-futures&granularity=1m&limit=2'),
          gate: await tt('https://api.gateio.ws/api/v4/futures/usdt/candlesticks?contract=BTC_USDT&interval=1m&limit=2'),
          mexc: await tt('https://contract.mexc.com/api/v1/contract/kline/BTC_USDT?interval=Min1'),
          kucoin: await tt('https://api-futures.kucoin.com/api/v1/kline/query?symbol=XBTUSDTM&granularity=1'),
          hl: await tp('https://api.hyperliquid.xyz/info', { type: 'candleSnapshot', req: { coin: 'BTC', interval: '1m', startTime: Date.now() - 180000, endTime: Date.now() } }),
          colo: (await (await fetch('https://www.cloudflare.com/cdn-cgi/trace')).text()).match(/colo=\w+/)?.[0],
          btc: (await this.candles('BTCUSDT') || []).slice(-1), pepe: (await this.candles('1000PEPEUSDT') || []).slice(-1),
          claimed: !!(await this.s.get('key')),
        });
      }
      const body = req.method === 'POST' ? await req.json().catch(() => ({})) : {};
      const key = req.headers.get('x-key') || url.searchParams.get('key') || body.key || '';
      if (path === '/claim') {
        const have = await this.s.get('key');
        if (!have && key.length >= 16) { await this.s.put('key', key); return json({ ok: true, claimed: true }); }
        return have && have === key ? json({ ok: true }) : json({ error: 'forbidden' }, 403);
      }
      const have = await this.s.get('key');
      if (!have || key !== have) return json({ error: 'forbidden' }, 403);

      if (path === '/alerts' && req.method === 'POST') return json(await this.setAlerts(body.alerts || []));
      if (path === '/alerts') return json({ alerts: (await this.s.get('alerts')) || [] });
      if (path === '/recent') {
        const since = +url.searchParams.get('since') || 0;
        const ev = ((await this.s.get('events')) || []).filter(e => e.t > since);
        return json({ items: ev, now: Date.now() });
      }
      if (path === '/fired' && req.method === 'POST') { await this.markFired(body.ids || [], body.from || 'app'); return json({ ok: true }); }
      if (path === '/sub' && req.method === 'POST') return json(await this.addSub(body.sub, body.dev));
      if (path === '/unsub' && req.method === 'POST') return json(await this.dropSub(body.endpoint));
      if (path === '/test' && req.method === 'POST') {
        await this.addEvents([{ id: 'test-' + Date.now(), sym: '', title: 'Проверка уведомлений', body: 'Если вы это видите — алёрты будут приходить сюда.', t: Date.now() }]);
        return json(await this.pushAll());
      }
      if (path === '/status') {
        const subs = (await this.s.get('subs')) || [];
        return json({
          alerts: ((await this.s.get('alerts')) || []).length, subs: subs.map(x => ({ dev: x.dev, at: x.at })),
          lastCheck: (await this.s.get('lastCheck')) || 0, lastErr: (await this.s.get('lastErr')) || null,
          alarm: await this.s.getAlarm(),
        });
      }
      return json({ error: 'not found' }, 404);
    } catch (e) {
      return json({ error: String(e && e.message || e) }, 500);
    }
  }

  // ---------- market data the page cannot fetch itself (no CORS): only the listed tickers ----------
  // Yahoo Finance chart API, cached a little so many charts do not ask Yahoo each time.
  async market(url) {
    const MKT = { DXY: 'DX-Y.NYB' };
    const sym = MKT[url.searchParams.get('s')];
    const iv = url.searchParams.get('i'), range = url.searchParams.get('r');
    if (!sym || !['1m', '5m', '15m', '60m', '1d', '1wk'].includes(iv) || !/^(1d|5d|7d|1mo|3mo|6mo|1y|2y|5y|10y|max|60d|730d)$/.test(range || '')) return json({ error: 'bad request' }, 400);
    const u = `https://query1.finance.yahoo.com/v8/finance/chart/${encodeURIComponent(sym)}?interval=${iv}&range=${range}&includePrePost=false`;
    const cache = caches.default, key = new Request(u);
    let r = await cache.match(key);
    if (!r) {
      const y = await fetch(u, { headers: { 'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36' } });
      const body = await y.text();
      if (!y.ok) return json({ error: 'source ' + y.status, body: body.slice(0, 200) }, 502);
      r = new Response(body, { headers: { 'content-type': 'application/json', 'cache-control': `max-age=${iv === '1d' || iv === '1wk' ? 300 : 20}` } });
      await cache.put(key, r.clone());
    }
    return new Response(r.body, { headers: { 'content-type': 'application/json', ...CORS } });
  }

  // CoinMarketCap's own chart data (whole-market caps and dominance, history back to 2013); pages may not call it themselves
  async cmc(url) {
    const iv = url.searchParams.get('i'), a = +url.searchParams.get('a'), b = +url.searchParams.get('b');
    if (!['5m', '15m', '1h', '4h', '1d', '1w'].includes(iv) || !(a > 1e9) || !(b > a)) return json({ error: 'bad request' }, 400);
    const kind = url.searchParams.get('k') === 'coin' ? 'coin' : 'global';
    const id = +url.searchParams.get('id') || 825;
    const u = kind === 'coin'
      ? `https://api.coinmarketcap.com/data-api/v3/cryptocurrency/historical?id=${id}&convertId=2781&timeStart=${a}&timeEnd=${b}&interval=${iv}`
      : `https://api.coinmarketcap.com/data-api/v3/global-metrics/quotes/historical?format=chart&interval=${iv}&timeStart=${a}&timeEnd=${b}`;
    const cache = caches.default, key = new Request(u);
    let r = await cache.match(key);
    if (!r) {
      const y = await fetch(u, { headers: { 'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36', accept: 'application/json' } });
      const body = await y.text();
      if (!y.ok) return json({ error: 'source ' + y.status, body: body.slice(0, 200) }, 502);
      r = new Response(body, { headers: { 'content-type': 'application/json', 'cache-control': `max-age=${iv === '1d' || iv === '1w' ? 600 : 60}` } });
      await cache.put(key, r.clone());
    }
    return new Response(r.body, { headers: { 'content-type': 'application/json', ...CORS } });
  }

  // ---------- alerts ----------
  async setAlerts(list) {
    const fired = new Set((await this.s.get('firedIds')) || []);
    const old = new Map(((await this.s.get('alerts')) || []).map(a => [a.id, a]));
    const clean = [];
    for (const a of list.slice(0, 500)) {
      if (!a || typeof a.id !== 'string' || typeof a.sym !== 'string' || fired.has(a.id)) continue;
      if (!/^[A-Z0-9]{3,30}$/.test(a.sym)) continue;            // Binance futures only (dominance is checked in the app)
      const prev = old.get(a.id);
      clean.push({
        id: a.id, sym: a.sym, title: String(a.title || '').slice(0, 120), lab: String(a.lab || '').slice(0, 60),
        prec: Math.max(0, Math.min(8, a.prec | 0)),
        lo: +a.lo, hi: +a.hi, line: a.line ? { t1: +a.line.t1, p1: +a.line.p1, t2: +a.line.t2, p2: +a.line.p2 } : null,
        side: prev ? prev.side : (a.side | 0),            // the server's own view of the side wins once it has one
        from: +a.from || Date.now(),
      });
    }
    await this.s.put('alerts', clean);
    await this.ensureAlarm();
    return { ok: true, n: clean.length };
  }
  async markFired(ids, from) {
    if (!ids.length) return;
    const fired = (await this.s.get('firedIds')) || [];
    for (const id of ids) if (!fired.includes(id)) fired.push(id);
    await this.s.put('firedIds', fired.slice(-KEEP_FIRED_IDS));
    const alerts = ((await this.s.get('alerts')) || []).filter(a => !ids.includes(a.id));
    await this.s.put('alerts', alerts);
  }
  async addEvents(evs) {
    const all = ((await this.s.get('events')) || []).concat(evs);
    await this.s.put('events', all.slice(-KEEP_EVENTS));
  }

  async ensureAlarm() {
    const alerts = (await this.s.get('alerts')) || [];
    if (!alerts.length) return;
    const at = await this.s.getAlarm();
    if (!at || at < Date.now() - 60000) await this.s.setAlarm(Date.now() + 1000);
  }
  async alarm() {
    try { await this.check(); }
    catch (e) { await this.s.put('lastErr', { t: Date.now(), e: String(e && e.message || e) }); }
    const alerts = (await this.s.get('alerts')) || [];
    if (alerts.length) await this.s.setAlarm(Date.now() + TICK_MS);
  }

  // 1-minute candles {t ms, h, l, c} of a Binance USDT-M symbol. Binance first; if it refuses this data centre, the same
  // perpetual on Gate, then MEXC (prices within a few hundredths of a percent). 1000PEPE-style names are scaled back.
  async candles(sym) {
    try {
      const r = await fetch(`https://fapi.binance.com/fapi/v1/klines?symbol=${sym}&interval=1m&limit=20`);
      if (r.ok) { const rows = await r.json(); if (Array.isArray(rows) && rows.length) return rows.map(k => ({ t: k[0], h: +k[2], l: +k[3], c: +k[4] })); }
    } catch {}
    const m = /^(1000000|1000|1M)?([A-Z0-9]+?)USDT$/.exec(sym);
    if (!m) return null;
    const mult = m[1] === '1000' ? 1000 : m[1] ? 1e6 : 1, base = m[2], c = `${base}_USDT`;
    const sc = k => ({ t: k.t, h: k.h * mult, l: k.l * mult, c: k.c * mult });
    try {
      const r = await fetch(`https://api.gateio.ws/api/v4/futures/usdt/candlesticks?contract=${c}&interval=1m&limit=20`);
      if (r.ok) { const rows = await r.json(); if (Array.isArray(rows) && rows.length) return rows.map(k => sc({ t: k.t * 1000, h: +k.h, l: +k.l, c: +k.c })); }
    } catch {}
    try {
      const r = await fetch(`https://contract.mexc.com/api/v1/contract/kline/${c}?interval=Min1&start=${Math.floor(Date.now() / 1000) - 1200}`);
      if (r.ok) {
        const d = (await r.json()).data;
        if (d && d.time && d.time.length) return d.time.map((t, i) => sc({ t: t * 1000, h: +d.high[i], l: +d.low[i], c: +d.close[i] }));
      }
    } catch {}
    return null;
  }

  async check() {
    const alerts = (await this.s.get('alerts')) || [];
    if (!alerts.length) return;
    const syms = [...new Set(alerts.map(a => a.sym))].slice(0, 40);
    const data = {};
    await Promise.all(syms.map(async s => { data[s] = await this.candles(s); }));
    const fired = [], keep = [];
    for (const a of alerts) {
      const kl = data[a.sym];
      if (!kl) { keep.push(a); continue; }
      // only whole minutes after the alert was armed: the arming minute may hold moves from before it
      const start = Math.ceil(a.from / MIN) * MIN;
      let hit = null;
      for (const k of kl) {
        if (k.t < start) continue;
        const [lo, hi] = legRange(a, k.t + MIN / 2);
        if (a.side > 0 && k.l <= hi) { hit = { k, lv: a.line ? lo : (a.lo === a.hi ? a.lo : hi) }; break; }
        if (a.side < 0 && k.h >= lo) { hit = { k, lv: a.line ? lo : (a.lo === a.hi ? a.lo : lo) }; break; }
        if (!a.side) { if (k.l > hi) a.side = 1; else if (k.h < lo) a.side = -1; }   // armed inside a zone: wait to leave it
      }
      if (hit) fired.push({ a, hit }); else keep.push(a);
    }
    await this.s.put('lastCheck', Date.now());
    if (!fired.length) { await this.s.put('alerts', keep); return; }
    await this.s.put('alerts', keep);
    const ids = fired.map(f => f.a.id);
    const old = (await this.s.get('firedIds')) || [];
    await this.s.put('firedIds', old.concat(ids).slice(-KEEP_FIRED_IDS));
    const now = Date.now();
    await this.addEvents(fired.map(({ a, hit }) => ({
      id: a.id, sym: a.sym, t: now, at: hit.k.t,
      title: a.title || a.sym,
      body: (a.line ? `${a.lab} ${hit.lv.toFixed(a.prec)}` : a.lab) + ` · цена ${hit.k.c.toFixed(a.prec)}`,
    })));
    await this.pushAll();
  }

  // ---------- Web Push (VAPID, no payload) ----------
  async vapid() {
    let v = await this.s.get('vapid');
    if (!v) {
      const kp = await crypto.subtle.generateKey({ name: 'ECDSA', namedCurve: 'P-256' }, true, ['sign', 'verify']);
      v = { priv: await crypto.subtle.exportKey('jwk', kp.privateKey), pub: b64u(await crypto.subtle.exportKey('raw', kp.publicKey)) };
      await this.s.put('vapid', v);
    }
    return v;
  }
  async addSub(sub, dev) {
    if (!sub || typeof sub.endpoint !== 'string' || !/^https:\/\//.test(sub.endpoint)) return { error: 'bad subscription' };
    const subs = ((await this.s.get('subs')) || []).filter(x => x.endpoint !== sub.endpoint);
    subs.push({ endpoint: sub.endpoint, dev: String(dev || '').slice(0, 60), at: Date.now() });
    await this.s.put('subs', subs.slice(-10));
    return { ok: true, n: subs.length };
  }
  async dropSub(endpoint) {
    const subs = ((await this.s.get('subs')) || []).filter(x => x.endpoint !== endpoint);
    await this.s.put('subs', subs);
    return { ok: true };
  }
  async pushAll() {
    const subs = (await this.s.get('subs')) || [];
    if (!subs.length) return { sent: 0, subs: 0 };
    const v = await this.vapid();
    const key = await crypto.subtle.importKey('jwk', v.priv, { name: 'ECDSA', namedCurve: 'P-256' }, false, ['sign']);
    let sent = 0;
    const gone = [];
    for (const sub of subs) {
      try {
        const aud = new URL(sub.endpoint).origin;
        const head = b64uStr(JSON.stringify({ typ: 'JWT', alg: 'ES256' }));
        const claims = b64uStr(JSON.stringify({ aud, exp: Math.floor(Date.now() / 1000) + 12 * 3600, sub: 'mailto:alerts@smc-chart.invalid' }));
        const sig = await crypto.subtle.sign({ name: 'ECDSA', hash: 'SHA-256' }, key, new TextEncoder().encode(`${head}.${claims}`));
        const r = await fetch(sub.endpoint, {
          method: 'POST',
          headers: { TTL: '3600', Urgency: 'high', Authorization: `vapid t=${head}.${claims}.${b64u(sig)}, k=${v.pub}`, 'Content-Length': '0' },
        });
        if (r.status === 404 || r.status === 410) gone.push(sub.endpoint);
        else if (r.ok) sent++;
      } catch {}
    }
    if (gone.length) await this.s.put('subs', subs.filter(x => !gone.includes(x.endpoint)));
    return { sent, subs: subs.length - gone.length };
  }
}
