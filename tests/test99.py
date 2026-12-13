import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE)
# 99: «Стены» — big limit orders from several exchanges' books (mocked), lines on the chart, the ladder in settings,
# a missing exchange shown as an error, a pulled wall marked «снята».
import json, time, random
from urllib.parse import urlparse, parse_qs
from playwright.sync_api import sync_playwright
from mkdata import consistent
DATA = consistent()
lib = open('node_modules/lightweight-charts/dist/lightweight-charts.standalone.production.js').read()
PX = [0.0]
PULL = [False]
calls = []

def ladder(px, n, tick, qty, big, side, rnd):
    rows = []
    for i in range(1, n + 1):
        p = round(px - i * tick, 2) if side == 'bid' else round(px + i * tick, 2)
        rows.append([p, qty * rnd.uniform(0.3, 1.7)])
    for bp, bq in big:
        if (side == 'bid') == (bp < px):
            best = min(rows, key=lambda r: abs(r[0] - bp)); best[1] += bq
    return [[str(p), str(round(q, 6))] for p, q in rows]

def book(name):
    px = PX[0]; rnd = random.Random(name)
    if name == 'binf':
        big = [(px - 40, 30)]
        return {'bids': ladder(px, 500, 0.1, 0.2, big, 'bid', rnd), 'asks': ladder(px, 500, 0.1, 0.2, big, 'ask', rnd)}
    if name == 'bins':
        big = [(px * 0.975, 60), (px * 1.02, 40)]
        return {'bids': ladder(px, 5000, 1, 0.05, big, 'bid', rnd), 'asks': ladder(px, 5000, 1, 0.05, big, 'ask', rnd)}
    if name == 'bybit':
        big = [] if PULL[0] else [(px + 30, 100)]
        return {'retCode': 0, 'result': {'b': ladder(px, 500, 0.1, 0.3, big, 'bid', rnd), 'a': ladder(px, 500, 0.1, 0.3, big, 'ask', rnd)}}
    if name == 'okx':
        big = [] if PULL[0] else [(px * 0.985, 80000)]
        b = ladder(px, 3000, 0.5, 300, big, 'bid', rnd); a = ladder(px, 3000, 0.5, 300, big, 'ask', rnd)
        return {'code': '0', 'data': [{'bids': [r + ['0', '3'] for r in b], 'asks': [r + ['0', '3'] for r in a]}]}

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=os.environ.get('CHROME') or None, args=['--no-sandbox'])
    def route(r):
        u = r.request.url
        if u.startswith('file'): return r.continue_()
        if 'unpkg' in u: return r.fulfill(body=lib, content_type='application/javascript')
        H = {'access-control-allow-origin': '*'}
        J = lambda o: r.fulfill(body=json.dumps(o), content_type='application/json', headers=H)
        q = parse_qs(urlparse(u).query)
        if 'fapi/v1/depth' in u: calls.append('binf'); return J(book('binf'))
        if 'api/v3/depth' in u: calls.append('bins'); return J(book('bins'))
        if 'bybit.com' in u: calls.append('bybit'); return J(book('bybit'))
        if 'okx.com' in u and 'instruments' in u: return J({'code': '0', 'data': [{'instId': 'BTC-USDT-SWAP', 'ctVal': '0.01'}]})
        if 'okx.com' in u: calls.append('okx'); return J(book('okx'))
        if 'coinbase' in u: calls.append('cb'); return r.fulfill(status=404, body='{"message":"NotFound"}', headers=H)
        if 'hyperliquid' in u:
            calls.append('hl'); px = PX[0]; base = round(px, -2)
            lv = lambda s: [{'px': str(base - s * 100 * (i + 1)), 'sz': str(2461.0 if (s > 0 and i == 18) else 20 + i), 'n': 3} for i in range(20)]
            return J({'coin': 'BTC', 'levels': [lv(1), lv(-1)]})
        if 'klines' in u:
            iv = q['interval'][0]
            if iv not in DATA: return J([])
            return J(DATA[iv][-int(q['limit'][0]):])
        if 'ticker/24hr' in u and 'symbol' not in q:
            return J([{'symbol': c + 'USDT', 'lastPrice': '100', 'priceChangePercent': '1.5', 'quoteVolume': '1'} for c in ['BTC', 'ETH', 'SOL']])
        return r.fulfill(body='{"openPrice":"60000","serverTime":%d}' % int(time.time() * 1000), content_type='application/json', headers=H)

    for name, (w, h, mob) in {'desk': (1360, 860, False), 'phone': (390, 820, True)}.items():
        calls.clear(); PULL[0] = False
        ctx = b.new_context(viewport={'width': w, 'height': h}, is_mobile=mob, has_touch=mob, device_scale_factor=2 if mob else 1)
        ctx.route('**/*', route); pg = ctx.new_page(); pg.on('pageerror', lambda e: print('PAGEERR', e))
        pg.goto('file://' + HERE + '/hook.html'); pg.evaluate("localStorage.clear(); localStorage.setItem('smc.tf', JSON.stringify('1h')); localStorage.setItem('smc.walls', JSON.stringify({min: 50000, hold: 0}))"); pg.reload(); pg.wait_for_timeout(1500)   # the mock books are small: no $ floor, no hold
        PX[0] = pg.evaluate("__s.bars[__s.bars.length-1].close")
        print(name, 'price', round(PX[0], 1), 'walls off by default', pg.evaluate("__walls.list.length"), 'no calls', len(calls) == 0)
        tap = (lambda s: pg.locator(s).first.tap()) if mob else (lambda s: pg.locator(s).first.click())
        tap('#setToggle'); pg.wait_for_timeout(200)
        pg.fill('#indFind', 'стакан'); pg.wait_for_timeout(100)
        print(' search стакан ->', pg.evaluate("[...document.querySelectorAll('.ind-item')].map(b=>b.dataset.ind)"))
        tap('.ind-item[data-ind="walls"]'); pg.wait_for_timeout(200)
        pg.keyboard.press('Escape'); pg.wait_for_timeout(3500)
        print(' legend', pg.evaluate("document.getElementById('indLeg').innerText.replace(/\\s+/g,' ')"))
        pg.evaluate("__ind('walls')"); pg.wait_for_timeout(300)
        L = pg.evaluate("__walls.list.map(w => ({side: w.side, p: Math.round(w.p), usd: Math.round(w.usd/1e3), by: Object.keys(w.by).join(',')}))")
        print(' sources asked', sorted(set(calls)))
        print(' walls', L)
        print(' status', pg.text_content('#wallStatus'), '|', pg.evaluate("[...document.querySelectorAll('#wallSrc label')].map(l => l.innerText.trim())"))
        px = PX[0]
        want = {'binf bid -40': ('bid', px - 40), 'bybit ask +30': ('ask', px + 30), 'okx bid -1.5%': ('bid', px * 0.985), 'spot bid -2.5%': ('bid', px * 0.975), 'spot ask +2%': ('ask', px * 1.02)}
        for k, (sd, p) in want.items():
            print('  found', k, any(x['side'] == sd and abs(x['p'] - p) < px * 0.0012 for x in L))
        print(' hyperliquid far wall beyond range (−3.8% within 3%?)', any(abs(x['p'] - (round(px, -2) - 1900)) < 60 for x in L))
        print(' ladder rows', pg.evaluate("document.querySelectorAll('#wallList span').length"), pg.text_content('#wallList')[:160])
        pg.screenshot(path=f'walls_{name}_settings.png')
        pg.click('#setClose'); pg.wait_for_timeout(300)
        pg.screenshot(path=f'walls_{name}.png')
        # pull the Bybit wall after it has stood a while → «снята»
        pg.evaluate("for (const t of __walls.track.values()) t.first -= 15*60e3; for (const w of __walls.list) w.first -= 15*60e3")
        PULL[0] = True
        pg.evaluate("__walls.next = {}"); pg.wait_for_timeout(3500)
        print(' gone', pg.evaluate("__walls.gone.map(g => [g.side, Math.round(g.p), g.filled])"), 'still listed bybit', pg.evaluate("__walls.list.some(w => w.by.bybit && w.side==='ask' && Math.abs(w.p - %f) < 5)" % (px + 30)))
        pg.evaluate("document.documentElement.dataset.theme='grey'"); pg.wait_for_timeout(300)
        pg.screenshot(path=f'walls_{name}_grey.png')
        # settings survive a reload; another coin starts clean
        pg.reload(); pg.wait_for_timeout(1800)
        # a $ floor and a hold time: small or brand-new walls stay hidden
        pg.evaluate("(()=>{ const s=document.getElementById('wallMin'); s.value='50000000'; s.dispatchEvent(new Event('change')); })()"); pg.wait_for_timeout(200)
        print(' floor $50M:', pg.evaluate("__walls.list.map(w=>Math.round(w.usd/1e6)+'M')"), '·', pg.text_content('#wallStatus')[:60])
        pg.evaluate("(()=>{ const s=document.getElementById('wallMin'); s.value='250000'; s.dispatchEvent(new Event('change')); const h=document.getElementById('wallHold'); h.value='5'; h.dispatchEvent(new Event('change')); })()"); pg.wait_for_timeout(200)
        print(' hold 5 min: shown', len(pg.evaluate("__walls.list")))
        print(' after reload on', pg.evaluate("JSON.parse(localStorage.getItem('smc.walls')).on"), 'symbol', pg.evaluate("__walls.sym"))
        ctx.close()
    b.close()
