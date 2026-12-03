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
    pg.on('pageerror',lambda e:print('PAGEERR',e)); pg.on('console', lambda m: print(m.text) if 'SIMMOVE' in m.text else None)
    def route(r):
        u=r.request.url
        if u.startswith('file'): return r.continue_()
        if 'unpkg' in u: return r.fulfill(body=lib,content_type='application/javascript')
        q=parse_qs(urlparse(u).query)
        if 'klines' in u:
            iv=q['interval'][0]
            if iv not in DATA: return r.fulfill(body='[]',content_type='application/json',headers={'access-control-allow-origin':'*'})
            d=DATA[iv]
            if 'endTime' in q: d=[k for k in d if k[0]<=int(q['endTime'][0])]
            return r.fulfill(body=json.dumps(d[-int(q['limit'][0]):]),content_type='application/json',headers={'access-control-allow-origin':'*'})
        return r.fulfill(body='{"openPrice":"60000","serverTime":%d}'%int(time.time()*1000),content_type='application/json',headers={'access-control-allow-origin':'*'})
    pg.route('**/*',route)
    pg.goto('file://'+HERE+'/hook.html'); pg.evaluate("localStorage.clear()"); pg.reload(); pg.wait_for_timeout(1500)
    pg.tap('#simToggle'); pg.wait_for_timeout(200)
    pg.tap('#simMode button[data-m="replay"]'); pg.tap('#rpRand'); pg.wait_for_timeout(700)
    pg.tap('#simSide button[data-s="-1"]'); pg.wait_for_timeout(200)
    pg.tap('#simPlace'); pg.wait_for_timeout(200)
    t=json.loads(pg.evaluate("localStorage.getItem('smc.replay')"))['trades'][0]
    box=pg.locator('#chart').bounding_box(); X,Y=box['x'],box['y']
    r0=pg.evaluate("JSON.stringify(__c.timeScale().getVisibleLogicalRange())")
    yt=pg.evaluate(f"__ser.priceToCoordinate({t['take']})")
    cdp=pg.context.new_cdp_session(pg)
    x=X+150; y=Y+yt
    cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y}]})
    print('before', pg.evaluate(f"[__ser.coordinateToPrice({yt}), JSON.stringify(__ser.priceScale().options().scaleMargins)]"))
    for k in range(1,8):
        cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':x+k*3,'y':y-k*4}]})
        print(k, pg.evaluate(f"[__ser.coordinateToPrice({yt}), JSON.parse(localStorage.getItem('smc.replay')).trades.length]"))
    cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
    pg.wait_for_timeout(300)
    R=json.loads(pg.evaluate("localStorage.getItem('smc.replay')")); print('trade', t, 'hist', R['hist'][:1])
    t2=R['trades'][0] if R['trades'] else R['hist'][0]
    print('touch drag take', t['take'], '->', t2['take'], 'panned', r0!=pg.evaluate("JSON.stringify(__c.timeScale().getVisibleLogicalRange())"))
    pg.screenshot(path='sim_m.png')
    pg.evaluate("document.querySelector('.sim-body').scrollTop=0")
    b.close()
