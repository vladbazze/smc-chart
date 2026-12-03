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
    pg.goto('file://'+HERE+'/hook.html'); pg.evaluate("localStorage.clear(); localStorage.setItem('smc.symbol', JSON.stringify('BTCUSDT')); localStorage.setItem('smc.theme', JSON.stringify('grey'))"); pg.reload(); pg.wait_for_timeout(1500)
    pg.click('#tf button[data-tf="1h"]'); pg.wait_for_timeout(800)
    n=pg.evaluate("__s.bars.length"); bar=pg.evaluate(f"__s.bars[{n-6}]")   # 1h candle inside a 4h one (not its start, maybe)
    box=pg.locator('#chart').bounding_box(); X,Y=box['x'],box['y']
    x=pg.evaluate(f"__c.timeScale().timeToCoordinate({bar['time']})"); y=pg.evaluate(f"__ser.priceToCoordinate({bar['close']})")
    pg.click('#tools button[data-tool="long"]'); pg.mouse.click(X+x,Y+y); pg.wait_for_timeout(300)
    pg.click('#tf button[data-tf="4h"]'); pg.wait_for_timeout(900)
    n4=pg.evaluate("__s.bars.length"); pg.evaluate(f"__c.timeScale().setVisibleLogicalRange({{from:{n4-14},to:{n4+8}}})"); pg.wait_for_timeout(300)
    d=pg.evaluate("__s.drawings[0]")
    l=pg.evaluate(f"(()=>{{const t={d['t1']}; const T=__s.bars.map(b=>b.time); let i=T.findLastIndex(x=>x<=t); return [i, __c.timeScale().logicalToCoordinate(i)]}})()")
    print('t1 inside 4h candle', l)
    pg.evaluate("__s.selected=__s.drawings[0].id"); pg.wait_for_timeout(300)
    pg.screenshot(path='postags.png', clip={'x':500,'y':130,'width':860,'height':500})
    b.close()
