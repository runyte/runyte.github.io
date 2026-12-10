"""Play timed keys and mouse gestures into a real terminal-edition Runyte; save a trace."""
import sys; sys.dont_write_bytecode=True
import os, json, time, select, base64, importlib.util, math
import fixture
HERE=fixture.HERE
REPO=os.environ["RUNYTE_REPO"]           # an editor checkout, for skills/runyte-demo-videos
spec=importlib.util.spec_from_file_location("rec",REPO+"/skills/runyte-demo-videos/scripts/record.py"); rec=importlib.util.module_from_spec(spec); spec.loader.exec_module(rec)
Base=rec.capture_driver.Capture
F=os.environ.get("FONT_PREFIX","/usr/share/fonts/TTF/JetBrainsMonoNerdFontMono-")   # JetBrains Mono Nerd Font Mono, any weight suffix follows
COLS,ROWS=int(os.environ.get('COLS',80)),int(os.environ.get('ROWS',22))
CW="\x17"
def options(root=None,args=(),cols=COLS,rows=ROWS):
    root=root or HERE
    return rec.parser().parse_args(["--binary",str(root/"run.sh"),"--cwd",str(HERE),"--config",str(root/"settings/config.yaml"),
      "--font",F+"Medium.ttf","--bold-font",F+"Bold.ttf","--italic-font",F+"MediumItalic.ttf","--bold-italic-font",F+"BoldItalic.ttf",
      "--columns",str(cols),"--rows",str(rows),"--font-size","40","--cell-width","24","--cell-height","52",
      "--background","#0F191F","--foreground","#C6D5CF","--steps","-","--output","x.mp4",*(f"--arg={a}" for a in args)])
def sgr58(s):
    p=s[2:-1].split(";"); out=[]; i=0
    while i<len(p):
        n={"2":5,"5":3}.get(p[i+1] if i+1<len(p) else "",1) if p[i] in ("38","48","58") else 1
        if p[i]!="58" and not p[i].startswith("58:"): out+=p[i:i+n]
        i+=n
    return "\x1b["+";".join(out)+"m"
def fix_stream(c):
    """pyte does not know SGR 58 (underline colour) and would read its arguments as colours."""
    raw=c.stream.feed
    def feed(s):
        if s[:2]=="\x1b[" and s[-1]=="m" and "58" in s:
            s=sgr58(s)
            if s=="\x1b[m": return
        raw(s)
    c.stream.feed=feed
class Cap(Base):
    live=False
    def __init__(self,o): self.pre=[]; self.trace=[]; super().__init__(o)
    def feed(self,data):
        if self.live: self.trace.append([time.monotonic()-self.t0,base64.b64encode(data).decode()])
        else: self.pre.append(data); super().feed(data)
    # ---- setup helpers
    def k(self,s,w=.25): self.write(s); self.pump(w)
    def cmd(self,s,w=.3): self.action({"op":"command","text":s,"wait":w})
    def m(self,x,y,b=0,rel=False,w=.12): self.action({"op":"mouse","x":x,"y":y,"button":b,"release":rel,"wait":w})
    def click(self,x,y): self.m(x,y); self.m(x,y,0,True)
    def drag(self,x0,y0,x1,y1): self.m(x0,y0); self.m(x1,y1,32); self.m(x1,y1,0,True,.3)
    def frame(self,tag):
        rows=self.screen.display
        for y,r in enumerate(rows):
            x=r.find("┌ "+tag)
            if x>0 and y>0:
                r2=r.find("┐",x); y2=y+1
                while rows[y2][x]!="└": y2+=1
                return x+1,y+1,r2+1,y2+1
        raise SystemExit("no float "+tag+"\n"+self.text())
    def place(self,tag,l,t,r,b):
        L,T,R,B=self.frame(tag); self.drag(R,B,L+(r-l),T+(b-t))
        L,T,R,B=self.frame(tag); self.drag(L+3,T,l+3,t)
        got=self.frame(tag)
        if got!=(l,t,r,b): print("placed",tag,got,"wanted",(l,t,r,b))
def ease(u): return u*u*(3-2*u)
def keyed(points):
    def f(u):
        n=len(points)-1; i=min(int(u*n),n-1); v=ease(u*n-i); a,b=points[i],points[i+1]
        return a[0]+(b[0]-a[0])*v,a[1]+(b[1]-a[1])*v
    return f
class Score:
    """What happens when, in seconds from the start of the take."""
    def __init__(self): self.ev=[]; self.cues=[]; self.ptr=[]
    def key(self,t,s,chip=None):
        self.ev.append((t,s))
        if chip: self.cues.append({"t":t,"key":chip})
    def keys(self,t,s,dt,chip=None):
        for i,ch in enumerate(s): self.ev.append((t+i*dt,ch))
        if chip: self.cues.append({"t":t,"key":chip})
        return t+len(s)*dt
    def mouse(self,t,x,y,b=0,rel=False): self.ev.append((t,f"\x1b[<{b};{x};{y}{'m' if rel else 'M'}"))
    def at(self,t,x,y,down=0): self.ptr.append([t,x,y,down])
    def drag(self,t0,t1,path,mods=0,hold=0.,chip=None):
        if chip: self.cues.append({"t":t0-.15,"key":chip})
        x,y=path(0); last=(round(x),round(y)); self.mouse(t0,*last,mods); n=int((t1-t0)*60)
        for i in range(n+1):
            u=i/n; x,y=path(u); t=t0+(t1-t0)*u; self.ptr.append([t,x,y,1]); q=(round(x),round(y))
            if q!=last: self.mouse(t,*q,32+mods); last=q
        t1+=hold; self.ptr.append([t1,x,y,1]); self.mouse(t1+.01,*last,mods,True); self.ptr.append([t1+.02,x,y,0])
def play(c,score,dur,out):
    ev=sorted(score.ev,key=lambda e:e[0]); c.live=True; c.t0=time.monotonic(); lag=0
    def until(t):
        while (left:=t-(time.monotonic()-c.t0))>0:
            if select.select([c.fd],[],[],left)[0]:
                d=os.read(c.fd,65536)
                if not d: raise SystemExit("runyte exited")
                c.feed(d)
    for t,s in ev: until(t); lag=max(lag,time.monotonic()-c.t0-t); c.write(s)
    until(dur); c.live=False
    (HERE/out).write_text(json.dumps({"pre":base64.b64encode(b"".join(c.pre)).decode(),"trace":c.trace,"cues":score.cues,"ptr":sorted(score.ptr),"dur":dur}))
    print(out,"lag",round(lag,4),"MB",round(sum(len(x[1]) for x in c.trace)/1e6,2))
