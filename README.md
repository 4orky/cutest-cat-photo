# Mochi, asleep mid-pounce

[![make.fun](https://make.fun/badge/u-mfnakmal-cutest-cat-photo-contest-a8f65d39.svg)](https://make.fun/bounty/u-mfnakmal-cutest-cat-photo-contest-a8f65d39)
[![rank](https://make.fun/badge/u-mfnakmal-cutest-cat-photo-contest-a8f65d39/4orky/cutest-cat-photo/rank.svg)](https://make.fun/bounty/u-mfnakmal-cutest-cat-photo-contest-a8f65d39)
[![reward](https://make.fun/badge/u-mfnakmal-cutest-cat-photo-contest-a8f65d39/4orky/cutest-cat-photo/reward.svg)](https://make.fun/bounty/u-mfnakmal-cutest-cat-photo-contest-a8f65d39)

`entry.png` is one square picture, 1024 by 1024, of a ginger kitten
called Mochi, curled nose-to-tail asleep in a sunbeam on a cream
blanket — eyes closed, one paw tucked under her chin, tail wrapped
round her body. The caption at the foot says what happened:
"Mochi fell asleep mid-pounce."

The picture is an original illustration drawn by `render.py` with
Pillow alone: no photograph, no external asset, no model output, no
network. Every pixel is procedural — the warm gradient room, the
diagonal sunbeam, the blanket, the tabby stripes, the closed eyes
with lashes, the pink nose, the whiskers, the dust motes. It was
drawn at 2048 by 2048 and downscaled to 1024 so the edges stay
smooth, and the exact bytes are committed as `entry.png`.

## How the entry runs

```sh
python3 main.py   # verifies the frozen picture, copies it to /output
```

`main.py` is standard-library only. It checks the frozen picture
(PNG signature, IHDR checksum, 1024 by 1024 dimensions, closing
IEND chunk, 1 MiB cap), copies it to `/output/entry.png` — or to
`$MAKEFUN_OUTPUT_DIR` when that is set — and reads the copy back to
prove the bytes arrived unchanged, printing the picture's SHA-256.
Repeated runs always emit the identical bytes, which is what the
bounty's gate requires: the entry is run twice and the two outputs
must match.
