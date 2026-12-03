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
    pg.evaluate("__c.subscribeCrosshairMove(p => { window.__cp = p.point ? 1 : 0; })")
    box=pg.locator('#chart').bounding_box(); X,Y=box['x'],box['y']
    cdp=pg.context.new_cdp_session(pg)
    # long-press and slide (library tracking mode), then lift
    cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':X+150,'y':Y+200}]})
    pg.wait_for_timeout(700)
    for k in range(5): cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':X+150+k*10,'y':Y+200}]})
    print('during', pg.evaluate("window.__cp"))
    cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]}); pg.wait_for_timeout(400)
    print('after lift legend', pg.inner_text('#legend')[:40]); pg.screenshot(path='cross_after.png')
    # aim mode
    pg.tap('#toolsToggle') if pg.locator('#toolsBar').is_hidden() else None
    pg.tap('#tools button[data-tool="h"]')
    box=pg.locator('#chart').bounding_box(); X,Y=box['x'],box['y']
    cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':X+150,'y':Y+250}]})
    cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':X+160,'y':Y+260}]})
    print('aim during', pg.evaluate("window.__cp"))
    cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]}); pg.wait_for_timeout(400)
    pg.screenshot(path='aim_after.png'); print('aim after', 'drawings', pg.evaluate("__s.drawings.length"))
    b.close()
