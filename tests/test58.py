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
    pg=b.new_context(viewport={'width':390,'height':820},has_touch=True,is_mobile=True,device_scale_factor=2).new_page()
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
    if pg.locator('#toolsBar').is_hidden(): pg.tap('#toolsToggle'); pg.wait_for_timeout(300)
    box=pg.locator('#chart').bounding_box(); X,Y,W,H=box['x'],box['y'],box['width'],box['height']
    cdp=pg.context.new_cdp_session(pg)
    def touch_drag(x,y,dx,dy):
        cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y}]})
        for k in range(1,7): cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':x+dx*k/6,'y':y+dy*k/6}]})
        cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]}); pg.wait_for_timeout(300)
    def tap(x,y):
        cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y}]}); cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]}); pg.wait_for_timeout(500)
    paneH=H-pg.evaluate("__c.timeScale().height()")
    rsiTop=pg.evaluate("__s.bands.rsi.top")*paneH
    h0=pg.evaluate("__s.bands.rsi.h")
    touch_drag(X+60, Y+rsiTop+10, 0, 50)   # finger 10px off the edge
    print('rsi h', h0, '->', round(pg.evaluate("__s.bands.rsi.h"),3))
    pg.screenshot(path='grips.png')
    # vprof + long overlapping; position created later → picked
    pg.tap('#tools button[data-tool="vprof"]'); tap(X+60,Y+180); tap(X+250,Y+180)
    pg.tap('#tools button[data-tool="long"]'); tap(X+150,Y+230)
    tap(X+W*0.9,Y+40)   # deselect
    d=pg.evaluate("__s.drawings.find(d=>d.type==='long')")
    ye=pg.evaluate(f"__ser.priceToCoordinate({d['entry']})"); yt=pg.evaluate(f"__ser.priceToCoordinate({d['target']})"); x1=pg.evaluate(f"__c.timeScale().timeToCoordinate({d['t1']})")
    cx=X+x1+30; cy=Y+(ye+yt)/2
    tap(cx,cy); print('selected', pg.evaluate("__s.drawings.find(x=>x.id===__s.selected)?.type"))
    touch_drag(cx,cy,30,60)
    d2=pg.evaluate("__s.drawings.find(d=>d.type==='long')"); print('long moved', d['entry'], '->', d2['entry'])
    b.close()
