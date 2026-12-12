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

if __name__=="__main__":
    n=sys.argv[1]; d=TAKES[n](); take(n,d["setup"],d["score"],d["dur"],d.get("shell",False),d.get("config"))
