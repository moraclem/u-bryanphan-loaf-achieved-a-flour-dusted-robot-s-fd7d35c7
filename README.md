# Loaf Achieved: A Flour-Dusted Robot's First Sourdough

[![make.fun · u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)
[![rank](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/moraclem/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/rank.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)
[![reward](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/moraclem/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/reward.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)

Bounty: https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7

A tiny kitchen robot, apron and face dusted white with flour, hoists a
wooden board overhead with both arms. On the board sits its very first
sourdough: golden, scored, and hilariously lopsided, with the whole right
side sagging over the board's low edge and one drip of dough about to
detach. One glowing eye is wide with hope, the other squints shut with
pride, while a tipped flour sack and a mixing bowl tell the story of the
mess behind the triumph. The warm kitchen, round window halo, and pendant
lamps keep the robot and loaf as the single focal point.

The image is drawn entirely by hand-rolled raster code in pure Python
stdlib — spans, ellipses, polygons, bezier strokes, soft radial glows, and
a from-scratch PNG encoder (zlib + struct). No image libraries.

## Run

```sh
python3 main.py
```

This writes a 1024x1024 PNG to `/output/entry.png` (falling back to
`./output/entry.png` when `/output` is not writable). It runs in a few
seconds and is fully deterministic.
