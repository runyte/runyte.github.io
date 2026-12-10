"""Record the First steps takes: python takes.py NAME [probe]."""
from engine import *
PROBE="probe" in sys.argv
CW="\x17"; ESC="\x1b"; CR="\r"

class Manual(Score):
    def __init__(self,**meta): super().__init__(); self.meta=meta; self.steps=[]; self.hl=[]; self.cam=[]; self.n=0
    def step(self,t,text,n=None):
        """A caption from time t. n is the step number in the guide's list, or None."""
        self.steps.append({"t":t,"text":text,"n":n})
    def press(self,t,seq,chip=None,dt=.18,life=1.6):
        """Keys pressed as one gesture: seq is a list of byte strings, chip the keycaps."""
        for i,s in enumerate(seq): self.ev.append((t+i*dt,s))
        if chip: self.cues.append({"t":t,"key":chip,"life":life})
        return t+len(seq)*dt
    def typ(self,t,s,dt=.11): return self.keys(t,s,dt)
    def ring(self,t0,t1,box): self.hl.append({"t0":t0,"t1":t1,"box":box})
    def ring_text(self,t0,t1,row,find): self.hl.append({"t0":t0,"t1":t1,"row":row,"find":find})
    def look(self,t,zoom,fx,fy): self.cam.append([t,zoom,fx,fy])

def take(name,setup,score,dur,shell=False):
    root=fixture.build(name,shell=shell); fixture.clean_env(); os.environ["DEMO_BIN"]="/bin/bash" if shell else fixture.binary("terminal")
    with Cap(options(root)) as c:
        fix_stream(c); c.pump(1.5 if not shell else .6)
        setup(c)
        if PROBE: print(c.text()); return
        s=score
        play(c,s,dur,f"{name}.json")
    p=HERE/f"{name}.json"; d=json.loads(p.read_text()); d.update(meta=s.meta,steps=s.steps,hl=s.hl,cam=s.cam); p.write_text(json.dumps(d))

def quiet(c): c.k(ESC,.3)
def opened(path):
    def setup(c): c.cmd(f"open {path}",.6); c.cmd("git-refresh",2); quiet(c)
    return setup

TAKES={}
def scene(f): TAKES[f.__name__]=f; return f

@scene
def start():
    s=Manual(title="Start Runyte",sub="in a project")
    s.step(1.6,"Go to your project's directory",1)
    t=s.typ(2.0,"cd orbit"); s.press(t+.3,[CR],"Enter")
    s.step(3.9,"Start Runyte",1)
    t=s.typ(4.3,"runyte"); s.press(t+.3,[CR],"Enter")
    s.step(6.2,"Runyte opens on its about page",2)
    s.press(6.9,["G"],"G"); s.press(8.3,["g","g"],"g g")
    s.step(8.9,"The status line shows your mode",3)
    s.ring(9.1,11.2,(0,ROWS-2,4,ROWS-2))
    s.step(11.4,"The interaction line names each key",3)
    s.press(12.0,["j"],"j"); s.press(13.2,["j"],"j"); s.press(14.4,["k"],"k")
    s.ring(11.8,16.0,(0,ROWS-1,COLS-1,ROWS-1))
    return dict(setup=lambda c: None,score=s,dur=17.5,shell=True)

@scene
def open_finder():
    s=Manual(title="Open a file",sub="with the Finder")
    s.step(1.4,"Press Space f to open the Finder",1)
    s.press(1.8,[" ","f"],"Space f")
    s.step(3.4,"Type some letters of the name",2)
    s.typ(3.9,"glw",.25)
    s.step(5.4,"Move with Up and Down",3)
    s.press(5.9,["\x1b[B"],"Down"); s.press(7.0,["\x1b[A"],"Up")
    s.step(8.8,"Press Enter to open it",3)
    s.press(9.3,[CR],"Enter")
    return dict(setup=opened("README.md"),score=s,dur=12.0)

@scene
def open_explorer():
    s=Manual(title="Open a file",sub="from the explorer")
    s.step(1.4,"Press Space e to open the explorer",1)
    s.press(1.8,[" ","e"],"Space e")
    s.step(3.4,"Move to a directory and press Enter",2)
    for i in range(4): s.press(3.9+i*.55,["k"],"k")
    s.press(6.0,[CR],"Enter")
    s.step(7.2,"Move to a file and press Enter",3)
    for i in range(4): s.press(7.7+i*.55,["j"],"j")
    s.press(10.2,[CR],"Enter")
    return dict(setup=opened("README.md"),score=s,dur=13.0)

@scene
def open_path():
    s=Manual(title="Open a file",sub="by its path")
    s.step(1.4,"Press : to open the command palette",1)
    s.press(1.8,[":"],":")
    s.step(3.0,"Type open and the start of the path",2)
    s.typ(3.5,"open src/sk")
    s.step(5.4,"Press Tab to complete the path",3)
    s.press(5.9,["\t"],"Tab")
    s.step(7.2,"Press Enter to open it",3)
    s.press(7.7,[CR],"Enter")
    return dict(setup=opened("README.md"),score=s,dur=10.5)

@scene
def select_word():
    s=Manual(title="Select, then act",sub="a word")
    s.step(1.4,"Move to the start of a word",1)
    s.press(1.8,["j"],"j"); s.press(2.4,["j"],"j")
    s.step(3.4,"Press w to select the word",2)
    s.press(3.9,["w"],"w")
    s.step(5.4,"Press d to delete the selection",3)
    s.press(5.9,["d"],"d")
    s.step(7.4,"Press u to undo",4)
    s.press(7.9,["u"],"u")
    s.step(9.2,"Press U to redo",4)
    s.press(9.7,["U"],"U")
    return dict(setup=opened("src/planet.rs"),score=s,dur=12.0)

@scene
def select_lines():
    s=Manual(title="Select, then act",sub="whole lines")
    s.step(1.4,"Press x to select the line",1)
    s.press(1.8,["x"],"x")
    s.step(3.2,"Press x again to add the next line",2)
    s.press(3.7,["x"],"x")
    s.step(5.2,"Press y to copy them",3)
    s.press(5.7,["y"],"y")
    s.step(7.0,"Press p to paste them below",3)
    s.press(7.5,["p"],"p")
    return dict(setup=lambda c:(opened("src/planet.rs")(c),c.k("4G",.3),c.k(ESC,.3)),score=s,dur=10.5)

@scene
def select_search():
    s=Manual(title="Select, then act",sub="every match")
    s.step(1.4,"Press s and type a word",1)
    s.press(1.8,["s"],"s"); s.typ(2.4,"self",.18)
    s.step(3.8,"Press Enter to select every match",1)
    s.press(4.3,[CR],"Enter")
    s.ring_text(4.7,6.3,-2,"3 sel")
    s.step(6.4,"Press , to keep just one",2)
    s.press(6.9,[","],",")
    s.step(8.4,"Press Esc to go back to Normal mode",3)
    s.press(8.9,[ESC],"Esc")
    return dict(setup=opened("src/planet.rs"),score=s,dur=11.5)

@scene
def type_text():
    s=Manual(title="Type some text")
    s.step(1.4,"Press i to enter Insert mode",1)
    s.press(1.8,["i"],"i")
    s.step(2.9,"Type something",1)
    s.typ(3.3,"Press q to go home. ",.09)
    s.step(5.7,"Press Esc to go back to Normal mode",2)
    s.press(6.2,[ESC],"Esc")
    s.step(7.6,"Press Ctrl-s to save",3)
    s.press(8.1,["\x13"],"Ctrl-s")
    return dict(setup=lambda c:(opened("README.md")(c),c.k("7G",.3),c.k(ESC,.3)),score=s,dur=11.0)

@scene
def browse():
    s=Manual(title="Browse the files")
    s.step(1.4,"Press Space e to open the explorer",1)
    s.press(1.8,[" ","e"],"Space e")
    s.step(3.4,"Press - to go up to the parent",2)
    s.press(3.9,["-"],"-")
    s.step(5.2,"Move to a directory and press Enter",3)
    s.press(5.7,["k"],"k"); s.press(6.15,["k"],"k"); s.press(6.9,[CR],"Enter")
    s.step(8.1,"Press Enter on a file to open it",4)
    s.press(8.6,["j"],"j"); s.press(9.4,[CR],"Enter")
    return dict(setup=opened("src/sky.rs"),score=s,dur=12.0)

@scene
def split():
    s=Manual(title="Split the screen")
    s.step(1.4,"Ctrl-w v splits side by side",1)
    s.press(1.8,[CW,"v"],"Ctrl-w v")
    s.step(3.3,"Open another file in the new pane")
    s.press(3.8,[" ","f"],"Space f"); s.typ(4.6,"plan",.14); s.press(5.6,[CR],"Enter")
    s.step(6.8,"Ctrl-w s splits top and bottom",1)
    s.press(7.3,[CW,"s"],"Ctrl-w s")
    s.step(8.8,"Ctrl-w h and l move between panes",2)
    s.press(9.3,[CW,"h"],"Ctrl-w h"); s.press(10.6,[CW,"l"],"Ctrl-w l")
    s.step(12.0,"Ctrl-w c closes the active pane",3)
    s.press(12.5,[CW,"c"],"Ctrl-w c")
    return dict(setup=opened("src/sky.rs"),score=s,dur=15.0)

@scene
def terminal():
    K="\x1b[92;5u"
    s=Manual(title="Open a terminal")
    s.step(1.4,"Type :terminal and press Enter",1)
    s.press(1.8,[":"],":"); t=s.typ(2.2,"terminal"); s.press(t+.3,[CR],"Enter")
    s.step(4.4,"Everything you type goes to the shell",1)
    t=s.typ(4.9,"ls",.18); s.press(t+.3,[CR],"Enter")
    s.step(6.8,"Ctrl-\\ gives the keys back to Runyte",2)
    s.press(7.3,[K],"Ctrl-\\")
    s.step(8.9,"Ctrl-\\ again freezes a snapshot",3)
    s.press(9.4,[K],"Ctrl-\\")
    s.step(11.0,"Space t q shows what the pane had before",4)
    s.press(11.5,[" ","t","q"],"Space t q")
    return dict(setup=opened("src/sky.rs"),score=s,dur=14.0)

@scene
def help():
    s=Manual(title="Ask for help")
    s.step(1.4,"Press Space to see the keys that follow")
    s.press(1.8,[" "],"Space")
    s.press(4.6,[ESC],"Esc")
    s.step(5.4,"Space ? opens help for what you see")
    s.press(5.9,[" ","?"],"Space ?")
    s.press(9.0,["q"],"q")
    s.step(9.8,"Press : and type to find a command")
    s.press(10.3,[":"],":"); s.typ(10.8,"split",.18)
    s.press(13.0,[ESC],"Esc")
    return dict(setup=opened("src/sky.rs"),score=s,dur=15.0)

if __name__=="__main__":
    n=sys.argv[1]; d=TAKES[n](); take(n,d["setup"],d["score"],d["dur"],d.get("shell",False))
