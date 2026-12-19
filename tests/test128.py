import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE)
# 128: the fractal search compares whole candles in their box, the height and the pace (time-warped analogs).
# The list says the analog's height and pace; a slower / faster analog is shown stretched to our candles
# (step = TF × N / M, anchor = its last matched candle); «подогнать» scales it to our height (k = 1 / amp).
src=open('test82.py').read().split("    for name,(w,h,mob)")[0].replace("with sync_playwright() as pw:","pw=sync_playwright().start()\nif True:")
exec(src)
ctx=b.new_context(viewport={'width':1360,'height':860}); ctx.route('**/*',route); pg=ctx.new_page(); pg.on('pageerror',lambda e:print('PAGEERR',e))
pg.goto('file://'+HERE+'/hook.html'); pg.evaluate("localStorage.clear(); localStorage.setItem('smc.fresh','true'); localStorage.setItem('smc.tf', JSON.stringify('1h'))"); pg.reload(); pg.wait_for_timeout(1500)
pg.evaluate("document.getElementById('frToggle').click()"); pg.wait_for_timeout(200)
pg.fill('#frN','60'); pg.fill('#frH','30'); pg.click('#frRun'); pg.wait_for_timeout(4000)
items=pg.eval_on_selector_all('#frList .fr-item', "e=>e.map(x=>x.innerText.replace(/\\n/g,' | '))")
for it in items: print(' ', it)
print('fit lines', sum('высота тогда ×' in t and 'время ×' in t for t in items), 'of', len(items))
res=pg.evaluate("__fr.results.map(x=>({M:x.M, sp:x.sp, amp:x.amp, s:x.s, e:x.e, n:x.ohlc.length}))")
print('amps within ±25%', all(0.74 <= x['amp'] <= 1.35 for x in res), '· paces', sorted(set(round(x['sp'],2) for x in res)))
ov=[ (a,b) for i,a in enumerate(res) for b in res[i+1:] if min(a['e'],b['e'])-max(a['e']-a['M'],b['e']-b['M']) >= 0.5*min(a['M'],b['M'])]
print('no place twice', not ov)
idx=next((i for i,x in enumerate(res) if abs(x['sp']-1) > 0.01), 0)
pg.locator('#frList .fr-item').nth(idx).click(); pg.wait_for_timeout(400)
g=pg.evaluate("(()=>{const g=__fr.ghost; return {a:g.a, n:g.bars.length, step:g.step, step0:g.step0, k:g.k}})()")
x=res[idx]
print('ghost a = M-1', g['a']==x['M']-1, '· step = 3600*60/M', g['step']==round(3600*60/x['M']), '· step0 same', g['step0']==g['step'], '· k', g['k'])
# the stretched candles keep even spacing between ours (exact x, not floored to a candle)
dx=pg.evaluate("(()=>{const h=__bph(__fr.ghost); return h ? h.map(p=>p.k) : null})()")
print('handles', dx)
pg.screenshot(path='fr_pace_desk.png')
pg.click('text=подогнать'); pg.wait_for_timeout(300)
g2=pg.evaluate("__fr.ghost.k")
print('подогнать: k = 1/amp', abs(g2 - 1/x['amp']) < 0.01, round(g2,3))
b.close(); pw.stop()
