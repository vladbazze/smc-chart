import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE)
# 127: a level drawn on 1H from a candle's low starts at that candle's wick on 4H (not between candles)
src=open('test82.py').read().split("    for name,(w,h,mob)")[0].replace("with sync_playwright() as pw:","pw=sync_playwright().start()\nif True:")
exec(src)
ctx=b.new_context(viewport={'width':1360,'height':860}); ctx.route('**/*',route); pg=ctx.new_page(); pg.on('pageerror',lambda e:print('PAGEERR',e))
pg.goto('file://'+HERE+'/hook.html'); pg.evaluate("localStorage.clear(); localStorage.setItem('smc.fresh','true'); localStorage.setItem('smc.tf', JSON.stringify('1h'))"); pg.reload(); pg.wait_for_timeout(1500)
# the lowest 1H candle of the last 2 days that is not the first hour of a 4H candle
t,low=pg.evaluate("(()=>{const B=__s.bars.slice(-48).filter(b=>(b.time/3600)%4!==0); const m=B.reduce((a,b)=>b.low<a.low?b:a); return [m.time,m.low]})()")
pg.click('[data-tf="4h"]'); pg.wait_for_timeout(1500)
pg.evaluate(f"__s.drawings.push({{id:'lv',type:'hray',p1:{{t:{t},p:{low}}},style:{{color:'#000',width:2}}}}); __c.timeScale().setVisibleLogicalRange({{from:__s.bars.length-60,to:__s.bars.length+5}}); __ui()"); pg.wait_for_timeout(400)
r=pg.evaluate(f"""(()=>{{const B=__s.bars; let i=B.findIndex(b=>b.time<= {t} && b.time+14400>{t});
  const ts=__c.timeScale(); return {{candleX: ts.logicalToCoordinate(i), low4h: B[i].low, level: {low}}}}})()""")
hx=pg.evaluate("(()=>{const h=document.createElement('canvas'); return null})()")
print('4H candle containing the 1H low:', r)
x0=pg.evaluate(f"""(()=>{{const c=document.getElementById('overlay'), k=c.width/c.clientWidth, y=Math.round(__ser.priceToCoordinate({low})*k), g=c.getContext('2d').getImageData(0,y-1,c.width,3).data;
  for(let x=0;x<c.width;x++) for(let r=0;r<3;r++){{const a=g[(r*c.width+x)*4+3]; if(a>150) return x/k;}} return null}})()""")
print('line starts at x', x0, '· candle x', r['candleX'], '· on the wick:', x0 is not None and abs(x0-r['candleX'])<6)
pg.screenshot(path='lvl_4h.png', clip={'x':0,'y':40,'width':1360,'height':800})
b.close(); pw.stop()
