import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE)
src=open('test82.py').read().split("    for name,(w,h,mob)")[0].replace("with sync_playwright() as pw:","pw=sync_playwright().start()\nif True:")
src=src.replace("    def route(r):\n        u=r.request.url\n","""    def route(r):
        u=r.request.url
        if 'aggTrades' in u:
            hits.append(time.time())
            q=parse_qs(urlparse(u).query); st=int(q.get('startTime',[int(time.time()*1000)-3600e3])[0]); fid=int(q.get('fromId',[1000])[0])
            rows=[{'a':fid+i,'p':'60000','q':'0.01','T':st+i*50,'m':i%2==0} for i in range(1000)]
            return r.fulfill(body=json.dumps(rows),content_type='application/json',headers={'access-control-allow-origin':'*'})
""")
hits=[]
exec(src)
ctx=b.new_context(viewport={'width':1360,'height':860}); ctx.route('**/*',route); pg=ctx.new_page(); pg.on('pageerror',lambda e:print('PAGEERR',e))
pg.goto('file://'+HERE+'/hook.html'); pg.evaluate("localStorage.clear(); localStorage.setItem('smc.tf', JSON.stringify('1h')); localStorage.setItem('smc.vol', JSON.stringify({fp:true}))"); pg.reload(); pg.wait_for_timeout(1500)
print('msg', pg.evaluate("(()=>{const m=document.getElementById('msg');return m&&!m.hidden?m.innerText:null})()"), pg.evaluate("localStorage.getItem('smc.vol')"))
pg.evaluate("(()=>{const c=document.getElementById('fpOn'); c.checked=true; c.dispatchEvent(new Event('change'))})()")
hits.clear(); pg.wait_for_timeout(15000); print('fp', pg.evaluate("JSON.stringify({st:__fp.status, sym:__fp.sym, run:__fp.run, sess:!!__fp.session})"), 'single chart 15 s:', len(hits), pg.evaluate("__s.symbol+' '+__s.tf"))
pg.click('#layoutBtn'); pg.click('#layoutSeg button[data-lay="4"]'); pg.wait_for_timeout(4000)
print('panes', len([f for f in pg.frames if 'pane=' in f.url]))
hits.clear(); t0=time.time(); pg.wait_for_timeout(15000)
print('aggTrades calls in 15 s with 4 charts:', len(hits), '(limit ~6)')
b.close(); pw.stop()
