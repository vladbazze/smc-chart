import os, sys, json, time
from urllib.parse import urlparse, parse_qs
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE)
# 126: the market data panels on REAL Binance data (BTCUSDT 4H, fetched 17 Dec 2026 08:18 UTC, fixtures/btc_4h_real.json)
src=open('test82.py').read().split("    for name,(w,h,mob)")[0].replace("with sync_playwright() as pw:","pw=sync_playwright().start()\nif True:")
exec(src)
R=json.load(open('fixtures/btc_4h_real.json'))
SH=int((time.time()-R['now'])//14400*14400)   # keep the data's place against the clock
def sh(t): return t+SH
def route3(r):
    u=r.request.url; q=parse_qs(urlparse(u).query); H={'access-control-allow-origin':'*'}
    js=lambda o: r.fulfill(body=json.dumps(o),content_type='application/json',headers=H)
    end=int(q['endTime'][0])/1000 if 'endTime' in q else 1e12
    if '/klines' in u and q.get('interval',[''])[0]=='4h':
        rows=[[sh(k[0])*1000,str(k[1]),str(k[2]),str(k[3]),str(k[4]),str(k[5]),sh(k[0])*1000+14399999,'0',k[7],str(k[6]),'0','0'] for k in R['kl'] if sh(k[0])<=end]
        return js(rows[-int(q.get('limit',['500'])[0]):])
    if 'openInterestHist' in u: return js([{'symbol':'BTCUSDT','sumOpenInterest':str(x[1]),'sumOpenInterestValue':str(x[2]),'timestamp':sh(x[0])*1000} for x in R['oi'] if sh(x[0])<=end][-int(q['limit'][0]):])
    if 'topLongShortPositionRatio' in u: return js([{'longShortRatio':str(x[1]),'timestamp':sh(x[0])*1000} for x in R['top'] if sh(x[0])<=end][-int(q['limit'][0]):])
    if 'globalLongShortAccountRatio' in u: return js([{'longShortRatio':str(x[1]),'timestamp':sh(x[0])*1000} for x in R['glob'] if sh(x[0])<=end][-int(q['limit'][0]):])
    if 'fundingRate' in u: return js([{'fundingRate':str(x[1]),'fundingTime':sh(x[0])*1000} for x in R['fr'] if sh(x[0])<=end][-int(q['limit'][0]):])
    if 'premiumIndex' in u: return js({'lastFundingRate':str(R['pi'][0]),'nextFundingTime':sh(R['pi'][1])*1000,'markPrice':'45190'})
    if '/openInterest' in u: return js({'openInterest':str(R['oin']),'time':int(time.time()*1000)})
    if 'ticker/24hr' in u and 'symbol' in q: return js({'openPrice':'44020.3','lastPrice':'45190.8'})
    return route(r)
for name,(w,h,mob),look,panels in [('desk',(1360,900,False),'grey',['cvd','tk','oi','ls','fund']),('phone',(390,820,True),'black',['oi','ls','fund'])]:
    ctx=b.new_context(viewport={'width':w,'height':h},is_mobile=mob,has_touch=mob,device_scale_factor=2 if mob else 1); ctx.route('**/*',route3); pg=ctx.new_page(); pg.on('pageerror',lambda e:print('PAGEERR',e))
    pg.goto('file://'+HERE+'/hook.html')
    md={k:True for k in panels}
    pg.evaluate(f"localStorage.clear(); localStorage.setItem('smc.fresh','true'); localStorage.setItem('smc.theme', JSON.stringify('{look}')); localStorage.setItem('smc.tf', JSON.stringify('4h')); localStorage.setItem('smc.md', JSON.stringify({json.dumps(md)})); localStorage.setItem('smc.ind', JSON.stringify({json.dumps(panels)})); localStorage.setItem('smc.legFold','false')")
    pg.reload(); pg.wait_for_timeout(2500)
    pg.evaluate("__c.timeScale().setVisibleLogicalRange({from: __s.bars.length-120, to: __s.bars.length+4})"); pg.wait_for_timeout(400)
    vals=pg.eval_on_selector_all('#bandLegs .ind-row', "rs=>rs.map(r=>r.dataset.ind+': '+(r.querySelector('.val')?r.querySelector('.val').textContent:''))")
    print(name, vals)
    # the candle 04:00–08:00 UTC closed at 08:00: OI and the ratios of the 08:00 snapshot
    print(' closed candle', pg.evaluate("(()=>{const v=__md.vals,n=__s.bars.length;return {oi:v.oi[n-2].close, top:v.ls.top&&v.ls.top[n-2], glob:v.ls.glob&&v.ls.glob[n-2], fund:v.fund[n-2], tk:v.tk&&+v.tk[n-2].toFixed(4)}})()"))
    pg.screenshot(path=f'md_real_{name}.png')
    ctx.close()
b.close(); pw.stop()
