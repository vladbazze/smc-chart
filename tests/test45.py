import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE)
import json, time, sys
from urllib.parse import urlparse, parse_qs
from playwright.sync_api import sync_playwright
sys.path.insert(0,'.')
from mkdata import consistent
DATA=consistent()
lib=open('node_modules/lightweight-charts/dist/lightweight-charts.standalone.production.js').read()
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.environ.get('CHROME') or None,args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':1360,'height':860})
    pg.on('pageerror',lambda e:print('PAGEERR',e))
    def route(r):
        u=r.request.url
        if u.startswith('file'): return r.continue_()
        if 'unpkg' in u: return r.fulfill(body=lib,content_type='application/javascript')
        q=parse_qs(urlparse(u).query)
        if 'klines' in u:
            iv=q['interval'][0]
            if iv not in DATA: return r.fulfill(body='[]',content_type='application/json',headers={'access-control-allow-origin':'*'})
            return r.fulfill(body=json.dumps(DATA[iv][-int(q['limit'][0]):]),content_type='application/json',headers={'access-control-allow-origin':'*'})
        return r.fulfill(body='{"openPrice":"60000","serverTime":%d}'%int(time.time()*1000),content_type='application/json',headers={'access-control-allow-origin':'*'})
    pg.route('**/*',route)
    pg.goto('file://'+HERE+'/hook.html'); pg.evaluate("localStorage.clear(); localStorage.setItem('smc.theme', JSON.stringify('grey'))"); pg.reload(); pg.wait_for_timeout(1500)
    pg.click('#frToggle'); pg.wait_for_timeout(200)
    v0=pg.input_value('#frH'); pg.click('#frH + .num-spin button:first-child'); pg.click('#frH + .num-spin button:first-child'); print('frH', v0, '->', pg.input_value('#frH'))
    pg.evaluate("__ind('rsi')"); pg.wait_for_timeout(200)
    r0=pg.input_value('#rsiLen'); pg.click('#rsiLen + .num-spin button:last-child'); print('rsiLen', r0, '->', pg.input_value('#rsiLen'), 'stored', pg.evaluate("JSON.parse(localStorage.getItem('smc.rsi')||'{}').len"))
    pg.click('#setClose'); pg.screenshot(path='spin.png', clip={'x':1020,'y':140,'width':340,'height':120})
    b.close()
