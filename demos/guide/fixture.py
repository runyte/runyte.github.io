"""Build the Orbit workspace, shell startup file and settings for one take."""
import os, shutil, subprocess, textwrap
from pathlib import Path
import files
HERE=Path(__file__).resolve().parent
BIN=os.environ.get("RUNYTE_BIN","")         # the release binary to record; read before clean_env()
CONFIG="""\
theme: neobones-dark
lsp:
  enable: false
editor:
  soft_wrap: {wrap}
  font_size: {font}
  command_mode_dim: false
{editor}git:
  refresh_interval_seconds: {refresh}
{extra}"""

# Commands a take runs in the sandbox before Runyte starts, such as branches, worktrees and a remote. Their
# paths are then the sandbox's. Commits made here and during the take get the same fixed date.
PREP="""\
export TZ=UTC GIT_AUTHOR_DATE=2026-11-16T10:00:00+0000 GIT_COMMITTER_DATE=2026-11-16T10:00:00+0000
git config --global user.name Orbit; git config --global user.email orbit@example.com
git config --global init.defaultBranch main; git config --global advice.detachedHead false
cd /home/you/orbit
{prep}
cd {start}
"""

def build(name, wrap="false", font=40, extra="", shell=False, editor="", writable=False, prep="", extra_files=None, refresh=0, mux=False):
    """Returns the take's root, holding orbit/, home/, settings/ and run/.

    prep: shell lines run inside the sandbox, in the project, before Runyte starts.
    extra_files: untracked or ignored files to add after the commits, as {path: text}.
    refresh: seconds between automatic Git refreshes; 0 turns them off, so nothing moves on its own.
    mux: the take runs in mux mode. Its session hosts end with the sandbox."""
    root=HERE/"takes"/name
    shutil.rmtree(root,ignore_errors=True)
    ws=root/"orbit"; (root/"home").mkdir(parents=True); (root/"settings").mkdir(); (root/"run").mkdir(mode=0o700)
    ws.mkdir()
    subprocess.run(["git","init","-q","-b","main",str(ws)],check=True)
    g=["git","-C",str(ws),"-c","user.name=Orbit","-c","user.email=orbit@example.com"]
    items=list(files.FILES.items()); n=len(files.COMMITS)
    for i,msg in enumerate(files.COMMITS):
        for p,text in items[i::n]:
            f=ws/p; f.parent.mkdir(parents=True,exist_ok=True); f.write_text(text)
        if i==n-1 and (HERE/"field-guide.pdf").exists(): shutil.copyfile(HERE/"field-guide.pdf",ws/"field-guide.pdf")
        # Fixed dates in UTC, so a clip that shows the log shows neither the recording time nor its time zone.
        when=dict(os.environ,GIT_AUTHOR_DATE=f"2026-11-{2+i:02d}T10:00:00+0000",GIT_COMMITTER_DATE=f"2026-11-{2+i:02d}T10:00:00+0000")
        subprocess.run(g+["add","-A"],check=True); subprocess.run(g+["commit","-q","--allow-empty","-m",msg],check=True,env=when)
    (ws/".git/info/exclude").write_text(".runyte/\n.Trash-*/\n")
    for p,text in (extra_files or {}).items():
        f=ws/p; f.parent.mkdir(parents=True,exist_ok=True); f.write_text(text)
    # Fixed modification times, for the explorer's details and sorting.
    for i,f in enumerate(sorted(p for p in ws.rglob("*") if ".git" not in p.relative_to(ws).parts)):
        at=1793613600+i*5400; os.utime(f,(at,at))       # from 2 November 2026, 10:00 UTC
    subprocess.run(["git","-C",str(ws),"status","--short"],check=True,stdout=subprocess.DEVNULL)
    start="/home/you" if shell else "/home/you/orbit"
    (root/"home/prep.sh").write_text(PREP.format(prep=prep,start=start))
    # The explorer names a file's owner, so the sandbox knows only "you".
    (root/"home/passwd").write_text(f"root:x:0:0::/root:/bin/sh\nyou:x:{os.getuid()}:{os.getgid()}::/home/you:/bin/bash\n")
    (root/"home/group").write_text(f"root:x:0:\nyou:x:{os.getgid()}:\n")
    (root/"settings/config.yaml").write_text(CONFIG.format(wrap=wrap,font=font,refresh=refresh,extra=extra+("workspace:\n  mode: persistent\n" if mux else ""),editor="".join(f"  {line}\n" for line in editor.splitlines())))
    (root/"home/.bashrc").write_text("PROMPT_COMMAND=\nPS1='\\[\\e[96m\\]\\W\\[\\e[0m\\] $ '\nexport GIT_PAGER=cat\nexport TZ=UTC\n")
    # The settings page saves by replacing the file, so a take that saves binds the whole directory.
    conf=(f"--bind {root}/settings /home/you/.config/runyte" if writable else
          f"--dir /home/you/.config/runyte --ro-bind {root}/settings/config.yaml /home/you/.config/runyte/config.yaml")
    (root/"run.sh").write_text(textwrap.dedent(f"""\
        #!/bin/bash
        # Runyte in a mount namespace that shows a neutral home directory.
        exec bwrap --dev-bind / / --tmpfs /home --dir /home/you --bind {root}/orbit /home/you/orbit \\
          --ro-bind {root}/home/.bashrc /home/you/.bashrc --bind {root}/run /home/you/.run \\
          ${{DEMO_BIND:-}} --setenv PATH /home/you/.local/bin:/usr/bin:/bin --setenv HOME /home/you --setenv SHELL /bin/bash --chdir {start} \\
          --ro-bind {root}/home/prep.sh /home/you/.prep.sh --ro-bind {root}/home/passwd /etc/passwd --ro-bind {root}/home/group /etc/group \\
          --dir /home/you/.local --dir /home/you/.local/bin --ro-bind {BIN} /home/you/.local/runyte --ro-bind {root}/bin/runyte /home/you/.local/bin/runyte \\
          --dir /home/you/.config {conf} \\
          --unsetenv WAYLAND_DISPLAY {"--unshare-pid --proc /proc " if mux else ""}--die-with-parent /bin/bash -c '. /home/you/.prep.sh >/home/you/.prep.log 2>&1; exec "$DEMO_BIN"'
        """)); (root/"run.sh").chmod(0o755)
    # Every take runs this wrapper, which gives Runyte the take's settings. The
    # recorder's own --config and file arguments are dropped: their host paths
    # may be hidden inside the sandbox.
    # /home is a tmpfs inside the sandbox, so the binary and wrapper are bound to fixed paths there.
    (root/"bin").mkdir(); (root/"bin/runyte").write_text(f'#!/bin/sh\nexec /home/you/.local/runyte --config /home/you/.config/runyte/config.yaml "$@"\n'); (root/"bin/runyte").chmod(0o755)
    return root

def clean_env():
    for k in list(os.environ):
        if k.startswith(("RUNYTE","CLAUDE","ANTHROPIC")): os.environ.pop(k)
    os.environ["PATH"]="/usr/local/bin:/usr/bin:/bin"
def binary(edition): return "/home/you/.local/bin/runyte"   # the wrapper run.sh binds, which adds --config
