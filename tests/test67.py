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
    pg.goto('file://'+HERE+'/hook.html'); pg.evaluate("localStorage.clear(); localStorage.setItem('smc.symbol', JSON.stringify('BTCUSDT'))"); pg.reload(); pg.wait_for_timeout(1500)
    pg.click('#tf button[data-tf="1h"]'); pg.wait_for_timeout(800)
    n=pg.evaluate("__s.bars.length"); pg.evaluate(f"__c.timeScale().setVisibleLogicalRange({{from:{n-40},to:{n+10}}})"); pg.wait_for_timeout(300)
    bars=pg.evaluate("__s.bars.slice(-30)")
    # a short whose left edge is 2 candles after the candle that crossed the entry
    k=10; e=bars[k]['close']; t1=bars[k+3]['time']
    pg.evaluate(f"__s.drawings=[{{id:'p1',type:'short',t1:{t1},t2:{bars[-1]['time']},entry:{e},stop:{e*1.01},target:{e*0.98}}}]; __s.selected='p1'")
    pg.wait_for_timeout(300)
    box=pg.locator('#chart').bounding_box(); X,Y=box['x'],box['y']
    hx=pg.evaluate(f"__c.timeScale().logicalToCoordinate(__s.bars.length-30+{k+3})"); hy=pg.evaluate(f"__ser.priceToCoordinate({e})")
    tx=pg.evaluate(f"__c.timeScale().logicalToCoordinate(__s.bars.length-30+{k})")
    pg.screenshot(path='pe_before.png', clip={'x':X+hx-200,'y':Y+hy-150,'width':500,'height':300})
    pg.mouse.move(X+hx,Y+hy); pg.mouse.down(); pg.mouse.move(X+(hx+tx)/2,Y+hy,steps=4); pg.mouse.move(X+tx,Y+hy,steps=4); pg.mouse.up(); pg.wait_for_timeout(300)
    d=pg.evaluate("__s.drawings[0]")
    print('t1 moved to candle k:', d['t1']==bars[k]['time'], 'entry kept ~', abs(d['entry']-e)<e*0.001, 't2 same', d['t2']==bars[-1]['time'])
    pg.screenshot(path='pe_after.png', clip={'x':X+tx-150,'y':Y+hy-150,'width':500,'height':300})
    b.close()
