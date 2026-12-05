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
    n=pg.evaluate("__s.bars.length"); t=pg.evaluate(f"__s.bars[{n}-30].time"); c=pg.evaluate(f"__s.bars[{n}-1].close")
    box=pg.locator('#chart').bounding_box(); X,Y=box['x'],box['y']
    if not pg.is_visible('#tools button[data-tool="h"]'): pg.click('#toolsToggle')
    keys=lambda: sorted(k for k in pg.evaluate("Object.keys(localStorage)") if k.startswith('smc.draw'))
    tabs=lambda: pg.evaluate("[...document.querySelectorAll('#sheetSeg button')].map(b=>(b.getAttribute('aria-pressed')==='true'?'*':'')+b.textContent)")
    hline=lambda yy: (pg.click('#tools button[data-tool="h"]'), pg.mouse.click(X+300,Y+yy), pg.wait_for_timeout(300))
    print('fresh tabs', tabs())
    hline(200)
    pg.click('#sheetSeg .sheet-add'); pg.wait_for_timeout(200); print('after +', tabs(), len(pg.evaluate("__s.drawings")))
    hline(260); hline(300)
    pg.click('#sheetSeg .sheet-add'); pg.wait_for_timeout(200); hline(340)
    print('3 tabs', tabs(), keys())
    pg.click('#sheetSeg button[data-sh="1"]'); pg.wait_for_timeout(200); print('tab1', len(pg.evaluate("__s.drawings")))
    pg.click('#sheetSeg button[data-sh="2"]'); pg.wait_for_timeout(200); print('tab2', len(pg.evaluate("__s.drawings")))
    # tap the open tab again: rename
    pg.click('#sheetSeg button[data-sh="2"]'); pg.wait_for_timeout(200); print('menu open', pg.is_visible('#sheetPop'))
    pg.fill('#sheetName','Медвежий'); pg.wait_for_timeout(100); print('renamed', tabs())
    pg.screenshot(path='sheet_menu.png')
    # delete tab 2: tab 3 becomes tab 2
    pg.click('#sheetDel'); print('armed', pg.text_content('#sheetDel')); pg.click('#sheetDel'); pg.wait_for_timeout(200)
    print('after delete', tabs(), 'drawings', len(pg.evaluate("__s.drawings")), {k: len(pg.evaluate(f"JSON.parse(localStorage.getItem('{k}'))")) for k in keys()})
    pg.reload(); pg.wait_for_timeout(1500); print('after reload', tabs())
    # old two-tab users: drawings in @intra give two tabs on first run
    pg.evaluate("localStorage.clear(); localStorage.setItem('smc.sheet', JSON.stringify('intra')); localStorage.setItem('smc.draw.BTCUSDT@intra', JSON.stringify([{id:'q',type:'h',p1:{t:1,p:1}}]))"); pg.reload(); pg.wait_for_timeout(1500)
    print('migrated', tabs(), len(pg.evaluate("__s.drawings")))
    pg.screenshot(path='sheet_desk.png', clip={'x':0,'y':0,'width':1360,'height':130})
    pg2=b.new_context(viewport={'width':390,'height':820},is_mobile=True,has_touch=True,device_scale_factor=2).new_page(); pg2.route('**/*',route)
    pg2.goto('file://'+HERE+'/hook.html'); pg2.evaluate("localStorage.clear(); localStorage.setItem('smc.sheets', JSON.stringify({n:3,names:{2:'Медвежий'}}))"); pg2.reload(); pg2.wait_for_timeout(1500)
    pg2.tap('#sheetSeg button[data-sh="1"]'); pg2.wait_for_timeout(300); pg2.screenshot(path='sheet_phone.png', clip={'x':0,'y':0,'width':390,'height':420})
    b.close()
