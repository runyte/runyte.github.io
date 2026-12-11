# User guide videos

`static/videos/guide/` holds the short clips shown in the user guide's First
steps and Panes chapters, and in the Custom key bindings sections on submodes
and temporary modes. `data/guide_videos.yaml` says which page, and which heading in
it, each clip goes under. `layouts/partials/guide/video.html` draws one.

Each clip is 1920 × 1080, 30 fps, H.264/yuv420p and silent, with a WebP
poster beside it taken from its title card.

| Clip | Shows |
| --- | --- |
| `start.mp4` | `cd orbit`, `runyte`, the about page, the mode in the status line, the interaction line |
| `open-finder.mp4` | `Space f`, a query, `Down`/`Up`, `Enter` |
| `open-explorer.mp4` | `Space e`, `k` to `src/`, `Enter`, `j` to a file, `Enter` |
| `open-path.mp4` | `:open src/sk`, `Tab` to complete, `Enter` |
| `select-word.mp4` | `w`, `d`, `u`, `U` |
| `select-lines.mp4` | `x`, `x`, `y`, `p` |
| `select-search.mp4` | `s self`, `Enter`, `,` |
| `type-text.mp4` | `i`, typing, `Esc`, `Ctrl-s` |
| `browse.mp4` | `Space e`, `-`, `k k`, `Enter`, `j`, `Enter` |
| `split.mp4` | `Ctrl-w v`, `Space f`, `Ctrl-w s`, `Ctrl-w h`, `Ctrl-w l`, `Ctrl-w c` |
| `terminal.mp4` | `:terminal`, `ls`, `Ctrl-\` twice, `Space t q` |
| `help.mp4` | `Space` key hints, `Space ?`, the command palette |
| `panes-try.mp4` | Panes' Try it: `Space w v`, `Space f`, `Space w h`/`l`, `Space w z`, `Ctrl-w p`, `Space w c` |
| `pane-keys.mp4` | The `Space w` hints, `Space w x`, `Space w J`, `Space w o` |
| `splitting.mp4` | A directory listing split with `Space w v`, `Enter` in the new pane, `Space w c`, `Space b b` |
| `fast-keys.mp4` | `Ctrl-h`, `Ctrl-l` with `editor.fast_pane_keys`, in Normal and Insert |
| `move-panes.mp4` | Alt-drag to an outer edge, onto part of a pane and into its middle; `:move`, `l l`, `Enter` |
| `extend-pane.mp4` | Shift-Alt-drag in an `AA / BC` layout; `:merge`, `k`, `Esc` |
| `resize-mouse.mp4` | Dragging the border between two panes |
| `resize-keys.mp4` | `:resize`, `l` ten times, `u` twice, `Enter` |
| `equalize.mp4` | `Space w =` on an uneven layout |
| `floating.mp4` | `Ctrl-w P`, dragging the title and a border, `Ctrl-w p` twice |
| `zen.mp4` | `Space w f` twice, `Space w z` twice |
| `compact.mp4` | `Space o o`, Pane style, compact, `Ctrl-o` |
| `submode.mp4` | The guide's `delete-pending` operator: `d w`, `d d`, `d Esc` |
| `temporary.mp4` | `x`, `x`, `j`; then `i`, `Ctrl-o`, `g g` with the guide's one-command binding |

## Look

The clips keep the style of the README tour (`../overview/README.md`): the
`neobones-dark` theme, the framed window on a tinted backdrop, keycaps for
every key pressed, and a caption band. They are calmer than the tour: the
camera stays still, nothing shakes, and each step is numbered and held long
enough to read. A badge in the bottom right shows the editing mode, read from
the status line, so a viewer sees Normal, Insert, Select and Command change as
the keys are pressed. A yellow ring points at a part of the screen when the
caption talks about it.

## How they are made

A take can add settings with `config` (see `fixture.build`): `editor` lines
go under `editor:`, `extra` adds top-level sections such as `keys` and
`modes`, and `writable` lets the settings page save. The submode takes use the
Custom key bindings chapter's own examples, so change them together. The Panes
takes set `editor.zen_width: 56`, because at 80 columns the default 100 leaves
Zen nothing to centre. Mouse gestures are SGR mouse reports; `manual.py` draws
the pointer from the take's `ptr` track, with a soft ring while a button is
down.

The terminal edition of a release binary runs in a pseudo-terminal at 80 × 22
in a small made-up Rust project, Orbit (`files.py`), with a neutral home
directory (`fixture.py`, using `bwrap`). `takes.py` plays each take's keys at
fixed times and records the terminal output; nothing is sped up or cut.
`manual.py` replays that output and draws the frame around it. The first
clip types `runyte` into a shell, so its fixture puts a wrapper on `PATH` that
passes the take's settings.

The terminal renderer is the editor repository's
`skills/runyte-demo-videos`. `kit.py` and `engine.py` come from the README
tour. Python needs the packages in that skill's `requirements.txt`; the fonts
are JetBrains Mono Nerd Font Mono and Adwaita Mono.

```sh
export RUNYTE_REPO=path/to/runyte RUNYTE_BIN=path/to/runyte-0.5.0/runyte
python3 takes.py open_finder        # record a take into open_finder.json
python3 manual.py open_finder 5 8   # draw frames 5 s and 8 s in to check them
./finish.sh open_finder             # render and encode into out/
```

`takes.py` lists every take. Recordings, frames and `out/` are scratch; copy
the encoded clips and posters into `static/videos/guide/`.

When a release changes what a clip shows, record it again with that
release's binary. The guide text and a clip's captions should say the same
thing, so change both together.
