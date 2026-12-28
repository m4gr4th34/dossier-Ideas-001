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

Known rough edges: the worlds are stylised (boards, crowds, sheets and the lattice are not maps of real data except where 41 says
so). The ledger episode's two columns stand partly off the frame. The three chess-engine episodes share one board. A 90-second
episode is about 15 MB; the connector that uploads to YouTube takes 100 MB at most. Motion and sound are judged only on sampled
frames and measured levels by the maker.
