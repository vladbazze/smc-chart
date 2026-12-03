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
    pg.goto('file://'+HERE+'/hook.html'); pg.evaluate("localStorage.clear(); localStorage.setItem('smc.symbol', JSON.stringify('BTCUSDT')); localStorage.setItem('smc.ui', JSON.stringify({tools:true}))"); pg.reload(); pg.wait_for_timeout(1500)
    if pg.locator('#toolsBar').is_hidden(): pg.tap('#toolsToggle'); pg.wait_for_timeout(300)
    box=pg.locator('#chart').bounding_box(); X,Y,W,H=box['x'],box['y'],box['width'],box['height']
    cdp=pg.context.new_cdp_session(pg)
    r0=pg.evaluate("JSON.stringify(__c.timeScale().getVisibleLogicalRange())")
    pg.tap('#tools button[data-tool="trend"]'); pg.wait_for_timeout(200)
    def press(x,y,dx=0,dy=0, shot=None):
        cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y}]})
        for k in range(1,5): cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':x+dx*k/4,'y':y+dy*k/4}]})
        if shot: pg.wait_for_timeout(150); pg.screenshot(path=shot)
        cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]}); pg.wait_for_timeout(250)
    press(X+80,Y+250,10,10)
    press(X+220,Y+200,10,-10, shot='aim.png')
    d=pg.evaluate("__s.drawings[0]")
    y1=pg.evaluate(f"__ser.priceToCoordinate({d['p1']['p']})"); y2=pg.evaluate(f"__ser.priceToCoordinate({d['p2']['p']})")
    print('trend placed y', round(y1), round(y2), 'expected ~', 250+10-80, 200-10-80, 'panned', r0!=pg.evaluate("JSON.stringify(__c.timeScale().getVisibleLogicalRange())"))
    b.close()
