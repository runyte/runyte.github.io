# User guide videos

`static/videos/guide/` holds the short clips shown in the user guide's First
steps, Panes, Files and buffers, Git and Terminals chapters, and in the Custom
key bindings sections on submodes and temporary modes. `data/guide_videos.yaml`
says which page, and which heading in it, each clip goes under. `layouts/partials/guide/video.html` draws one.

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
| `terminals-try.mp4` | Terminals' Try it: `Space t n`, `git log --stat`, `Ctrl-\` twice, `/comet`, `n`, `i`, `Ctrl-\`, `Space t q`, `Space t t`, `Enter`, `Ctrl-w t` twice |
| `terminal-keys.mp4` | The `Space t` hints, `Space t r`, then in review `g w`, `v e`, `y`, `p` |
| `terminal-start.mp4` | `:terminal-file-directory`, `Space t q`, `Tab t` in an explorer |
| `floating-terminals.mp4` | `Ctrl-w t` three times, `Space t N`, `Space t c`, `Space t q` twice |
| `terminal-modes.mp4` | A counting loop in Insert, live Normal and review, then `i` and `Ctrl-c` |
| `terminal-review.mp4` | Review: `/src/sky.rs`, `y`, `p`; `/src/planet.rs`, `g f` |
| `terminal-output.mp4` | `Space t y`, `%`, `s the`, `Alt-o` |
| `terminal-send.mp4` | A command written in `Space b n`, `:terminal-send 2`, `Enter` in the terminal |
| `terminal-sessions.mp4` | `Space t q` while a loop runs, `Space t t`, `Enter`, `Ctrl-c`, `exit` |
| `terminal-list.mp4` | `Space t t`, `Ctrl-n`, `Ctrl-p`, `Tab`, Float |
| `terminal-numbers.mp4` | Two terminals, `exit` in the first, `Space t n` takes number 1 again, `Space t r` |
| `terminal-emulation.mp4` | `vim src/sky.rs`, a few motions, `:q` |
| `terminal-scrollback.mp4` | The wheel up and down, then `g g` and `g e` in review |
| `terminal-mouse.mp4` | Clicks and the wheel in `vim` |
| `files-try.mp4` | Files' Try it: `Space f`, `Tab`, `Space e`, `o`, `:w`, `Enter` twice, `Space b b` |
| `file-keys.mp4` | `?` twice in a Markdown file, `Space E`, `Space b n`, `Space b c`, `Space ?` |
| `finder.mp4` | `Space f`, a query, `Ctrl-n` with the preview, `Tab`, `Enter` (110 × 30) |
| `finder-keys.mp4` | `Ctrl-v`, `Ctrl-s`, `Ctrl-t` twice, `Space` on an empty query (110 × 30) |
| `finder-query.mp4` | Four queries: letters in order, two terms, a trailing `/`, a capital letter |
| `finder-scopes.mp4` | `Space f`, `Space / a`, `Space / p` with ignored files under `target/` |
| `open-links.mp4` | `g f` on a path and on a Markdown link, `Ctrl-o` |
| `open-at-line.mp4` | `runyte +LINE:COLUMN` with two files, `Space b b` |
| `save-close.mp4` | `o`, `Space b c` refused, `Ctrl-s`, `Space b c` |
| `buffer-list.mp4` | `Space b b`, a filter, `Enter`, `Tab`, Close hidden buffers |
| `directory-edit.mp4` | `c` on a name, `x d`, `o` for a file and a directory, `:w`, `Enter` |
| `directory-apply.mp4` | `x x d`, `:w`, `Esc`, `u`, then the same again and `Enter` |
| `directory-display.mp4` | `.` twice, `?`, `Tab` |
| `directory-move.mp4` | `Space w v`, `Enter`, `x d` on the left, `p` on the right, `:w`, `Enter` |
| `directory-tree.mp4` | `Space d t`, `Space d d`, `k k`, `Enter`, `Ctrl-w h`, `h`, `l`, `Space d t` |
| `tree-actions.mp4` | `v`, `n`, `r`, `d`, `y` |
| `tree-width.mp4` | Dragging the tree's border |
| `stale-file.mp4` | `sed` in a terminal below the file, `Space b d`, `Space r` |
| `compare-files.mp4` | `:dt`, `:open`, `:dt`, `Ctrl-d` twice, `g g`, `:do` (110 × 30) |
| `binary-file.mp4` | `Enter` on an audio file, a program name, `Esc` |
| `shell-pipe.mp4` | `x` five times, `:pipe sort`, `:pipe tr`, `u u` |
| `git-try.mp4` | Git's Try it: `Space g g`, `x x`, `Tab s`, `Tab c`, `:w`, `Tab P` |
| `git-keys.mp4` | The `Space g` hints, `d`, `Space g l`, `Ctrl-o` twice |
| `git-gutter.mp4` | `o`, `A` and `x d` in a tracked file, `Ctrl-s` |
| `git-changes.mp4` | `Space g g`, `Enter` on both rows of `src/sky.rs` |
| `git-stage-hunk.mp4` | `Space g d`, `Ctrl-d`, `Tab s`, `Space g g` |
| `git-commit.mp4` | `Tab i`, `Ctrl-o`, `Tab c`, a message, `:w` |
| `git-discard.mp4` | `x x`, `Tab D`, `Enter` |
| `git-diffs.mp4` | `Space g d`, `Space g D`, `Ctrl-d` twice, `g g`, `:do` (110 × 30) |
| `git-checkout.mp4` | `Space g b`, `Enter`, with a file in the left pane (110 × 30) |
| `git-branch-new.mp4` | `Tab n`, a name; `Tab D`, the name, `Enter` |
| `git-branch-worktree.mp4` | `Tab w`, a path, `Enter`, `Space g b` |
| `git-worktrees.mp4` | `Space g w`, `Enter` there and back, `Space b b` in each, in a persistent session |
| `git-worktree-remove.mp4` | `Tab D`, `Enter`, `Space g b` |
| `git-compare-tips.mp4` | `Tab d` on a branch, `Enter`, `Ctrl-o`, `Tab d` (110 × 30) |
| `git-history.mp4` | `Space g l`, `/`, `Enter` |
| `git-network.mp4` | `Space g n`, `Tab h`, `Enter` (110 × 30) |
| `git-search.mp4` | `Space g f`, two queries, `Enter` (110 × 30) |
| `git-blame.mp4` | `Space g B`, `8 G`, `Enter`, `Ctrl-o` (110 × 30) |
| `git-stash.mp4` | `:git-stash-all`, `Space g t`, `Tab a`, `Space g g` |
| `git-merge.mp4` | `Tab m`, `a`, `Space g g`, `Tab C`, `a`, `:w`, in a persistent session |
| `git-conflicts.mp4` | `Space g c`, `Enter`, `Tab t`, `Tab n`, `Tab o`, `Ctrl-s`, `Tab r`, `a`, `Space g c`, `Tab c`, `a`, in a persistent session |
| `git-fetch.mp4` | `Tab f`, `Tab p` |
| `git-pull.mp4` | `Tab p` on a diverged branch, `Enter`, `Space g l` |
| `git-push.mp4` | `Tab P` on a branch with no upstream |
| `git-refresh.mp4` | `git add` and `git commit` in a terminal beside the list |
| `git-init.mp4` | `Space g g`, `git init` in a terminal |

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
Custom key bindings chapter's own examples, so change them together. The Terminals
takes run real commands in the take's shell, so the fixture commits Orbit with
fixed dates, the shell runs with `TZ=UTC`, and the takes that need a running
program use a loop that counts rather than a clock: nothing on screen gives
away when or where a clip was recorded. The Panes
takes set `editor.zen_width: 56`, because at 80 columns the default 100 leaves
Zen nothing to centre. Mouse gestures are SGR mouse reports; `manual.py` draws
the pointer from the take's `ptr` track, with a soft ring while a button is
down.

The Files and Git takes use a few more settings. `prep` is a shell script
that runs in Orbit before Runyte starts, to make branches, remotes, stashes and
conflicts. It runs with a fixed date, so commit hashes and dates stay the same
from one recording to the next. `extra_files` adds files, `refresh` turns on
the automatic Git refresh, and `mux` starts a persistent session: switching
between worktrees needs one, and in 0.5.0 the merge reviews are only drawn in
one. The fixture also gives every file a fixed date and replaces
`/etc/passwd`, so a listing's details never name the person recording. A take
with `size=WIDE` runs at 110 × 30, because the Finder's and commit search's
previews and side-by-side diffs need the room; `manual.py` reads the size from
the recording and draws it at a smaller scale.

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
