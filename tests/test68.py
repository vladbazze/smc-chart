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
    hi=max(b['high'] for b in bars[5:]); e=round(hi*1.003,1)   # entry above every candle in the span: never touched
    pg.evaluate(f"__s.drawings=[{{id:'p1',type:'short',t1:{bars[5]['time']},t2:{bars[-1]['time']},entry:{e},stop:{e*1.02},target:{e*0.9}}}]; __s.selected='p1'")
    pg.wait_for_timeout(400)
    box=pg.locator('#chart').bounding_box(); X,Y=box['x'],box['y']
    x=pg.evaluate(f"__c.timeScale().logicalToCoordinate(__s.bars.length-25)"); y=pg.evaluate(f"__ser.priceToCoordinate({e})")
    pg.screenshot(path='pe_untouched.png', clip={'x':X+x-60,'y':Y+y-150,'width':560,'height':330})
    # entry touched only by a later candle (index 15): fill should still start at the left edge (index 5)
    k=next(j for j in range(8,len(bars)) if bars[j]['high']>max(b['high'] for b in bars[5:j]))
    hi5=max(b['high'] for b in bars[5:k]); e2=round((hi5+bars[k]['high'])/2,1)
    print('touch candle', k, 'earlier below entry:', hi5 < e2 <= bars[k]['high'])
    pg.evaluate(f"__s.drawings[0].entry={e2}; __s.drawings[0].stop={e2*1.02}; __s.drawings[0].target={e2*0.9}")
    pg.wait_for_timeout(400)
    y=pg.evaluate(f"__ser.priceToCoordinate({e2})")
    pg.screenshot(path='pe_touched.png', clip={'x':X+x-60,'y':Y+y-150,'width':560,'height':330})
    b.close()
