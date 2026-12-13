"""Capture the Screenshots page's About image: RUNYTE_REPO=... RUNYTE_BIN=... python3 about.py OUTPUT.webp"""
import os, sys
from pathlib import Path
sys.dont_write_bytecode=True
os.environ.update(COLS="160",ROWS="58")
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"guide"))
import engine, fixture
out=Path(sys.argv[1]).resolve()
root=fixture.build("about_screenshot")
config=root/"settings/config.yaml"; config.write_text(config.read_text().replace("theme: neobones-dark","theme: gruvbox"))
fixture.clean_env(); os.environ["DEMO_BIN"]=fixture.binary("terminal")
o=engine.options(root); o.font_size,o.cell_width,o.cell_height=20,12,26; o.background,o.foreground="#282828","#ebdbb2"
with engine.Cap(o) as c:
    engine.fix_stream(c); c.pump(1.5); c.expect("Getting around"); c.pump(2)
    c.save(out)
