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
    pg=b.new_context(viewport={'width':390,'height':820},is_mobile=True,has_touch=True,device_scale_factor=2).new_page()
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
    print('vp', pg.evaluate("innerWidth"))
    box=pg.locator('#chart').bounding_box(); X,Y=box['x'],box['y']
    if not pg.is_visible('#tools button[data-tool="path"]'): pg.tap('#toolsToggle')
    pg.locator('#tools button[data-tool="path"]').scroll_into_view_if_needed(); pg.tap('#tools button[data-tool="path"]'); pg.wait_for_timeout(200)
    for i,(x,y) in enumerate([(80,300),(160,220),(240,280)]):
        pg.touchscreen.tap(X+x,Y+y); pg.wait_for_timeout(500)
        print(' after tap', i+1, 'pts', pg.evaluate("(__s.pathPts||[]).length"), 'hover', pg.evaluate("!!__s.hover"))
    pg.screenshot(path='path_touch.png')
    pg.tap('#tools button[data-tool="path"]'); pg.wait_for_timeout(300)
    print('finished', pg.evaluate("__s.drawings.filter(d=>d.type==='path').map(d=>d.pts.length)"))
    # circle on touch
    pg.locator('#tools button[data-tool="circle"]').scroll_into_view_if_needed(); pg.tap('#tools button[data-tool="circle"]'); pg.wait_for_timeout(200)
    pg.touchscreen.tap(X+200,Y+380); pg.wait_for_timeout(500); pg.screenshot(path='circle_pending.png')
    pg.touchscreen.tap(X+260,Y+380); pg.wait_for_timeout(500)
    print('circle', pg.evaluate("__s.drawings.filter(d=>d.type==='circle').length"))
    pg.screenshot(path='circle_touch.png')
    b.close()
