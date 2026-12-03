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
    c=pg.evaluate("__s.bars[__s.bars.length-1].close"); t=pg.evaluate("__s.bars[__s.bars.length-30].time")
    # levels right at, just above and just below the current price, and a position around it
    pg.evaluate(f"__s.drawings=[{{id:'a',type:'h',p1:{{t:{t},p:{c}+5}}}},{{id:'b',type:'h',p1:{{t:{t},p:{c}+25}}}},{{id:'c',type:'h',p1:{{t:{t},p:{c}-20}}}},{{id:'p',type:'short',t1:{t},t2:{t}+86400,entry:{c}-10,stop:{c}+60,target:{c}-400}}]; __s.selected='p'")
    pg.wait_for_timeout(500)
    box=pg.locator('#chart').bounding_box(); y=pg.evaluate(f"__ser.priceToCoordinate({c})")
    pg.screenshot(path='tags_stack.png', clip={'x':box['x']+box['width']-160,'y':box['y']+y-120,'width':160,'height':240})
    b.close()
