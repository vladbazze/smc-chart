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
    n=pg.evaluate("__s.bars.length"); t=lambda k: pg.evaluate(f"__s.bars[{n}-{k}].time"); c=pg.evaluate(f"__s.bars[{n}-20].close")
    pg.evaluate(f"localStorage.setItem('smc.draw.BTCUSDT', JSON.stringify([{{id:'r',type:'rect',p1:{{t:{t(40)},p:{c}*1.03}},p2:{{t:{t(20)},p:{c}*0.99}}}},{{id:'o',type:'circle',p1:{{t:{t(60)},p:{c}*0.97}},p2:{{t:{t(55)},p:{c}*0.97}}}}]))"); pg.reload(); pg.wait_for_timeout(1500)
    xy=lambda tt,f:(X+pg.evaluate(f"__c.timeScale().timeToCoordinate({tt})"),Y+pg.evaluate(f"__ser.priceToCoordinate({c}*{f})"))
    cx,cy=xy(t(30),1.01)
    ex,ey=xy(t(30),1.08); pg.mouse.click(ex,ey); pg.wait_for_timeout(500)
    print('selected', pg.evaluate("__s.selected"))
    pg.mouse.move(cx+5,cy+5); pg.wait_for_timeout(100)
    el=pg.evaluate(f"(()=>{{const e=document.elementFromPoint({cx+5},{cy+5});return e.tagName+' '+getComputedStyle(e).cursor}})()")
    print('cursor over body', el)
    r0=pg.evaluate("JSON.stringify(__s.drawings.find(d=>d.id==='r'))")
    pg.mouse.move(cx,cy); pg.mouse.down(); pg.mouse.move(cx-80,cy+60,steps=8); pg.mouse.up(); pg.wait_for_timeout(300)
    r0=json.loads(r0); r1=pg.evaluate("__s.drawings.find(d=>d.id==='r')")
    print('dt same', r1['p1']['t']-r0['p1']['t']==r1['p2']['t']-r0['p2']['t']!=0, 'height kept', round(r1['p1']['p']-r1['p2']['p'],2)==round(r0['p1']['p']-r0['p2']['p'],2), 'moved', r1['p1']['p']!=r0['p1']['p'])
    print('saved', json.loads(pg.evaluate("localStorage.getItem('smc.draw.BTCUSDT')"))[0]['p1']==r1['p1'])
    # circle
    ox,oy=xy(t(60),0.97); rx,_=xy(t(55),0.97); pg.wait_for_timeout(600); pg.mouse.click(rx,oy); pg.wait_for_timeout(500); print('dbg', rx-X, oy-Y, pg.evaluate("__c.timeScale().timeToCoordinate(%d)"%t(60)), pg.evaluate("(()=>{const d=__s.drawings.find(d=>d.id==='r');return [__c.timeScale().timeToCoordinate(d.p1.t),__c.timeScale().timeToCoordinate(d.p2.t),__ser.priceToCoordinate(d.p1.p),__ser.priceToCoordinate(d.p2.p)]})()")); print('circle sel', pg.evaluate("__s.selected"))
    pg.mouse.move(ox+3,oy+3); pg.mouse.down(); pg.mouse.move(ox+60,oy-40,steps=6); pg.mouse.up(); pg.wait_for_timeout(300)
    print('circle', pg.evaluate("__s.drawings.find(d=>d.id==='o')"))
    pg.screenshot(path='rect_move.png')
    # phone: tap the edge to select, then hold a finger inside the zone and drag it
    pg=b.new_context(viewport={'width':390,'height':820},is_mobile=True,has_touch=True,device_scale_factor=2).new_page()
    pg.on('pageerror',lambda e:print('PAGEERR',e)); pg.route('**/*',route)
    pg.goto('file://'+HERE+'/hook.html'); pg.evaluate(f"localStorage.clear(); localStorage.setItem('smc.draw.BTCUSDT', JSON.stringify([{{id:'r',type:'rect',p1:{{t:{t(40)},p:{c}*1.08}},p2:{{t:{t(6)},p:{c}*0.94}}}}]))"); pg.reload(); pg.wait_for_timeout(1500)
    box=pg.locator('#chart').bounding_box(); X,Y=box['x'],box['y']
    ex,ey=xy(t(30),1.08); pg.touchscreen.tap(ex,ey); pg.wait_for_timeout(600); print('phone selected', pg.evaluate("__s.selected"))
    r0=pg.evaluate("__s.drawings[0]"); cx,cy=xy(t(20),1.01)
    cdp=pg.context.new_cdp_session(pg)
    cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':cx,'y':cy}]}); pg.wait_for_timeout(550)   # a finger inside an area picks it up after a hold
    for k in range(1,11): cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':cx-k*6,'y':cy+k*5}]}); pg.wait_for_timeout(16)
    cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]}); pg.wait_for_timeout(400)
    r1=pg.evaluate("__s.drawings[0]")
    print('phone moved', r1['p1']!=r0['p1'], 'width kept', r1['p2']['t']-r1['p1']['t']==r0['p2']['t']-r0['p1']['t'], 'height kept', round(r1['p1']['p']-r1['p2']['p'],2)==round(r0['p1']['p']-r0['p2']['p'],2))
    pg.screenshot(path='rect_move_phone.png')
    b.close()
