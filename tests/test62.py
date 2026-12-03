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
    for name,vp in [('land',{'width':844,'height':390}),('port',{'width':390,'height':844})]:
        pg=b.new_context(viewport=vp,has_touch=True,is_mobile=True,device_scale_factor=2).new_page()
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
        pg.goto('file://'+HERE+'/hook.html'); pg.evaluate("localStorage.clear(); localStorage.setItem('smc.symbol', JSON.stringify('BTCUSDT')); localStorage.setItem('smc.theme', JSON.stringify('grey'))"); pg.reload(); pg.wait_for_timeout(1500)
        if pg.locator('#toolsBar').is_hidden(): pg.tap('#toolsToggle'); pg.wait_for_timeout(300)
        box=pg.locator('#chart').bounding_box()
        print(name, 'chart box', {k:round(v) for k,v in box.items()}, 'fs btn visible', pg.locator('#fsBtn').is_visible())
        pg.screenshot(path=f'mob_{name}.png')
        pg.close()
    b.close()
