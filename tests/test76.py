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
    box=pg.locator('#chart').bounding_box(); X,Y=box['x'],box['y']
    n=pg.evaluate("__s.bars.length"); t1=pg.evaluate(f"__s.bars[{n}-40].time"); t2=pg.evaluate(f"__s.bars[{n}-15].time"); c=pg.evaluate(f"__s.bars[{n}-20].close")
    pg.evaluate(f"__s.drawings=[{{id:'r',type:'trend',p1:{{t:{t1},p:{c}*1.01}},p2:{{t:{t2},p:{c}*0.99}}}}]"); pg.wait_for_timeout(300)
    xa=pg.evaluate(f"__c.timeScale().timeToCoordinate({t1})"); xb=pg.evaluate(f"__c.timeScale().timeToCoordinate({t2})"); ya=pg.evaluate(f"__ser.priceToCoordinate({c}*1.01)"); yb=pg.evaluate(f"__ser.priceToCoordinate({c}*0.99)")
    mx,my=X+(xa+xb)/2,Y+(ya+yb)/2
    pg.mouse.click(mx,my); pg.wait_for_timeout(600)
    print('single tap: selected', pg.evaluate("__s.selected"), 'bar hidden', pg.evaluate("document.getElementById('stylebar').hidden"))
    pg.mouse.click(mx,my); pg.wait_for_timeout(120); pg.mouse.click(mx,my); pg.wait_for_timeout(500)
    print('double tap: bar hidden', pg.evaluate("document.getElementById('stylebar').hidden"))
    pg.mouse.click(X+30,Y+30); pg.wait_for_timeout(500)
    print('tap elsewhere: selected', pg.evaluate("__s.selected"), 'bar hidden', pg.evaluate("document.getElementById('stylebar').hidden"))
    b.close()
