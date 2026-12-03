import time, math, random
def consistent():
    random.seed(7)
    H=3600; n=6000
    now=int(time.time())//H*H
    p=60000.0; h1=[]
    for i in range(n):
        t=(now-(n-1-i)*H)*1000
        o=p; c=o*math.exp(random.gauss(0,0.006)); p=c
        h1.append([t,o,max(o,c)*1.002,min(o,c)*0.998,c])
    def agg(rows,k):
        out=[];cur=None
        for r in rows:
            b=(r[0]//(k*H*1000))*(k*H*1000)
            if cur is None or cur[0]!=b:
                if cur: out.append(cur)
                cur=[b,r[1],r[2],r[3],r[4]]
            else:
                cur[2]=max(cur[2],r[2]);cur[3]=min(cur[3],r[3]);cur[4]=r[4]
        out.append(cur);return out
    def fmt(rows,step):
        out=[]; rr=random.Random(step)
        for r in rows:
            v=rr.uniform(300,3000)*(step/3600); tb=v*rr.uniform(0.35,0.65)
            out.append([r[0],str(r[1]),str(r[2]),str(r[3]),str(r[4]),str(round(v,3)),r[0]+step*1000-1,"1",int(v*40),str(round(tb,3)),"1","0"])
        return out
    return {'1h':fmt(h1,H),'4h':fmt(agg(h1,4),4*H),'1d':fmt(agg(h1,24),86400)}
