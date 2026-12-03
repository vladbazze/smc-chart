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
W,Hh=int(sys.argv[1]) if len(sys.argv)>1 else 1440, int(sys.argv[2]) if len(sys.argv)>2 else 860
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.environ.get('CHROME') or None,args=['--no-sandbox'])
    ctx=b.new_context(viewport={'width':W,'height':Hh})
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
    pg.goto('http://127.0.0.1:8765/hook.html'); pg.evaluate("localStorage.clear(); localStorage.setItem('smc.symbol', JSON.stringify('BTCUSDT')); localStorage.setItem('smc.tf', JSON.stringify('15m'))"); pg.reload(); pg.wait_for_timeout(1500)
    pg.click('#layoutBtn'); pg.wait_for_timeout(200); pg.screenshot(path='lay_menu.png')
    pg.click('#layoutSeg button[data-lay="tf"]'); pg.wait_for_timeout(3500)
    print('layout', pg.evaluate("localStorage.getItem('smc.layout')"))
    fr=[f for f in pg.frames if 'pane=' in f.url]
    print('frames', [f.url.split('?')[1] for f in fr])
    print('pane tfs', [f.evaluate("__s.symbol+' '+__s.tf+' bars '+__s.bars.length") for f in fr])
    pg.screenshot(path='lay_tf.png')
    # hover on pane 0 -> others get crosshair
    ifr=pg.locator('iframe').first.bounding_box()
    f0=fr[0]; cb=f0.locator('#chart').bounding_box()
    pg.mouse.move(ifr['x']+cb['x']+cb['width']*0.6, ifr['y']+cb['y']+cb['height']*0.4); pg.wait_for_timeout(400)
    print('xhair in pane1', fr[1].evaluate("JSON.stringify(__s.xhair)"))
    pg.screenshot(path='lay_cross.png')
    # link: switch coin in pane 1 -> all switch
    fr[1].click('#symSeg button[data-sym="ETHUSDT"]'); pg.wait_for_timeout(1500)
    print('after link', [f.evaluate("__s.symbol+' '+__s.tf") for f in fr], pg.evaluate("localStorage.getItem('smc.layout')"))
    # drawing in pane 0 appears in pane 2
    f0.evaluate("__s.drawings.push({id:'x1',type:'h',p1:{t:__s.times[__s.times.length-5],p:__s.bars[__s.bars.length-1].close}}); localStorage.setItem('smc.draw.ETHUSDT', JSON.stringify(__s.drawings))")
    pg.wait_for_timeout(500)
    print('pane2 drawings', fr[2].evaluate("__s.drawings.length"))
    # theme change in pane 2 -> pane 0 follows
    fr[2].click('#themeBtn'); fr[2].click('#themeSeg button[data-theme="grey"]'); pg.wait_for_timeout(500)
    print('themes', [f.evaluate("document.documentElement.dataset.theme||'std'") for f in fr], pg.evaluate("document.documentElement.dataset.theme"))
    # buttons hidden in other panes
    print('sync/sim hidden', [f.evaluate("[document.getElementById('syncBtn').hidden, document.getElementById('simToggle').hidden]") for f in fr])
    # maximize pane 1
    fr[1].click('#layoutBtn'); fr[1].click('#layMax'); pg.wait_for_timeout(600); pg.screenshot(path='lay_max.png')
    print('max', pg.evaluate("document.getElementById('host').dataset.max"), fr[1].evaluate("document.getElementById('layMax').textContent"))
    fr[1].click('#layoutBtn'); fr[1].click('#layMax'); pg.wait_for_timeout(400)
    # switch to 4 assets from pane 0
    fr=[f for f in pg.frames if 'pane=' in f.url]
    fr[0].click('#layoutBtn'); fr[0].click('#layoutSeg button[data-lay="4"]'); pg.wait_for_timeout(3500)
    fr=[f for f in pg.frames if 'pane=' in f.url]
    print('4 layout', [f.evaluate("__s.symbol+' '+__s.tf") for f in fr]); pg.screenshot(path='lay_4.png')
    # back to one
    fr[2].click('#layoutBtn'); fr[2].click('#layoutSeg button[data-lay="1"]'); pg.wait_for_timeout(2500)
    print('single', pg.evaluate("[!!window.__s, __s && __s.symbol, __s && __s.tf, document.querySelectorAll('iframe').length]"))
    pg.screenshot(path='lay_1.png')
    b.close()
srv.shutdown()
