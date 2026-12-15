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
    pg.goto('file://'+HERE+'/hook.html'); pg.evaluate("localStorage.clear(); localStorage.setItem('smc.theme', JSON.stringify('grey')); localStorage.setItem('smc.fresh', 'true')"); pg.reload(); pg.wait_for_timeout(1500)
    box=pg.locator('#chart').bounding_box(); X,Y=box['x'],box['y']
    if not pg.is_visible('#tools button[data-tool="path"]'): pg.click('#toolsToggle')
    pg.click('#tools button[data-tool="path"]'); pg.wait_for_timeout(100)
    for (x,y) in [(300,400),(420,300),(520,360)]:
        pg.mouse.click(X+x,Y+y); pg.wait_for_timeout(450)
    pg.mouse.move(X+640,Y+220); pg.wait_for_timeout(200); pg.screenshot(path='path_preview.png')
    pg.mouse.click(X+640,Y+220); pg.wait_for_timeout(450)
    pg.mouse.click(X+640,Y+220); pg.wait_for_timeout(400)
    print('paths', pg.evaluate("__s.drawings.filter(d=>d.type==='path').map(d=>d.pts.length)"), 'tool', pg.evaluate("__s.tool"), 'selected', pg.evaluate("(__s.drawings.find(d=>d.id===__s.selected)||{}).type"))
    pg.screenshot(path='path_done.png')
    pg.mouse.move(X+420,Y+300); pg.mouse.down(); pg.mouse.move(X+430,Y+250,steps=5); pg.mouse.up(); pg.wait_for_timeout(200)
    print('moved vertex y', round(pg.evaluate("__ser.priceToCoordinate(__s.drawings.find(d=>d.type==='path').pts[1].p)")))
    pg.wait_for_timeout(500); pg.keyboard.press('KeyW'); print('tool after W', pg.evaluate('__s.tool'))
    for (x,y) in [(250,380),(350,330)]: pg.mouse.click(X+x,Y+y); pg.wait_for_timeout(450); print('  pts', pg.evaluate('(__s.pathPts||[]).length'), pg.evaluate('__s.tool'))
    print('pts before Enter', pg.evaluate('JSON.stringify(__s.pathPts)'), pg.evaluate('document.activeElement.tagName')); pg.keyboard.press('Enter'); pg.wait_for_timeout(200)
    print('after Enter', pg.evaluate("__s.drawings.filter(d=>d.type==='path').map(d=>d.pts.length)"))
    pg.click('#tools button[data-tool="path"]'); pg.mouse.click(X+200,Y+520); pg.wait_for_timeout(450); pg.mouse.dblclick(X+300,Y+560); pg.wait_for_timeout(400)
    print('after dblclick', pg.evaluate("__s.drawings.filter(d=>d.type==='path').map(d=>d.pts.length)"), pg.evaluate("__s.tool"))
    b.close()
