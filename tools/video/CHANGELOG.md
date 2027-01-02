# Changes to the video pipeline

One line per visible or audible change: date, what changed, how it was checked. Checks are by an AI system on sampled frames and
transcripts; it cannot hear, and it sees motion only as stills. A person's eye and ear are the real test.

## 26 Dec 2026

1. Motion on every change of picture in renderer 1 (parts rise in, bars grow, numbers count up, dots fill). Checked on sampled frames.
2. Renderer 2: every frame is drawn, 30 a second, so anything can move at any time. Checked by rebuilding 13 episodes.
3. Widescreen 1920 by 1080, for television and desktop. Square episodes made earlier are padded when a night's video is packed.
4. Two-pane layout: the words on the left, the number or chart on a stage at the right.
5. Captions that follow the voice word by word, from the word timings of the transcription.
6. Plain paragraphs are no longer drawn: the captions carry the sentences, so far fewer words sit on screen.
7. A living background: a deep gradient with two soft lights that drift.
8. Entrances are eased and staggered; bars run slightly past their length and settle.
9. Older lines dim when a new one arrives, so the eye follows the newest.
10. Scenes slide into each other; the picture no longer fades to black between them.
11. A continuous progress line at the top replaces the "1 / 6" slide counter.
12. Key numbers carry a soft glow and count up to their value.
13. A chart element that draws real data from left to right; first used in idea 62 with the test's own output.
14. Sound cues made in code: a quiet tick when something appears, a breath of air between scenes. Not heard by the maker.
15. A 1280 by 720 thumbnail image is written for every episode.
16. Build time is about 32 seconds an episode: frames go straight to the encoder, with no image files.
17. An accent colour per kind of episode (ideas teal, new papers amber, the day's main episode violet).
18. The cutter anchors each sentence boundary on the nearest matched word, saves a time for every word, and survives a transcriber crash.

## 26 December 2026, evening: drawings

19. A library of fifteen line drawings made in code (chess piece, atom, error bars, Moon and stars, number sequence, people, document, qubits, ledger, light bulb, hourglass, scales, eye, magnifier, rising chart). No copied or stock images.
20. Drawings draw themselves stroke by stroke over about a second and a half, then float gently.
21. An episode names its drawings once (`"icons": [...]` in its first scene). The first one opens the episode beside the question; the others fill any scene that would otherwise have an empty stage.
22. Thumbnails are designed: the question in large type, the episode's drawing, the series name. No longer a plain frame.
23. A label that introduces a bar group or a chart now sits on the stage with it, not on the left.
24. The last scene ends with a bright line pointing to the full write-up in the description.

## 26 December 2026, late evening: a moving drawing in every scene

25. Every drawing now moves in a loop after it has drawn itself: electrons orbit, scales tip, the hourglass runs, gears turn, a value slips outside its error bar, qubit arrows flip in pairs.
26. Thirteen more drawings (28 in all): hit, miss, gears, loop, checklist, database, note, dice, gauge, robot, satellite, shield, fork.
27. Every scene names its own drawing (`"icon": "name"` on the scene), chosen for what that scene says. A scene with numbers or bars shows it small above the title; a scene without shows it large on the stage.
28. The thumbnail uses the first scene's drawing.

Why drawings are chosen per scene and not for decoration: a 2020 meta-analysis of 58 studies (Sundararajan and Adesope, Educational
Psychology Review) reports that interesting but irrelevant additions lower learning, while a 2018 meta-analysis of emotional design
(Brom and colleagues, Educational Research Review, doi:10.1016/j.edurev.2018.09.004) reports gains when the relevant graphics
themselves are made appealing, and a 2016 meta-analysis (Berney and Betrancourt, Computers and Education,
doi:10.1016/j.compedu.2016.06.005) reports a small gain for animation over stills, larger with spoken commentary. Read as abstracts
and search excerpts only.

## 26 December 2026, night: quieter sound, and a first "particles" look

29. Sound: the tick on every new line is gone. One low, slow breath marks a scene change, at under half the old level. Reason: the narration is listened to like a podcast, and a repeated ping grates.
30. A second look, `"look": "particles"` on an episode (`viz3.py`): one cloud of about 27,000 glowing points that reshapes itself from scene to scene, drawn as light with a soft glow. The inner loop is a small C routine, compiled on first use (needs gcc).
31. First scenes built for it: a lit Moon in a star field whose phase runs, and a turning globe with observers and an orbiting satellite. Tried on idea 52 (`episodes/idea-052-particles.json`); each scene sets `"viz": {...}`.
32. In the Moon scenes the faint stars go out as the Moon fills by the amounts the idea-52 test measured (0.14, 0.29, 0.49 and 0.78 magnitudes over its four steps); the readout beside the Moon shows those figures. In the "guess first" scene the stars do not change, so the answer is not given away.
33. The globe is a stylised sphere: its land shapes and the observers' places are invented for the picture and are not a map of where anyone watched. It carries 5,140 points, one per observer in the test.

## 27 December 2026, small hours: the particles look becomes the house look

34. The glowing points can now form any drawing in the library (`"kind": "draw"`): grains are spread along the drawing's strokes, a third of them loose as a sandy halo, and the drawing's own movement carries them. The drawing swings gently in depth.
35. A few hundred fireflies drift and pulse around each picture.
36. Any scene without its own `"viz"` gets its `"icon"` drawn this way automatically, placed clear of the numbers and bars; if there is no room it sits large and faint behind them.
37. All thirteen queued episodes carry `"look": "particles"`. Numbers, bars and charts stay crisp type on top of the points.
38. Files in this look are encoded smaller (about 17 MB for 90 seconds).

## 27 December 2026, before dawn: a built scene for every subject

39. Eight more scenes made of glowing points, each a small 3-D world the camera turns around: a chessboard with a piece moving as a knight does (`board`), a five-by-five qubit lattice whose errors flash alone or spread to neighbours (`lattice`), a bell-shaped pile of grains with the two-error-bar lines marked (`bell`), a nucleus with electron shells inside a detector sphere (`atom`), pairs of number sequences that run together and then part (`lanes`), rows of figures (`crowd`), an hourglass (`sand`), and written sheets turning past (`pages`).
40. Every scene of all thirteen episodes now names one of these (`"viz": {"kind": ...}`), chosen for what the scene says. Fireflies and stars are gone except where the sky is the subject.
41. Where the test gave a number, the picture uses it: in the error-bar episode the share of grains outside the lines goes from 4.6 to 18.1 percent; in the sequence episode 1 lane in 20 parts for Laplace's rule and 4 in 20 for the measured rate; in the ledger episode two columns stand in the ratio 2,907 to 850.
42. `"scan": true` sweeps a sheet of light across any scene (used for "how sure").
43. The picture is large and sits behind the numbers; if the stage is full it goes faint.

## 27 December 2026, morning: first day's episodes in the house look

44. A power-waveform scene (`wave`): demand over time as a ribbon of grains scrolling past a "now" line above a row of racks; `ideal` gives a tidy square wave, `stack` sums racks that are out of step. Made for a paper on data-centre power.
45. First four episodes made directly in the house look: the daily recap (violet) and three paper recaps (amber). In the agent paper's result scene the share of figures picked out runs from 19 to 86 percent, the paper's reported figures.
46. First two episodes from the daily idea engine (ideas 74 and 75, teal): three scenes each, the caveat spoken inside the last scene instead of a separate trust scene. In idea 75 the chart is the listed record by year against the line fitted to 2011 to 2023; the hourglass is placed by hand under it.
47. 27 Dec: new scene kind `mirror` (viz3.py): quantum systems as glowing spheres joined by threads; `only: 3` shows three, `spares` lights small spare copies, `mirror` brings up the mirror image of the whole state, `glue` lights the threads joining spares to their images. Built for the episode on the new quantum entropy inequality. Checked on sampled frames of every scene.
48. 27 Dec: new element `step` (render2.py), a type ladder taken as design input from the author's reading-exercise booklet: each rung is set smaller, closer, narrower and further in from the left (point sizes 15 to 8 mapped to 66 to 35 pixels). First used in the last scene of the entropy episode (rungs 13, 12, 11). It is a layout experiment; no claim is made about eyesight. Checked on sampled frames; the first try ran into the captions and was shortened.
49. 27 Dec: `free_voice.py`: the free voice (Kokoro, voice 3, runs in the workspace) now feeds the widescreen renderer. It writes the take and a word-timing file in the same form as the paid voice's transcription; word times are estimated from letter counts inside each measured stretch of speech, so caption highlighting is approximate. Checked by the local transcriber and on sampled frames. By the author's direction of 27 Dec the free voice is used while content and structure are being worked out.
50. 27 Dec: "Breakthrough of the day" format: series label on the first scene and the thumbnail (`"series"` on scene 1), a contenders scene, and a score scene with three five-dot scales (size if it holds, proof, reach). First episode: breakthrough-2026-12-27.json.
51. 27 Dec: three scene kinds built for one subject (viz3.py): `pillar` (a monolith standing alone, `second` raises another beside it), `cone` (a cone of light, `cut` peels a sliver off and shows the face left behind), `podium` (three columns, the winner warm with sparks). Any scene can now push in or pull out slowly with `"zoom": [a, b]`.
52. 27 Dec: two more layouts per scene (render2.py): `"layout": "hero"` puts the picture in the middle with a line of words across the top; `"layout": "right"` puts the words on the right and the picture on the left. Used in rotation in the first "Epic result of the day" episode (seven scenes, four scene kinds, three layouts). Checked on sampled frames; the first centred scene ran its title into the picture and was moved down.
53. 27 Dec: house rule from the author: every day is a custom build. At least two scene kinds coded new for each daily episode, no kind reused within three days unless built for the same subject, layouts rotated, theme colour varied.
54. 27 Dec: two scene kinds drawn from a test's own numbers (viz3.py): `tiles` (a wall of small tiles, one per item counted; `on` lights a share, `hot` turns a share warm and lifts it) for idea 76, and `skyline` (one column per value in `vals`, rising left to right; `hi` and `warm_from` mark columns) for idea 77. Both idea episodes use the free voice and three layouts. Checked on sampled frames and by the local transcriber; one word ("limits") was pinned in the lexicon after the transcriber missed it twice.
55. 27 Dec (evening): three entrances for a scene's picture, set with `"enter"` in its `viz`: `burst` (flies in from all sides), `rain` (falls into place), `swirl` (winds in around its centre); the picture before it fades first. Without `enter` the cloud still reshapes itself from the last picture. Checked on frames 0.7 s into each scene of the 27 Dec episode.
56. 27 Dec (evening): when the picture changes sides between scenes it now dims while it crosses the incoming words (fixes the rough edge noted under 52). Checked on a frame at the change.
57. 27 Dec (evening): a title can arrive a word at a time with `"reveal": "words"`, the newest word in the accent colour. Checked on two frames of the opening.
58. 27 Dec (evening): thumbnail: the picture is placed on the right and the title wraps clear of it (fixes "the title runs over the picture"). Checked on the rebuilt thumbnail.
59. 27 Dec (evening): two more theme colours, `green` and `silver` (with teal, amber, violet, blue, rose: seven), so the colour can change by day. Checked on test frames of idea 77 in both.
60. 28 Dec: three scene kinds built for the day's subject (viz3.py): `diamond` (a cut diamond drawn by its edges, turning, with a glowing flaw at its heart), `link` (two qubits on a chip, each on its own track for light, pulses running to one detector; `ent` raises the arc that joins them) and `waveguides` (a hundred tracks side by side, lit one after another; `bad` stay dark). Episode epic-2026-12-28.json: six scenes, theme blue, entrances burst, rain and swirl, word-by-word titles. Checked on a frame per scene, three frames of the finished file and the local transcriber; four words pinned in the lexicon.
61. 28 Dec: the channel name signs every frame (`CHANNEL` in render2.py, small, bottom right) and the thumbnail; the standing "AI-narrated, not checked by a person" line is gone from the frames. Checked on frames of epic-2026-12-28, idea 55 and idea 52.
62. 28 Dec: an end card: three seconds after the last scene the last picture dims and the channel name rises, with a rule and "Made with AI. Not fact-checked by a person." (`END` in render2.py; the sound track is padded to match). Checked on three frames of the card and the length of the finished file (89.4 s of scenes, 92.4 s in all).
63. 28 Dec: `"skip": [head, tail]` on a scene reuses a voice take without its first or last words; audio (with short fades), captions, timing and the caption file follow. Used to turn idea 55's "how far to trust this" scene into a 13-second "the catch" scene without a new take. Checked on two frames, the captions shown and the caption file; the cut itself was not heard.
64. 28 Dec: scene kind `stacks` (viz3.py), built for idea 55: the ledger's claimed 2,907 points as a tall, slightly swaying stack of discs beside the 850 measured. Discs drop into place. Checked on frames of three scenes; moved clear of the bar chart in the result scene.
65. 28 Dec: two older idea videos remade in the current design: idea 55 (theme green, stacks in place of the generic sheets and crowd, entrances burst, rain and swirl, one scene with words on the right) and idea 52 (theme violet, two entrances). Episode scripts replaced in episodes/idea-055.json and idea-052.json. Checked on a frame per scene and the check report (pitch in range in every scene).
66. 28 Dec: the channel has a mark, drawn in code: a small branch putting out leaves under three stars (`sprig` in render2.py). It grows on the end card beside the name and sits, tiny, before the name on every frame and thumbnail. The end card now reads: mark and name, a rule, "Directed by" and the director (`DIRECTOR`), then one quiet line, "Made with AI, which can make mistakes. Sources in the description." (`AI_NOTE`), replacing "Not fact-checked by a person". Checked on four frames.
67. 28 Dec: the mark became the wordmark itself (`Logo` in render2.py, replacing `sprig`): at the end of every video the name grows out of the ground letter by letter with a bounce, leaves sprout from the letters, and a few stars come out; the same colours and motion in every video, on a plain dark ground. The small wordmark, with its leaves, sits at the bottom right of every frame and on the thumbnail. End card 4.8 seconds. Checked on nine frames across the animation.
68. 28 Dec: the wordmark of entry 67 is saved as version 1 and stays the default (`LOGO_STYLE`, "v1"). A warmer trial, "v2", is drawn by the same class: a soft old-style face (Fraunces, open licence, from the Google Fonts repository, kept in /tmp/fonts and not in this repository), each letter tilted a little, cream letters in lamplight, round leaves in green and gold, slow fireflies, a curved underline; run with `LOGO_STYLE=v2`. Also fixed: a scene trimmed with "skip" was cut again on every re-run; the cut now goes to its own file. Checked on nine frames of each style.
69. 28 Dec: a third wordmark trial, "v3" (`Logo3` in render2.py; run with `LOGO_STYLE=v3`): the name in lowercase, round and squat (Fredoka, open licence, kept in /tmp/fonts), with the t in the middle carried up as a trunk under a small round crown. It grows from dust like the episode pictures: glowing motes fall to a ground line, the word rises out of them from the bottom up, the crown puffs out, fireflies stay, and a low warm light comes up behind like a dawn. Version 1 stays the default. Checked on thirteen frames.
70. 28 Dec: wordmark "v2" (warm, tilted letters, round leaves, fireflies, lamplight) is now the one in use, by the author's choice after seeing all three; "v1" and "v3" stay in the code (`LOGO_STYLE`). If the v2 typeface is not in /tmp/fonts the build falls back to v1. Checked on two frames of a default build.
71. 28 Dec: a fourth wordmark trial, "v4" (`Logo4`; run with `LOGO_STYLE=v4`): the name in a round joined-up script (Pacifico, open licence, kept in /tmp/fonts), written from left to right by motes that come into being inside the frame and circle before they condense; a branch runs on from the last letter and back under the word; leaves open on the letters and along the branch; fireflies and lamplight as in v2. Version 2 stays the default. Checked on nine frames.
72. 28 Dec: a fifth wordmark trial, "v5" (`Logo5`; run with `LOGO_STYLE=v5`, optional `LOGO_FONT`): the name in a formal pointed-pen script (Great Vibes, open licence, kept in /tmp/fonts), written along the path of the pen. The centre line of the strokes is found by thinning the letter shapes and followed in order, so the word appears stroke by stroke with a small light at the nib, not as a wipe. Slender leaves open at stroke ends and along the line after the pen has passed; motes, fireflies and lamplight as before. Needs scikit-image and scipy. Version 2 stays the default. Checked on eleven frames.
73. 28 Dec: a sixth wordmark trial, "v6" (`Logo5(gnarl=True)`; run with `LOGO_STYLE=v6`): the Alex Brush hand (open licence, kept in /tmp/fonts), the author's pick from six, made into old wood: short kinked twigs leave the line and end in leaves, knots swell on the thick strokes, the whole outline is bent a little out of true with smooth noise, and the strokes are shaded and grained like a branch; leaves in green, olive, amber and russet. Still written along the pen path. Version 2 stays the default. Checked on four frames.
74. 28 Dec: a seventh wordmark trial, "v7" (`Logo5(gnarl=True, baroque=True)`; run with `LOGO_STYLE=v7`): the gnarled hand of entry 73 with ornament and wear: twigs curl into small scrolls that end in a bud, a flourish where the pen starts and where it leaves, more twigs and knots, fine cracks along the grain, patches of lichen, uneven staining, leaves that run to russet and brown, and three leaves that let go and drift down after the word is written. Version 2 stays the default. Checked on three frames.
75. 28 Dec: the written wordmark now follows a stroke order set by hand (`ductus.py`), after the author saw three loops written the wrong way round. Working the order out from the letter shapes had drawn the bowl of the k anticlockwise and both e loops clockwise, and had written the S, the stem of the k and the tail of the y from the wrong end. For the Alex Brush "Skytree" the five strokes are now listed as points along the centre line, and the pen walks the shortest way between them; it may go back over a line, and the nib light follows it. Measured on the pen path: k bowl clockwise, both e loops anticlockwise, four pen lifts. Checked on a drawing of the path with arrows and on four frames of the writing; not watched in motion. `DUCTUS=0` gives the old order. Leaves are 1.5 times larger in the ornate styles (author's request).
76. 28 Dec: an eighth wordmark trial, "v8" (`Logo5(..., seasons=True)`; run with `LOGO_STYLE=v8`), the author's idea of the four seasons in one mark. The year runs through the word from left to right as it is written: blossom and pale new leaves on the S with petals drifting, large dark leaves on k and y with the fireflies gathered above, amber and russet leaves on t and r with some coming down, and bare grey wood on the two e's with snow lying on the upper edges, a few red berries and snow falling. Version 2 stays the default. Checked on eight frames.
77. 28 Dec: the four-seasons wordmark trial ("v8") gains three things the author asked for. Snow is piled on the upper edges of the two e's, deep on the flat tops and thin on the steep sides, lit from above, and it settles a little after each stroke is written; the falling flakes are larger. A raven, drawn in code, sits on the top of the S, turns its head and blinks. A moon with seas, a darker limb and a halo comes up behind the raven before the pen starts. Checked on seven frames and on one frame shrunk to phone width (390 pixels), where the snow, the raven and the moon can all be made out. Version 2 stays the default.
78. 28 Dec: the author chose the four-seasons wordmark as the ending and the corner signature of every video from now on, and it has a name: "Four Seasons" (`LOGO_STYLE=four-seasons`, the default; `v8` still works). It needs the Alex Brush typeface (open licence, from the Google Fonts repository, ofl/alexbrush) at /tmp/fonts/AlexBrush.ttf and `ductus.py` beside `render2.py`; without the typeface the tool says so and falls back to version 2. The end card runs 7.4 seconds. Checked on one ordinary frame and one end-card frame built with no setting given: the corner signature is busy at its small size but the name can be read.
79. 28 Dec: in the "Four Seasons" ending the raven now flies in (author's request). It comes from the left edge with its legs tucked and its wings beating about three and a half times a second, lets its legs down, brakes with its wings held high in front of the moon, lands on the top of the S with a small dip, and folds its wings. The wings have a bowed leading edge and fingered flight feathers. Checked on seventeen frames across the flight and landing; not watched in motion.
80. 28 Dec: the raven in the "Four Seasons" ending is redrawn, after the author called the first one a stick figure. It is our own design, drawn feather by feather: a plump body with a smooth outline, a fanned tail, a folded wing in four rows of feathers, soft breast and thigh feathers, a shaggy throat, a heavy beak with bristles over its base, and a larger eye with a glint. In the air each wing is an arm with long flight feathers fanned from the hand, shorter ones along the arm and small ones over their roots; the far wing is darker. A drawn outline and a line of moonlight along its upper edges keep it visible against the dark. The flight path and timing are unchanged. Checked on thirteen frames; not watched in motion.
81. 28 Dec: the raven's wingbeat is reworked, after the author called it mechanical and stiff. Before, the wing was one rigid fan swung up and down on a sine wave. Now the wing has an arm and a hand: the hand follows the arm a little late, so the wing bends at the wrist; on the way up the hand folds back and the fan of flight feathers closes, and on the way down it opens; the feathers curve against the air; the upstroke takes slightly longer than the downstroke and the wing eases at the top and bottom. The body rises on each downstroke and sinks on the way up, and tips a little. The beats are not quite even, there is a short glide with the wings out before the brake, and the far wing runs slightly behind the near one. Checked on thirty frames, sixteen of them consecutive; not watched in motion.
82. 28 Dec: the raven's motion is rebuilt from drawn key poses, after the author still found the wingbeat stiff and asked for research into how animators do it. What the reading said (animation tutorials and two papers on bird flight, listed in the chat): a beat needs several distinct wing shapes, not two; seen from the side the wing tip goes round a ring or a figure of eight; the feathers open on the way down and close on the way up; feathers and tips follow the bones late; the body, head and tail move against the wings and the tail reacts last; the tail fans to brake; a landing overshoots and settles. What changed: the wing is now upper arm, forearm and hand, carried smoothly through six poses round a loop (`Logo5.CYC`), with feathers that lean and curve away from the way the tip is moving; beats are slower and deeper (about 2.2 a second, was 3.1); the bird glides with its wings out before braking; it rears back and fans its tail to brake, rocks on its feet and springs on touchdown, folds the far wing first, shakes its feathers out, then throws both wings up with its tail fanned and calls once (`Logo5.act` holds the whole performance), and later cocks its head. Checked on fifty frames, sixteen of them consecutive; not watched in motion.
83. 28 Dec: entry 82 was a step back and most of it is undone. The author watched it and said the wings "weren't beating, they were rotating, like really bad swimming", and that a flourish had been added to the flourish. The looping wingbeat that swung the wing forward and back is no longer used for anything on screen, and the feather shake, the wings-up call and the cocked head are gone. What plays now is the author's own idea: the raven glides in with no wingbeat at all, down in a swoop and up to a stall above the S (wings out, swept back in the dive, wide and high as it pulls up), drops the last little way onto the S and sinks into its feet, flutters its raised wings a few times, quick and shallow and only up and down (`Logo5.lift`), and folds them, the far wing first. That flutter is the one flourish. Kept from entry 82: the three-part wing, feathers that lean and curve against their own movement, the fanned tail for braking, the spring and rock on touchdown. `Logo5.CYC` and `Logo5.cyc` remain in the file unused. Checked on forty frames, twelve of them consecutive, and on one picture of the whole flight path; not watched in motion.
84. 28 Dec: weight for the raven, after the author said the glide was better but lacked "that bouncy weighty feel of a good animation". The swoop is now timed by a simple rule of weight instead of a smooth easing curve (`Logo5.flight`): the bird trades height for speed, so it is quickest at the bottom of the swoop (about 940 pixels a second), slows all the way up, and hangs above the S (the last 40 pixels take 0.18 s) before it falls the final 60 pixels, slowly then quickly. Its body stretches when it is fast and as it falls. On landing it squashes into its feet (to about four fifths of its height), springs back taller and settles; the top of the S gives 8 pixels under it and springs back, carrying the bird (`Logo5.dip`); the wings and tail carry on down after the body stops, the hand after the arm, and come back up into the flutter; four petals are shaken loose. Checked on twenty-four frames, eleven of them consecutive across the landing; not watched in motion.
85. 28 Dec: the raven bends, after the author said that in flight it looked like "three or four stiff parts pivoting", not "a fluid elastic look ... like a biological being". The finished drawing of the bird is now bent along its length before it is placed (`bend` in `Logo5.raven`): a bow, head and tail both one way, sized by how hard the path is turning, and an S, head one way and tail the other, sized by how fast the bird is turning. Both answer about a sixteenth of a second late. So in the pull-up the head and tail sag behind the middle, and on landing they whip down and spring back. Also: the neck reaches forward in the dive and draws back in the climb; the wing bows upward under the bird's weight, most at the tip; the flight feathers curve with the load and quiver; the tail feathers ripple one after another. Checked on sixteen frames; not watched in motion.
86. 28 Dec: the flight drawing is rebuilt after a frame-by-frame review the author asked for. Eight key frames (glide in, dive, into the pull-up, bottom of the swoop, climb, hang, fall, squash) were set side by side and judged against ordinary drawing and animation practice. Findings on the old frames: the dive, pull-up and bottom frames were one drawing turned a few degrees, so nothing changed shape; the wing was a small sail on the back, so the outline did not say "spread wings"; the body did not point along the path; the head stayed level whatever the bird was doing; there was no line running through head, body and tail; a black bird on a near-black ground did not read. The landing frames held up. Changes: seen as it banks through the swoop, the wings are now one long span across the body, the far wing beyond it and the near wing towards the viewer, swept back in the dive, full span at the bottom, thrown up to brake at the top; the body lies along the direction of travel, a touch late; the head lies in line with the body and turns part of the way towards the perch; the body stretches along its own length in the dive and presses short at the bottom of the swoop; a faint light sits round the bird while it is out in the dark. Checked on the same eight frames, before and after; not watched in motion. Still weak: the hang and the fall are nearly the same drawing; the wings are flat shapes with no thickness; the face is always in profile.
87. 28 Dec: two fixes to the raven after the author watched entry 86 ("Better. At least it rotates."). He asked what the tuft under its chin was in the glide, "a third wing?": it was the throat feathers hanging down; in the air they now lie back along the neck, and the thigh feathers lie back along the belly. He asked for more bend: the bow and the S along the body are about two and a half times stronger, with a slow ripple while it glides, and the landing whip is stronger. Checked on sixteen frames; not watched in motion. Also: episode scripts for ideas 78 and 79.
88. 28 Dec: a trial of the wordmark called "spell book" (`LOGO_STYLE=spell-book`; `Logo5(..., spell=True)`), after the author judged the cursive closer to a wedding invitation than a book of spells. It is Four Seasons with only the letters changed: they are drawn again along the pen's own path, heavier where the pen comes down and fine where it rises or runs sideways, slightly uneven, with ink pooled where the pen was set down and lifted, and finished as flat matte ink in place of grained wood (no knots, cracks or lichen). Everything else is the same. Four Seasons stays the default. Checked on one still of the last frame and the corner mark; the animation was not rendered.
89. 28 Dec: the "spell book" trial made plain to see, after the author said the first one looked almost the same and that the letters were "still typeface, same size", and asked for different sizes, thicker strokes and more wobble. Now each letter after the S is a little taller or shorter than its neighbours (0.8 to 1.22 times), sits above or below the line, and leans more or less; the pen is heavier on the downstrokes; the wobble of the line is doubled and the wobble of its weight more than doubled. The nib light and the gathering motes follow the letters where they now sit. Four Seasons stays the default. Checked on two stills and the corner mark; the full animation was not rendered.
90. 28 Dec: the "spell book" trial made bespoke, after the author explained that what he disliked was a stock cursive typeface in italics, "not custom made", and then asked for "more warble, more unsteady hand, thicker". The word now has strokes no typeface has (`ductus.BESPOKE`): the k starts with a small hook; the tail of the y loops back and runs under "tree" like a root; and the t is crossed last of all with one long bough that sweeps over the final letters and curls at its end (the short bar of the typeface is dropped). Each part appears when the pen is nearest to it, and the pen light follows the extra strokes. The pen is heavier again, the line wanders half as much again, and a faster tremor is added. Four Seasons stays the default. Checked on three stills and the corner mark; the full animation was not rendered. Known risk: the r is small and the last letters sit under snow, so the word is harder to read, and the corner mark is crowded at its size.
91. 28 Dec: the corner mark is no longer the written name. By the author's idea, the mark on every frame is now a small emblem, the raven on its branch against the moon (`Logo5.emblem`), and the whole name is spelt out only at the ending. `CORNER=word` puts the written name back in the corner. The same emblem is saved for other uses, such as a browser tab icon (`EMBLEM_OUT=<file>`). Checked on one frame at actual size and on the emblem at 16 to 128 pixels.
92. 28 Dec: fix. The line that saves the emblem (91) had been placed inside the chain that picks the wordmark style, so every
normal build fell back to the old wordmark object and stopped with an error. The line now sits after the chain. Also two trial
endings, not the default: `LOGO_STYLE=aged-across` (the hand starts smooth at the S and grows crooked and heavy by the last e) and
`LOGO_STYLE=aged-time` (the whole word is written smooth, then grows old in place over about two seconds; `LogoAged` blends four
ages). Checked on sampled frames only.
93. 28 Dec: the corner mark redrawn after reading how broadcasters and video makers handle a standing mark (`Logo5.mark`). What
was taken from that reading: design for the smallest screen it will be seen on, so no detail a phone cannot show; one tone, not
several colours; keep it still; keep it inside the safe margins and off the very edge; strong enough to recognise, weak enough
not to pull the eye; leave it off the end frame. The mark is now a pale moon in one tone with the raven and its branch cut out
of it, so the picture shows through; the raven has an outline of its own and looks into the frame (it is turned on the
thumbnail, where it stands on the left). It stands on the caption's line, as far from the right edge as the caption is from the
left, at about half strength; it comes up over the first second and a half and fades before the ending. `CORNER=emblem` gives
the full-colour picture back, `CORNER=word` the written name, `MARK_OUT=<file>` saves the mark at 1024 px.
94. 28 Dec: the ending in use is now "Seasoned" (`LOGO_STYLE=seasoned`, the author's choice and name): the Four Seasons name is
written in the smooth hand and then grows old in place. Seven ages are built instead of four and each melts into the next, so
the letters no longer look doubled half way. `LOGO_STYLE=four-seasons` gives the ending that does not age. A build takes about
15 seconds longer. Checked on sampled frames only.
95. 28 Dec: the moon no longer drifts while the lettering grows old (the author saw it). The S moves about 25 px left and
19 px up as it ages, and the moon was tied to the raven's perch on it. The raven still rides the S; the moon now hangs where it
will be at the end. Measured in the finished files: the same place to within 2 px before, during and after the ageing.
96. 28 Dec, craft sprint: the chess board redrawn after the author's feedback that one piece hopping back and forth "feels a
little like 1989" (`chess()` and `k_board` in viz3.py). Six kinds of piece, each a cloud of points on its own outline (pawn,
rook with battlements, knight with a head, bishop, queen with a crown, king with a cross), set up as a real position. A real
game is played move by move, a different piece each move: the seventeen-move game of 1858 known as the Opera game (the moves are
facts). The square a piece is going to lights up, taken pieces lift off and scatter, the piece that just moved stays brighter,
and the mated king turns coral. `"plies": [from, to]` on a scene sets which stretch of the game it plays, so each scene shows a
later position; `"turn"` is a slow swing of the camera in place of the endless spin. Lines between squares make the board read
from any angle. Idea 55 rebuilt with three stretches of the game and three cameras; checked on ten frames from the built file
(position changes in every one, nothing over the captions), voice check 0 scenes out of range, build 192 s.
97. 28 Dec: "Seasoned" now ages into a more handsome hand, not a crooked one (the author's idea: seasoning should make a thing
more handsome). The old hand keeps the strokes made for this word and the fuller downstrokes, and loses the wobble, the ink
blots and most of the uneven letter sizes; upstrokes stay fine, the line runs a little truer, and the stroke is shaded round
like polished wood. `HAND=crooked` gives the earlier ageing. Checked on sampled frames only.
98. 28 Dec: `"series": "SIDE QUEST"` on a video's first scene sets the small heading on its thumbnail (default "RESEARCH LOG").
99. 28 Dec: the side quest "What is AI actually for?" was first made in about ten minutes from six pictures already seen in
earlier videos (tiles, podium, crowd, board, sand, skyline). The author's verdict: decent, a rehash; and a rule: do not reuse
old animations without excellent cause. It was rebuilt in an hour around one idea (we use AI like a search box; three jobs that
make you think harder: opponent, mirror, witness) with eight pictures coded for it, none used before: `bubbles` (a search box
typed into, one question and one answer that vanish, then three hundred chat bubbles falling into two piles, 3 in 10 work and
7 in 10 not), `orbit` (one person, a companion that brightens while a ring of other people drifts away and dims), `stairs` (a
learner lifted to the top on a disc of light, then at rest on the same step as one who climbed alone), `triad` (three lights
with their own signs), `clash` (a plan's stream meeting the case against it and tightening), `rings` (a tree's cut face
putting on a ring a year), `calib` (twenty predictions dropping into a glass, eleven stacking below the line that marks
"eighty percent sure"; the eleven is an invented example and the video says "might"), `thread` (sparks that flare and die
drawn into one winding thread). `fig()` draws a standing figure. Self-review: monotony, three layouts and eight different
pictures, but every scene is still a title with one or two lines under it and one steady voice; eye-opening, the top use and
the loneliness finding side by side, and the tutor that helped on the spot with no gain ten weeks later; still weak, no chart
of real data on screen, and the three jobs are the AI's own untested suggestions. Checked on frames from the built file.
100. 28 Dec: further passes on the same side quest within the hour. Small words now stand inside the pictures, placed in
the picture's own space so they turn with it (`s.lab` in a `k_` function; drawn in `layer`): the two piles, the chatbot and the
other people, the two learners, the plan and the case against it, the year on the tree's newest ring, "you said: 80% sure",
"came true: 11 of 20". The pivot scene gained evidence (the longest users have fewer personal chats, bring harder tasks and
succeed more often: one company's data, an association) shown as three arrows that turn into the three lights. The opening
claim was tightened to what the study counted (about half of messages are asking; seven in ten are not about work).
`"thumb_at"` on the first scene sets the moment of its picture used on the thumbnail. Four voice takes were made in all
(about $0.14). Final build 148 s, 21.9 MB, voice check 0 scenes out of range, 2 cuts without a pause in the voice.

101. 29 Dec: eight new picture kinds, made for the Epic result of 29 December (arXiv 2612.39828: a classical model of gravity
     reported to entangle two plates): `sheet` (gravity as a dented sheet that can split into two faint copies, or shiver,
     with two spots that shiver in step), `pair` (two weights, each in two places, pulled together, then tied by a braid),
     `plates` (four slabs in the order A B A B sliding together like the fingers of two hands), `dial` (a gauge whose needle
     stops at root two minus one and is thrown back when it pushes on), `suspects` (one knot, two threads: a thick one to
     quantum gravity, a thin one to classical gravity), `balance` (gravity against the Casimir force, which swells and tips
     the beam), `tug` (a rope pulled both ways across a centre line), `proof` (a page of proof lines in two hands, ticked,
     then signed). A helper `kv` lets each key of a picture have its own timing (`"<key>_at": [from, to]`).
102. 29 Dec: how that video was made, as a record of the one-hour rule. Draft 1 (eight scenes, first voice take) was judged in
     writing: pictures too small, labels colliding, one 39-second scene on a single still picture. Before draft 2 the source
     was read past the abstract, through its Discussion, and two things found there went into the script: by the authors'
     own account the noise needs entangled resources behind it, and they state that an AI system helped develop and check
     the proofs. Ten scenes, second voice take. Draft 3 fixed a dim thumbnail picture and gave the "how much" line something
     that moves. After the upload the opposing papers were read and the description corrected: they answer an earlier claim,
     not this paper. Two voice takes, about $0.13. The video went up at minute 38 of the hour, which was too early.
103. 29 Dec, the author: the hour covers the research as well as the video, and nothing is uploaded that has not been through
     it. Working order from now on: research first; drafts on the free voice as a timing track; judge in writing; go back
     to the research; one final take in the paid voice when the script has stopped changing; upload last.

104. 29 Dec: idea 78 remade under the one-hour rule, research first. Before any picture: the first look's code was re-read,
     three preprints were read as abstracts (they had been excerpts), and a second look in four parts was written down
     and run once each (home category, month by month, stated length, different author names): 9 of 13 predictions met.
     The video is about those checks. Drafts ran on the free voice as a timing track (three drafts, no cost); the paid
     voice was used when the script stopped changing (three takes: one had a scene 13 percent low in pitch and was
     redone; one more after part D was added). About $0.20.
105. 29 Dec: eight new picture kinds made for it: `bylines` (a paper's front page whose author chips go out until one is
     left; `trace` keeps the others as outlines, `ghost` asks who else helped), `seats` (a team of five becomes one
     person and the tools), `lanterns` (eight Octobers on a thread at the height of their share), `halls` (one dot for
     four papers: home papers and cross-listed visitors, single-author papers in coral; only counted values are ever
     shown as labels), `months` (35 months with the first year's highest month as a line and the lasting rise in coral),
     `names` (one light per different author name, repeat names in coral), `reams` (piles of sheets, one per page of the
     median paper) and `fountains` (jets for the reported rise by field, after two columns for the whole archive).

106. 29 Dec: `make_ep.sh` no longer falls back to the first renderer by itself, and refuses to start while another build
     is running. Two builds of idea 78 had been started at once by mistake; they wrote over each other, the second
     renderer failed, and the fallback quietly produced a square file in the old look, with an on-frame line the author
     has ruled out. It was caught because frames of the finished file are always looked at before an upload, and it was
     not uploaded. Rule: one build at a time; a failed build stops.

107. 29 Dec: idea 81 (abstracts pressing against arXiv's length limit) made under the one-hour rule. The research moved the
     video three times: a month-by-month second look changed the title from a break in December 2025 to "a creep in 2025,
     a jump in April 2026"; a third look that held paper length fixed became its own scene; and the one experiment cited
     was read past its excerpt (its abstract says nothing on length; Appendix A.1 does), so the line became "the authors
     report". Draft 1 said "hardly any came close" for one in twenty: corrected. Two paid takes (the first had
     neighbouring scenes at 148 and 190 Hz); frames viewed; 1920x1080; mean volume -17.0 dB. Not judged: sound, motion.
108. 29 Dec: eight new picture kinds made for it: `ceiling` (a curtain of abstracts under the limit line, one October then
     another), `fill` (a writer's page and a model's page), `strips` (one strip a year, short end and long end), `slide`
     (the pile of lengths sliding toward the wall, spread printed), `comb` (35 months as teeth, the 2024 high dashed),
     `sheaf` (a stack of sheets beside a page of lines, both growing), `bands` (pairs of columns by paper length, the
     earlier year first, each group with its own timing) and `twin` (two columns; replaced by `sheaf` after the draft
     because three scenes in a row were columns, and left in the file unused). `ceiling` returns in the last scene on
     the other side of the frame: the picture is the subject.
     Judged again after the final build: the monthly scene held a finished picture for its last 17 seconds while the
     voice turned to solo against team papers, so `comb` gained two marks (`split`) that arrive with those words; and
     the check scene began on an empty frame, so `bands` raises the earlier year's columns at once.
109. 29 Dec: RULE (the author): one topic at a time, done properly, for as long as the tools only carry one properly.
     One video, one idea or one remake in hand; no second is started until the first is finished and logged. Videos
     uploaded before the one-hour rule are a remake queue, taken from the top, one per free hour.

110. 29 Dec: idea 79 (the drafter's own record) made under the one-hour rule, research first. Three further looks,
     each written before its one run: a recount from printed verdicts (18 of 21 cards traced, all agree), the first
     scoring of the 29 predictions that carry a probability, resampling by whole looks and ideas, and the stated
     probabilities against a running hit rate (0.201 to 0.207). The research changed the video three times: two
     sources were read past their excerpts and one claim corrected (models 14 to 26 percent, experts about 20); the
     headline "its confidence ran backwards" was withdrawn when the outputs showed five of the six low-probability
     guesses belong to one idea, and became "sorted nothing"; and a study that counts against the idea got a scene of
     its own. Four free-voice drafts, three paid takes (takes 1 and 2 had scenes at 214 and 141 Hz), three builds;
     frames viewed; 1920x1080; mean volume -17.4 dB. Not judged: sound, motion.
111. 29 Dec: ten new picture kinds made for it: `tally` (a column of cells for each test), `coin` (a spinning coin over
     a scale with its band), `receipts` (card against printed verdicts, joined or broken), `beads` (one bead for each
     guess, placed by the probability stated, rising or sinking, then gathering into two groups), `verdicts` (two cards
     stamped in turn, each timed to the voice), `track` (scores as pins on a line, heights set by hand so labels
     clear), `whiskers` (ranges against a line at zero), `slopes` (a climbing dotted line whose two ends only are
     reported, and a level one), `inrange` (bars for five variants of an agent) and `walk` (every verdict as a step up
     or down, in order).
     Judged again after the first full build: the opening held an empty picture for six seconds (the tally now starts
     at once); the example cards showed their verdicts before the voice gave them (each card is now timed); the score
     pins now arrive in the order they are spoken; and two notes arrive with the words that state them.

112. 29 Dec: idea 55 (the honest ledger) remade under the one-hour rule, research first, to replace the copy uploaded
     before the rule. Four further looks, each written before its one run except two descriptions marked as such: the
     yardstick's shrinking scale (the gap does not shrink near a release), a second yardstick (it sees less, not more),
     matching openings (3.15 where matched, 6.08 where not), the most cautious count (2.43), and a simulation of what
     luck alone writes down in a textbook test. The framework's own notes on the bias were found and read. The research
     changed the video: the old version asserted one ratio and one catch; this one tries three ways to explain the
     gap away and reports the cautious count. Two free-voice drafts, three paid takes (the second after the simulation
     changed the script, the third because a scene sat at 202 Hz), three builds; frames viewed; 1920x1080; mean
     volume -17.7 dB. Not judged: sound, motion.
113. 29 Dec: seven new picture kinds made for it, the charts drawn from the engine's own record: `mill` (the loop of
     three stations and the pile it writes down, later measured from outside), `diverge` (running totals of ledger
     and yardstick, 2013 to 2026, and again with the second yardstick), `sieve` (an illustration, labelled as one:
     candidates, a pass mark, and where the passers really sit), `sawtooth` (every regression reading, resetting at
     each release), `eras` (blocks on a time line by kind of openings), `forest` (every way of counting as a range
     against the line where ledger and yardstick would agree) and `ranges2` (how far a kept score ran above the true
     one). `diverge` is used twice and `mill` returns at the end in a new state: in both the subject returns.

114. Idea 52 remade under the one-hour rule (29 December 2026), eleven picture kinds made for it: nightlog (a counting triangle in a
star field, a sky that brightens and is wound back, a strip of notes), eyes (three watchers' limits on one column of stars), lamp
(the Moon rising between a dark site and a bright one), steps (four Moons and the magnitudes lost under each), shuffle (every
other note lifted out to sort the sites and thrown away), twosites (one arc per watcher who observed from two places), bend (the
straight line against the curve in the paper), beams (a dim Moon and a bright Moon pointing at the sky they imply), ladder (five
groups against a satellite-based map), reach (the gap to the map against distance from the spot on record, drawn as a watcher
walks away from a town's glow) and meter (an eye and a sky meter under the same stars). Not to be reused in coming days. The
first build was judged and the long last-but-one scene was split in two, with reach made for the second half; the thumbnail
was remade from the lamp picture so that it shows the Moon.
115. Picture timing is now set from the take's word times by a small script kept beside the episode (episodes/idea-052.times.py):
each key names the phrase it starts on and the phrase it ends on, so a new take needs no hand timing. Numbers are matched as the
transcriber writes them (digits), with the scene's second to fourth words as a fallback.

116. Idea 82 (the Moon and the meteor law) made under the one-hour rule, research first, three looks. Six picture kinds made for
it: shower (meteors over a star field, the sky losing a magnitude, the count scaled up), moonslide (the Moon as a dimmer on an arc
with a gauge of the limit taken), fall (predicted against written loss, then the share of meteors still counted under the usual
and the measured factor), noisyruler (a cloud of points smearing sideways as limits are written with error, the fitted line
flattening), slices (a placebo, eight slices dropping onto a scale, small against large losses) and staff (published values as
notes on five lines, the Moon rolling to its own value). Not to be reused in coming days. Two builds: the first was judged, the
published values were brought in earlier and the thumbnail was remade to show the Moon.
117. render_thumb.py: makes a thumbnail without a build. Put the picture wanted on the thumbnail in the first scene of
script.json (any kind, with its keys fixed at the moment wanted), run it with an output name, and restore script.json.

Known rough edges: the worlds are stylised (boards, crowds, sheets and the lattice are not maps of real data except where 41 says
so). The ledger episode's two columns stand partly off the frame. The three chess-engine episodes share one board. A 90-second
episode is about 15 MB; the connector that uploads to YouTube takes 100 MB at most. Motion and sound are judged only on sampled
frames and measured levels by the maker.

118. 29 Dec 2026, idea 82, third build: the answer picture (kind `fall`) takes an optional `pts` list and draws the measured bins as warm dots on the curve, so the fall is shown as data and not only as a fitted line. The six points come from `ideas/first-looks/idea-082-binned-described.py`.

119. 29 Dec 2026, the ending is rebuilt as one lit shot, named "Moonlit" by the author the same evening (the author's choice the same evening: "It is so very very nice. I do
want it."). Made by an Opus 5.6 helper given free rein over the whole ending, after the author said the old one looked low-budget
on a television beside the rest of the video. New file `finale.py` (must sit beside `render2.py`); `endcard` in `render2.py` now
calls it when the style is the ageing one (`seasoned`, the default), and `END` is 9.0 s (was 8.2). What changed: the last picture
of the video melts into a night sky in the film's own blue-green, with a large textured moon, clouds lit from behind, stars and
firs in mist; the moon lights the letters, the raven and the clouds; the camera starts on the moon, follows the raven in and
draws back; the name keeps its hand and shapes but is written in molten gold that cools into grained wood and fills about 80
percent of the width; the four seasons are redrawn; the raven (still our own drawing) is feathered all over, comes in from near
the camera, tucks, dives, brakes, reaches with its feet, sinks into its legs and catches itself with two beats. The credit
words are unchanged; the corner mark is unchanged. `END_FLAT=1` gives the earlier flat ending; `END_ALONE=1` renders the ending
without the melt from a last scene. Cost: about 1.5 minutes more build time per video. First full build with it: idea 82
(198.8 s); the join from the last scene was looked at on frames. Known rough edges, the helper's own: a rich picture and not a
restrained one; the bark is close to fantasy-film lettering; the raven is partly out of frame in its first second; the small
credit line is no bigger than before.

120. 29 Dec 2026, from now on the pictures in every video are made by an Opus 5.6 helper (the author's decision after the first
video made that way: "That was epic. We use opus. For sure."), always in two takes: the helper builds take 1 and writes its own
critique at television size; the session that runs the hour checks every picture against the narration and the numbers and adds
notes; take 2 is built from both lists; take 1 is kept. The research, script, voice, checks and uploads stay with the session.
121. 29 Dec 2026, Epic result of 28 Dec remade (two tin atoms in a diamond chip, linked through plain waveguides). Seven new
picture kinds by the helper, one per scene: `tinflaws` (inside the diamond; the light leaves the crystal and returns),
`tunedbox` (a cavity; a wave that fits and waves that strike the mirror), `twobars` (the bar grows round the atom; chip, fridge,
half-silvered mirror, early and late click, 73 against 50), `elevensteps` (822 pairs; the two error bars; eleven steps back to
50), `wafer` (all 8,336 bars, 86 dark), `patience` (attempts raining in a five-minute ring; 300 to 1; 90 atoms in two groups and
four pairs across the gap; the authors' 1 in 100, not shown yet), `tworoads` (score stones become two lanes racing to a thousand
qubits). The helper also let a picture use more grains than the shared cloud and gave new pictures slightly larger labels;
six stills of an older episode were rendered before and after and matched pixel for pixel. Not to be reused in other videos.
122. 29 Dec 2026, `render2.py`: a title element may carry `px`, which sets its size outright; used so that a 40-letter hero
title sits on one line and does not leave one word alone on a second.

123. 29 Dec 2026, `PICTURES-GUIDE.md`: the guide handed to every helper that makes the pictures, written by the helper that made the first set. It teaches the tools only (the kind skeleton, coordinates, safe areas, timing from words, stills, build, thumbnail, checks, traps, the two-take hand-backs) and opens with the rule that every scene of every video gets a new picture made for what it says. With it, four small tools: `stills.py` (test frames, or frames from a finished film), `check_labels.py` (sweeps every label through every scene for clipping and overlap), `check_old_kinds.py` (compares an older episode's stills pixel by pixel before and after a change), `install_kinds.py` (adds new kinds to the current `viz3.py`; tested on a copy only so far).

124. 30 Dec 2026, the ending "Moonlit" in its "Gathered" form (the author's choice: "Gathered. Definitely. It meshes much better
now."). Made by the Opus 5.6 helper that built Moonlit, after the author said the ending did not completely mesh with the body
of the videos. Its diagnosis: the main fault was the join (the words vanished in one frame and a see-through moon faded in over
the last diagram), then painted solids against points of light, then colour. Now the last picture and its words break into
their own points of light, which sweep round and become the moon, the stars and the gold ink of the name; the name then takes
on the painted Moonlit world as before, with its colours pulled a little toward the film. `END` is 9.9 s (was 9.0). A second
trial, "Starlit" (nothing turns solid), was made and not chosen. The fix for a sliver of snow that floated at the top right
before its bough arrived is included. First full build: the diamond video, 207.7 s, about one minute more build time than
before; the handover was looked at on frames, and a frame from the body matched the earlier build exactly. The backups of the
first Moonlit are `finale.py.bak-1230-moonlit-as-first-made` and `render2.py.bak-1230-before-gathered` in the working folder;
`END_FLAT=1` still gives the flat "Seasoned" ending.
125. 30 Dec 2026, `PICTURES-GUIDE.md` gains a paragraph, "The look may grow": after seeing the Gathered ending the author said
the visual style of the rest of the video "can improve and vary over time".

126. 30 Dec 2026, side quest "Who gets better with age?" (episode `episodes/side-quest-super-agers.json`, timings
`.times.py`). Research and a check as well as the video: a 2026 paper reports that 45% of older adults improved in thinking or
walking speed; the check (`episodes/side-quest-super-agers.check.py`, output beside it; one run, pass mark written first; a
note added afterwards with the paper's own baseline spreads) asks how many would score higher from test noise alone if nobody
truly improved, and finds about 28 in 100 for the thinking test (32 reported) and about 20 past the stricter walking bar (27
reported), at an assumed test reliability of 0.7. Seven new picture kinds by the Opus helper, two takes and one small third
build: twenty trees (one per person in twenty); a mountain range whose summits sit at the ages abilities peak; a crowd of 11,300
people each holding a light, then a hundred figures; a night sea where a boat is a person and the waves are test noise; a
figure whose reflection is their memory, and two brains; nine lit windows and a board of 89 lamps; a tree whose crown is a
brain. The source check between takes removed counts that were not the study's (a "more hopeful" split), softened "the same
markers" to "no difference found", and marked nine invented lives as invented. Not to be reused in other videos.
127. 30 Dec 2026, `render2.py`: only the ending's frames are written at a higher quality (x264 zones, `END_CRF`, default 14;
`END_CRF=off` gives the old behaviour); the body is encoded as before. Reason: the author saw the ending look worst on a
television; the files were 1920x1080 but ran at 0.6 to 1.3 Mbps where YouTube's guidance for 1080p is 8. The author's choice
was to raise the ending only, since few viewers of short linked videos watch on a television. Measured on the first video:
the ending went from 5.5 to 25 Mbps and the file from 39 to 63 MB. To do: find the lowest rate that still holds on a television.
128. 30 Dec 2026, Epic result "Superconductivity near 0 °C, in three labs. I checked which zero" (episode
`episodes/epic-2026-12-30-superconductor-near-zero.json`, timings `.times.py`, check `.check.py` and `.check.out.txt`). The
research: three papers in Nature (online 16 Dec 2026) in which three labs report superconductivity starting near 0 °C in a
lanthanum-scandium hydride at 187 to 272 GPa. The publisher's pages could not be fetched, so the reading rests on the abstracts
as search results show them, the arXiv draft, one institute's press release and one news report; the description says so. The
check ran nothing: it sets the three labs' reported numbers against two yardsticks ("starts to fall" and "reaches zero
resistance") and finds that "near 0 °C" is true of the first in two labs and of the second only on warming in one. Seven new
picture kinds by the Opus helper, two takes: a loop of current closed in ice; depth in ice as temperature, with a light that
waits seven years; a search among cages of atoms and three pairs of diamonds; resistance as water going over an edge; a rough
stone cut down to a small gem (the claim that shrank from 25 °C in the draft to "above −3 °C" in print); the pressure, let
go; a frozen valley with dark power lines. The diamonds are drawn by a small ray tracer written for this video. Between takes
the source check labelled the crystal drawing as simplified, crossed out two withdrawn earlier claims, and marked a
temperature band as approximate. Known flaws left in: in the gem scene the rough stone is cut flat along its top for about
seven seconds and one label sits over it for about a second. Not to be reused in other videos.
129. 30 Dec 2026, idea 84 "One revised paper in four changes its title. I read them blind" (episode
`episodes/idea-84-titles-between-versions.json`, timings `.times.py`). Seven new picture kinds by the Opus helper, two
takes: a title whose letters fall off the sheet and a hall of papers counted one by one; shelves of exactly 1,000 spines,
565 thickened and 133 warm; two word-list cards and 133 strips that gather as 8, 8 and 117; a coin, two unmarked cards
and a key sealed under wax; the seal breaking into 39, 30, 30 and 34, then six illustrated rounds of 69 tosses against a
line at 39; a hundred prints on drying lines, 23 of them coloured by class; seven envelopes ticked in the order the
guesses really held. Between takes the source check replaced a key card that said the order was fixed with rows from the
real key, put the seven guesses in their real order, showed "weaker" and "stronger" by light where take 1 had used
length, marked the second reader as still to come, and redrew the hundred prints from the four classes rounded one by
one. The first voice take said "thirty-four" where the script says "thirty"; the line was reworded and the take remade.
Lesson kept: two different numbers close together in one sentence can be merged by the voice, so the transcript's digits
are read against the script before any build. Not to be reused in other videos.
130. 30 Dec 2026, the Epic result of 27 Dec remade: "A new law for quantum entropy, with no strings. Found twice in
December" (episode `episodes/epic-2026-12-27-entropy-new-law.json`, timings `.times.py`, check `.check.py` and
`.check.out.txt`, and `.states.npy`, the 20,000 values one scene draws; that scene reads the file from
`/tmp/recap/eps/epic1227r.states.npy`). The research corrected the first version, which said the hunt for a second law of
quantum entropy had found nothing: laws that hold only under extra conditions were found in 2004 and 2011, and what
December 2026 brought is the first reported without conditions, by two separate routes. The AI's note itself could not be
opened by the automated reader and was read through two outside indexes; the description says so. The check, four
predictions written before one run, all met: on four systems the Zhang-Yeung quantity can fall to −0.2 inside
everything strong subadditivity and weak monotonicity allow, and it never fell below zero on 20,000 random classical
distributions or 20,000 random quantum states (lowest value −2e-15 bits, rounding). Eight new picture kinds by the
Opus helper, two takes, built on one idea, a law as a rod of light: proofs leaning on one rod; three systems tied by
strands; rods held down by strings; five systems and 28; a wall that stops copying and two ways round it; a floor at zero
with an empty room beneath and one grain per random state; a doorway, a marked grid and a rod that bends and springs
back; a border on a map with 53 marks. Between takes the source check reworded three labels so they claim no more than
was read, replaced a street scene with the opening's proofs, and marked the joining of the 24 spare systems as a drawing.
Not to be reused in other videos.
131. 30 Dec 2026, idea 87 "One revised paper in 54 admits an error. In machine learning, almost none do" (episode
`episodes/idea-87-what-authors-say-they-fixed.json`, timings `.times.py`). Seven new picture kinds by the Opus helper,
two takes, built on one idea, a repair you can see (coral for the error, gold for what the author wrote or stitched, an
ice-blue lens for the checker): planted wrong sums ringed at once and a real page that carries no mark until its author
sews in a patch and leaves a note; two versions of a paper with their comment boxes; three fields of 1,500 stalks, with
the marked ones in ear and the admissions gold; cloth of 100 threads per field with 2.8, 2.5 and 0.4 in gold, and the
same cloth mended in its own colour; three paraphrased notes as handwritten slips, and 45 cards of which 24 are pinned to
a place; a bolt of 100,000 stitches and one lens sorting 52 cards; ten weighted threads, six holding, and a floor of old
versions waiting. Between takes the source check kept the lens off the real page's wrong line (whether an AI finds real
errors is not known), marked the scoring picture as how a score would work, marked the formulas as made up, and gave the
two cloths that stand for other people's published sets equal threads and no count. Not to be reused in other videos.

132. 30 Dec 2026, idea 77 remade: "1 in 100 quantum abstracts mentions AI. Inside the papers, nearly half do" (episode
`episodes/idea-77-what-papers-say-inside.json`, timings `.times.py`). The remake carries new research: a second look that
reads the papers' own text (58 of 120 drawn from December 2026 state that an AI tool helped make them; 8 of 120 a year
earlier). Eight new picture kinds by the Opus helper, two takes, on moonlit blue paper where amber means "this paper says
an AI tool helped": 100 standing papers seen from the front (one abstract lit) and then from behind (their feet lit);
one front page, then walls of 2,276 and 1,606 abstracts with 23 and 4 lit; piles seen from the edge, one sheet for 100
papers, with a slot that takes two; 120 papers lifted out of 2,404 and unrolled into strips, 58 lit near the foot; 58
notes sorted by what the help was for, with the overlap of code and research drawn as split notes; a snowy village of
books, 8 of 120 lit on one hill and 58 of 120 on the other; one light that carries through five doubts (a glass whose
level will not settle between 40 and 57, the same AI, declared against done, folders already lit inside, a slate for
mathematics only); and a house with twelve month doors, only December open. Between takes the source check changed a
label that read as a count ("48 in 100") to "58 of 120 drawn: about 48 in 100", made the record count land on 40,363
before the next thing arrives, kept the glass level off both marks, and shortened on-screen words that did not fit.
Nothing is drawn between the two Decembers, and nothing names a cause for the growing pile. Not to be reused in other
videos.

133. 31 Dec 2026, Epic result of the day: "Unpublished maths from AI labs just put an end date on the web's locks"
(episode `episodes/epic-2026-12-31-web-locks-end-date.json`, its timing script and the small check beside it, with the
check's printed output). On 30 December 2026 five US agencies said that mathematical discoveries by US AI labs put some
traditional public-key cryptography at risk, and the standards institute's timeline page marks elliptic curves under 384
bits as deprecated now and disallowed after 31 December 2027, where October's plan said after 2035. No method is
published, no broken key is shown and no lab is named; the video says so in its own scene and on screen. The statements
and the timeline page were read at source by an automated reader. Check, five guesses written first, one run: of the 115
master keys on the build machine's trusted list, 76 are RSA, 35 are on P-384, 3 on P-256, 1 on P-521 and none is
quantum-safe; all five guesses held. Score, the AI's own judgment: size 5, proof 2, reach 5, 12 of 15. Eight new picture
kinds by the Opus helper, two takes, in blue: one padlock that becomes a field of tagged locks and then a closed folder of
mathematics; a drawn statement signed by five offices and a rulebook page that rewrites itself; a road of arches where
the lock at 2035 is carried back to the end of 2027 and two more follow to 2032; mountains for hard open problems, with a
dotted quantum computer that is not built yet and lights for the AI labs; three empty glass cases (not published, not
shown, not named) and people standing outside a closed door; 115 keys sorted on hooks, with an empty row for
quantum-safe; two crystal balls marked IF and IF NOT; and a standards table where one date changes. The kinds need
`solids1231.c` compiled beside `viz3.py` (the compiled file is not kept here). Between takes the source check restored a
missing label for RSA and the larger curves, kept "NOT PUBLISHED" on screen for the whole of its case, enlarged the IF
and IF NOT labels, and added "THE STATEMENT'S WORDS, NOT A SHOWN RESULT" where the statement's wording is drawn. Known
soft spots: the last scene is quiet for about five seconds before the date changes, and its closing line still reads
"full write-up" where this video has sources only. Not to be reused in other videos.

134. 31 Dec 2026, idea 88: "I dated the AI turn in quantum physics to June. A bigger count says August" (episode
`episodes/idea-88-dating-the-turn.json` and its timing script). The story is a result that passed all five predictions
written for it and still had its date moved by the next test: a draw of 30 papers a month said June, a tracker that
reads every paper said August, and the two agree in ten of eleven months. The script was judged in writing and changed
before any picture: the hook now promises that turn; a ninth scene gives the ordinary explanation its own place (a note
shows what authors tell, not what they did); and the voice was retaken until every number was heard right and no line
could be read as a remark about the video itself. Nine new picture kinds by the Opus helper, two takes, in green: a tree
of 100 leaves that goes from 7 gold to 48, then a row of twelve trees and a lantern that settles on June and moves to
August; 330 cards dealt into eleven fans of 30, one turned over to its notes; an abacus of eleven wires with the true
counts; five bells that ring and a sixth left unrung; 1,256 paper boats under a lighthouse, fog, and a rule marked by two
buoys; a vine on a trellis with every month at its true share; eleven glass tubes spanning what 30 papers allow, with
June's light a hair outside; flowers above ground and bulbs below for telling against using; and a moondial whose shadow
moves from June to August. Between takes the source check made the frames say which instrument each figure comes from
(the two samples of 120; the tracker for January to November), named June on the boats, and kept the helper's own finding
on screen: June misses the draw's range by about 0.15 of a point, which the dossier page now states. Known soft spots: in
the second scene flying cards pass behind one label for about a second, and in the sixth a label sits on the 20 percent
rail. Not to be reused in other videos.

135. 31 Dec 2026, idea 76 remade: "I said few AI-written notes state their limits. Then I read forty of them" (episode
`episodes/idea-76-read-forty.json` and its timing script; it replaces the first video of 28 December, which reported a
count of headings). The hour went to the research first: forty front pages were drawn at random and read against five
predictions written beforehand, and the first look's headline was taken back. 33 of 40 name a concrete thing the result
does not establish; 25 of those 33 say it only below the top third of the page; 5 of the 32 that mention a machine proof
say what that proof leaves out. Reading the other side further corrected the page as well: the outside review was done
with heavy use of AI agents, by its author's own account, and was not a hand review. The script says what was not judged
(whether any title promises more than its proof) and that the reader is the same family of model as the notes' author.
Eight new picture kinds by the Opus helper, two takes, in violet: a turning wheel of 223 notes and a hand stamp whose seal
lands on 179 of them; a file drawer where a script lights 39 tabs and a page with no tab still carries its sentence; a
flock of notes, forty dropped into a pile, and three small models of a limit; a round window of forty panes, 33 gold,
whose heart of seven lifts out; one long page, with the first limit marked above or below the one-third line and a fall
to a line near the foot; a tape of 32 seals, five with a gold line, and a bridge with one plank trusted and one only
tested; ten blocks with slabs reaching past them, shown as the reviewers see them and then as an open question; and two
lines rising to the top of every page. Between takes the source check made exactly 33 notes carry both a seal and a
heading mark, moved the "5" on screen to the moment it is spoken (one part split in two, no word changed), kept the
reviewers' label on screen for as long as their slabs overhang, and replaced two flower-like figures with two prints from
one plate. Known soft spots: the cipher diagram in the fifth scene is whole for about a second, and the seventh scene
changes picture five times. Not to be reused in other videos.

136. 31 Dec 2026, idea 91: "Where did all the papers come from?" (episode `episodes/idea-91-flood-and-footnote.json`, timing
`episodes/idea-91-flood-and-footnote.times.py`, rose). Three changes to how a video is made. First, the voice: the script was
judged in text, the first pictures were built on the free draft voice (`free_voice.py`), and one paid take was made only for
the final build; the timing script finds every cue from the word times, so it re-ran on the new take without change. Second,
the look: the pictures guide has a new section 11, "The television test" (mechanical movement, diagrams in place of pictures,
hairlines, empty glow, the same picture nine times), and for this film the Opus helper drew the body as a lit scene of paper,
wood, linen and brass with window light and a moving camera (`paper91.c`, switched on through a `cfgs` property and
`_lay91` in `viz3.py` only when scene 1 uses one of its kinds; older films draw as before, checked pixel for pixel on two of
them). Third, the data rate: `render2.py` now reads `BODY_CRF` and `BODY_PRESET` from the environment (defaults unchanged);
this film was built with `BODY_CRF=18`, about 4.9 Mbit/s against about 0.9 before. Eight pictures, two takes: two piles of
sheets, 115 and 255, one sheet for a hundred papers; the foot of a page; a cabinet of 48 drawers; the 48 fields as two sorted
rows joined by threads, with a labelled view of what a perfect match would be; a block of 140 sheets of which 116 turn amber;
a thread stretched level that the pile pushes up; a hundred papers on a desk and a hundred on a bench; a lamp, a pile and a
thin book. Between takes: three amber sheets added to the winter piles (317 of 11,514), "A DRAWING, NOT A COUNT" on the
drawer, a picture for "a link is not a cause" (two leaves falling in step, nothing joining them). Not judged: a television,
the sound by ear. Not to be reused in other videos.

137. 31 Dec 2026, a new ending, "Lamplight" (`finale.py` replaced; same interface and length, `render2.py` unchanged). The
director chose it from four from-scratch pitches by the Opus helper, first as stills, then in motion, then against a version
with the raven flying in ("Flying adds nothing"). The film's last picture still breaks into points of light; the pale ones
gather into a moon, a hill and a tree with a perched raven, the gold ones stream to the foot of the trunk and catch as a
lamp, and its light runs down the roots, which are the word Skytree, drawn stroke by stroke in code with no font beneath.
Credits follow and hold for about 2.6 seconds. It draws a little faster than the old ending and adds about a third of the
memory. A cache file (`finale_lamplight_cache.npz`, about 154 MB) is built beside `finale.py` on first use and is not kept
in this repository. Install only between builds: `render2.py` loads `finale.py` when it reaches the ending. The earlier
ending ("Moonlit", in its "Gathered" form) is in this file's history.

138. 31 Dec 2026, side quest: "Six numbers nobody publishes" (episode `episodes/side-quest-8nm-six-numbers.json`, timing
`episodes/side-quest-8nm-six-numbers.times.py`, silver), a reading of chapter 4 of the EUV dossier: what a machine that
prints 8 nm lines would have to be, and the six places where the chapter stops for a number that is not published. Made
the new way (script judged in text, first pictures on the free voice, one paid take for the final build, `BODY_CRF=18`) and
the first film to carry the Lamplight ending. The Opus helper drew it as a lit scene with its own renderer (`draft8n.c`,
grown from the method of `paper91.c`: reflections on metal, a wafer's sheen, ink that arrives along its strokes, beams of
light, several shots per scene). One sign runs through it: a brass ring round a blank white face is a number nobody
publishes. Eight pictures, two takes: a wafer, a line a few dozen atoms wide and a drafting sheet that inks itself;
fifteen blocks and four versions with three stamps; the coating as the model has it and as it was printed; a travel along
an optical bench past five blanks; a hall of eight mirrors and two columns of light; nine wheels and six rings; wires that
pass a test, 9 beside 8, two belts; the drawing as a map with the lamp going down on six white faces. Between takes: no
shot still for more than about three seconds, the rings brought into frame, "ABOUT" on the two wattages, "NOT TO SCALE" on
the exaggerated mirror, the belts at 1.3 to 1. Not judged: play at full speed, the sound by ear, a television. Not to be
reused in other videos.

139. 1 Jan 2027, Epic result of the day: "Six bodies, one second, infinity: gravity's equations can end" (episode
`episodes/epic-2027-01-01-six-bodies.json`, timing `.times.py`; pictures by the Opus helper, two takes, as a lit scene with
its own small renderer `orbs0101.c`; take 1 on the free voice, one paid take for take 2). `render2.py`: the last scene's
tag now reads "SOURCES: LINKS IN THE DESCRIPTION" when the series starts with EPIC (or scene 1 sets `end_tag`), and
"FULL WRITE-UP: LINK IN THE DESCRIPTION" otherwise. Lesson of the day: run nothing heavy beside a build (a search running
next to this one stretched it to 1 h 50 min). Not judged: play at full speed, the sound by ear, a television. Not to be
reused in other videos.

140. 1 Jan 2027, idea 92: "821 AI-written maths papers: which proofs did a machine check?" (episode
`episodes/idea-92-which-proofs-checked.json`, timing `.times.py`; pictures by the Opus helper, two takes, a candlelit
room drawn by `seals92.c`: a rolled paper is a result, violet wax with a turned-corner page is the release's mark, a
cut-open lock is the proof checker, six candles are the six guesses and go out as each fails). A word fault was caught at
take 1 and fixed before the paid voice: the script said everything so far was as guessed, when the first guess (35 to 50
percent marked) had failed at 66.8. Between takes: the flood of papers made to last, the guessed band shown on the wall,
the five New Year's Eve rolls lifted clear, no answer on screen before it is said. Measured on the finished file: no
flicker frames, no hold over 1.0 s. Not judged: play at full speed, the sound by ear, a television. Not to be reused.

141. 1 Jan 2027, the ending's raven: `finale.py` now draws the raven redesigned on 30 December ("Ink": built in depth,
flat black shapes, one gold eye), perched, in place of the first one. Chosen by the author from a side-by-side clip. It
looks toward the lamp as it catches, shakes its feathers out and turns to look at us. Same interface, length and
sequence; `render2.py` unchanged; the corner mark still shows the first raven. Films built before this entry keep the
first raven. Its cache file (`finale_lamplight_ink_cache.npz`, about 154 MB, rebuilt if missing) is not kept here.

142. 1 to 2 Jan 2027, remake of the 26 December research log: "Does inequality slow growth? Between countries, yes.
Within one country, no sign" (episode `episodes/research-log-inequality-between-and-within.json`, timing `.times.py`;
pictures by the Opus helper as a lit scene drawn by `sky26.c`: one balloon per country per decade over a valley, its
panels the shares of income, wooden spars for the tilt of growth against inequality, mist where nothing can be told, a
silk tie for one country's own past). The research was redone first: a further check with six predictions written before
its one run, published in the economics dossier. Faults caught before the paid voice: the script said four rechecked
studies where the paper re-ran three; bars that showed an answer before it was said. A fault caught after the second
build: a label naming the poor end stood over the rich end for three seconds; fixed and built again, because a label on
screen has to be true. Take 2 added motion blur on fast moves (take 1 had about 100 frames flagged, the final file none).
First film with the ending of entry 141 drawn finer (the tree and lettering slimmed, chosen by the author). Two machine
restarts killed one build; a notes file beside the picture code now records what is built and what is running. Not
judged: play at full speed, the sound by ear, a television. Not to be reused in other videos.
