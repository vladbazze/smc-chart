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
    for name,(w,h,mob) in {'desk':(1360,860,False),'phone':(390,820,True),'land':(860,390,True)}.items():
        c=b.new_context(viewport={'width':w,'height':h},is_mobile=mob,has_touch=mob,device_scale_factor=2 if mob else 1)
        c.route('**/*',route); pg=c.new_page(); pg.on('pageerror',lambda e:print('PAGEERR',e))
        pg.goto('file://'+HERE+'/hook.html'); pg.evaluate("localStorage.clear(); localStorage.setItem('smc.theme', JSON.stringify('grey'))"); pg.reload(); pg.wait_for_timeout(1800)
        pg.evaluate("const b=__s.bars[__s.bars.length-1]; b.close=b.close-50; __s.open24=b.close*1.001"); pg.wait_for_timeout(100)
        pg.screenshot(path=f'q_{name}.png', clip={'x':0,'y':0,'width':w,'height':min(h,200)})
        print(name, pg.evaluate("document.getElementById('px').className+' | '+document.querySelector('.quote').innerText.replace(/\\n/g,' / ')"))
        c.close()
    b.close()
