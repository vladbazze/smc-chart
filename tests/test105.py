import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE)
# 105: after a finger lifts, no crosshair price tag stays on the price scale (only while the finger is down)
src=open('test82.py').read().split("    for name,(w,h,mob)")[0].replace("with sync_playwright() as pw:","pw=sync_playwright().start()\nif True:")
exec(src)
ctx=b.new_context(viewport={'width':390,'height':820},is_mobile=True,has_touch=True,device_scale_factor=1); ctx.route('**/*',route); pg=ctx.new_page(); pg.on('pageerror',lambda e:print('PAGEERR',e))
pg.goto('file://'+HERE+'/hook.html'); pg.evaluate("localStorage.clear(); localStorage.setItem('smc.tf', JSON.stringify('1h'))"); pg.reload(); pg.wait_for_timeout(1500)
cdp=ctx.new_cdp_session(pg); box=pg.locator('#chart').bounding_box(); X,Y=box['x'],box['y']; W=pg.evaluate("__c.timeScale().width()")
def touch(kind, pts): cdp.send('Input.dispatchTouchEvent', {'type':kind,'touchPoints':[{'x':x,'y':y} for x,y in pts]})
# count the tag's dark pixels (#131722) in the price scale column around y
def tag_px(y):
    import io; from PIL import Image
    im=Image.open(io.BytesIO(pg.screenshot(clip={'x':X+W+2,'y':y-12,'width':box['width']-W-4,'height':24}))).convert('RGB')
    return sum(1 for p in im.get_flattened_data() if abs(p[0]-0x13)<6 and abs(p[1]-0x17)<6 and abs(p[2]-0x22)<6)
x,y=X+150,Y+300
pg.evaluate("(() => { window.__lab=[]; const o=CanvasRenderingContext2D.prototype.fillRect; CanvasRenderingContext2D.prototype.fillRect=function(a,b,c,d){ if(this.fillStyle==='#131722'||this.fillStyle==='#000000'||this.fillStyle==='#d1d4dc') window.__lab.push(Math.round(b)); return o.apply(this,arguments); }; })()")
pg.touchscreen.tap(x,y); pg.wait_for_timeout(100)
# the phone case: the chart keeps its last crosshair point after the finger is gone
pg.evaluate("__s.hoverXY={x:150,y:300}; window.__lab=[]"); pg.wait_for_timeout(300)
print('tag drawn with no finger down:', len(pg.evaluate("window.__lab"))>0)
touch('touchStart',[(x,y)]); pg.evaluate("__s.hoverXY={x:150,y:300}; window.__lab=[]"); pg.wait_for_timeout(300)
print('tag drawn while the finger is down:', len(pg.evaluate("window.__lab"))>0)
touch('touchEnd',[])
ctx.close(); b.close(); pw.stop()
