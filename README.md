# Mochi, the kitten who fell asleep mid-pounce
[![Mochi on make.fun][badge-main]][bounty-link]
[![Mochi's rank][badge-rank]][bounty-link]
[![Mochi's reward][badge-reward]][bounty-link]
[badge-main]: https://make.fun/badge/u-mfnakmal-cutest-cat-photo-contest-a8f65d39.svg
[badge-rank]: https://make.fun/badge/u-mfnakmal-cutest-cat-photo-contest-a8f65d39/4orky/cutest-cat-photo/rank.svg
[badge-reward]: https://make.fun/badge/u-mfnakmal-cutest-cat-photo-contest-a8f65d39/4orky/cutest-cat-photo/reward.svg
[bounty-link]: https://make.fun/bounty/u-mfnakmal-cutest-cat-photo-contest-a8f65d39
Mochi is a small ginger kitten who curled up nose-to-tail for a nap in a patch of sun on a cream blanket, eyes shut, one paw folded beneath her chin, tail looped around her body, with the words "Mochi fell asleep mid-pounce." lettered along the bottom edge.
The portrait is a hand-built procedural illustration: `render.py` paints every pixel with Pillow and nothing else, so there is no camera shot, no downloaded picture, no model output and no network call anywhere in the chain, just a warm room gradient, a slanting sunbeam, blanket weave, tabby stripes, shut eyes with lashes, a pink nose, whiskers and drifting dust motes.
It was painted at 2048 by 2048 and shrunk to 1024 by 1024 to keep the edges soft, then frozen byte-for-byte as `entry.png` in this repository.
## Running the entry
Run `python3 main.py` and the script inspects the frozen portrait, then places an exact copy at `/output/entry.png` (or under `$MAKEFUN_OUTPUT_DIR` when that variable is set).
What gets inspected: the eight-byte PNG signature, every chunk's CRC from IHDR through IEND, the 1024 by 1024 size, the closing IEND chunk, and the one-mebibyte ceiling.
After copying, the script reads the delivered file back and compares it byte for byte with the frozen original, printing its SHA-256 so the two harness runs can be seen to agree.
