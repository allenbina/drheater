# PC simulation of display_map.py with random wiring and polarity. No hardware needed.
# Run: python tools/test_display_map.py
import os, sys, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import display_map as d
def make(txt,leds,w):
    tens,ones,act,on,seg=w; out=[]
    for r in range(8):
        for sel in (tens,ones,d.LED_SEL,None):
            lit=set()
            if sel in (tens,ones): lit={seg[L] for L in d.STD[txt[sel==ones]]}
            elif sel is not None: lit={p for n,p in d.LEDS if n in leds}
            v=0
            for p in range(13):
                if p in (7,8,9): b=act if p==sel else 1-act
                else: b=on if p in lit else 1-on
                v|=b<<p
            out+=[v]*(4 if sel is None else 40)
    return d.histogram(out)[0]
bad=0;used=[]
for s in range(200):
    R=random.Random(s); q=list(range(7));R.shuffle(q);dg=[7,8];R.shuffle(dg)
    w=(dg[0],dg[1],R.randint(0,1),R.randint(0,1),dict(zip('abcdefg',q)))
    rd=[];cfg=None;n=R.randint(60,80)
    while not cfg and len(rd)<15:
        rd.append((str(n),make(str(n),('amber','auto'),w)));cfg,_=d.solve(rd);n-=1
    ok=cfg and all(d.decode(cfg,make(str(k),l,w))==(str(k),l) for k in range(50,90) for l in ((),('auto','amber'),('high','amber')))
    bad+=not ok;used.append(len(rd))
print('failures',bad,'of 200; readings needed',min(used),'to',max(used))
sys.exit(1 if bad else 0)
