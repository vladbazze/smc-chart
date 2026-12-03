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
    pg.goto('file://'+HERE+'/hook.html'); pg.evaluate("localStorage.clear(); localStorage.setItem('smc.theme', JSON.stringify('graphite'))"); pg.reload(); pg.wait_for_timeout(1500)
    pg.click('#tf button[data-tf="1h"]'); pg.wait_for_timeout(800)
    box=pg.locator('#chart').bounding_box(); X,Y,W,H=box['x'],box['y'],box['width'],box['height']
    pg.click('#tools button[data-tool="long"]'); pg.mouse.click(X+W*0.6,Y+H*0.3); pg.wait_for_timeout(300)
    pg.screenshot(path='pos1.png', clip={'x':500,'y':130,'width':860,'height':400})
    pg.evaluate("""(()=>{const s=(id,v)=>{const e=document.getElementById(id); e.value=v; e.dispatchEvent(new Event('input',{bubbles:true}));}; s('cUp','#2962ff'); s('cDown','#ff9800'); s('cFill','40');})()""")
    pg.wait_for_timeout(200)
    print('style', pg.evaluate("__s.drawings[0].style"), 'remembered', pg.evaluate("JSON.parse(localStorage.getItem('smc.style')).byType.pos"))
    pg.screenshot(path='pos2.png', clip={'x':500,'y':130,'width':860,'height':400})
    pg.keyboard.press('Escape'); pg.click('#tools button[data-tool="short"]'); pg.mouse.click(X+W*0.3,Y+H*0.25); pg.wait_for_timeout(300)
    print('new short style', pg.evaluate("__s.drawings[1].style"))
    b.close()
