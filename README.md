# Crumb Concierge

A wordless 1024x1024 gag image for "World's Worst Guard Dog: The Snack Heist".

The guard dog is not stopping the heist. He is staffing it. Cap on backwards,
eyes squeezed shut with pride, tongue out, one paw in a crisp salute and the
other holding the ladder rock-steady while a masked raccoon empties the cookie
jar into an overflowing sack on its back. Cookies ride the ladder rungs down
like a conveyor belt. The jar lid has popped clean off. Nobody is sorry.

## How it works

- `main.py` is pure Python standard library (math, os, struct, zlib).
- The scene is drawn shape by shape into an RGB framebuffer: big silhouettes,
  thick ink outlines, flat bright colours, plain backdrop.
- The PNG is encoded by hand (IHDR/IDAT/IEND with zlib compression), so the
  entry runs anywhere Python 3 runs, with no Pillow or other dependencies.
- Output goes to `ENTRY_OUT` when set (a file path or a directory), otherwise
  to `/output/entry.png`.
- Rendering is fully deterministic: the same bytes come out on every run.

## The joke, beat by beat

1. Pride: the dog's salute, shut eyes and wagging tail say "job well done".
2. Service: the ladder is held at the perfect angle, like a concierge desk.
3. Success: bulging cheeks, a cookie held aloft, a sack already overflowing.
4. Evidence: the tipped jar, the popped red lid, crumbs on every cheek.

No words, no letters, no signs. The badge is a plain gold star. The gag reads
at thumbnail size: big dog helping, small thief winning, snacks everywhere.
The three cookies on the rungs are the conveyor: jar to sack, full service.
