import os, sys, json, math, time
from urllib.parse import urlparse, parse_qs
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE)
# 125: futures market data panels: CVD, takers, OI, long/short, funding, liquidations, book delta (mocked Binance data)
src=open('test82.py').read().split("    for name,(w,h,mob)")[0].replace("with sync_playwright() as pw:","pw=sync_playwright().start()\nif True:")
exec(src)
PER={'5m':300,'15m':900,'1h':3600,'4h':14400,'1d':86400}
NOW=time.time()
seen=[]
def snaps(q, f):
    per=PER[q['period'][0]]; lim=int(q.get('limit',['30'])[0])
    end=int(q['endTime'][0])/1000 if 'endTime' in q else NOW
    last=int(end//per*per); first=int((NOW-30*86400)//per*per+per)
    ts=[t for t in range(last-(lim-1)*per,last+1,per) if t>=first]
    return [f(t) for t in ts]
def route2(r):
    u=r.request.url; q=parse_qs(urlparse(u).query); H={'access-control-allow-origin':'*'}
    js=lambda o: r.fulfill(body=json.dumps(o),content_type='application/json',headers=H)
    if 'fapi.binance.com' in u: seen.append(urlparse(u).path.split('/')[-1])
    if 'openInterestHist' in u: return js(snaps(q, lambda t: {'symbol':'BTCUSDT','sumOpenInterest':str(100000+8000*math.sin(t/86400)),'sumOpenInterestValue':str((100000+8000*math.sin(t/86400))*60000),'timestamp':t*1000}))
    for ep,base in [('topLongShortPositionRatio',2.0),('topLongShortAccountRatio',2.8),('globalLongShortAccountRatio',2.5)]:
        if ep in u: return js(snaps(q, lambda t: {'symbol':'BTCUSDT','longShortRatio':str(round(base+0.3*math.sin(t/43200),4)),'longAccount':'0.6','shortAccount':'0.4','timestamp':t*1000}))
    if 'fundingRate' in u:
        lim=int(q.get('limit',['100'])[0]); end=int(q['endTime'][0])/1000 if 'endTime' in q else NOW
        last=int(end//28800*28800)
        return js([{'symbol':'BTCUSDT','fundingRate':str(round(0.0001*math.sin(t/200000),8)),'fundingTime':t*1000,'markPrice':'60000'} for t in range(last-(lim-1)*28800,last+1,28800)])
    if 'premiumIndex' in u: return js({'symbol':'BTCUSDT','lastFundingRate':'0.00007085','nextFundingTime':int(NOW//28800*28800+28800)*1000,'markPrice':'60000','time':int(NOW*1000)})
    if '/openInterest' in u: return js({'symbol':'BTCUSDT','openInterest':'101234.5','time':int(NOW*1000)})
    if '/depth' in u:
        px=float(DATA['1h'][-1][4])
        return js({'bids':[[str(round(px*(1-i*0.000006),1)),str(1.5 if i<300 else 0.5)] for i in range(1000)],'asks':[[str(round(px*(1+i*0.000006),1)),'1.0'] for i in range(1000)]})
    return route(r)
ALL=['cvd','tk','oi','ls','fund','liq','book']
for name,(w,h,mob),look in [('desk',(1360,900,False),'grey'),('phone',(390,820,True),'black')]:
    ctx=b.new_context(viewport={'width':w,'height':h},is_mobile=mob,has_touch=mob,device_scale_factor=2 if mob else 1); ctx.route('**/*',route2); pg=ctx.new_page(); pg.on('pageerror',lambda e:print('PAGEERR',e))
    pg.goto('file://'+HERE+'/hook.html')
    md={k:True for k in ALL}; md.update({'lsTopA':True})
    pg.evaluate(f"localStorage.clear(); localStorage.setItem('smc.fresh','true'); localStorage.setItem('smc.theme', JSON.stringify('{look}')); localStorage.setItem('smc.tf', JSON.stringify('1h')); localStorage.setItem('smc.md', JSON.stringify({json.dumps(md)})); localStorage.setItem('smc.ind', JSON.stringify({json.dumps(ALL)})); localStorage.setItem('smc.legFold', 'false')")
    pg.reload(); pg.wait_for_timeout(2500)
    r=pg.evaluate("""(()=>{const B=__s.bars, v=__md.vals, n=B.length, cnt=a=>a?a.filter(x=>x!=null&&(typeof x==='object'&&'time' in x?x.close!=null:true)).length:0;
      return {n, bands:Object.keys(__s.bands), sum:+Object.values(__s.bands).reduce((a,b)=>a+b.h,0).toFixed(3), k:__s.bandK,
        cvd:cnt(v.cvd), cvdLast:v.cvd&&+v.cvd[n-1].close.toFixed(1), tk:cnt(v.tk), oi:cnt(v.oi), oiLast:v.oi&&v.oi[n-1].close, oiPrev:v.oi&&v.oi[n-2].close,
        top:cnt(v.ls.top), topA:cnt(v.ls.topA), glob:cnt(v.ls.glob), fund:cnt(v.fund), fundLive:v.fund?v.fund.filter(x=>x&&x.live).length:0,
        book:cnt(v.book), liq:cnt(v.liq), oiNow:__md.oiNow&&__md.oiNow.v, est:__md.fundEst}})()""")
    print(name, json.dumps(r))
    # 30 days of 1h snapshots = 720 candles with OI; the open candle takes the live OI
    print(' oi ~720', 700<=r['oi']<=722, '· live last', r['oiLast']==101234.5, '· cvd all', r['cvd']==r['n'], '· funding live bars', r['fundLive'])
    # inject a few liquidations into this minute and the hour before, then redraw
    pg.evaluate("""(()=>{const L=__md.live, m=Math.floor(Date.now()/60000)*60+(__s.bars.at(-1).time-Math.floor(__s.bars.at(-1).time/3600)*3600===0?0:0);
      const t=Math.floor(Date.now()/60000)*60 + (__s.bars.at(-1).time - (Math.floor((Date.now()/1000)/3600)*3600));
      L.liq.set(t, [250000, 40000]); L.liq.set(t-3600, [0, 1200000]); L.cov.push([t-7200, t]); __mdRefresh(); })()""")
    pg.wait_for_timeout(300)
    vals=pg.eval_on_selector_all('#bandLegs .ind-row', "rs=>rs.map(r=>r.dataset.ind+': '+(r.querySelector('.val')?r.querySelector('.val').textContent:''))")
    for v in vals: print('  ', v)
    pg.screenshot(path=f'md_{name}.png')
    for ind in ['oi','fund','liq']:
        pg.evaluate(f"__ind('{ind}')"); pg.wait_for_timeout(250)
        if ind=='oi': pg.screenshot(path=f'md_set_{ind}_{name}.png')
        print('  note', ind, pg.inner_text(f'#{ind}Note')[:160].replace('\n',' '))
    ctx.close()
print('endpoints', sorted(set(seen)))
b.close(); pw.stop()
# options and the indicator list
pw=sync_playwright().start(); b=pw.chromium.launch(executable_path=os.environ.get('CHROME') or None,args=['--no-sandbox'])
ctx=b.new_context(viewport={'width':1360,'height':900}); ctx.route('**/*',route2); pg=ctx.new_page(); pg.on('pageerror',lambda e:print('PAGEERR',e))
pg.goto('file://'+HERE+'/hook.html')
pg.evaluate("localStorage.clear(); localStorage.setItem('smc.fresh','true'); localStorage.setItem('smc.tf', JSON.stringify('1h'))"); pg.reload(); pg.wait_for_timeout(1500)
pg.click('#setToggle')
pg.wait_for_timeout(300)
cats=pg.eval_on_selector_all('#indList .ind-cat','e=>e.map(x=>x.textContent)')
print('list cats', cats)
# add OI and CVD from the list
for nm in ['Открытый интерес','CVD — накопленная дельта']:
    pg.locator('#indList button', has_text=nm).first.click(); pg.wait_for_timeout(200)
pg.keyboard.press('Escape'); pg.wait_for_timeout(800)
print('added', pg.evaluate("JSON.parse(localStorage.getItem('smc.ind'))"), 'bands', pg.evaluate("Object.keys(__s.bands)"))
# options
pg.evaluate("__ind('cvd')"); pg.select_option('#cvdView','bars'); pg.select_option('#cvdReset','day'); pg.wait_for_timeout(200)
print('cvd bars day', pg.evaluate("(()=>{const v=__md.vals.cvd,B=__s.bars; let resets=0; for(let i=1;i<B.length;i++) if(Math.floor(B[i].time/86400)!==Math.floor(B[i-1].time/86400)&&v[i].open!==0) resets++; return {resetsWrong:resets, first:v[0].open}})()"))
pg.evaluate("__ind('oi')"); pg.select_option('#oiUnit','usd'); pg.select_option('#oiView','line'); pg.wait_for_timeout(200)
print('oi usd', pg.evaluate("(()=>{const v=__md.vals.oi; return [Math.round(v.at(-2).close/1e6)+'M', v.at(-1).close]})()"), pg.inner_text('#bandLegs [data-ind=oi] .val'))
# a level drawn on the OI panel keeps OI values
pg.evaluate("document.getElementById('setClose').click()")
box=pg.locator('#chart').bounding_box(); bnd=pg.evaluate("__s.bands.oi"); H=box['height']-pg.evaluate("__c.timeScale().height()")
y=box['y']+H*(bnd['top']+bnd['h']*0.5)
pg.evaluate("document.querySelector('[data-tool=h]').click()"); pg.mouse.click(box['x']+box['width']*0.5, y); pg.wait_for_timeout(300)
d=pg.evaluate("__s.drawings.at(-1)"); print('level on OI panel:', d and d.get('type'), d and d.get('band'), d and round(d['p1']['p']/1e9,2), 'B$')
pg.screenshot(path='md_opts_desk.png')
ctx.close(); b.close(); pw.stop()
