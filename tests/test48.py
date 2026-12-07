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
    pg=b.new_page(viewport={'width':1360,'height':900})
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
    pg.goto('file://'+HERE+'/hook.html'); pg.evaluate("localStorage.clear(); localStorage.setItem('smc.vz', JSON.stringify({base:30,atr:20,inner:1.5,outer:2.5}))"); pg.reload(); pg.wait_for_timeout(1500)
    vals=lambda: [pg.inner_text('#vzoTfName')]+[pg.input_value(i) for i in ['#vzoRsi','#vzoSt','#vzoK','#vzoD','#vzOb','#vzOs']]
    for tf in ['1h','4h','1d','1h']:
        pg.click(f'#tf button[data-tf="{tf}"]'); pg.wait_for_timeout(600); print(tf, vals())
    pg.click('#tf button[data-tf="4h"]'); pg.wait_for_timeout(600)
    pg.evaluate("__ind('vzo')"); pg.fill('#vzoRsi','9'); pg.wait_for_timeout(200)
    pg.click('#tf button[data-tf="1h"]'); pg.wait_for_timeout(600); print('1h after 4h edit', vals())
    pg.click('#tf button[data-tf="4h"]'); pg.wait_for_timeout(600); print('4h', vals())
    pg.click('#vzoReset'); print('4h reset', vals())
    pg.evaluate("document.querySelector('#settings').scrollTop=9999"); pg.screenshot(path='vzo_set.png', clip={'x':450,'y':130,'width':580,'height':720})
    b.close()
