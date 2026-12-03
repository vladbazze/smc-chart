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
    for mob in [False]:
        if mob: pg=b.new_context(viewport={'width':390,'height':820},has_touch=True,is_mobile=True,device_scale_factor=2).new_page()
        else: pg=b.new_page(viewport={'width':1360,'height':860})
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
        box=pg.locator('#chart').bounding_box(); X,Y,W,H=box['x'],box['y'],box['width'],box['height']
        cdp=pg.context.new_cdp_session(pg) if mob else None
        def tap(x,y):
            if mob:
                cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y}]}); cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
            else: pg.mouse.click(x,y)
        def dragp(x,y,dx,dy):
            if mob:
                cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y}]})
                for k in range(1,7): cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':x+dx*k/6,'y':y+dy*k/6}]})
                cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
            else:
                pg.mouse.move(x,y); pg.mouse.down(); pg.mouse.move(x+dx,y+dy,steps=6); pg.mouse.up()
        if mob: pg.tap('#toolsToggle'); pg.wait_for_timeout(300); box=pg.locator('#chart').bounding_box(); X,Y,W,H=box['x'],box['y'],box['width'],box['height']
        pg.click('#tools button[data-tool="long"]'); tap(X+W*0.5,Y+H*0.3); pg.wait_for_timeout(500)
        print('mob' if mob else 'desk', 'calc hidden after create', pg.locator('#calc').is_hidden(), '| hint', pg.inner_text('#hint'))
        d=pg.evaluate("__s.drawings[0]")
        ye=pg.evaluate(f"__ser.priceToCoordinate({d['entry']})"); yt=pg.evaluate(f"__ser.priceToCoordinate({d['target']})")
        x1=pg.evaluate(f"__c.timeScale().timeToCoordinate({d['t1']})")
        cx=X+x1+25; cy=Y+(ye+yt)/2
        dragp(cx,cy,40,30); pg.wait_for_timeout(500)
        d2=pg.evaluate("__s.drawings[0]"); print(' moved', d['entry'],'->',d2['entry'], 'calc hidden', pg.locator('#calc').is_hidden())
        ye=pg.evaluate(f"__ser.priceToCoordinate({d2['entry']})"); yt=pg.evaluate(f"__ser.priceToCoordinate({d2['target']})"); x1=pg.evaluate(f"__c.timeScale().timeToCoordinate({d2['t1']})")
        cx=X+x1+25; cy=Y+(ye+yt)/2
        tap(cx,cy); pg.wait_for_timeout(120); tap(cx,cy); pg.wait_for_timeout(400)
        print(' after double tap calc shown', not pg.locator('#calc').is_hidden())
        pg.click('#cMode button[data-m="usd"]'); pg.fill('#cRisk','2000'); pg.wait_for_timeout(200)
        print(' label', pg.inner_text('#cRiskL'), '|', pg.inner_text('#calcOut').replace('\n',' / ')[:200])
        pg.click('#cMode button[data-m="riskusd"]'); pg.fill('#cRisk','25'); pg.wait_for_timeout(200)
        print(' label', pg.inner_text('#cRiskL'), '|', pg.inner_text('#calcOut').replace('\n',' / ')[:200])
        pg.screenshot(path='calc_mode.png')
        pg.click('#calcClose'); pg.wait_for_timeout(200); print(' closed', pg.locator('#calc').is_hidden(), 'still selected', pg.evaluate('__s.selected')==d['id'])
        pg.close()
    b.close()
