import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE)
# 130: the highest high and the lowest low among the candles on screen: a faint caption at the wick (over the high,
# under the low), never past the price scale, following scrolls and zooms; off / on in «Оформление».
src=open('test82.py').read().split("    for name,(w,h,mob)")[0].replace("with sync_playwright() as pw:","pw=sync_playwright().start()\nif True:")
exec(src)
CHECK="""(()=>{const r=__c.timeScale().getVisibleLogicalRange(), b=__s.bars, n=b.length, W=__c.timeScale().width();
  const i0=Math.max(0,Math.ceil(r.from)), i1=Math.min(n-1,Math.floor(r.to)); let hi=-1/0, lo=1/0;
  for(let i=i0;i<=i1;i++){hi=Math.max(hi,b[i].high); lo=Math.min(lo,b[i].low);}
  const h=__s.hilo; if(!h) return null;
  const fits=x=> x ? (x.right ? x.x+3+x.w<=W : x.x-3-x.w>=0) : null;
  return {hiOk: h.hi && h.hi.p===hi, loOk: h.lo && h.lo.p===lo, hiTxt: h.hi&&h.hi.text, loTxt: h.lo&&h.lo.text,
    hiAbove: h.hi&&h.hi.above, loBelow: h.lo&&!h.lo.above, fits:[fits(h.hi),fits(h.lo)], sides:[h.hi&&h.hi.right,h.lo&&h.lo.right]};})()"""
for name,(w,h,mob) in {'desk':(1360,860,False),'phone':(390,820,True)}.items():
    ctx=b.new_context(viewport={'width':w,'height':h},is_mobile=mob,has_touch=mob,device_scale_factor=2)
    ctx.route('**/*',route); pg=ctx.new_page(); pg.on('pageerror',lambda e:print('PAGEERR',e))
    pg.goto('file://'+HERE+'/hook.html'); pg.evaluate("localStorage.clear(); localStorage.setItem('smc.fresh','true'); localStorage.setItem('smc.tf', JSON.stringify('1h'))"); pg.reload(); pg.wait_for_timeout(1500)
    print(name, 'default', pg.evaluate(CHECK))
    # zoom into an older stretch: the marks follow what is on screen
    pg.evaluate("(()=>{const n=__s.bars.length; __c.timeScale().setVisibleLogicalRange({from:n-400,to:n-330});})()"); pg.wait_for_timeout(300)
    print(' older stretch', pg.evaluate(CHECK))
    hl=pg.evaluate("__s.hilo"); off=pg.evaluate("(()=>{const r=document.getElementById('chart').getBoundingClientRect(); return [r.left, r.top]})()")
    shot=lambda x,path: pg.screenshot(path=path, clip={'x':max(0,int(off[0]+x['x']-(150 if x['right'] else 60))),'y':max(0,int(off[1]+x['y']-45)),'width':210,'height':90})
    for k in ['hi','lo']:
        if hl[k]: shot(hl[k], f'hilo_{name}_{k}.png')
    for look in ['grey','black']:
        pg.evaluate(f"document.querySelector('#themeSeg button[data-theme=\"{look}\"]').click()"); pg.wait_for_timeout(200)
        shot(pg.evaluate("__s.hilo.hi"), f'hilo_{name}_{look}.png')
    pg.evaluate("document.querySelector('#themeSeg button[data-theme=\"std\"]').click()")
    pg.evaluate("document.getElementById('themeBtn').click()"); pg.wait_for_timeout(200)
    pg.click('#hiloMode button[data-h="0"]'); pg.wait_for_timeout(200)
    print(' off:', pg.evaluate("__s.hilo"), pg.evaluate("JSON.parse(localStorage.getItem('smc.bg')).hl"), pg.evaluate("[...document.querySelectorAll('#hiloMode button')].map(b=>b.getAttribute('aria-pressed'))"))
    pg.click('#hiloMode button[data-h="1"]'); pg.wait_for_timeout(200)
    print(' on again:', pg.evaluate("!!__s.hilo && !!__s.hilo.hi"))
    # scrolled to the newest candle at the right edge: the caption turns left, away from the price scale
    pg.evaluate("(()=>{const n=__s.bars.length; const b=__s.bars; let k=n-1; __c.timeScale().setVisibleLogicalRange({from:n-60,to:n-0.6});})()"); pg.wait_for_timeout(300)
    print(' at the right edge', pg.evaluate(CHECK))
    if name=='phone': pg.screenshot(path='hilo_phone_full.png')
    ctx.close()
b.close(); pw.stop()
