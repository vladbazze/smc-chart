import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE)
# 131: a stretch's volume profile (tool «Профиль») is counted from the same small candles on every timeframe:
# the POC and the value area are the same on 1H, 4H and 1D; the small candles are fetched once (startTime / endTime of
# the stretch), reused when the timeframe changes; while they load the chart's own are shown faded; Binance not
# answering leaves the chart's own with a note.
src=open('test82.py').read().split("    for name,(w,h,mob)")[0].replace("with sync_playwright() as pw:","pw=sync_playwright().start()\nif True:")
exec(src)
from urllib.parse import urlparse, parse_qs
SEC={'1m':60,'3m':180,'5m':300,'15m':900,'30m':1800,'1h':3600,'2h':7200,'4h':14400,'6h':21600,'12h':43200,'1d':86400}
H1=[[r[0],float(r[1]),float(r[2]),float(r[3]),float(r[4]),float(r[5]),float(r[9])] for r in DATA['1h']]
cache={}
def series(iv):
    if iv in cache: return cache[iv]
    s=SEC[iv]; out=[]
    if s<3600:
        m=3600//s
        for t,o,h,l,c,v,tb in H1:
            pts=[(0,o),(1/3,l),(2/3,h),(1,c)] if c>=o else [(0,o),(1/3,h),(2/3,l),(1,c)]
            def at(x):
                for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
                    if x<=x1: return y0+(y1-y0)*(x-x0)/(x1-x0)
                return c
            for j in range(m):
                a,z=j/m,(j+1)/m; oo,cc=at(a),at(z); inside=[y for x,y in pts if a<x<z]
                out.append([t+j*s*1000,oo,max([oo,cc]+inside),min([oo,cc]+inside),cc,v/m,tb/m])
    else:
        k=s//3600; cur=None
        for t,o,h,l,c,v,tb in H1:
            b=(t//(s*1000))*(s*1000)
            if cur is None or cur[0]!=b:
                if cur: out.append(cur)
                cur=[b,o,h,l,c,v,tb]
            else: cur[2]=max(cur[2],h); cur[3]=min(cur[3],l); cur[4]=c; cur[5]+=v; cur[6]+=tb
        out.append(cur)
    cache[iv]=out; return out
calls=[]; FAIL={'on':False}
def route2(r):
    u=r.request.url
    if 'klines' in u and 'fapi' in u:
        q=parse_qs(urlparse(u).query); iv=q['interval'][0]; lim=int(q.get('limit',['500'])[0])
        if 'startTime' in q:
            calls.append((iv,int(q['startTime'][0]),int(q.get('endTime',['0'])[0]),lim))
            if FAIL['on']: return r.fulfill(status=500,body='{}',headers={'access-control-allow-origin':'*'})
        rows=series(iv)
        if 'startTime' in q: rows=[x for x in rows if x[0]>=int(q['startTime'][0])]
        if 'endTime' in q: rows=[x for x in rows if x[0]<=int(q['endTime'][0])]
        rows=rows[:lim] if 'startTime' in q else rows[-lim:]
        s=SEC[iv]
        body=[[x[0],str(x[1]),str(x[2]),str(x[3]),str(x[4]),str(round(x[5],4)),x[0]+s*1000-1,"1",10,str(round(x[6],4)),"1","0"] for x in rows]
        return r.fulfill(body=json.dumps(body),content_type='application/json',headers={'access-control-allow-origin':'*'})
    return route(r)
ctx=b.new_context(viewport={'width':1360,'height':860}); ctx.route('**/*',route2); pg=ctx.new_page(); pg.on('pageerror',lambda e:print('PAGEERR',e))
pg.goto('file://'+HERE+'/hook.html'); pg.evaluate("localStorage.clear(); localStorage.setItem('smc.fresh','true'); localStorage.setItem('smc.tf', JSON.stringify('4h'))"); pg.reload(); pg.wait_for_timeout(1500)
last=pg.evaluate("__s.bars[__s.bars.length-1].time")
tA=last-13*86400; tB=last-3*86400   # 10 days, on 4H candles' times
d={'id':'vp1','type':'vprof','p1':{'t':tA,'p':70000},'p2':{'t':tB,'p':71000},'style':{'color':'#2962ff','width':1}}
pg.evaluate(f"localStorage.setItem('smc.draw.BTCUSDT', JSON.stringify([{json.dumps(d)}]))"); pg.reload(); pg.wait_for_timeout(400)
G="(()=>{const d=__s.drawings.find(x=>x.id==='vp1'); const g=d&&__vpGeom.get(d); return g?{exact:g.exact,tf:g.tf,n:g.n,poc:g.poc&&+g.poc.toFixed(1),vah:g.vah&&+g.vah.toFixed(1),val:g.val&&+g.val.toFixed(1)}:null})()"
print('4H while loading:', pg.evaluate(G))
pg.wait_for_timeout(1600)
r4=pg.evaluate(G); print('4H:', r4, '· requests', [(c[0],c[3]) for c in calls])
TZ=pg.evaluate("-new Date().getTimezoneOffset()*60")
print(' asked from', calls[0][1]==((tA-TZ)//300)*300*1000, 'to', calls[-1][2]==(tB-TZ)*1000)
n0=len(calls); res={'4h':r4}
pg.evaluate(f"__c.timeScale().setVisibleLogicalRange({{from:__s.bars.length-120,to:__s.bars.length+3}})")
pg.screenshot(path='vprof_4h.png')
for tf in ['1h','1d','4h']:
    pg.click(f'[data-tf="{tf}"]'); pg.wait_for_timeout(1500)
    if tf=='1h': pg.evaluate(f"__c.timeScale().setVisibleLogicalRange({{from:__s.bars.length-400,to:__s.bars.length+3}})"); pg.wait_for_timeout(300)
    res[tf]=pg.evaluate(G); print(tf.upper()+':', res[tf])
    if tf=='1h': pg.screenshot(path='vprof_1h.png')
print('same zone on every TF:', all(res[k] and (res[k]['poc'],res[k]['vah'],res[k]['val'])==(r4['poc'],r4['vah'],r4['val']) for k in res), '· no new requests:', len(calls)==n0)
# zoom does not move it either (rows are a fixed number, not pixels)
pg.evaluate("__c.priceScale('right').applyOptions({autoScale:false}); __c.timeScale().setVisibleLogicalRange({from:__s.bars.length-300,to:__s.bars.length+3})"); pg.wait_for_timeout(300)
z=pg.evaluate(G); print('zoomed out:', (z['poc'],z['vah'],z['val'])==(r4['poc'],r4['vah'],r4['val']))
# picked: the note says what it is counted from
pg.evaluate("__s.selected='vp1'; __ui()"); pg.wait_for_timeout(200)
# Binance not answering: the chart's own candles with a note
FAIL['on']=True
d2={'id':'vp2','type':'vprof','p1':{'t':tA-20*86400,'p':70000},'p2':{'t':tA-15*86400,'p':71000},'style':{'color':'#e91e63','width':1}}
pg.evaluate(f"__s.drawings.push({json.dumps(d2)}); __ui()"); pg.wait_for_timeout(1500)
print('Binance down:', pg.evaluate(G.replace("'vp1'","'vp2'")))
b.close(); pw.stop()
