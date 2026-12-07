import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE)
import json, time, sys, re
from urllib.parse import urlparse, parse_qs
from playwright.sync_api import sync_playwright
sys.path.insert(0,'.')
from mkdata import consistent
DATA=consistent()
lib=open('node_modules/lightweight-charts/dist/lightweight-charts.standalone.production.js').read()
GISTS={}  # id -> {'description','files':{name:{content}}}
calls=[]
CORS={'access-control-allow-origin':'*','access-control-allow-headers':'authorization,content-type,accept','access-control-allow-methods':'GET,POST,PATCH,OPTIONS'}
def gh(r):
    req=r.request; u=urlparse(req.url); path=u.path; m=req.method
    if m=='OPTIONS': return r.fulfill(status=204,headers=CORS)
    auth=req.headers.get('authorization','')
    calls.append((m,path))
    if auth!='Bearer ghp_TEST': return r.fulfill(status=401,body='{}',headers=CORS)
    J=lambda o,st=200: r.fulfill(status=st,body=json.dumps(o),content_type='application/json',headers=CORS)
    if path=='/user': return J({'login':'vladbazze'})
    if path=='/gists' and m=='GET': return J([{'id':k,'files':{n:{'filename':n} for n in g['files']}} for k,g in GISTS.items()])
    if path=='/gists' and m=='POST':
        b=json.loads(req.post_data); gid='g%d'%(len(GISTS)+1); GISTS[gid]={'description':b['description'],'files':b['files']}; return J({'id':gid},201)
    mm=re.match(r'/gists/(\w+)$',path)
    if mm:
        g=GISTS[mm.group(1)]
        if m=='PATCH':
            b=json.loads(req.post_data); g['files'].update(b['files']); return J({'id':mm.group(1)})
        return J({'id':mm.group(1),'files':{n:{'content':f['content'],'truncated':False} for n,f in g['files'].items()}})
    return J({},404)
def mkpage(b,mobile=False):
    if mobile: c=b.new_context(viewport={'width':390,'height':800},has_touch=True,is_mobile=True)
    else: c=b.new_context(viewport={'width':1300,'height':820})
    pg=c.new_page(); pg.on('pageerror',lambda e:print('PAGEERR',e))
    def route(r):
        u=r.request.url
        if u.startswith('file'): return r.continue_()
        if 'api.github.com' in u: return gh(r)
        if 'unpkg' in u: return r.fulfill(body=lib,content_type='application/javascript')
        q=parse_qs(urlparse(u).query)
        if 'klines' in u:
            d=DATA[q['interval'][0]]
            if 'endTime' in q: d=[k for k in d if k[0]<=int(q['endTime'][0])]
            return r.fulfill(body=json.dumps(d[-int(q['limit'][0]):]),content_type='application/json',headers={'access-control-allow-origin':'*'})
        return r.fulfill(body='{"openPrice":"60000","serverTime":%d}'%int(time.time()*1000),content_type='application/json',headers={'access-control-allow-origin':'*'})
    pg.route('**/*',route)
    return pg
URL='file://'+HERE+'/hook.html'
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.environ.get('CHROME') or None,args=['--no-sandbox'])
    A=mkpage(b)
    A.goto(URL); A.wait_for_timeout(1500)
    # A draws a level before logging in
    box=A.locator('#chart').bounding_box(); X,Y,W,H=box['x'],box['y'],box['width'],box['height']
    A.click('#tools button[data-tool="h"]'); A.mouse.click(X+W*0.5,Y+H*0.3); A.wait_for_timeout(200)
    A.click('#syncBtn'); A.fill('#syncKey','ghp_BAD'); A.click('#syncLogin'); A.wait_for_timeout(500)
    print('bad key status:', A.inner_text('#syncStatus'))
    A.fill('#syncKey','ghp_TEST'); A.click('#syncLogin'); A.wait_for_timeout(800)
    print('A status:', A.inner_text('#syncStatus'), '| btn:', A.inner_text('#syncBtn'))
    rem=json.loads(GISTS['g1']['files']['smc-chart-sync.json']['content'])
    print('remote rev', rem['rev'], 'keys', sorted(rem['data'].keys()))
    A.screenshot(path='sync_a.png')
    # A changes RSI length -> pushed
    A.click('#syncClose'); A.evaluate("__ind('rsi')"); A.fill('#rsiLen','21'); A.press('#rsiLen','Tab'); A.click('#setClose')
    A.wait_for_timeout(3500)
    rem=json.loads(GISTS['g1']['files']['smc-chart-sync.json']['content'])
    print('after rsi: rev', rem['rev'], 'rsi', rem['data'].get('smc.rsi'))
    # phone joins via link, with one local drawing of its own
    P=mkpage(b,True)
    P.goto(URL); P.wait_for_timeout(1200)
    P.evaluate("localStorage.setItem('smc.draw.BTCUSDT', JSON.stringify([{id:'phone1',type:'h',p1:{t:0,p:70000}}]))")
    P.goto('about:blank'); P.goto(URL+'#sync=ghp_TEST'); P.wait_for_timeout(3500)
    print('P url hash cleared:', P.evaluate("location.hash")=='' , '| P rsi len', P.evaluate("document.getElementById('rsiLen').value"))
    print('P drawings', P.evaluate("__s.drawings.map(d=>d.id)"))
    P.screenshot(path='sync_p.png')
    # A pulls the merged drawing
    A.click('#syncBtn'); A.click('#syncNowBtn'); A.wait_for_timeout(800)
    print('A drawings', A.evaluate("__s.drawings.length"), A.evaluate("__s.drawings.map(d=>d.id).includes('phone1')"))
    # A deletes phone1 -> phone should lose it
    A.evaluate("__s.selected='phone1'"); A.click('#syncClose'); A.keyboard.press('Delete'); A.wait_for_timeout(3500)
    P.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); P.wait_for_timeout(800)
    print('P after delete', P.evaluate("__s.drawings.map(d=>d.id)"))
    print('calls', len(calls))
    b.close()
