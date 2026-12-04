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
    pg=b.new_page(viewport={'width':1360,'height':860}, color_scheme='dark')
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
    for theme in ['graphite']:
        pg.goto('file://'+HERE+'/hook.html'); pg.evaluate(f"localStorage.clear(); localStorage.setItem('smc.theme', JSON.stringify('{theme}')); localStorage.setItem('smc.vz', JSON.stringify({{chan:false}}))"); pg.reload(); pg.wait_for_timeout(1500)
        pg.click('#tf button[data-tf="4h"]'); pg.wait_for_timeout(800)
        z=pg.evaluate("__s.fvgs.filter(z=>z.end==null).slice(-1)[0]")
        pg.evaluate(f"__c.timeScale().setVisibleLogicalRange({{from:{z['start']-25},to:{z['start']+35}}})"); pg.wait_for_timeout(400)
        box=pg.locator('#chart').bounding_box(); X,Y,W,H=box['x'],box['y'],box['width'],box['height']
        pg.click('#tools button[data-tool="ray"]'); pg.mouse.click(X+W*0.3,Y+H*0.28); pg.wait_for_timeout(150); pg.mouse.click(X+W*0.5,Y+H*0.28); pg.wait_for_timeout(300)
        pg.evaluate('__s.editFor=__s.selected; __ui()'); pg.click('#swMore'); pg.click('#swGrid button:nth-child(10)'); pg.click('#swDash button[data-dash="dash"]'); pg.fill('#swText','FVG 4H'); pg.press('#swText','Enter'); pg.wait_for_timeout(200)
        print('style', pg.evaluate("__s.drawings[0].style"))
        pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
        pg.screenshot(path=f'under_{theme}.png', clip={'x':0,'y':130,'width':1020,'height':340})
    b.close()
