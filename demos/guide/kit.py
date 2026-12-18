"""Shared look: easing, glyph tiles, captions, keycaps, pointer, backdrop."""
import sys; sys.dont_write_bytecode=True
import engine as lab, math, functools, subprocess, re
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
W,H=1920,1080
CWd,CHt=24,52
PX,PY=26,20                    # padding inside the window, in source pixels
TW,TH=lab.COLS*CWd+2*PX,lab.ROWS*CHt+2*PY
BASEW,BASEH=1680,910           # window size on screen at zoom 1
CX,CY=960,491                  # where the camera's focus point sits
BAND=952
FG=(198,213,207); MUT=(120,140,152); BG=(15,25,31); DEEP=(7,11,14)
LAV=(129,144,212); COP=(214,140,104); GRN=(144,220,120); ROSE=(222,110,124)
F=lab.F
@functools.lru_cache(None)
def font(sz,w="ExtraBold"): return ImageFont.truetype(F+w+".ttf",sz)

# ------------------------------------------------------------ easing
def cl(x): return max(0.,min(1.,x))
def smooth(u): u=cl(u); return u*u*u*(u*(6*u-15)+10)
def outc(u): u=cl(u); return 1-(1-u)**3
def outback(u): u=cl(u); s=1.9; u-=1; return 1+u*u*((s+1)*u+s)
def mixc(a,b,k): return tuple(round(x+(y-x)*k) for x,y in zip(a,b))
def span(t,a,b): return cl((t-a)/(b-a))
def window(t,a,b,fin=.28,fout=.2):
    """0..1 visibility of something shown between a and b."""
    return outc(span(t,a,a+fin))*(1-smooth(span(t,b-fout,b)))

# ------------------------------------------------------------ terminal
sgr58=lab.sgr58
@functools.lru_cache(4096)
def fallback(ch,main):
    """A font for a glyph the terminal font lacks, or None when it has it."""
    if ch[0]<"\u2000": return None
    same=lambda f: bytes(f.getmask(ch))==bytes(f.getmask("\U0010fffe")) and f.getbbox(ch)==f.getbbox("\U0010fffe")
    if not same(main): return None
    f=ImageFont.truetype(__import__("os").environ.get("FALLBACK_FONT","/usr/share/fonts/Adwaita/AdwaitaMono-Regular.ttf"),36)
    if same(f): print("no glyph",repr(ch)); return None
    while f.getlength(ch)>CWd+2: f=ImageFont.truetype(f.path,f.size-2)
    return f
class Term(lab.Base):
    def __init__(self,o):
        self.init_screen(o); self.img=Image.new("RGB",(TW,TH),BG); self.tiles={}; self.drawn={}
        # pyte does not know SGR 58 (underline colour) and would read its arguments as colours.
        raw=self.stream.feed
        def feed(s):
            if s[:2]=="\x1b[" and s[-1]=="m" and "58" in s:
                s=sgr58(s)
                if s=="\x1b[m": return
            raw(s)
        self.stream.feed=feed
    def write(self,_): pass
    def tile(self,ch,fg,bg,b,i,u):
        key=(ch,fg,bg,b,i,u); t=self.tiles.get(key)
        if t is None:
            t=Image.new("RGB",(CWd,CHt),bg); d=ImageDraw.Draw(t)
            if ch=="▀": d.rectangle((0,0,CWd,CHt//2-1),fill=fg)
            elif ch in "▁▂▃▄▅▆▇█": d.rectangle((0,CHt-round(CHt*("▁▂▃▄▅▆▇█".index(ch)+1)/8),CWd,CHt),fill=fg)
            elif ch.strip():
                f=("bold_italic_font" if b else "italic_font") if i else ("bold_font" if b else "font")
                fb=fallback(ch,self.fonts["font"])
                if fb: d.text((CWd/2,CHt*.48),ch,font=fb,fill=fg,anchor="mm")
                else: d.text((0,0),ch,font=self.fonts[f],fill=fg)
            if u: d.line((0,CHt-4,CWd,CHt-4),fill=fg,width=2)
            if len(self.tiles)<60000: self.tiles[key]=t
        return t
    def paint(self):
        s=self.screen; A=lab.rec.capture_driver.ANSI; o=self.options
        rgb=lambda v,d: d if v=="default" else "#"+A.get(v,v)
        for y in sorted(s.dirty):
            if y>=s.lines: continue
            row=s.buffer[y]
            for x in range(s.columns):
                c=row[x]; fg,bg=rgb(c.fg,o.foreground),rgb(c.bg,o.background)
                if c.reverse: fg,bg=bg,fg
                key=(c.data,fg,bg,c.bold,c.italics,c.underscore)
                if self.drawn.get((x,y))!=key:
                    self.drawn[x,y]=key; self.img.paste(self.tile(*key),(PX+x*CWd,PY+y*CHt))
        ch=bool(s.dirty); s.dirty.clear(); return ch
    def label(self): return self.screen.display[lab.ROWS-2].split("│")[0].strip()

# ------------------------------------------------------------ sprites
@functools.lru_cache(4096)
def text(s,sz,col,w="ExtraBold"):
    f=font(sz,w); x0,y0,x1,y1=f.getbbox(s); asc,desc=f.getmetrics()
    im=Image.new("RGBA",(max(1,math.ceil(f.getlength(s))+4),asc+desc),col+(0,))
    ImageDraw.Draw(im).text((2,0),s,font=f,fill=col+(255,)); return im
def put(fr,im,x,y,alpha=1.,scale=1.,anchor=(0,0)):
    """Blend an RGBA sprite at x,y (anchor in 0..1 of its size)."""
    if alpha<=.004: return
    if abs(scale-1)>.002: im=im.resize((max(1,round(im.width*scale)),max(1,round(im.height*scale))),Image.BICUBIC)
    m=im.getchannel("A")
    if alpha<.996: m=m.point(lambda v:int(v*alpha))
    fr.paste(im.convert("RGB"),(round(x-im.width*anchor[0]),round(y-im.height*anchor[1])),m)
def rrect(w,h,r,fill,outline=None,lw=0):
    S=3; im=Image.new("RGBA",(w*S,h*S),fill[:3]+(0,))
    ImageDraw.Draw(im).rounded_rectangle((0,0,w*S-1,h*S-1),r*S,fill=fill,outline=outline,width=lw*S)
    return im.resize((w,h),Image.LANCZOS)
@functools.lru_cache(4096)
def pill(s,sz,fg,fill,outline,padx=22,h=64,r=18):
    t=text(s,sz,fg,"Bold"); im=rrect(t.width+2*padx,h,r,fill,outline,2); im.alpha_composite(t,(padx,(h-t.height)//2)); return im
@functools.lru_cache(512)
def keycaps(s):
    """A row of keycaps for a chip such as 'Ctrl-w p'."""
    caps=[]
    for k in s.split(" "):
        t=text(k,38,(232,240,237),"Bold"); w=max(76,t.width+44); im=Image.new("RGBA",(w,88),(0,0,0,0))
        im.alpha_composite(rrect(w,84,16,(6,10,13,255)),(0,4)); im.alpha_composite(rrect(w,78,16,(40,54,64,255),(96,116,130,255),2),(0,0))
        im.alpha_composite(t,((w-t.width)//2,(76-t.height)//2)); caps.append(im)
    out=Image.new("RGBA",(sum(c.width for c in caps)+10*(len(caps)-1)+32,120),(0,0,0,0))
    out.alpha_composite(rrect(out.width,120,26,(8,13,17,225)),(0,0))
    x=16
    for c in caps: out.alpha_composite(c,(x,16)); x+=c.width+10
    return out
def pointer_sprite():
    S=4; im=Image.new("RGBA",(60*S,80*S),(0,0,0,0)); d=ImageDraw.Draw(im)
    p=[(4,4),(4,54),(16,43),(24,62),(33,58),(25,40),(42,40)]; p=[(x*S,y*S) for x,y in p]
    d.polygon(p,fill=(245,250,248,255)); d.line(p+[p[0],p[1]],fill=(8,12,15,255),width=3*S,joint="curve")
    return im.resize((60,80),Image.LANCZOS)
POINTER=pointer_sprite()
def logo(h,col):
    """The shape in resources/logo/runyte_logo.svg."""
    P=[(35,0),(0,35),(25,60),(35,50),(20,35),(35,20),(50,35),(35,50),(45,60),(70,35)]
    k=h/60*4; im=Image.new("RGBA",(round(70*k)+4,h*4+4),col+(0,))
    ImageDraw.Draw(im).polygon([(x*k,y*k) for x,y in P],fill=col+(255,))
    return im.resize((im.width//4,im.height//4),Image.LANCZOS)

# ------------------------------------------------------------ background
def backdrop(tint):
    w,h=W//8,H//8; im=Image.new("RGB",(w,h)); px=im.load()
    for y in range(h):
        for x in range(w):
            u,v=x/w,y/h
            g=math.exp(-((u-.12)**2*5+(v-1.02)**2*7))*.42+math.exp(-((u-.95)**2*6+(v+.05)**2*8))*.26
            px[x,y]=mixc(DEEP,tint,g)
    im=im.resize((W,H),Image.BICUBIC)
    n=Image.effect_noise((W,H),2.2).convert("L")        # dither away banding
    return ImageChops.add(im,Image.merge("RGB",(n,n,n)),1,-128)
BACK={k:backdrop(c) for k,c in dict(lav=LAV,cop=COP,teal=(70,120,130)).items()}

def place_window(fr,term,x,y,w,h,t,dim=0.,blur=0.):
    r=18*w/BASEW
    sh=Image.new("L",(W//8,H//8),0); ImageDraw.Draw(sh).rounded_rectangle((x/8,(y+22)/8,(x+w)/8,(y+h+22)/8),4,fill=190)
    sh=sh.filter(ImageFilter.GaussianBlur(5)).resize((W,H),Image.BILINEAR); fr.paste((0,0,0),(0,0),sh)
    L,T,R,B=max(0,math.floor(x)),max(0,math.floor(y)),min(W,math.ceil(x+w)),min(H,math.ceil(y+h))
    sx,sy=TW/w,TH/h
    box=(max(0,(L-x)*sx),max(0,(T-y)*sy),min(TW,(R-x)*sx),min(TH,(B-y)*sy))
    view=term.resize((R-L,B-T),Image.LANCZOS,box=box,reducing_gap=3.0)
    if blur>.3: view=view.reduce(4).filter(ImageFilter.GaussianBlur(blur/4)).resize(view.size,Image.BICUBIC)
    if dim>0: view=Image.blend(view,Image.new("RGB",view.size,DEEP),dim)
    S=2; m=Image.new("L",((R-L)*S,(B-T)*S),0)
    ImageDraw.Draw(m).rounded_rectangle(((x-L)*S,(y-T)*S,(x+w-L)*S,(y+h-T)*S),r*S,fill=255)
    m=m.resize((R-L,B-T),Image.BILINEAR); fr.paste(view,(L,T),m)
    ImageDraw.Draw(fr).rounded_rectangle((x,y,x+w,y+h),r,outline=mixc((46,62,72),DEEP,dim),width=2)

BANDMASK=Image.new("L",(W,H),0)
_d=ImageDraw.Draw(BANDMASK)
for _y in range(BAND-6,H): _d.line((0,_y,W,_y),fill=min(255,int((_y-BAND+6)*255/10)))

