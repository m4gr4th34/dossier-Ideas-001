# Guide for the helper who makes the pictures

**RULE ONE. Every scene of every video gets a NEW picture, made for what that scene says.** No existing kind is reused without excellent cause. This guide holds no ready-made pictures, no house recipe and no example to copy, on purpose: it teaches the tools. If your idea would suit another video just as well, it is the wrong idea.

**The bar.** On a television it should feel beautifully made, and each picture should make the idea "more delicious" to take in (Irfan's word). Show the thing itself, doing what the sentence says, at the moment it is said.

**The look may grow.** The body of the videos is drawn in glowing points and thin lines of light on a deep blue-green ground, and the ending grows out of those points into a painted, moonlit world. Since 31 December 2026 the ending is "Lamplight" (the film's last picture breaks into points that gather into a moonlit hill with a tree and a perched raven; a lamp catches at the foot of the trunk and its light runs down the roots, which are the word Skytree). Two films of that day (idea 91 and the 8 nm side quest) were drawn as lit scenes of real materials instead of points, and that is now an accepted way to draw a film. After seeing that, Irfan said the visual style of the rest of the video "can improve and vary over time". So the look is a living thing, not a cage: you may bring in richer light, depth, texture and substance where it serves the idea, video by video, as long as the film still feels like one film from its first frame to the ending, and reads on a phone.

## 1. Before any code
1. Read the narration, then the source's numbers. For each sentence write one line: what is seen, and what changes on which word.
2. List what the picture must not claim (section 8). Ask about facts you cannot settle; do not guess.
3. Vary scale, viewpoint, movement and layout between neighbouring scenes. Read the names of the existing `k_` methods in `viz3.py` to know what is taken, not to borrow.

## 2. Where things are
| What | Where |
|---|---|
| Renderer, pictures, tools | `/tmp/recap/src` (`render2.py`, `viz3.py`) |
| Episode, voice take, word times, cut report | `/tmp/recap/eps/<ep>.json`, `.wav`, `.words.json`, `.check.txt` |
| Your kinds, kept as their own file | `/tmp/recap/src/new_kinds_<ep>.py` |
| Your timing script | `/tmp/recap/eps/times_<ep>.py` |
| Test frames and working files | `/tmp/recap/out` |
| Finished video, `.srt`, `.thumb.jpg` | `/home/claude/<output name>.*` |

**You may change:** your kinds file, your timing script, each scene's `viz` and `layout` in the episode file, and `viz3.py` through `install_kinds.py`.
**You may not change:** the narration, the on-screen words, the take, `render2.py`, `finale.py`, any existing kind. No uploads, commits, messages or purchases. If a title cannot fit, say so in your report.

## 3. A kind, bare
```python
    def k_yourname(s, cfg, u, tau, t):
        """What it shows and which cues drive it."""
        n, r, g, P, C, S = s.base()      # about 26,840 grains
        # fill P, C and S here
        s.lab.append((x, y, z, 'SHORT CAPITALS', colour, alpha))
        return P, C, S, yaw, pitch
```
- `u` runs 0 to 1 over the scene, `tau` is seconds into the scene, `t` is seconds into the video. Drive events with `tau`, idle movement with `t`.
- `P` (n,3) places, `C` (n,3) light, `S` (n) grain size in pixels; start values are 0, 0 and 1.1. `r` is (n,5) fixed random numbers 0 to 1, `g` is (n,3) fixed normal ones.
- Light ADDS. Nothing hides anything behind it, and overlaps burn to white. A grain's light is spread over its area: to keep brightness when you raise `S`, raise `C` by S squared.
- The number and order of grains must stay the same all scene. Turn a grain off with `C = 0`, never by leaving it out.
- Pixels: `cx + R*x*q` and `cy - R*y*q`, where `q = 1/(1 + 0.35*z)`; positive z is further away. World y points up.
- Colours: `s.acc` (the video's accent), `s.CORAL`, `s.WARM`, `s.BLUE`, or your own float32 triple. Labels are drawn with their colour directly, so keep label colours near 0 to 1.
- `s.kv(cfg, 'grow', u, [0, 1], [0.2, 0.5])` eases from 0 to 1 over that stretch of `u`. A `grow_at: [u0, u1]` entry in the scene's `viz` overrides the stretch, and `grow` overrides the values.
- Heavy fixed geometry: build it once and keep it on `s` under a name nobody else uses.

**The scene's entry:** `"viz": {"kind": "yourname", "c": [cx, cy], "R": 400}` plus your own keys. `zoom: [a, b]` and `enter` (`burst`, `rain`, `swirl`) also exist.

| `layout` | Words | Picture, to start from |
|---|---|---|
| none | left, x 110 to 990 | `c` [1400, 540], `R` 340 |
| `right` | x 1010 to 1810 | `c` [500, 520], `R` 335 |
| `hero` | across the top from x 110 | `c` [960, 600], `R` 400 |

Hero can also hold a picture at the right under a long title. `dots`, `bars`, `big` and `curve` elements sit at x 1090, y 190 down (`right`: x 110): keep clear of them.

## 4. Extra tools inside viz3.py
- **More grains.** Set `s.more = (P2, C2, S2)` in your kind, any number. Clean lines and solid shapes need them. They fade in from 0.25 to 1.35 s and fade out over the first 0.7 s of the next scene; only the base grains travel between pictures. 100,000 or more is fine.
- **Label size.** `s.lsz = 25` for all your labels (default 22), `s.lmap['73%'] = 44` for one. Any size but 22 also blends a fading label into the ground instead of to black. A character is about 0.6 of the size wide.
- **A small drawing stage** (optional, any number of grains, one camera). `s._open(pos, zoom, yaw, pitch, fog)` starts it and `return s._close(cfg, top)` ends it. Between them:
  - `s._put(P, colour, brightness, size)` adds grains.
  - `s._ln(A, B, m)` and `s._path(points, m)` give evenly spaced points; `_path` also returns how far along each one is.
  - `s._ball(p, radius, colour, brightness, m)` is a lit bead, `s._halo(p, colour, brightness, sigma)` is soft light.
  - `s._say(p, text, colour, alpha, dx, dy)` ties a label to a place. `s.lab` entries are in final view space instead.
  - `s._w(cfg, 'cue', tau, seconds, lag)` rises 0 to 1 from cue `cfg['T']['cue']`; `s._sp(x)` arrives, overshoots a little and settles.
  - `_close(cfg)` fades light between y 834 and 868, and above `top` pixels if you give one.
  - It returns yaw and pitch 0, because the camera is already applied. `s._lv = 0..1` dims the whole picture.
- `_bar`, `_tin` and `_cav` are parts of one video's pictures, not tools. Leave them alone.

## 5. Safe areas, 1920 x 1080
- **Sides and top:** labels at least 40 px from the frame edge. Scenery may run off if it fades.
- **Scene label:** x 110, y 92. Nothing on it.
- **Titles:** `render2.py` sets the size (hero 92 px, 78 from 46 characters up; others 68 or 60). `size` is ignored; `px` on the title overrides it, but that is the coordinator's change to make. One hero line ends near y 270, each more line adds about 104. A tag above pushes it down.
- **Hero words below the title:** each `bar` adds about 95 px. A light picture under words that arrive later needs that room kept.
- **Bottom:** keep pictures and labels above y 850. Captions start at y 928.
- **Corner mark:** x 1726 to 1810, y 914 to 998, and it needs air round it.

## 6. Timing to the words
A scene lasts 0.40 s + its take + 0.70 s, so a word spoken at second w of the scene's take happens at `tau = 0.40 + w`.
- `split_words.py` writes `/tmp/recap/out/timings.json`: for each scene, `words` holds the SCRIPT's own words with start and end. Find a phrase there and store its `tau`. Your script should write all cues at once, for instance as `viz['T'] = {'cue': seconds}`, and stop if a phrase is missing.
- The raw `<ep>.words.json` is what the transcriber heard: numbers are digits and some words are misheard. Anchor on ordinary words there.
- A phrase matches its FIRST place in the scene: use two or three words if it repeats.
- Start a movement slightly before its word so that it LANDS on the word. A count should end as the number ends.

**Order after any change:** put the episode in place, `split_words.py`, your times script, copy the episode to `script.json`, then stills or build:
```
cd /tmp/recap/src; cp ../eps/EP.json script.json; cp ../eps/EP.wav ../out/take.wav
python3 split_words.py ../eps/EP.words.json > ../eps/EP.check.txt
python3 install_kinds.py new_kinds_EP.py
python3 ../eps/times_EP.py; cp ../eps/EP.json script.json
```

## 7. Running and checking
- **`python3 install_kinds.py new_kinds_EP.py`** puts your kinds before `k_twin` in the current `viz3.py`, between markers. Run it after each edit. It refuses names already taken, because a second method of the same name silently changes older pictures. Never use a script that rebuilds `viz3.py` from an old backup: it erases later work (`install1228.py` did, and is retired).
- **`python3 stills.py s1:6.5 s3:20`** draws full-size frames `out/v2_<time>.jpg` at seconds into each scene, and a sheet `out/tile.jpg`. About a second a frame after start-up. Look at some at full size, not only the sheet.
- **`python3 check_labels.py`** sweeps every scene every 0.4 s and lists labels near an edge, in the caption band, on the corner mark, on the on-screen words, or touching each other. About 20 seconds. It checks labels only; judge the drawing by eye.
- **`python3 check_old_kinds.py <backup viz3.py> <old episode> [seconds]`** compares older stills pixel by pixel; it must say SAME. Copy `viz3.py` before you start, to compare with. Needed whenever you touch anything but your own kinds.
- **Full build:** `./make_ep.sh EP <output name>`, one at a time, in the foreground, never with `&`, 10 minutes allowed. The ending is added by itself.
- **`python3 stills.py --from <video.mp4> <sheet.jpg> s1:6.5 ...`** pulls the same moments from the finished file. Also look at one frame a second through the whole film: `ffmpeg -i film.mp4 -vf "fps=1,scale=480:270,tile=7x15" d_%d.jpg`.
- **Thumbnail:** the automatic one is usually weak. It shows scene 1 at `thumb_at` (share of the scene), moved to `c` [1480, 560], `R` 330, without labels, so a wide hero picture gets cut. Give scene 1 a `thumb` switch for a tighter, finished state, set it in `script.json` only, run `python3 render_thumb.py <output name>`, copy `out/<name>.thumb.jpg` to `/home/claude/`, restore `script.json`. A new build overwrites it.

## 8. Traps met so far
- **Previous picture behind the next title.** The old extra grains need 0.7 s to go. Fade the picture out in its last 0.5 s if the next scene's words land on it. The price is about half a second of empty picture, so do it only where they collide.
- **Things pop in.** A shape growing from nothing packs all its grains into one bright nub. Tie brightness to size.
- **Light climbing behind words.** On-screen words arrive during the scene: check just after each one appears, not only at the end.
- **Camera moves clip labels.** Check the middle of the move. Fade a label before it reaches the edge.
- **Balls that look like flat discs.** They need a dark side and one highlight.
- **Even dot patterns** make fingerprint moire up close. Random scatter looks like dirt in lines. Use even spacing for lines, some jitter for surfaces.
- **Noise instead of number.** If a grain stands for something, say so in a label ("ONE GRAIN = 100 ATTEMPTS").
- **Saying more than the words.** Any thread, count, order or grouping you draw is a claim. A line between two things said never to touch is an error. Rows standing over an axis look like data. Mark illustrations as such, say "at best" or "the authors expect" where the source does, and draw exact counts when a number is given.
- **Labels that disagree with the drawing** ("dark" on something glowing).
- **Doubling the words.** A picture repeating the score dots or the title adds nothing.
- **A one-line comment** added in the middle of a long line switches off the rest of it.
- **Old frames.** A failed render leaves earlier stills in place. `stills.py` clears them first.

## 9. Two takes, always
"Good, it works" is where take 2 begins. One full build per take is the least; pull frames and fix before you hand back.

**Hand back take 1 with:** the built file copied to `<name>.take1.mp4`; `<name>.take1.frames.jpg` with three or four frames per scene, 960 px each; your own critique at TV size, scene by scene, with at least three improvements in order of worth and where words and picture could mesh better; questions to check against the source; any label wording the narration does not say. Then stop and wait for the coordinator's notes.

**Hand back take 2 with:** the final file, `.frames.jpg` at the same moments, the thumbnail, the updated kinds file; each scene judged better, same or worse than take 1 (if worse, put take 1's picture back); what still falls short; results of the label and older-picture checks. Leave take 1 untouched.

## 10. Rough times (2-core machine, video of about 3.5 minutes)
Build about 9 minutes; ten stills under 20 seconds; label check 20 seconds; older-picture check under a minute. The first video made this way took about 35 minutes to a finished take 1 (two builds) and about 45 more for take 2 (three builds). Builds are most of it: settle all you can with stills first.

## 11. The television test (added 31 Dec 2026, his words)
Irfan on 31 Dec: the pictures "look fantastic on a phone" but "very mechanical and 'ok' on a tv or large screen". This is now the first thing to fix in every video. Judge each scene at 100 percent on a 1920 x 1080 frame, as seen from three metres, before judging it small. Causes to look for in your own work, and the cure for each:
- **Mechanical movement.** Things that start and stop on a straight ramp, all arrive together, or move at one speed. Cure: ease in and out, let parts arrive a beat apart, let a move overshoot a little and settle, and keep something alive when nothing is happening (a slow drift, a breath), never a loop the eye can count.
- **Diagram, not picture.** Thin lines and dots floating on flat dark with nothing between them. Cure: give the scene a ground, a light and a near and a far; let one large form carry the scene and let detail sit on it; use size and overlap for depth.
- **Hairlines and sparkle.** Fine points and one-pixel lines shimmer and smear once YouTube compresses them. Cure: fewer, bolder strokes; grains of 2 px and up for anything that matters; no fine sparkle as decoration.
- **Empty glow.** Glow standing in for detail reads as cheap at this size. Cure: surface you can see (grain, weave, layers, ink that pools) where a form is large.
- **Same picture nine times.** Same distance, same angle, same rhythm. Cure: at least one wide scene, one close scene and one scene with a real camera move in every video.
In your take 1 critique, give each scene one line headed TV: what would look mechanical or thin from the sofa, and what take 2 does about it. The encode is being raised as well (the body can now be built at a higher data rate), so do not soften a picture to hide compression.
