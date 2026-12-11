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

def take(name,setup,score,dur,shell=False,config=None):
    """config: extra settings for the take, as fixture.build's keyword arguments."""
    root=fixture.build(name,shell=shell,**(config or {})); fixture.clean_env(); os.environ["DEMO_BIN"]="/bin/bash" if shell else fixture.binary("terminal")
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
    s=Manual(title="A submode",sub="delete what?")
    s.step(1.4,"Press d, and the status line shows DEL",1)
    s.press(1.9,["d"],"d"); s.ring(2.2,4.6,(0,ROWS-2,4,ROWS-2))
    s.step(4.8,"Press w: the word is cut, and you are back in Normal",2)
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

if __name__=="__main__":
    n=sys.argv[1]; d=TAKES[n](); take(n,d["setup"],d["score"],d["dur"],d.get("shell",False),d.get("config"))
