import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE)
import json, time, sys, threading, http.server, functools
from urllib.parse import urlparse, parse_qs
from playwright.sync_api import sync_playwright
sys.path.insert(0,'.')
from mkdata import consistent
DATA=consistent()
q=[]
for r in DATA['1h'][-1500:]:
    t,o,c=r[0],float(r[1]),float(r[4]); hi,lo=float(r[2]),float(r[3])
    for k in range(4):
        a=o+(c-o)*k/4; z=o+(c-o)*(k+1)/4
        q.append([t+k*900000,str(a),str(max(a,z)+(hi-max(o,c))/2),str(min(a,z)-(min(o,c)-lo)/2),str(z),str(float(r[5])/4),t+(k+1)*900000-1,"1",10,str(float(r[9])/4),"1","0"])
DATA['15m']=q
lib=open('node_modules/lightweight-charts/dist/lightweight-charts.standalone.production.js').read()
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8765),functools.partial(Q, directory=HERE))
threading.Thread(target=srv.serve_forever,daemon=True).start()
W,Hh=int(sys.argv[1]) if len(sys.argv)>1 else 390, int(sys.argv[2]) if len(sys.argv)>2 else 820
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.environ.get('CHROME') or None,args=['--no-sandbox'])
    ctx=b.new_context(viewport={'width':W,'height':Hh},has_touch=True,is_mobile=W<700)
    pg=ctx.new_page()
    pg.on('pageerror',lambda e:print('PAGEERR',e))
    pg.on('console',lambda m: print('CONSOLE',m.text) if m.type=='error' else None)
    def route(r):
        u=r.request.url
        if '127.0.0.1' in u: return r.continue_()
        if 'unpkg' in u: return r.fulfill(body=lib,content_type='application/javascript')
        q=parse_qs(urlparse(u).query)
        if 'klines' in u:
            iv=q['interval'][0]
            if iv not in DATA: return r.fulfill(body='[]',content_type='application/json',headers={'access-control-allow-origin':'*'})
            return r.fulfill(body=json.dumps(DATA[iv][-int(q['limit'][0]):]),content_type='application/json',headers={'access-control-allow-origin':'*'})
        return r.fulfill(body='{"openPrice":"60000","serverTime":%d}'%int(time.time()*1000),content_type='application/json',headers={'access-control-allow-origin':'*'})
    ctx.route('**/*',route)
    pg.goto('http://127.0.0.1:8765/hook.html'); pg.evaluate("localStorage.clear(); localStorage.setItem('smc.layout', JSON.stringify({kind:'2',n:2,link:false,panes:[{s:'BTCUSDT',tf:'15m'},{s:'ETHUSDT',tf:'15m'}]}))"); pg.reload(); pg.wait_for_timeout(3000)
    fr=[f for f in pg.frames if 'pane=' in f.url]
    ifs=pg.locator('iframe')
    before=[ifs.nth(i).bounding_box() for i in range(2)]
    # the list from the lower chart sits in the middle of the whole screen
    fr[1].click('#coinBtn'); pg.wait_for_timeout(700)
    lifted=pg.evaluate("[...document.querySelectorAll('iframe')].map(f=>f.classList.contains('lift'))")
    box=ifs.nth(1).bounding_box(); pb=fr[1].locator('#coinPop').bounding_box()
    cx=box['x']+pb['x']+pb['width']/2; cy=box['y']+pb['y']+pb['height']/2
    print('lifted', lifted, 'frame', box, 'popup centre', round(cx), round(cy), 'screen', W/2, Hh/2, 'size', round(pb['width']), round(pb['height']))
    assert lifted==[False,True] and abs(cx-W/2)<3 and abs(cy-Hh/2)<3
    print('shade', fr[1].is_visible('#coinShade'), 'docked', fr[1].evaluate("document.getElementById('coinPop').classList.contains('dock')"))
    pg.screenshot(path='pane_list_mid.png')
    fr[1].click('#coinSort button[data-s="all"]'); pg.wait_for_timeout(300)
    print('all: heads', fr[1].evaluate("document.querySelectorAll('#coinList .coin-head').length"), 'rows', fr[1].evaluate("[...document.querySelectorAll('#coinList .coin-row')].map(r=>r.dataset.sym).slice(0,5)"))
    pg.screenshot(path='pane_list_all.png')
    fr[1].click('#coinList .coin-row[data-sym="BTCUSDT"]'); pg.wait_for_timeout(1200)
    after=[ifs.nth(i).bounding_box() for i in range(2)]
    print('picked', fr[1].evaluate("__s.symbol"), 'unlifted', pg.evaluate("[...document.querySelectorAll('iframe')].map(f=>f.classList.contains('lift'))"), 'frames back', after==before)
    assert after==before
    # tap on the dimmed screen closes it too
    fr[0].click('#coinBtn'); pg.wait_for_timeout(600)
    fr[0].mouse.click(10, Hh-10) if False else pg.mouse.click(8, Hh-8); pg.wait_for_timeout(500)
    print('shade closes', fr[0].is_hidden('#coinPop'), pg.evaluate("[...document.querySelectorAll('iframe')].map(f=>f.classList.contains('lift'))"))
    b.close()
srv.shutdown()
