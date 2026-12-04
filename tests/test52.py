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
    for theme,mob in [('std',False),('graphite',False),('std',True)]:
        if mob: pg=b.new_context(viewport={'width':390,'height':820},has_touch=True,is_mobile=True,device_scale_factor=2).new_page()
        else: pg=b.new_page(viewport={'width':1360,'height':860}, color_scheme='dark')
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
        pg.goto('file://'+HERE+'/hook.html'); pg.evaluate(f"localStorage.clear(); localStorage.setItem('smc.theme', JSON.stringify('{theme}'))"); pg.reload(); pg.wait_for_timeout(1500)
        if mob:
            pg.tap('#toolsToggle'); pg.wait_for_timeout(200); pg.screenshot(path='icons_m.png', clip={'x':0,'y':0,'width':390,'height':300}); pg.close(); continue
        pg.click('#tf button[data-tf="1h"]'); pg.wait_for_timeout(800)
        box=pg.locator('#chart').bounding_box(); X,Y,W,H=box['x'],box['y'],box['width'],box['height']
        pg.click('#tools button[data-tool="hray"]'); pg.mouse.click(X+W*0.4,Y+H*0.25); pg.wait_for_timeout(300)
        d=pg.evaluate("__s.drawings[0]"); print(theme, 'drawn', d['type'], 'tool', pg.evaluate('__s.tool'))
        pg.evaluate('__s.editFor=__s.selected; __ui()'); pg.fill('#swText','Ликвидность'); pg.press('#swText','Enter')
        # move start point
        x0=pg.evaluate(f"__c.timeScale().timeToCoordinate({d['p1']['t']})"); y0=pg.evaluate(f"__ser.priceToCoordinate({d['p1']['p']})")
        pg.mouse.move(X+x0,Y+y0); pg.mouse.down(); pg.mouse.move(X+x0-80,Y+y0+30,steps=5); pg.mouse.up(); pg.wait_for_timeout(200)
        d2=pg.evaluate("__s.drawings[0]"); print('moved', d['p1']['t']!=d2['p1']['t'], round(d['p1']['p']), '->', round(d2['p1']['p']))
        pg.mouse.click(X+W*0.9,Y+H*0.15); pg.wait_for_timeout(200)
        pg.screenshot(path=f'icons_{theme}.png', clip={'x':0,'y':0,'width':1360,'height':400})
        pg.close()
    b.close()
