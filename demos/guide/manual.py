"""Compose a recorded take into a calm, manual-style clip.

The look follows the README tour (backdrop, framed window, keycaps, captions)
without the camera shake: the camera stays still unless a take asks it to
lean in, and a mode badge shows the editing mode read from the status line.
"""
import sys; sys.dont_write_bytecode=True
import json, base64, os
from pathlib import Path
if __name__=="__main__":     # a take's terminal size, which kit reads as it loads
    size=json.loads((Path(__file__).resolve().parent/f"{sys.argv[1]}.json").read_text()).get("size",[80,22])
    os.environ.update(COLS=str(size[0]),ROWS=str(size[1]))
from kit import *
HERE=lab.HERE; FPS=30
WH=868; WW=round(WH*TW/TH); WX=(W-WW)/2; WY=30     # the window at rest
BAND=WY+WH+22                                        # top of the caption band
MODES={"NOR":("Normal",LAV),"INS":("Insert",GRN),"SEL":("Select",COP),"REP":("Replace",ROSE),
       "CMD":("Command",(214,190,110)),"DEL":("Delete",(232,150,112)),"TER":("Terminal",(110,190,200)),"TRM":("Terminal",(110,190,200))}

class Take:
    def __init__(self,name):
        d=json.loads((HERE/f"{name}.json").read_text()); self.d=d
        self.term=Term(lab.options()); self.term.feed(base64.b64decode(d["pre"])); self.term.paint()
        self.ev=d["trace"]; self.i=0
    def at(self,t):
        ch=False
        while self.i<len(self.ev) and self.ev[self.i][0]<=t: self.term.feed(base64.b64decode(self.ev[self.i][1])); self.i+=1; ch=True
        if ch: self.term.paint()
        return self.term.img
    def mode(self):
        row=self.term.screen.display[lab.ROWS-2].strip()
        tok=row.split("│")[0].strip() if row else ""
        return MODES.get(tok[:3].upper()) if tok else None

def camera(t,keys):
    """keys: [[t, zoom, fx, fy]] with fx, fy the window point kept at the centre (0..1)."""
    k=[[0,1,.5,.5]]+keys
    for a,b in zip(k,k[1:]):
        if t<=b[0]: break
    else: a=b=k[-1]
    u=smooth(span(t,a[0],b[0])) if b[0]>a[0] else 1
    z,fx,fy=(p+(q-p)*u for p,q in zip(a[1:],b[1:]))
    w,h=WW*z,WH*z; cx,cy=WX+WW*fx,WY+WH*fy
    x,y=W/2-fx*w if z>1 else WX,(WY+WH/2)-fy*h if z>1 else WY
    if z>1:   # keep the zoomed window covering the frame where the band is not
        x=min(WX,max(WX+WW-w,W/2-fx*w)); y=min(WY,max(WY+WH-h,WY+WH/2-fy*h))
    return x,y,w,h

@functools.lru_cache(64)
def badge(name,col):
    lab_=text("MODE",24,MUT,"Bold"); t=text(name,40,(14,20,24),"ExtraBold")
    pill=rrect(t.width+44,64,32,col+(255,)); pill.alpha_composite(t,(22,(64-t.height)//2))
    im=Image.new("RGBA",(lab_.width+14+pill.width,64),(0,0,0,0))
    im.alpha_composite(lab_,(0,(64-lab_.height)//2)); im.alpha_composite(pill,(lab_.width+14,0)); return im

@functools.lru_cache(64)
def stepnum(n,col):
    im=rrect(56,56,28,col+(255,)); t=text(str(n),34,(14,20,24),"ExtraBold")
    im.alpha_composite(t,((56-t.width)//2,(56-t.height)//2-1)); return im

KEYS=.9                    # keycaps at 90% of the README tour's size
BADGEW=max(badge(n,c).width for n,c in MODES.values())
def chipw(cues,a,b):
    """Widest keycaps shown while a caption is up, so the caption can make room."""
    ws=[keycaps(c["key"]).width*KEYS for c in cues if a-1<=c["t"]<b]
    return max(ws,default=0)

def highlight(fr,cam,box,v):
    """A soft ring around terminal cells (x0, y0, x1, y1), inclusive."""
    if v<=0: return
    x,y,w,h=cam; x0,y0,x1,y1=box
    X0=x+(PX+x0*CWd)/TW*w-10; Y0=y+(PY+y0*CHt)/TH*h-1; X1=x+(PX+(x1+1)*CWd)/TW*w+10; Y1=y+(PY+(y1+1)*CHt)/TH*h+3
    ov=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov)
    d.rounded_rectangle((X0,Y0,X1,Y1),14,outline=(250,214,120,round(235*v)),width=5)
    fr.paste(ov.convert("RGB"),(0,0),ov.getchannel("A"))

def pointer_at(ptr,t):
    """Where the mouse pointer is at t, in 1-based cells, and whether a button is down; None when hidden."""
    if not ptr or t<ptr[0][0]-.4 or t>ptr[-1][0]+.8: return None
    for a,b in zip(ptr,ptr[1:]):
        if a[0]<=t<b[0]:
            u=(t-a[0])/(b[0]-a[0]) if b[0]>a[0] else 1
            return a[1]+(b[1]-a[1])*u,a[2]+(b[2]-a[2])*u,a[3]
    q=ptr[0] if t<ptr[0][0] else ptr[-1]
    return q[1],q[2],q[3]

def draw_pointer(fr,cam,at):
    """The pointer's tip sits in the middle of the cell the gesture names."""
    x,y,w,h=cam; cx,cy,down=at
    X=x+(PX+(cx-.5)*CWd)/TW*w; Y=y+(PY+(cy-.5)*CHt)/TH*h
    if down:
        ov=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(ov).ellipse((X-26,Y-26,X+26,Y+26),fill=(250,214,120,90))
        fr.paste(ov.convert("RGB"),(0,0),ov.getchannel("A"))
    fr.paste(POINTER.convert("RGB"),(round(X-4),round(Y-4)),POINTER.getchannel("A"))

def render(name,out=None,only=None):
    tk=Take(name); d=tk.d; meta=d["meta"]; steps=d["steps"]; cues=d["cues"]; hls=d.get("hl",[]); cams=d.get("cam",[])
    INTRO=meta.get("intro",1.2); DUR=d["dur"]; N=round(DUR*FPS)
    back=backdrop(meta.get("tint",LAV) if isinstance(meta.get("tint"),tuple) else tuple(meta.get("tint",LAV)))
    head=text(meta["title"],60,(235,242,239)); sub=text(meta.get("sub",""),40,MUT,"Medium") if meta.get("sub") else None
    enc=None
    if only is None:
        enc=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-an","-c:v","libx264","-preset","veryfast","-crf","8",
          "-vf","scale=out_color_matrix=bt709:out_range=tv","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709",str(HERE/(out or f"{name}.mkv"))],stdin=subprocess.PIPE)
    mode_prev=None; mode_cur=None; mode_since=-9
    for n in range(N):
        t=n/FPS; img=tk.at(t); md=tk.mode()
        if md!=mode_cur: mode_prev,mode_cur,mode_since=mode_cur,md,t
        if only is not None and n not in only: continue
        fr=back.copy()
        soft=max(1-smooth(span(t,INTRO-.45,INTRO)),smooth(span(t,DUR-.65,DUR-.3)))
        cam=camera(t,cams)
        place_window(fr,img,*cam,t,dim=.6*soft,blur=7*soft)
        # band: the clip's subject, then the current step
        bt=fr.copy(); bm=Image.new("L",(W,H),0); ImageDraw.Draw(bm).rectangle((0,BAND-4,W,H),fill=255); fr.paste(back,(0,0),bm)
        cur=[s for s in steps if s["t"]<=t]
        if cur:
            s=cur[-1]; i=len(cur); v=window(t,s["t"],next((q["t"] for q in steps[i:]),DUR-.3),.3,.2)
            o=(1-outc(span(t,s["t"],s["t"]+.3)))*24
            col=LAV
            if s.get("n"): put(fr,stepnum(s["n"],col),96,BAND+58+o,v,1,(0,.5)); x=96+56+24
            else: x=96
            room=W-96-BADGEW-36-chipw(cues,s["t"],next((q["t"] for q in steps[i:]),DUR))-40-x
            sz=48
            while sz>32 and text(s["text"],sz,FG,"Bold").width>room: sz-=2
            put(fr,text(s["text"],sz,FG,"Bold"),x,BAND+58+o,v,1,(0,.5))
        # mode badge, bottom right
        outro=t>DUR-.7
        if mode_cur and t>INTRO-.3 and not outro:
            k=cl((t-mode_since)/.25); name_,col=mode_cur
            if mode_prev and k<1: col=mixc(mode_prev[1],col,k)
            put(fr,badge(name_,col),W-96,BAND+58,cl((t-INTRO+.3)/.3),1+.12*math.exp(-(t-mode_since)*12) if mode_since>INTRO else 1,(1,.5))
            bx=W-96-badge(name_,mode_cur[1]).width-36
        else: bx=W-96
        # keycaps of the latest key, just left of the badge
        past=[c for c in cues if c["t"]<=t]
        if past and not outro:
            c=past[-1]; dt=t-c["t"]; life=c.get("life",1.6)
            if dt<=life:
                kc=keycaps(c["key"]); sc=KEYS
                put(fr,kc,bx,BAND+58,(1-smooth(span(dt,life-.25,life)))*cl(dt/.06+.4),sc*(1+.18*math.exp(-dt*14)),(1,.5))
        for h_ in hls:
            box=h_.get("box")
            if h_.get("find"):
                row=h_["row"]%lab.ROWS; line=tk.term.screen.display[row]; i=line.find(h_["find"])
                box=(i,row,i+len(h_["find"])-1,row) if i>=0 else None
            if box: highlight(fr,cam,box,window(t,h_["t0"],h_["t1"],.3,.3))
        at=pointer_at(d.get("ptr",[]),t)
        if at and soft==0: draw_pointer(fr,cam,at)
        # title card over the softened window
        if soft>0:
            v=1-smooth(span(t,INTRO-.6,INTRO-.35)) if t<DUR/2 else smooth(span(t,DUR-.35,DUR-.1))
            if sub:
                put(fr,head,W/2,WY+WH/2-34,v,1,(.5,.5)); put(fr,sub,W/2,WY+WH/2+38,v,1,(.5,.5))
            else: put(fr,head,W/2,WY+WH/2,v,1,(.5,.5))
        if enc: enc.stdin.write(fr.tobytes())
        else: fr.save(HERE/f"{name}_{n:04d}.png")
    if enc: enc.stdin.close(); enc.wait()

if __name__=="__main__":
    name=sys.argv[1]
    if len(sys.argv)>2: render(name,only={round(float(a)*FPS) for a in sys.argv[2:]})
    else: render(name)
