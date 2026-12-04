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
    pg.evaluate(f"localStorage.setItem('smc.draw.BTCUSDT', JSON.stringify([{{id:'a',type:'h',p1:{{t:{t(30)},p:{c}*1.02}}}},{{id:'b',type:'h',p1:{{t:{t(30)},p:{c}*0.98}}}},{{id:'c',type:'h',p1:{{t:{t(30)},p:{c}*0.96}}}}]))"); pg.reload(); pg.wait_for_timeout(1500)
    y=lambda f: Y+pg.evaluate(f"__ser.priceToCoordinate({c}*{f})")
    pg.mouse.click(X+300,y(1.02)); pg.wait_for_timeout(500)
    pg.keyboard.down('Control'); pg.mouse.click(X+300,y(0.98)); pg.wait_for_timeout(500); pg.mouse.click(X+300,y(0.96)); pg.wait_for_timeout(300); pg.keyboard.up('Control')
    print('group', sorted(pg.evaluate("__s.multi?[...__s.multi]:[]")), 'hint', pg.evaluate("document.getElementById('hint').textContent")[:40])
    pg.screenshot(path='multi_sel.png')
    pg.keyboard.press('Delete'); pg.wait_for_timeout(200)
    print('left', [d['id'] for d in pg.evaluate("__s.drawings")])
    pg.keyboard.press('Control+z'); pg.wait_for_timeout(200)
    print('after undo', [d['id'] for d in pg.evaluate("__s.drawings")])
    # Ctrl + box over the lower two lines and a trend line
    pg.keyboard.press('Escape'); pg.wait_for_timeout(100)
    pg.evaluate(f"__s.drawings.push({{id:'t',type:'trend',p1:{{t:{t(25)},p:{c}*0.97}},p2:{{t:{t(10)},p:{c}*0.975}}}},{{id:'far',type:'trend',p1:{{t:{t(60)},p:{c}*1.05}},p2:{{t:{t(50)},p:{c}*1.06}}}})"); pg.wait_for_timeout(200)
    x1=X+pg.evaluate(f"__c.timeScale().timeToCoordinate({t(28)})"); x2=X+pg.evaluate(f"__c.timeScale().timeToCoordinate({t(5)})")
    pg.keyboard.down('Control'); pg.mouse.move(x1,y(0.985)); pg.mouse.down(); pg.mouse.move((x1+x2)/2,y(0.97),steps=4); pg.mouse.move(x2,y(0.955),steps=4)
    pg.screenshot(path='box_sel.png'); pg.mouse.up(); pg.keyboard.up('Control'); pg.wait_for_timeout(200)
    print('box picked', sorted(pg.evaluate("__s.multi?[...__s.multi]:[__s.selected]")))
    pg.click('#del') if pg.is_visible('#del') else pg.keyboard.press('Delete'); pg.wait_for_timeout(200)
    print('left after delete', sorted(d['id'] for d in pg.evaluate("__s.drawings")))
    b.close()
