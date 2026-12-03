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
    box=pg.locator('#chart').bounding_box(); X,Y=box['x'],box['y']
    n=pg.evaluate("__s.bars.length"); t1=pg.evaluate(f"__s.bars[{n}-40].time"); t2=pg.evaluate(f"__s.bars[{n}-15].time"); c=pg.evaluate(f"__s.bars[{n}-20].close")
    pg.evaluate(f"__s.drawings=[{{id:'r',type:'rect',p1:{{t:{t1},p:{c}*1.01}},p2:{{t:{t2},p:{c}*0.99}}}}]; __s.selected='r'"); pg.wait_for_timeout(300)
    x2=pg.evaluate(f"__c.timeScale().timeToCoordinate({t2})"); ym=pg.evaluate(f"(__ser.priceToCoordinate({c}*1.01)+__ser.priceToCoordinate({c}*0.99))/2")
    pg.screenshot(path='rect_handles.png', clip={'x':X+x2-300,'y':Y+ym-120,'width':420,'height':240})
    pg.mouse.move(X+x2,Y+ym); pg.mouse.down(); pg.mouse.move(X+x2+60,Y+ym+40,steps=6); pg.mouse.up(); pg.wait_for_timeout(200)
    d=pg.evaluate("__s.drawings[0]"); print('right side moved', d['p2']['t']>t2, 'prices kept', abs(d['p1']['p']-c*1.01)<1e-6, abs(d['p2']['p']-c*0.99)<1e-6)
    pg.wait_for_timeout(500)
    # brush: a shaky circle
    import math, random
    if not pg.is_visible('#tools button[data-tool="brush"]'): pg.click('#toolsToggle')
    pg.click('#tools button[data-tool="brush"]')
    cx,cy,R=X+300,Y+260,60
    pg.mouse.move(cx+R,cy); pg.mouse.down()
    for i in range(1,91):
        a=i/90*2*math.pi; r=R+random.uniform(-4,4)
        pg.mouse.move(cx+r*math.cos(a)+random.uniform(-2,2), cy+r*math.sin(a)+random.uniform(-2,2))
    pg.mouse.move(cx+R+5,cy+4); pg.mouse.up(); pg.wait_for_timeout(300)
    b2=pg.evaluate("__s.drawings.filter(d=>d.type==='brush').map(d=>[d.pts.length, d.pts[0][0]===d.pts[d.pts.length-1][0] && d.pts[0][1]===d.pts[d.pts.length-1][1]])"); print('brush', b2)
    pg.screenshot(path='brush_circle.png', clip={'x':cx-100,'y':cy-100,'width':200,'height':200})
    b.close()
