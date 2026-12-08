# Overview tour

`static/videos/runyte-demo.mp4` is 74.7 seconds, 1920 × 1080, 60 fps,
H.264/yuv420p, and silent. The homepage hero and the demo overlay use it. The
editor README embeds a smaller encode of the same edit as a GitHub attachment.

| Time | Scene |
| --- | --- |
| 0–2 s | Title |
| 2–8.7 s | `m a f` selects a function, `/\bp\b` selects 12 matches in it, and `c` renames them all |
| 8.7–20.2 s | `Space E` opens the explorer; `/field` and Enter open a PDF. Two `Ctrl-f`, three `+`, and `z f` page, zoom and fit |
| 20.2–27.4 s | Six panes. Shift-Alt-drag extends two of them; Alt-drag swaps two columns |
| 27.4–40.4 s | Floating panes: `Ctrl-w t` and `Space t c` show three terminals, which are moved and resized; `Ctrl-w p` hides them |
| 40.4–47.2 s | The Navigator previews the hidden terminals live and brings one back |
| 47.2–52.1 s | `Space f` finds `src/glow.rs` and opens it |
| 52.1–72.1 s | Claude Code and Codex talk in `[agent channel]` |
| 72.1–74.7 s | Closing card |

Recorded from the Runyte 0.5.0 release binaries on Linux, in the `neobones-dark`
theme, on a small made-up Rust project. The PDF scene is the desktop edition in
an isolated Xvfb display; the rest is the terminal edition, replayed from its
PTY output. The captions, keycaps, pointer, camera moves and cards are added in
the edit. The editing plays at normal speed.

The PDF and the terminal animations were made for the recording. Both agents are
real and have Read only, which is all the channel needs. Their prompts are part
of the scene, and their typing and waiting are sped up.

The homepage still, `static/videos/runyte-demo-poster.webp`, is the frame at two
seconds. `layouts/index.html` and `assets/js/home.js` start the homepage video
there, past the title, so replace the video, the still and that time together.
`reviewed-take.json` records the hashes.
