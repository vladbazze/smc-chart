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
    pg.goto('file://'+HERE+'/hook.html'); pg.evaluate("localStorage.clear()"); pg.reload(); pg.wait_for_timeout(1500)
    pg.click('#tf button[data-tf="1h"]'); pg.wait_for_timeout(800)
    print(pg.evaluate("__s.fvgs.filter(z=>z.end==null).slice(-3).map(z=>[Math.round(z.vol),z.volX&&z.volX.toFixed(2)])"))
    pg.screenshot(path='fvg1.png', clip={'x':0,'y':130,'width':1000,'height':330})
    pg.evaluate("__ind('fvg')"); pg.fill('#fvgAlpha','30'); pg.dispatch_event('#fvgAlpha','input'); pg.click('#setClose'); pg.wait_for_timeout(300)
    pg.screenshot(path='fvg2.png', clip={'x':0,'y':130,'width':1000,'height':330})
    pg.click('#themeBtn'); pg.click('#themeSeg button[data-theme="grey"]'); pg.click('#themeClose'); pg.wait_for_timeout(300)
    pg.screenshot(path='fvg3.png', clip={'x':0,'y':130,'width':1000,'height':330})
    b.close()
