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

def take(name,setup,score,dur,shell=False,config=None,wait=0):
    """config: extra settings for the take, as fixture.build's keyword arguments. wait: seconds its prep needs."""
    root=fixture.build(name,shell=shell,**(config or {})); fixture.clean_env(); os.environ["DEMO_BIN"]="/bin/bash" if shell else fixture.binary("terminal")
    with Cap(options(root)) as c:
        fix_stream(c); c.pump((1.5 if not shell else .6)+wait)
        setup(c)
        if PROBE: print(c.text()); return
        s=score
        play(c,s,dur,f"{name}.json")
    p=HERE/f"{name}.json"; d=json.loads(p.read_text()); d.update(meta=s.meta,steps=s.steps,hl=s.hl,cam=s.cam,size=[COLS,ROWS]); p.write_text(json.dumps(d))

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

# ---------------------------------------------------------------- Panes
SP=" "
def two_panes(left,right):
    """The left pane shows left, the focused right pane shows right."""
    def setup(c): opened(left)(c); c.k(CW+"v",.5); c.cmd(f"open {right}",.6); quiet(c)
    return setup

@scene
def panes_try():
    s=Manual(title="Panes",sub="try it")
    s.step(1.4,"Space w v splits the pane in two",1)
    s.press(1.8,[SP,"w","v"],"Space w v")
    s.step(3.4,"Open another file in the new pane",2)
    s.press(3.9,[SP,"f"],"Space f"); s.typ(4.7,"plan",.14); s.press(5.7,[CR],"Enter")
    s.step(6.9,"Space w h and Space w l move between panes",3)
    s.press(7.4,[SP,"w","h"],"Space w h"); s.press(8.9,[SP,"w","l"],"Space w l")
    s.step(10.3,"Space w z centres the pane on the screen",4)
    s.press(10.8,[SP,"w","z"],"Space w z"); s.press(12.9,[SP,"w","z"],"Space w z")
    s.step(14.2,"Ctrl-w p opens a floating pane",5)
    s.press(14.7,[CW,"p"],"Ctrl-w p"); s.press(16.8,[CW,"p"],"Ctrl-w p")
    s.step(18.1,"Space w c closes the pane",6)
    s.press(18.6,[SP,"w","c"],"Space w c")
    return dict(setup=opened("src/sky.rs"),score=s,dur=21.0,config=ZEN)

@scene
def pane_keys():
    s=Manual(title="Pane keys")
    s.step(1.4,"Space w lists every pane command")
    s.press(1.8,[SP,"w"],"Space w",life=3.2)
    s.press(5.0,[ESC],"Esc")
    s.step(5.8,"Space w x swaps the two panes")
    s.press(6.3,[SP,"w","x"],"Space w x")
    s.step(8.0,"Space w J moves the pane to the bottom edge")
    s.press(8.5,[SP,"w","J"],"Space w J")
    s.step(10.4,"Space w o closes every other pane")
    s.press(10.9,[SP,"w","o"],"Space w o")
    return dict(setup=two_panes("src/sky.rs","src/planet.rs"),score=s,dur=13.5)

ZEN=dict(editor="zen_width: 56")   # the clips are 80 columns wide; Zen needs room to centre
ALT,SHIFT=8,4                      # SGR mouse modifier bits
def approach(s,t,x0,y0,x1,y1,d=.6):
    """Show the pointer moving to where a gesture starts."""
    for i in range(13): u=ease(i/12); s.at(t+d*i/12,x0+(x1-x0)*u,y0+(y1-y0)*u)

@scene
def splitting():
    s=Manual(title="Splitting")
    s.step(1.4,"Space e opens a directory listing",1)
    s.press(1.8,[SP,"e"],"Space e")
    for i in range(4): s.press(2.8+i*.35,["k"],"k")
    s.step(4.4,"The split shows the same listing and row",2)
    s.press(4.9,[SP,"w","v"],"Space w v")
    s.step(7.0,"Go elsewhere, and it gets a listing of its own",3)
    s.press(7.5,[CR],"Enter")
    s.step(9.6,"Closing a pane never closes what it shows",4)
    s.press(10.1,[SP,"w","c"],"Space w c")
    s.press(11.6,[SP,"b","b"],"Space b b")
    return dict(setup=lambda c:(opened("README.md")(c),c.cmd("open .",.6),c.k("gg",.3),quiet(c),c.cmd("open README.md",.5),quiet(c)),score=s,dur=15.0)

@scene
def fast_keys():
    s=Manual(title="Fast pane keys",sub="editor.fast_pane_keys: true")
    s.step(1.4,"Ctrl-h and Ctrl-l move between panes",1)
    s.press(1.8,["\x1b[104;5u"],"Ctrl-h"); s.press(3.2,["\x1b[108;5u"],"Ctrl-l")
    s.step(4.6,"They work while you type, too",2)
    s.press(5.1,["i"],"i"); s.typ(5.7,"// ",.12)
    s.press(6.8,["\x1b[104;5u"],"Ctrl-h"); s.press(8.2,["\x1b[108;5u"],"Ctrl-l")
    s.press(9.6,[ESC],"Esc")
    return dict(setup=two_panes("src/sky.rs","src/planet.rs"),score=s,dur=12.0,config=dict(editor="fast_pane_keys: true"))

@scene
def move_panes():
    s=Manual(title="Moving panes",sub="with the mouse")
    s.step(1.2,"Hold Alt and drag a pane to the left edge",1)
    approach(s,1.4,60,4,60,15)
    s.drag(2.2,4.0,keyed([(60,15),(30,12),(2,10)]),ALT,hold=.9,chip="Alt drag")
    s.step(5.6,"Drop it on part of a pane to split that pane",2)
    approach(s,5.8,10,4,67,6)            # comet | sky | planet now
    s.drag(6.6,8.2,keyed([(67,6),(52,14),(40,18)]),ALT,hold=.9,chip="Alt drag")
    s.step(9.8,"Drop it in the middle of a pane to swap them",3)
    approach(s,10.0,40,18,13,8)
    s.drag(10.8,12.2,keyed([(13,8),(28,7),(40,6)]),ALT,hold=.9,chip="Alt drag")
    s.step(14.0,":move does the same from the keyboard",4)
    s.press(14.5,[":"],":"); t=s.typ(14.9,"move"); s.press(t+.3,[CR],"Enter")
    s.press(16.6,["l"],"l"); s.press(17.8,["l"],"l"); s.press(19.0,[CR],"Enter")
    return dict(setup=lambda c:(two_panes("src/sky.rs","src/planet.rs")(c),c.k(CW+"s",.5),c.cmd("open src/comet.rs",.6),quiet(c)),score=s,dur=21.5)

@scene
def extend_pane():
    s=Manual(title="Extending a pane",sub="A on top, B and C below")
    s.step(1.2,"Hold Shift and Alt, and drag C up into A",1)
    approach(s,1.4,40,6,62,15)
    s.drag(2.2,3.8,keyed([(62,15),(62,9),(62,4)]),ALT+SHIFT,hold=1.0,chip="Shift Alt drag")
    s.step(5.6,"C now reaches the top, and A gave up the room",2)
    s.step(8.0,":merge is the keyboard version",3)
    s.press(8.4,[SP,"w","h"],"Space w h")
    s.press(9.6,[":"],":"); t=s.typ(10.0,"merge"); s.press(t+.3,[CR],"Enter")
    s.step(11.8,"Press k to grow it, and see what would close",3)
    s.press(12.3,["k"],"k")
    s.step(14.6,"Esc cancels",4)
    s.press(15.1,[ESC],"Esc")
    return dict(setup=lambda c:(opened("src/sky.rs")(c),c.k(CW+"s",.5),c.cmd("open src/planet.rs",.6),c.k(CW+"v",.5),c.cmd("open src/comet.rs",.6),quiet(c)),score=s,dur=17.5)

@scene
def resize_mouse():
    s=Manual(title="Resizing",sub="with the mouse")
    s.step(1.2,"Drag the border between two panes")
    approach(s,1.4,20,10,40,10)
    s.drag(2.2,4.0,keyed([(40,10),(52,10),(56,10)]),0,hold=.4)
    approach(s,5.2,56,10,56,10,.1)
    s.drag(5.6,7.0,keyed([(56,10),(46,10),(32,10)]),0,hold=.4)
    return dict(setup=two_panes("src/sky.rs","src/planet.rs"),score=s,dur=9.5)

@scene
def resize_keys():
    s=Manual(title="Resizing",sub="from the keyboard")
    s.step(1.4,"Type :resize to preview the layout",1)
    s.press(1.8,[":"],":"); t=s.typ(2.2,"resize"); s.press(t+.3,[CR],"Enter")
    s.step(4.2,"Press l to move the right edge",2)
    for i in range(10): s.press(4.7+i*.22,["l"],"l")
    s.step(7.6,"Press u to undo a step",3)
    s.press(8.1,["u"],"u"); s.press(9.0,["u"],"u")
    s.step(10.8,"Enter applies, Esc cancels",4)
    s.press(11.3,[CR],"Enter")
    return dict(setup=lambda c:(two_panes("src/sky.rs","src/planet.rs")(c),c.k(CW+"h",.4)),score=s,dur=13.8)

@scene
def equalize():
    s=Manual(title="Equalizing")
    s.step(1.4,"Space w = gives every pane the same size")
    s.press(2.0,[SP,"w","="],"Space w =")
    def setup(c):
        three_panes(c); c.k(CW+"h",.4); c.cmd("resize",.5)
        for i in range(14): c.k("l",.05)
        c.k(CR,.5); quiet(c)
    return dict(setup=setup,score=s,dur=5.5)

@scene
def floating():
    s=Manual(title="Floating panes")
    s.step(1.4,"Ctrl-w P opens a floating pane",1)
    s.press(1.8,[CW,"P"],"Ctrl-w P")
    s.step(3.4,"Drag its title to move it",2)
    approach(s,3.6,40,12,20,3)            # the title row; the frame spans 9-72 by 3-17
    s.drag(4.4,5.8,keyed([(20,3),(22,3.5),(24,4)]),0,hold=.3)
    s.step(6.8,"Drag a border to resize it",3)
    approach(s,7.0,40,12,76,11,.5)        # the right border, after the move
    s.drag(7.6,8.8,keyed([(76,11),(70,11),(64,11)]),0,hold=.3)
    s.step(9.8,"Ctrl-w p hides it, and brings it back",4)
    s.press(10.3,[CW,"p"],"Ctrl-w p"); s.press(12.0,[CW,"p"],"Ctrl-w p")
    return dict(setup=opened("src/sky.rs"),score=s,dur=14.5)

@scene
def zen():
    s=Manual(title="Zen and fullscreen")
    s.step(1.4,"Space w f makes the pane fill the editor",1)
    s.press(1.8,[SP,"w","f"],"Space w f"); s.press(4.0,[SP,"w","f"],"Space w f")
    s.step(5.4,"Space w z does too, with the text centred",2)
    s.press(5.9,[SP,"w","z"],"Space w z")
    s.step(8.4,"Press it again for the layout you had",3)
    s.press(8.9,[SP,"w","z"],"Space w z")
    return dict(setup=two_panes("src/sky.rs","src/planet.rs"),score=s,dur=11.5,config=ZEN)

def three_panes(c):
    two_panes("src/sky.rs","src/planet.rs")(c); c.k(CW+"s",.5); c.cmd("open src/comet.rs",.6); quiet(c)

@scene
def compact():
    s=Manual(title="Compact panes")
    s.step(1.4,"Space o o opens the settings page",1)
    s.press(1.8,[SP,"o","o"],"Space o o")
    s.step(3.3,"Move to Pane style and press Enter",2)
    for k in range(3): s.press(3.8+k*.4,["j"],"j")
    s.press(5.4,[CR],"Enter")
    s.step(6.6,"Choose compact and press Enter",3)
    s.press(7.1,["\x1b[B"],"Down"); s.press(8.4,[CR],"Enter")
    s.step(9.8,"Ctrl-o goes back. Each pane has a title strip now")
    s.press(10.3,["\x0f"],"Ctrl-o")
    return dict(setup=three_panes,score=s,dur=14.0,config=dict(writable=True))

# ------------------------------------------------- Submodes and temporary modes
# The configurations are the Custom key bindings chapter's own examples.
OPERATOR="""modes:
  delete-pending:
    inherits: normal
    motions: extend
    display-name: DEL
    after-each: [cut-selection, {action: mode-enter, arg: normal}]
keys:
  bind:
    normal:
      d: {action: mode-enter, arg: delete-pending, keep-count: true, keep-register: true}
    delete-pending:
      d: select-line
      i: null
      i w: select-inside-word
"""
ONE_COMMAND="""keys:
  bind:
    insert:
      Ctrl-o: {action: mode-enter, arg: normal, temporary: command}
"""
def at_line(path,n):
    def setup(c): opened(path)(c); c.k(f"{n}G",.3); quiet(c)
    return setup

@scene
def submode():
    s=Manual(title="A d that waits",sub="as in the Vim preset, on top of Runyte's keys")
    s.step(1.4,"With the keys below, d waits and shows DEL",1)
    s.press(1.9,["d"],"d"); s.ring(2.2,4.6,(0,ROWS-2,4,ROWS-2))
    s.step(4.8,"w answers: delete a word, then back to Normal",2)
    s.press(5.3,["w"],"w")
    s.step(7.4,"d d deletes the line",None)
    s.press(7.9,["d"],"d"); s.press(8.9,["d"],"d")
    s.step(10.4,"d then Esc goes back, with nothing done",3)
    s.press(10.9,["d"],"d"); s.press(12.2,[ESC],"Esc")
    return dict(setup=at_line("README.md",3),score=s,dur=14.5,config=dict(extra=OPERATOR))

@scene
def temporary():
    s=Manual(title="Temporary modes")
    s.step(1.4,"x selects the line and enters Select for a moment")
    s.press(1.9,["x"],"x")
    s.step(3.4,"x again adds the next line, still in Select")
    s.press(3.9,["x"],"x")
    s.step(5.4,"j goes back to Normal first, then moves")
    s.press(5.9,["j"],"j")
    s.step(7.6,"In Insert, Ctrl-o enters Normal for one command")
    s.press(8.1,["i"],"i"); s.press(9.2,["\x0f"],"Ctrl-o")
    s.step(10.6,"g g goes to the top, and you are back in Insert")
    s.press(11.1,["g","g"],"g g")
    return dict(setup=at_line("README.md",7),score=s,dur=14.0,config=dict(extra=ONE_COMMAND))

# ------------------------------------------------------------------ Terminals
CB="\x1b[92;5u"                    # Ctrl-\ as the enhanced keyboard protocol sends it
CLOCK="while sleep 1; do echo tick $((n+=1)); done"   # counts, so no clip shows when it was recorded
def run(s,t,line,dt=.08):
    """Type a shell line and press Enter; returns when the Enter is pressed."""
    t=s.typ(t,line,dt); s.press(t+.25,[CR],"Enter"); return t+.25
def in_terminal(path,*lines,wait=.6,pending=""):
    """A file in the pane, a shell started over it, lines run in that shell, and pending typed at its prompt."""
    def setup(c):
        opened(path)(c); c.k(SP+"tn",1.2)
        for line in lines: c.k(line+CR,wait)
        if pending: c.k(pending,.4)
    return setup

@scene
def terminals_try():
    s=Manual(title="Terminals",sub="try it")
    s.step(1.4,"Space t n starts a shell in this pane",1)
    s.press(1.8,[SP,"t","n"],"Space t n")
    s.step(3.4,"Run something with a lot of output",2)
    run(s,3.9,"git log --stat")
    s.step(6.6,"Ctrl-\\ twice freezes it for review",3)
    s.press(7.1,[CB],"Ctrl-\\"); s.press(8.1,[CB],"Ctrl-\\")
    s.ring_text(8.4,10.0,0,"[review]")
    s.step(10.2,"Search it with /, like a file",3)
    s.press(10.7,["/"],"/"); s.typ(11.1,"comet",.14); s.press(12.2,[CR],"Enter")
    s.press(13.2,["n"],"n")
    s.step(14.4,"i types in the shell again",4)
    s.press(14.9,["i"],"i")
    s.step(16.2,"Ctrl-\\, then Space t q shows the file",5)
    s.press(16.7,[CB],"Ctrl-\\"); s.press(17.5,[SP,"t","q"],"Space t q")
    s.step(19.4,"Space t t lists terminals",6)
    s.press(19.9,[SP,"t","t"],"Space t t"); s.press(21.6,[CR],"Enter")
    s.step(23.2,"Ctrl-w t opens a floating terminal",7)
    s.press(23.7,[CW,"t"],"Ctrl-w t")
    s.step(26.4,"Press it again to hide it",7)
    s.press(26.9,[CW,"t"],"Ctrl-w t")
    return dict(setup=opened("src/sky.rs"),score=s,dur=29.5)

@scene
def terminal_keys():
    s=Manual(title="Terminal keys")
    s.step(1.4,"Space t lists the terminal commands")
    s.press(1.8,[SP,"t"],"Space t",life=3.0)
    s.press(4.8,[ESC],"Esc")
    s.step(5.6,"Space t r gives the terminal a name")
    s.press(6.1,[SP,"t","r"],"Space t r"); s.typ(7.3,"planets",.12); s.press(8.4,[CR],"Enter")
    s.ring_text(8.7,10.4,0,"planets")
    s.step(10.6,"In review, g w labels words. Type one")
    s.press(11.1,[CB],"Ctrl-\\"); s.press(11.9,["g","w"],"g w",life=2.4)
    s.press(14.4,[LABEL],LABEL)
    s.step(15.8,"v e selects the word, and y copies it")
    s.press(16.3,["v"],"v"); s.press(17.0,["e"],"e"); s.press(18.0,["y"],"y")
    s.step(19.2,"p types it at the program's prompt")
    s.press(19.7,["p"],"p"); s.press(21.0,[CR],"Enter")
    return dict(setup=lambda c:(in_terminal("src/sky.rs","ls",pending="ls ")(c),c.k(CB,.4),quiet(c)),score=s,dur=24.0)
LABEL="h"    # the label g w gives examples, read from a recording

@scene
def terminal_start():
    s=Manual(title="Starting a terminal")
    s.step(1.4,"Start one in the file's directory")
    s.press(1.8,[":"],":"); t=s.typ(2.2,"terminal-file-directory",.07); s.press(t+.3,[CR],"Enter")
    s.ring_text(t+.8,t+2.6,1,"src $")
    run(s,t+2.0,"ls")
    s.step(7.6,"Space t q shows the file again")
    s.press(8.1,[CB],"Ctrl-\\"); s.press(8.9,[SP,"t","q"],"Space t q")
    s.step(10.6,"Tab t in an explorer starts one there")
    s.press(11.1,[SP,"e"],"Space e"); s.press(12.6,["\t"],"Tab"); s.press(14.0,["t"],"t")
    run(s,15.6,"pwd")
    return dict(setup=opened("src/sky.rs"),score=s,dur=19.0)

@scene
def floating_terminals():
    s=Manual(title="Floating terminals")
    s.step(1.4,"Ctrl-w t opens a floating terminal",1)
    s.press(1.8,[CW,"t"],"Ctrl-w t")
    run(s,3.0,CLOCK,.05)
    s.step(6.8,"Ctrl-w t hides it. It keeps running",2)
    s.press(7.3,[CW,"t"],"Ctrl-w t")
    s.step(9.4,"Press it again to bring it back",2)
    s.press(9.9,[CW,"t"],"Ctrl-w t")
    s.step(11.8,"Space t N opens another one",3)
    s.press(12.3,[CB],"Ctrl-\\"); s.press(13.0,[SP,"t","N"],"Space t N")
    s.step(15.0,"Space t c cycles through them",4)
    s.press(15.5,[CB],"Ctrl-\\"); s.press(16.2,[SP,"t","c"],"Space t c")
    s.ring_text(16.6,18.4,2,"#1")
    s.step(18.8,"Space t q hides each one",5)
    s.press(19.3,[CB],"Ctrl-\\"); s.press(20.0,[SP,"t","q"],"Space t q")
    s.press(21.2,[CB],"Ctrl-\\"); s.press(21.9,[SP,"t","q"],"Space t q")
    return dict(setup=opened("src/sky.rs"),score=s,dur=24.5)

@scene
def terminal_modes():
    s=Manual(title="Terminal modes")
    s.step(1.4,"In Insert, every key goes to the program",1)
    s.ring_text(1.6,4.0,0,"[insert]")
    s.step(4.4,"Ctrl-\\ gives the keys to Runyte",2)
    s.press(4.9,[CB],"Ctrl-\\")
    s.step(8.2,"Ctrl-\\ again freezes a copy to review",3)
    s.press(8.7,[CB],"Ctrl-\\")
    s.ring_text(9.0,11.4,0,"[review] [new output]")
    s.step(12.0,"i goes back to Insert and the live screen",4)
    s.press(12.5,["i"],"i")
    s.press(15.0,["\x03"],"Ctrl-c")
    return dict(setup=in_terminal("src/sky.rs",CLOCK,wait=2.2),score=s,dur=17.5)

@scene
def terminal_review():
    s=Manual(title="Review mode")
    s.step(1.4,"Ctrl-\\ twice to review the output",1)
    s.press(1.8,[CB],"Ctrl-\\"); s.press(2.6,[CB],"Ctrl-\\")
    s.step(4.0,"Search for a path, and y copies it",2)
    s.press(4.5,["/"],"/"); s.typ(4.9,"src/sky.rs",.1); s.press(6.2,[CR],"Enter"); s.press(7.4,["y"],"y")
    s.step(8.6,"p types it at the program's prompt",3)
    s.press(9.1,["p"],"p"); s.press(10.6,[CR],"Enter")
    s.step(12.2,"g f opens the path that is selected",4)
    s.press(12.7,[CB],"Ctrl-\\"); s.press(13.4,[CB],"Ctrl-\\")
    s.press(14.2,["/"],"/"); s.typ(14.6,"src/planet.rs",.09); s.press(16.1,[CR],"Enter")
    s.press(17.3,["g","f"],"g f")
    return dict(setup=in_terminal("src/sky.rs","grep -n Planet src/*.rs",pending="wc -l "),score=s,dur=20.5)

@scene
def terminal_output():
    s=Manual(title="Moving text in and out")
    s.step(1.4,"Space t y copies the output",1)
    s.press(1.8,[CB],"Ctrl-\\"); s.press(2.5,[SP,"t","y"],"Space t y")
    s.step(4.4,"In the copy, % and s select every match",2)
    s.press(4.9,["%"],"%"); s.press(5.6,["s"],"s"); s.typ(6.1,"the",.14); s.press(6.9,[CR],"Enter")
    s.step(8.8,"Alt-o goes back to the terminal",3)
    s.press(9.3,[ESC],"Esc"); s.press(9.9,["\x1bo"],"Alt-o")
    return dict(setup=in_terminal("src/sky.rs","git log --oneline"),score=s,dur=12.5)

@scene
def terminal_send():
    s=Manual(title="Moving text in and out",sub="write a prompt in a buffer")
    s.step(1.4,"Space b n, then write in it",1)
    s.press(1.8,[SP,"b","n"],"Space b n"); s.press(3.0,["i"],"i")
    s.typ(3.5,"git log --oneline -3",.09)
    s.step(6.0,"Esc, so nothing is selected",2)
    s.press(6.5,[ESC],"Esc")
    s.step(7.6,":terminal-send 2 pastes it into terminal 2",3)
    s.press(8.1,[":"],":"); t=s.typ(8.5,"terminal-send 2",.09); s.press(t+.3,[CR],"Enter")
    s.step(11.8,"Go to the terminal and press Enter",4)
    s.press(12.3,[CW,"l"],"Ctrl-w l"); s.press(13.6,[CR],"Enter")
    def setup(c):
        opened("src/sky.rs")(c); c.k(SP+"tn",1.2); c.k(CB,.4); c.k(SP+"tq",.6)    # terminal 1, out of sight
        c.k(CW+"v",.5); c.k(SP+"tn",1.2); c.k(CW+"h",.5); quiet(c)
    return dict(setup=setup,score=s,dur=16.5)

@scene
def terminal_sessions():
    s=Manual(title="Managing terminal sessions")
    s.step(1.4,"Space t q shows the file again",1)
    s.press(1.8,[CB],"Ctrl-\\"); s.press(2.5,[SP,"t","q"],"Space t q")
    s.step(5.0,"Space t t and Enter bring it back",2)
    s.press(5.5,[SP,"t","t"],"Space t t"); s.press(7.0,[CR],"Enter")
    s.step(9.6,"When it exits, the file comes back",3)
    s.press(10.1,["\x03"],"Ctrl-c"); run(s,11.0,"exit",.14)
    return dict(setup=in_terminal("src/sky.rs",CLOCK,wait=2.2),score=s,dur=15.0)

@scene
def terminal_list():
    s=Manual(title="The terminal list")
    s.step(1.4,"Space t t lists the terminals",1)
    s.press(1.8,[SP,"t","t"],"Space t t")
    s.step(3.6,"Ctrl-n and Ctrl-p move through them",2)
    s.press(4.1,["\x0e"],"Ctrl-n"); s.press(5.0,["\x10"],"Ctrl-p")
    s.step(5.8,"Tab lists what you can do with one",3)
    s.press(6.3,["\t"],"Tab")
    s.step(8.4,"Float shows it in a floating pane",4)
    s.press(8.9,["\x1b[A"],"Up"); s.press(10.2,[CR],"Enter")
    def named(name): return SP+"tr"+name+CR
    def setup(c):
        in_terminal("src/sky.rs","ls src")(c); c.k(CB,.4); c.k(named("files"),.6); c.k(SP+"tq",.6)
        c.k(SP+"tn",1.2); c.k(CLOCK+CR,1.0); c.k(CB,.4); c.k(named("count"),.6); c.k(SP+"tq",.6); quiet(c)
    return dict(setup=setup,score=s,dur=13.5)

@scene
def terminal_numbers():
    s=Manual(title="Numbers and titles")
    s.step(1.4,"The title shows the number and the name")
    s.ring_text(1.6,3.6,0,"#1"); s.ring_text(1.6,3.6,0,"#2")
    s.step(4.0,"When terminal 1 exits, its number is free")
    s.press(4.4,[CW,"h"],"Ctrl-w h"); run(s,5.4,"exit",.14)
    s.step(7.6,"A new one takes the lowest free number")
    s.press(8.1,[SP,"t","n"],"Space t n")
    s.ring_text(8.9,10.6,0,"#1")
    s.step(11.0,"Space t r gives it a name of your own")
    s.press(11.5,[CB],"Ctrl-\\"); s.press(12.2,[SP,"t","r"],"Space t r"); s.typ(13.3,"tests",.12); s.press(14.2,[CR],"Enter")
    s.ring_text(14.5,16.4,0,"tests")
    def setup(c):
        opened("src/sky.rs")(c); c.k(SP+"tn",1.2); c.k(CW+"v",.5); c.k(SP+"tn",1.2); c.k(CB,.4); c.k("i",.4)
    return dict(setup=setup,score=s,dur=17.5)

@scene
def terminal_emulation():
    s=Manual(title="Emulation",sub="full-screen programs")
    s.step(1.4,"Full-screen programs run as they would anywhere")
    run(s,1.9,"vim src/sky.rs",.1)
    s.press(4.6,["j"]*6,"j",dt=.12); s.press(6.2,["w"],"w"); s.press(6.8,["w"],"w")
    s.step(8.2,"When it quits, the shell's screen comes back")
    s.press(8.7,[":"],":"); s.typ(9.1,"q",.1); s.press(9.6,[CR],"Enter")
    return dict(setup=in_terminal("src/sky.rs","git log --oneline -4"),score=s,dur=12.5)

WHEEL_UP,WHEEL_DOWN=64,65
def wheel(s,t,n,b,x=40,y=10,dt=.12):
    for i in range(n): s.mouse(t+i*dt,x,y,b); s.at(t+i*dt,x,y)
    return t+n*dt

@scene
def terminal_scrollback():
    s=Manual(title="Scrollback")
    s.step(1.4,"The mouse wheel scrolls back through history")
    approach(s,1.4,60,16,40,10); wheel(s,2.2,8,WHEEL_UP)
    s.ring_text(3.4,5.4,0,"↑")
    s.step(5.8,"Scroll down again to the live screen")
    wheel(s,6.3,8,WHEEL_DOWN)
    s.step(8.4,"In review, g g goes to the oldest row")
    s.press(8.9,[CB],"Ctrl-\\"); s.press(9.6,[CB],"Ctrl-\\"); s.press(10.5,["g","g"],"g g")
    s.step(12.2,"g e goes back to the newest")
    s.press(12.7,["g","e"],"g e")
    return dict(setup=in_terminal("src/sky.rs","git log --stat"),score=s,dur=15.5)

@scene
def terminal_mouse():
    s=Manual(title="Mouse and colours")
    s.step(1.4,"When a program asks for the mouse, clicks go to it")
    approach(s,1.4,60,4,15,9); s.mouse(2.3,15,9,0); s.mouse(2.45,15,9,0,True); s.at(2.45,15,9,1); s.at(2.6,15,9)
    approach(s,3.6,15,9,22,15); s.mouse(4.5,22,15,0); s.mouse(4.65,22,15,0,True); s.at(4.65,22,15,1); s.at(4.8,22,15)
    s.step(6.0,"So does the wheel")
    wheel(s,6.5,6,WHEEL_DOWN,22,15,.18)
    return dict(setup=in_terminal("src/sky.rs","vim src/sky.rs",wait=1.0),score=s,dur=10.5)

# ------------------------------------------------------------------ Files and buffers
WIDE=(110,30)                      # for lists with a preview and for files side by side
UP,DOWN="\x1b[A","\x1b[B"; CTRL_N,CTRL_P="\x0e","\x10"
def colon(s,t,line,dt=.09):
    """Type a : command and press Enter; returns when the Enter is pressed."""
    s.press(t,[":"],":"); t=s.typ(t+.4,line,dt); s.press(t+.3,[CR],"Enter"); return t+.3
def files(*paths,keys="",wait=.5):
    """Files opened in order, the last one shown, then keys pressed one group at a time."""
    def setup(c):
        for p in paths: c.cmd(f"open {p}",.6)
        c.cmd("git-refresh",2)
        for k in ([keys] if isinstance(keys,str) else keys):
            if k: c.k(k,wait)
        quiet(c)
    return setup

@scene
def files_try():
    s=Manual(title="Files and buffers",sub="try it")
    s.step(1.4,"Space f, part of a name, then Enter",1)
    s.press(1.8,[SP,"f"],"Space f"); s.typ(3.0,"planet",.12); s.press(4.5,[CR],"Enter")
    s.step(5.8,"In the Finder, Tab searches contents",2)
    s.press(6.3,[SP,"f"],"Space f"); s.press(7.3,["\t"],"Tab"); s.typ(8.1,"visitors",.12); s.press(10.0,[CR],"Enter")
    s.step(11.4,"Space e opens the file's directory",3)
    s.press(11.9,[SP,"e"],"Space e")
    s.step(13.6,"o adds a line. Type a file name",4)
    s.press(14.1,["o"],"o"); s.typ(14.7,"notes.md",.12); s.press(16.1,[ESC],"Esc")
    s.step(17.2,":w shows the plan, and Enter applies it",5)
    s.press(17.7,[":"],":"); s.typ(18.1,"w"); s.press(18.6,[CR],"Enter"); s.press(21.0,[CR],"Enter")
    s.step(22.6,"Enter on the new file opens it",6)
    s.press(23.1,[CR],"Enter")
    s.step(24.8,"Space b b lists the open buffers",7)
    s.press(25.3,[SP,"b","b"],"Space b b"); s.press(26.9,[CTRL_N],"Ctrl-n"); s.press(28.0,[CR],"Enter")
    return dict(setup=opened("README.md"),score=s,dur=30.5)

@scene
def file_keys():
    s=Manual(title="File and buffer keys")
    s.step(1.4,"? shows Markdown as a page")
    s.press(1.8,["?"],"?"); s.press(4.2,["?"],"?")
    s.step(5.6,"Space E opens the working directory")
    s.press(6.1,[SP,"E"],"Space E")
    s.step(8.0,"Space b n opens a new scratch buffer")
    s.press(8.5,[SP,"b","n"],"Space b n")
    s.step(10.2,"Space b c closes it and keeps the pane")
    s.press(10.7,[SP,"b","c"],"Space b c")
    s.step(12.4,"Space ? opens help for this pane")
    s.press(12.9,[SP,"?"],"Space ?")
    return dict(setup=opened("README.md"),score=s,dur=16.0)

@scene
def finder():
    s=Manual(title="The Finder")
    s.step(1.4,"Space f finds files and buffers by name",1)
    s.press(1.8,[SP,"f"],"Space f"); s.typ(3.2,"gl",.25)
    s.step(5.0,"The preview shows the selected result",2)
    s.press(5.5,[CTRL_N],"Ctrl-n"); s.press(6.5,[CTRL_N],"Ctrl-n")
    s.step(8.2,"Tab searches contents for the same text",3)
    s.press(8.7,["\t"],"Tab"); s.typ(10.0,"ow",.25)
    s.press(11.6,[CTRL_N],"Ctrl-n");
    s.step(13.8,"Enter opens the file at that line",4)
    s.press(14.3,[CR],"Enter")
    return dict(setup=opened("README.md"),score=s,dur=17.0,size=WIDE)

@scene
def finder_keys():
    s=Manual(title="Finder keys")
    s.step(1.4,"Ctrl-v opens the result in a vertical split")
    s.press(1.8,[SP,"f"],"Space f"); s.typ(2.8,"comet",.12); s.press(4.2,["\x16"],"Ctrl-v")
    s.step(6.0,"Ctrl-s opens it in a horizontal split")
    s.press(6.5,[SP,"f"],"Space f"); s.typ(7.5,"worlds",.12); s.press(9.0,["\x13"],"Ctrl-s")
    s.step(10.8,"Ctrl-t hides the preview, or shows it")
    s.press(11.3,[SP,"f"],"Space f"); s.press(12.8,["\x14"],"Ctrl-t"); s.press(14.2,["\x14"],"Ctrl-t")
    s.step(15.6,"Space with nothing typed closes the Finder")
    s.press(16.1,[SP],"Space")
    return dict(setup=opened("src/sky.rs"),score=s,dur=18.5,size=WIDE)

@scene
def finder_query():
    s=Manual(title="Writing a query")
    def again(t,n): s.press(t,["\x7f"]*n,"Backspace",dt=.05)
    s.press(1.5,[SP,"f"],"Space f")
    s.step(1.4,"The letters match in order, with gaps")
    s.typ(2.7,"plrs",.2)
    s.step(5.2,"A space separates two terms")
    again(5.7,4); s.typ(6.6,"src gl",.18)
    s.step(9.2,"A slash at the end finds directories only")
    again(9.7,6); s.typ(10.5,"docs",.16); s.typ(12.0,"/",.2)
    s.step(13.6,"A capital letter makes it case-sensitive")
    again(14.1,5); s.typ(15.0,"READ",.18)
    return dict(setup=opened("src/sky.rs"),score=s,dur=18.0)

@scene
def finder_scopes():
    s=Manual(title="Wider scopes")
    s.step(1.4,"The Finder skips ignored files",1)
    s.press(1.8,[SP,"f"],"Space f"); s.typ(2.8,"build",.14); s.press(5.0,[ESC],"Esc")
    s.step(6.0,"Space / a searches them too",2)
    s.press(6.5,[SP,"/","a"],"Space / a"); s.typ(7.9,"build",.14); s.press(10.2,[ESC],"Esc")
    s.step(11.2,"Space / p searches a path you type",3)
    s.press(11.7,[SP,"/","p"],"Space / p"); s.typ(13.0,"target/",.14); s.press(14.8,[CR],"Enter")
    return dict(setup=opened("src/sky.rs"),score=s,dur=18.0,
        config=dict(extra_files={".gitignore":"/target\n","target/debug/build.log":"Compiling orbit v0.5.0\nFinished in 0.61s\n","target/debug/orbit.d":"orbit: src/main.rs\n"}))

TOUR="""\
# A short tour

Start with the sun in `src/glow.rs`, then see
how a planet moves in src/planet.rs.

The maths is [Kepler's](kepler.md#three-laws), and the
words are in the [glossary](glossary.md).
"""
@scene
def open_links():
    s=Manual(title="Opening files and links")
    s.step(1.4,"g f opens the path under the cursor",1)
    s.press(1.8,["/"],"/"); s.typ(2.2,"src/glow",.1); s.press(3.3,[CR],"Enter"); s.press(4.0,[ESC],"Esc")
    s.press(4.9,["g","f"],"g f")
    s.step(6.8,"Ctrl-o goes back",2)
    s.press(7.3,["\x0f"],"Ctrl-o")
    s.step(8.8,"On a Markdown link, it opens the target",3)
    s.press(9.3,["/"],"/"); s.typ(9.7,"Kepler",.1); s.press(10.6,[CR],"Enter"); s.press(11.3,[ESC],"Esc")
    s.press(12.2,["g","f"],"g f")
    return dict(setup=files("docs/tour.md"),score=s,dur=15.0,config=dict(extra_files={"docs/tour.md":TOUR}))

@scene
def open_at_line():
    s=Manual(title="Files on the command line")
    s.step(1.4,"+LINE:COLUMN before a file places the caret")
    t=s.typ(1.9,"runyte +14:5 src/sky.rs src/planet.rs",.07); s.press(t+.4,[CR],"Enter")
    s.step(6.6,"The first file is active, at that line")
    s.ring_text(7.0,9.0,-2,"14:5")
    s.step(9.4,"The other files are open too")
    s.press(9.9,[SP,"b","b"],"Space b b")
    return dict(setup=lambda c:c.k("cd orbit\rclear\r",.6),score=s,dur=13.0,shell=True)

@scene
def save_close():
    s=Manual(title="Saving and closing")
    s.step(1.4,"[+] marks a buffer with unsaved changes",1)
    s.press(1.8,["o"],"o"); s.typ(2.4,"Bring a telescope.",.07); s.press(4.0,[ESC],"Esc")
    s.ring_text(4.3,6.0,0,"[+]")
    s.step(6.2,"Closing it is refused until you save",2)
    s.press(6.7,[SP,"b","c"],"Space b c")
    s.step(9.2,"Ctrl-s saves",3)
    s.press(9.7,["\x13"],"Ctrl-s")
    s.step(11.6,"Space b c closes it and keeps the pane",4)
    s.press(12.1,[SP,"b","c"],"Space b c")
    return dict(setup=files("src/sky.rs","README.md",keys=["8G"]),score=s,dur=15.0,size=WIDE)

@scene
def buffer_list():
    s=Manual(title="Buffer list")
    s.step(1.4,"Space b b lists the open buffers",1)
    s.press(1.8,[SP,"b","b"],"Space b b")
    s.step(3.8,"Type to filter, and Enter goes to one",2)
    s.typ(4.3,"plan",.16); s.press(5.8,[CR],"Enter")
    s.step(7.4,"Tab lists actions for a buffer",3)
    s.press(7.9,[SP,"b","b"],"Space b b"); s.press(9.4,["\t"],"Tab")
    s.step(11.4,"Close every buffer that no pane shows",4)
    s.press(11.9,[UP],"Up"); s.press(13.2,[CR],"Enter")
    return dict(setup=files("src/worlds.rs","src/comet.rs","src/planet.rs","src/sky.rs"),score=s,dur=16.5)

@scene
def directory_edit():
    s=Manual(title="Editing entries")
    s.step(1.4,"Change a name to rename the file",1)
    s.press(1.8,["w"],"w"); s.press(2.6,["c"],"c"); s.typ(3.2,"TODO",.14); s.press(4.2,[ESC],"Esc")
    s.step(5.2,"Delete a line to delete the file",2)
    s.press(5.7,["j"],"j"); s.press(6.5,["x"],"x"); s.press(7.3,["d"],"d")
    s.step(8.4,"Add a line to create a file",3)
    s.press(8.9,["o"],"o"); s.typ(9.5,"CHANGES.md",.1); s.press(10.9,[CR],"Enter")
    s.step(11.8,"End it with / to create a directory",4)
    s.typ(12.3,"assets/",.12); s.press(13.5,[ESC],"Esc")
    s.step(14.6,":w lists the changes before it makes them",5)
    s.press(15.1,[":"],":"); s.typ(15.5,"w"); s.press(16.0,[CR],"Enter")
    s.step(18.8,"Enter makes them",6)
    s.press(19.3,[CR],"Enter")
    return dict(setup=files(".",keys=["6G"]),score=s,dur=22.0)

@scene
def directory_apply():
    s=Manual(title="Applying changes")
    s.step(1.4,"Select two files and delete their lines",1)
    s.press(1.8,["x"],"x"); s.press(2.6,["x"],"x"); s.press(3.6,["d"],"d")
    s.step(4.8,":w shows the plan. Nothing has changed yet",2)
    s.press(5.3,[":"],":"); s.typ(5.7,"w"); s.press(6.2,[CR],"Enter")
    s.step(8.4,"Esc cancels, and u brings the lines back",3)
    s.press(8.9,[ESC],"Esc"); s.press(9.9,["u"],"u")
    s.step(11.2,"Delete them again, and save",4)
    s.press(11.6,["g","g"],"g g"); s.press(12.3,["x"],"x"); s.press(12.9,["x"],"x"); s.press(13.6,["d"],"d"); s.press(14.4,[":"],":"); s.typ(14.8,"w"); s.press(15.3,[CR],"Enter")
    s.step(17.2,"Enter applies it. Files go to the trash",5)
    s.press(17.7,[CR],"Enter")
    return dict(setup=files("examples",keys=["gg"]),score=s,dur=21.0)

@scene
def directory_display():
    s=Manual(title="Display settings")
    s.step(1.4,". shows dotfiles, and hides them again")
    s.press(1.8,["."],"."); s.press(4.0,["."],".")
    s.step(5.6,"? shows permissions, owner, size and date")
    s.press(6.1,["?"],"?")
    s.step(8.8,"Tab lists more, such as the sort order")
    s.press(9.3,["\t"],"Tab")
    return dict(setup=files("."),score=s,dur=14.0,config=dict(writable=True,extra_files={".gitignore":"/target\n"}))

@scene
def directory_move():
    s=Manual(title="Navigating and splitting")
    s.step(1.4,"Split the listing: both panes show it",1)
    s.press(1.8,[SP,"w","v"],"Space w v")
    s.step(3.6,"Enter opens another directory on the right",2)
    s.press(4.1,["g","g"],"g g"); s.press(4.9,[CR],"Enter")
    s.step(6.4,"On the left, x d cuts a file",3)
    s.press(6.9,[CW,"h"],"Ctrl-w h"); s.press(7.8,["x"],"x"); s.press(8.6,["d"],"d")
    s.step(9.8,"p pastes it on the right",4)
    s.press(10.3,[CW,"l"],"Ctrl-w l"); s.press(11.2,["p"],"p")
    s.step(12.6,":w there moves the file",5)
    s.press(13.1,[":"],":"); s.typ(13.5,"w"); s.press(14.0,[CR],"Enter"); s.press(16.4,[CR],"Enter")
    return dict(setup=files(".",keys=["6G"]),score=s,dur=19.0)

@scene
def directory_tree():
    s=Manual(title="Directory tree sidebar")
    s.step(1.4,"Space d t shows the tree on the left",1)
    s.press(1.8,[SP,"d","t"],"Space d t")
    s.step(3.6,"Space d d finds the active file in it",2)
    s.press(4.1,[SP,"d","d"],"Space d d")
    s.step(6.0,"Move with j and k, and open with Enter",3)
    s.press(6.5,["k"],"k"); s.press(7.2,["k"],"k"); s.press(8.1,[CR],"Enter")
    s.step(9.8,"Ctrl-w h goes back into the tree",4)
    s.press(10.3,[CW,"h"],"Ctrl-w h")
    s.step(11.8,"h collapses a directory, l expands one",5)
    s.press(12.3,["h"],"h"); s.press(13.1,["h"],"h"); s.press(14.1,["k"],"k"); s.press(15.0,["l"],"l")
    s.step(16.4,"Space d t hides the tree",6)
    s.press(16.9,[SP,"d","t"],"Space d t")
    return dict(setup=opened("src/sky.rs"),score=s,dur=19.0)

@scene
def tree_actions():
    s=Manual(title="Tree actions")
    s.step(1.4,"v opens the file in a vertical split",1)
    s.press(1.8,["v"],"v")
    s.step(3.6,"n creates a file beside it",2)
    s.press(4.1,[CW,"h"],"Ctrl-w h"); s.press(4.8,[CW,"h"],"Ctrl-w h"); s.press(5.6,["n"],"n"); s.typ(6.5,"moon.rs",.12); s.press(7.8,[CR],"Enter")
    s.step(9.2,"r renames it",3)
    s.press(9.7,["r"],"r"); s.press(10.6,["\x7f"]*7,"Backspace",dt=.06); s.typ(11.5,"moons.rs",.12); s.press(12.9,[CR],"Enter")
    s.step(14.2,"d deletes it, after you press y",4)
    s.press(14.7,["d"],"d"); s.press(16.4,["y"],"y")
    def setup(c): opened("src/sky.rs")(c); c.k(SP+"dt",1.0); c.k(SP+"dd",.8); c.k("k",.4)
    return dict(setup=setup,score=s,dur=19.0)

@scene
def tree_width():
    s=Manual(title="Width")
    s.step(1.4,"Drag the tree's right border to resize it")
    approach(s,1.4,50,6,33,12)
    s.drag(2.2,3.8,keyed([(33,12),(26,12),(22,12)]),0,hold=.4)
    approach(s,4.8,22,12,22,12,.1)
    s.drag(5.2,6.6,keyed([(22,12),(34,12),(40,12)]),0,hold=.4)
    return dict(setup=files("src/sky.rs",keys=[SP+"dt"],wait=1.0),score=s,dur=9.0)

@scene
def stale_file():
    s=Manual(title="Files changed outside Runyte")
    s.step(1.4,"A program changes a file that is open",1)
    run(s,1.9,"sed -i s/Sun/Moon/ NOTES.md",.06)
    s.step(5.0,"Its title says [STALE]. Your text stays",2)
    s.ring_text(5.4,7.4,0,"[STALE]")
    s.step(7.8,"Space b d compares it with the disk",3)
    s.press(8.3,[CB],"Ctrl-\\"); s.press(9.0,[CW,"k"],"Ctrl-w k"); s.press(9.8,[SP,"b","d"],"Space b d")
    s.step(13.0,"Space r reloads it from disk",4)
    s.press(13.5,[SP,"r"],"Space r")
    def setup(c):
        opened("NOTES.md")(c); c.k(CW+"s",.5); c.k(SP+"tn",1.2); c.k(CB,.4); c.k("i",.4)
    return dict(setup=setup,score=s,dur=16.5)

@scene
def compare_files():
    s=Manual(title="Comparing two files")
    s.step(1.4,":dt marks the first file",1)
    colon(s,1.8,"dt",.14)
    s.step(4.0,"Open the other one",2)
    colon(s,4.4,"open src/sky.rs",.07)
    s.step(7.0,":dt again puts them side by side",3)
    colon(s,7.4,"dt",.14)
    s.step(9.8,"They scroll together, and you can edit both",4)
    s.press(10.2,["\x04"],"Ctrl-d"); s.press(11.0,["\x04"],"Ctrl-d"); s.press(12.5,["g","g"],"g g")
    s.step(13.6,":do ends the comparison",5)
    colon(s,14.0,"do",.14)
    return dict(setup=files("src/sky_old.rs"),score=s,dur=17.5,size=WIDE,config=dict(extra_files={"src/sky_old.rs":files_old()}))
def files_old():
    """An earlier src/sky.rs: no labels, no rings, and a moon that is gone now."""
    t=fixture.files.FILES["src/sky.rs"]
    t=t.replace("    labels: bool,\n","").replace("""            if self.labels {
                frame.text(at.below(p.radius), p.name);
            }
""","").replace("trail, rings and name","trail and rings").replace("radius * 2.5","radius * 2.0")
    return t.replace("    pub fn add(","    pub fn clear(&mut self) {\n        self.planets.clear();\n    }\n\n    pub fn add(")

@scene
def binary_file():
    s=Manual(title="Opening binary files")
    s.step(1.4,"Open a file that isn't text",1)
    s.press(1.8,[CR],"Enter")
    s.step(3.4,"Enter would open it with the system's choice",2)
    s.step(6.0,"Or type the name of another program",3)
    s.typ(6.5,"mpv",.2)
    s.step(8.6,"Esc leaves the file alone",4)
    s.press(9.1,[ESC],"Esc")
    return dict(setup=files(".",keys=["9G"]),score=s,dur=11.5,config=dict(extra_files={"zenith.ogg":"OggS\0\0"}))

CREW="# Crew\n\nvalentina\nyuri\nchristina\nmae\nneil\n"
@scene
def shell_pipe():
    s=Manual(title="Shell pipes")
    s.step(1.4,"Select some lines",1)
    s.press(1.8,["x"],"x"); s.press(2.3,["x"]*4,"x",dt=.25)
    s.step(4.0,":pipe sort replaces them with sort's output",2)
    colon(s,4.5,"pipe sort",.1)
    s.step(7.2,"Any filter works, such as tr",3)
    colon(s,7.7,"pipe tr a-z A-Z",.09)
    s.step(11.2,"Each pipe is one step to undo",4)
    s.press(11.7,["u"],"u"); s.press(12.9,["u"],"u")
    return dict(setup=files("crew.md",keys=["3G"]),score=s,dur=15.0,config=dict(extra_files={"crew.md":CREW}))

# ------------------------------------------------------------------ Git
REMOTE="git init -q --bare /home/you/orbit.git; git remote add origin /home/you/orbit.git; git push -qu origin main\n"
COMET="""\
git switch -qc comet-tails
sed -i 's/pub returns_in: u32,/&\\n    pub brightness: f64,/' src/comet.rs; git commit -qam 'Let comets glow'
printf '\\n/// Twice in one lifetime, if you are lucky.\\npub const LEGS: u32 = 2;\\n' >>src/comet.rs; git commit -qam 'Count the visits'
git switch -q main
"""
CHANGES="sed -i 's/radius \\* 1.8/radius * 2.0/' src/sky.rs; printf '\\nBring a telescope.\\n' >>README.md; echo '//! The quiet one.' >src/moon.rs\n"
def git_at(*keys,path="src/sky.rs",wait=.8):
    """A file in the pane, Git read, then keys pressed one group at a time. Nothing is left selected."""
    def setup(c):
        opened(path)(c)
        for k in keys: c.k(k,wait)
    return setup
def message(s,t,text,dt=.08):
    """Write text in the commit message buffer, which opens in Insert."""
    t=s.typ(t,text,dt); s.press(t+.3,[ESC],"Esc"); return t+.3

@scene
def git_try():
    s=Manual(title="Git",sub="a typical commit")
    s.step(1.4,"Space g g lists the changed files",1)
    s.press(1.8,[SP,"g","g"],"Space g g")
    s.step(4.0,"x selects rows, and Tab s stages them",2)
    s.press(4.5,["x"],"x"); s.press(5.2,["x"],"x"); s.press(6.2,["\t","s"],"Tab s",dt=.5)
    s.step(8.6,"Tab c opens a commit message",3)
    s.press(9.1,["\t","c"],"Tab c",dt=.5)
    t=message(s,10.8,"Give Saturn wider rings")
    s.step(14.4,":w saves it. That is the commit",4)
    s.press(14.9,[":"],":"); s.typ(15.3,"w"); s.press(15.8,[CR],"Enter")
    s.step(18.0,"Tab P pushes it",5)
    s.press(18.5,["\t","P"],"Tab P",dt=.5)
    return dict(setup=git_at(),score=s,dur=22.5,config=dict(prep=REMOTE+CHANGES),wait=1)

@scene
def git_keys():
    s=Manual(title="Git keys")
    s.step(1.4,"Space g lists the Git commands")
    s.press(1.8,[SP,"g"],"Space g",life=3.0)
    s.step(5.0,"d shows this file's unstaged changes")
    s.press(5.5,["d"],"d")
    s.step(8.0,"Space g l shows the commit history")
    s.press(8.5,[SP,"g","l"],"Space g l")
    s.step(11.0,"Ctrl-o goes back, one step at a time")
    s.press(11.5,["\x0f"],"Ctrl-o"); s.press(12.8,["\x0f"],"Ctrl-o")
    return dict(setup=git_at(),score=s,dur=15.0,config=dict(prep=CHANGES))

@scene
def git_gutter():
    s=Manual(title="Status line and gutter")
    s.step(1.4,"A new line gets a + in the gutter")
    s.press(1.8,["o"],"o"); s.typ(2.4,"pub moons: u32,",.09); s.press(4.0,[ESC],"Esc")
    s.ring(4.3,5.6,(1,6,4,6))
    s.step(5.8,"A changed line gets a ~")
    s.press(6.3,["1","2","G"],"12 G"); s.press(7.2,["A"],"A"); s.typ(7.7," Roughly.",.1); s.press(8.8,[ESC],"Esc")
    s.ring(9.1,10.2,(1,12,4,12))
    s.step(10.4,"A - shows where lines were removed")
    s.press(10.9,["4","G"],"4 G"); s.press(11.8,["x"],"x"); s.press(12.5,["d"],"d")
    s.ring(12.9,14.0,(1,4,4,4))
    s.step(14.2,"The status line counts changed files")
    s.press(14.7,["\x13"],"Ctrl-s")
    s.ring_text(15.6,18.2,-2,"main ↑1 ~1 ?1")
    return dict(setup=files("src/planet.rs",keys=["5G"]),score=s,dur=19.0,
        config=dict(prep=REMOTE+"printf '\\nBring a telescope.\\n' >>README.md; git commit -qam 'Add some advice'; echo '//! The quiet one.' >src/moon.rs\n"),wait=1)

TWICE="sed -i 's/radius \\* 1.8/radius * 2.0/' src/sky.rs; git add src/sky.rs; sed -i 's/radius \\* 2.5/radius * 3.0/' src/sky.rs; printf '\\nBring a telescope.\\n' >>README.md; echo '//! The quiet one.' >src/moon.rs\n"
@scene
def git_changes():
    s=Manual(title="Reading the changed-file list")
    s.step(1.4,"The first row adds everything up",1)
    s.press(1.8,[SP,"g","g"],"Space g g")
    s.ring_text(2.6,4.4,1,"# main · 1 staged · 2 not staged · 1 untracked · +5 -2")
    s.step(4.8,"src/sky.rs was edited again after staging",2)
    s.step(7.2,"A staged row shows what is staged",3)
    s.press(7.7,[CR],"Enter")
    s.step(10.4,"On the other row, what it would leave out",4)
    s.press(10.9,["\x0f"],"Ctrl-o"); s.press(12.0,["/"],"/"); s.typ(12.4,"sky",.12); s.press(13.1,[CR],"Enter"); s.press(13.8,[","],","); s.press(14.6,["n"],"n"); s.press(15.6,[CR],"Enter")
    return dict(setup=git_at(path="README.md"),score=s,dur=19.0,config=dict(prep=TWICE))

@scene
def git_stage_hunk():
    s=Manual(title="Staging",sub="part of a file")
    s.step(1.4,"Space g d shows what isn't staged",1)
    s.press(1.8,[SP,"g","d"],"Space g d")
    s.step(4.2,"Move to a hunk, and Tab s stages only that",2)
    s.press(4.7,["\x04"],"Ctrl-d"); s.press(6.2,["\t","s"],"Tab s",dt=.5)
    s.step(8.8,"Now the file is listed in both groups",3)
    s.press(9.3,[SP,"g","g"],"Space g g")
    return dict(setup=git_at(),score=s,dur=13.0,config=dict(prep="sed -i 's/labels: bool,/names: bool,/; s/self.time += dt;/self.time += dt * 2.0;/' src/sky.rs\n"))

@scene
def git_commit():
    s=Manual(title="Committing")
    s.step(1.4,"Tab i shows everything that is staged",1)
    s.press(1.8,["\t","i"],"Tab i",dt=.5)
    s.step(5.0,"Tab c in the list opens the message",2)
    s.press(5.5,["\x0f"],"Ctrl-o"); s.press(6.7,["\t","c"],"Tab c",dt=.5)
    s.step(8.8,"Write it above the comments",3)
    message(s,9.3,"Give Saturn wider rings",.07)
    s.step(12.6,":w commits, and brings the list back",4)
    s.press(13.1,[":"],":"); s.typ(13.5,"w"); s.press(14.0,[CR],"Enter")
    return dict(setup=git_at(SP+"gg"),score=s,dur=17.5,config=dict(prep=CHANGES+"git add src\n"))

@scene
def git_discard():
    s=Manual(title="Discarding")
    s.step(1.4,"Select the files whose changes should go",1)
    s.press(1.8,["x"],"x"); s.press(2.6,["x"],"x")
    s.step(3.8,"Tab D asks before it throws anything away",2)
    s.press(4.3,["\t","D"],"Tab D",dt=.5)
    s.step(7.6,"Enter discards it. This can't be undone",3)
    s.press(8.1,[CR],"Enter")
    return dict(setup=git_at(SP+"gg"),score=s,dur=11.5,config=dict(prep=CHANGES))

@scene
def git_diffs():
    s=Manual(title="Diffs")
    s.step(1.4,"Space g d shows what isn't staged",1)
    s.press(1.8,[SP,"g","d"],"Space g d")
    s.step(4.8,"Space g D shows the whole file twice",2)
    s.press(5.3,["\x0f"],"Ctrl-o"); s.press(6.2,[SP,"g","D"],"Space g D")
    s.step(8.8,"The two sides scroll together",3)
    s.press(9.2,["\x04"],"Ctrl-d"); s.press(10.0,["\x04"],"Ctrl-d"); s.press(11.4,["g","g"],"g g")
    s.step(12.4,":do gives the pane back to the file",4)
    colon(s,12.9,"do",.14)
    return dict(setup=git_at(),score=s,dur=16.5,size=WIDE,
        config=dict(prep="sed -i 's/labels: bool,/names: bool,/; /if p.rings/,+2d; s/self.time += dt;/self.time += dt * 2.0;\\n        self.redraw = true;/' src/sky.rs\n"))

@scene
def git_checkout():
    s=Manual(title="Checking out a branch")
    s.step(1.4,"Space g b lists the branches",1)
    s.press(1.8,[SP,"g","b"],"Space g b")
    s.step(4.0,"Move to one and press Enter to check it out",2)
    s.press(4.5,["g","g"],"g g"); s.press(5.3,["j"],"j"); s.press(6.4,[CR],"Enter")
    s.ring_text(7.6,9.4,-2,"comet-tails")
    s.step(9.8,"Open files are read again from that branch",3)
    s.ring(10.2,12.8,(1,6,50,6))
    def setup(c): opened("src/comet.rs")(c); c.k(CW+"v",.5); quiet(c)
    return dict(setup=setup,score=s,dur=13.5,size=WIDE,config=dict(prep=REMOTE+COMET),wait=1)

@scene
def git_branch_new():
    s=Manual(title="Creating and deleting branches")
    s.step(1.4,"Tab n creates a branch and switches to it",1)
    s.press(1.8,["\t","n"],"Tab n",dt=.5); s.typ(3.4,"rings",.14); s.press(4.5,[CR],"Enter")
    s.step(6.4,"Tab D deletes the selected branch",2)
    s.press(6.9,["g","g"],"g g"); s.press(7.6,["j"],"j"); s.press(8.4,["\t","D"],"Tab D",dt=.5)
    s.step(10.6,"Unmerged commits, so type its name",3)
    s.typ(11.3,"comet-tails",.12); s.press(13.0,[CR],"Enter")
    return dict(setup=git_at(SP+"gb"),score=s,dur=16.5,config=dict(prep=REMOTE+COMET),wait=1)

@scene
def git_branch_worktree():
    s=Manual(title="A worktree from a branch")
    s.step(1.4,"Tab w asks where to put the worktree",1)
    s.press(1.8,["g","g"],"g g"); s.press(2.6,["j"],"j"); s.press(3.4,["\t","w"],"Tab w",dt=.5)
    s.step(5.4,"Type a path. Here, beside the project",2)
    s.typ(5.9,"../orbit-comet",.11); s.press(8.0,[CR],"Enter")
    s.step(9.8,"The branch now names its worktree",3)
    s.press(10.3,[SP,"g","b"],"Space g b")
    return dict(setup=git_at(SP+"gb"),score=s,dur=13.5,config=dict(prep=REMOTE+COMET),wait=1)

@scene
def git_worktrees():
    s=Manual(title="Worktrees",sub="in mux mode")
    s.step(1.4,"Space g w lists the worktrees",1)
    s.press(1.8,[SP,"g","w"],"Space g w")
    s.step(4.0,"Enter switches to that worktree's session",2)
    s.press(4.5,["j"],"j"); s.press(5.4,[CR],"Enter")
    s.step(8.6,"Each has its own buffers and terminals",3)
    s.press(9.1,[SP,"b","b"],"Space b b"); s.press(11.2,[ESC],"Esc")
    s.step(12.0,"Space g w and Enter switch back",4)
    s.press(12.5,[SP,"g","w"],"Space g w"); s.press(14.0,["g","g"],"g g"); s.press(14.8,[CR],"Enter")
    s.step(16.8,"Your files are still open here",5)
    s.press(17.3,[SP,"b","b"],"Space b b")
    return dict(setup=git_at(path="src/comet.rs"),score=s,dur=20.5,config=dict(prep=COMET+"git worktree add -q ../orbit-comet comet-tails\n",mux=True),wait=1.5)

@scene
def git_worktree_remove():
    s=Manual(title="Removing a worktree")
    s.step(1.4,"Tab D says what it will remove",1)
    s.press(1.8,["g","g"],"g g"); s.press(2.6,["j"],"j"); s.press(3.4,["\t","D"],"Tab D",dt=.5)
    s.step(6.8,"Enter removes the worktree",2)
    s.press(7.3,[CR],"Enter")
    s.step(9.2,"Its branch is still there",3)
    s.press(9.7,[SP,"g","b"],"Space g b")
    return dict(setup=git_at(SP+"gw"),score=s,dur=13.0,config=dict(prep=COMET+"git worktree add -q ../orbit-comet comet-tails\n"),wait=1)

@scene
def git_compare_tips():
    s=Manual(title="Committed comparisons")
    s.step(1.4,"Tab d compares a branch's tip with yours",1)
    s.press(1.8,["g","g"],"g g"); s.press(2.5,["j"],"j"); s.press(3.3,["\t","d"],"Tab d",dt=.5)
    s.step(6.4,"Enter shows a file's diff",2)
    s.press(6.9,[CR],"Enter")
    s.step(9.4,"Tab d shows it side by side",3)
    s.press(9.9,["\x0f"],"Ctrl-o"); s.press(11.0,["\t","d"],"Tab d",dt=.5)
    return dict(setup=git_at(SP+"gb"),score=s,dur=15.0,size=WIDE,config=dict(prep=COMET))

@scene
def git_history():
    s=Manual(title="Commit history")
    s.step(1.4,"Space g l lists the newest commits",1)
    s.press(1.8,[SP,"g","l"],"Space g l")
    s.step(4.2,"Move or search as in any buffer",2)
    s.press(4.7,["/"],"/"); s.typ(5.1,"rings",.12); s.press(6.0,[CR],"Enter"); s.press(6.8,[ESC],"Esc")
    s.step(7.8,"Enter shows the commit and its diff",3)
    s.press(8.3,[CR],"Enter")
    return dict(setup=git_at(),score=s,dur=12.5)

@scene
def git_network():
    s=Manual(title="Commit network")
    s.step(1.4,"Space g n draws the commit network",1)
    s.press(1.8,[SP,"g","n"],"Space g n")
    s.step(5.2,"Tab h shows only what HEAD can reach",2)
    s.press(5.7,["\t","h"],"Tab h",dt=.5)
    s.step(8.6,"Enter shows the commit and its parents",3)
    s.press(9.1,["g","g"],"g g"); s.press(9.8,["j"],"j"); s.press(10.6,[CR],"Enter")
    return dict(setup=git_at(),score=s,dur=14.5,size=WIDE,config=dict(prep=COMET+"""\
git switch -qc rings; sed -i 's/radius \\* 1.8/radius * 2.0/' src/sky.rs; git commit -qam 'Widen the rings'; git switch -q main
printf '\\nBring a telescope.\\n' >>README.md; git commit -qam 'Add some advice'
git merge -q --no-ff -m 'Merge branch rings' rings; git switch -qc moons; echo '//! The quiet one.' >src/moon.rs; git add .; git commit -qm 'Start on the moon'; git switch -q main
"""),wait=1)

@scene
def git_search():
    s=Manual(title="Searching commits")
    s.step(1.4,"Space g f searches commit messages",1)
    s.press(1.8,[SP,"g","f"],"Space g f"); s.typ(3.4,"sun",.2)
    s.step(5.6,"The preview shows the whole message",2)
    s.press(6.1,["\x7f"]*3,"Backspace",dt=.1); s.typ(7.0,"uranus",.14)
    s.step(9.2,"Enter shows the commit",3)
    s.press(9.7,[CR],"Enter")
    return dict(setup=git_at(),score=s,dur=13.5,size=WIDE)

@scene
def git_blame():
    s=Manual(title="Blame")
    s.step(1.4,"Space g B shows who changed each line",1)
    s.press(1.8,[SP,"g","B"],"Space g B")
    s.step(4.6,"Enter on a line opens its commit",2)
    s.press(5.1,["8","G"],"8 G"); s.press(6.4,[CR],"Enter")
    s.step(9.4,"Ctrl-o goes back to the blame",3)
    s.press(9.9,["\x0f"],"Ctrl-o")
    return dict(setup=git_at(),score=s,dur=12.5,size=WIDE,
        config=dict(prep="sed -i 's/labels: bool,/names: bool,/' src/sky.rs; git commit -qam 'Call them names'\n"))

@scene
def git_stash():
    s=Manual(title="Stashes")
    s.step(1.4,":git-stash-all puts your changes away",1)
    colon(s,1.8,"git-stash-all rings",.08); s.press(5.4,[CR],"Enter")
    s.step(7.0,"Space g t lists the stashes",2)
    s.press(7.5,[SP,"g","t"],"Space g t")
    s.step(9.6,"Tab a applies one, after you confirm",3)
    s.press(10.1,["\t","a"],"Tab a",dt=.5); s.press(12.4,[CR],"Enter")
    s.step(14.2,"The changes are back",4)
    s.press(14.7,[SP,"g","g"],"Space g g")
    return dict(setup=git_at(SP+"gg"),score=s,dur=17.5,config=dict(prep="sed -i 's/radius \\* 1.8/radius * 2.0/' src/sky.rs; printf '\\nBring a telescope.\\n' >>README.md\n"))

@scene
def git_merge():
    s=Manual(title="Reviewing a merge")
    s.step(1.4,"Tab m reviews merging the selected branch",1)
    s.press(1.8,["g","g"],"g g"); s.press(2.5,["j"],"j"); s.press(3.3,["\t","m"],"Tab m",dt=.5)
    s.step(7.8,"a approves it. Nothing is committed yet",2)
    s.press(8.3,["a"],"a")
    s.step(11.0,"Tab C in the file list continues",3)
    s.press(11.5,[SP,"g","g"],"Space g g"); s.press(13.4,["\t","C"],"Tab C",dt=.5); s.press(16.6,["a"],"a")
    s.step(18.4,"Saving the message creates the commit",4)
    s.press(18.9,["\x1b"],"Esc"); s.press(19.9,[":"],":"); s.typ(20.3,"w"); s.press(20.9,[CR],"Enter")
    return dict(setup=git_at(SP+"gb"),score=s,dur=23.5,config=dict(mux=True,prep=COMET+"printf '\\nBring a telescope.\\n' >>README.md; git commit -qam 'Add some advice'\n"),wait=2)

CONFLICT="""\
git switch -qc rings; sed -i 's/labels: bool,/names: bool,/; s/radius \\* 1.8/radius * 2.2/' src/sky.rs; git commit -qam 'Widen the rings'
git switch -q main; sed -i 's/labels: bool,/titles: bool,/; s/radius \\* 1.8/radius * 2.0/' src/sky.rs; git commit -qam 'Tidy the rings'
git merge rings
"""
@scene
def git_conflicts():
    s=Manual(title="Resolving conflicts")
    s.step(1.4,"Space g c lists the files in conflict",1)
    s.press(1.8,[SP,"g","c"],"Space g c")
    s.step(3.8,"Enter opens one at its first conflict",2)
    s.press(4.3,[CR],"Enter")
    s.step(6.8,"Tab t takes Other, Tab o keeps Current",3)
    s.press(7.3,["\t","t"],"Tab t",dt=.6); s.press(9.6,["\t","n"],"Tab n",dt=.6); s.press(11.4,["\t","o"],"Tab o",dt=.6)
    s.step(13.6,"Save, then Tab r and a resolve the file",4)
    s.press(14.1,["\x13"],"Ctrl-s"); s.press(15.2,["\t","r"],"Tab r",dt=.6); s.press(18.0,["a"],"a")
    s.step(20.0,"Tab c in the list continues the merge",5)
    s.press(20.5,[SP,"g","c"],"Space g c"); s.press(22.0,["\t","c"],"Tab c",dt=.6); s.press(25.2,["a"],"a")
    return dict(setup=git_at(path="README.md"),score=s,dur=28.0,config=dict(mux=True,prep=CONFLICT),wait=2)

AHEAD="""git clone -q /home/you/orbit.git /home/you/.other; (cd /home/you/.other; echo '/// Mostly dust.' >>src/comet.rs; git commit -qam 'Explain comets'; git push -q); rm -rf /home/you/.other\n"""
@scene
def git_fetch():
    s=Manual(title="Fetch")
    s.step(1.4,"Tab f fetches this branch from the remote",1)
    s.press(1.8,["\t","f"],"Tab f",dt=.5)
    s.step(5.4,"↓1: your branch is one commit behind",2)
    s.ring_text(5.6,8.2,2,"[↓1]")
    s.step(8.6,"Tab p pulls it into your branch",3)
    s.press(9.1,["\t","p"],"Tab p",dt=.5)
    return dict(setup=git_at(SP+"gb"),score=s,dur=13.0,config=dict(prep=REMOTE+AHEAD),wait=1.5)

@scene
def git_pull():
    s=Manual(title="Pull",sub="when both sides have moved on")
    s.step(1.4,"Both sides have a new commit",1)
    s.ring_text(1.7,3.6,2,"[↑1 ↓1]")
    s.step(4.0,"Tab p offers to replay yours on top",2)
    s.press(4.5,["\t","p"],"Tab p",dt=.5)
    s.step(8.2,"Enter does it. Esc would leave things alone",3)
    s.press(8.7,[CR],"Enter")
    s.step(11.0,"Your commit is now the newest",4)
    s.press(11.5,[SP,"g","l"],"Space g l")
    return dict(setup=git_at(SP+"gb"),score=s,dur=15.0,config=dict(prep=REMOTE+AHEAD+"printf '\\nBring a telescope.\\n' >>README.md; git commit -qam 'Add some advice'; git fetch -q\n"),wait=1.5)

@scene
def git_push():
    s=Manual(title="Push")
    s.step(1.4,"This branch has no upstream yet",1)
    s.step(3.6,"Tab P pushes it and sets the upstream",2)
    s.press(4.1,["\t","P"],"Tab P",dt=.5)
    s.step(7.4,"It is on the remote, and in step",3)
    s.ring_text(7.7,9.6,2,"[=]")
    return dict(setup=git_at(SP+"gb","gg","j"),score=s,dur=10.5,config=dict(prep=REMOTE+COMET),wait=1.5)

@scene
def git_refresh():
    s=Manual(title="Automatic refresh")
    s.step(1.4,"Stage a file from a terminal",1)
    run(s,1.9,"git add README.md",.09)
    s.step(6.0,"The list catches up by itself",2)
    s.step(8.4,"The same goes for a commit",3)
    run(s,8.9,"git commit -qm 'Add some advice'",.07)
    def setup(c):
        opened("src/sky.rs")(c); c.k(SP+"gg",.8); c.k(CW+"s",.5); c.k(SP+"tn",1.2); c.k(CB,.4); c.k("i",.4)
    return dict(setup=setup,score=s,dur=15.5,config=dict(prep=CHANGES,refresh=1))

@scene
def git_init():
    s=Manual(title="A project outside Git")
    s.step(1.4,"Git commands find no repository",1)
    s.press(1.8,[SP,"g","g"],"Space g g")
    s.step(4.6,"Run git init in a terminal",2)
    s.press(5.1,[SP,"t","n"],"Space t n"); run(s,6.8,"git init -q",.1)
    s.step(9.6,"The branch appears in the status line",3)
    return dict(setup=lambda c:(c.cmd("open src/sky.rs",.6),quiet(c)),score=s,dur=14.0,size=WIDE,config=dict(prep="rm -rf .git\n",refresh=1))

if __name__=="__main__":
    n=sys.argv[1]; d=TAKES[n](); cols,rows=d.get("size",(80,22))
    if (COLS,ROWS)!=(cols,rows):      # the engine reads the terminal size as it loads
        os.execve(sys.executable,[sys.executable]+sys.argv,dict(os.environ,COLS=str(cols),ROWS=str(rows)))
    take(n,d["setup"],d["score"],d["dur"],d.get("shell",False),d.get("config"),d.get("wait",0))
