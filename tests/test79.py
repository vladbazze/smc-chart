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
    n=pg.evaluate("__s.bars.length"); t=pg.evaluate(f"__s.bars[{n}-30].time"); c=pg.evaluate(f"__s.bars[{n}-1].close")
    box=pg.locator('#chart').bounding_box(); X,Y=box['x'],box['y']
    if not pg.is_visible('#tools button[data-tool="h"]'): pg.click('#toolsToggle')
    pg.click('#tools button[data-tool="h"]'); pg.mouse.click(X+300,Y+200); pg.wait_for_timeout(300)
    print('long-term drawings', len(pg.evaluate("__s.drawings")), 'key', [k for k in pg.evaluate("Object.keys(localStorage)") if k.startswith('smc.draw')])
    pg.click('#sheetSeg button[data-sh="intra"]'); pg.wait_for_timeout(200)
    print('intraday tab drawings', len(pg.evaluate("__s.drawings")))
    pg.click('#tools button[data-tool="h"]'); pg.mouse.click(X+300,Y+260); pg.wait_for_timeout(300)
    pg.click('#tools button[data-tool="h"]'); pg.mouse.click(X+300,Y+300); pg.wait_for_timeout(300)
    print('intraday now', len(pg.evaluate("__s.drawings")), sorted(k for k in pg.evaluate("Object.keys(localStorage)") if k.startswith('smc.draw')))
    pg.click('#sheetSeg button[data-sh="main"]'); pg.wait_for_timeout(200)
    print('back to long-term', len(pg.evaluate("__s.drawings")))
    pg.screenshot(path='sheet_desk.png', clip={'x':0,'y':0,'width':1360,'height':130})
    pg.reload(); pg.wait_for_timeout(1500); print('after reload tab', pg.evaluate("document.querySelector('#sheetSeg [aria-pressed=true]').textContent"))
    b.close()
