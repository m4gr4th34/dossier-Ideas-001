# Video recaps: the pipeline

This folder holds what turns one idea, test or paper into a short narrated video (about 45 to 110 seconds, 1080 by 1080).
The videos themselves are not kept in this repository; they go to YouTube. `episodes/` holds the script of every episode made
so far, so any of them can be rebuilt.

Every video is written and narrated by an AI system. Every frame carries the line "AI-NARRATED · NOT CHECKED BY A PERSON".

## What one episode is

One JSON file: a list of scenes. Each scene has a `label`, its narration as `parts` (`[text, state]`: the picture advances to
that state when the sentence starts) and a `screen` (a list of elements drawn top to bottom; an element appears once the scene
reaches its `st`). Element types, all in `frames.py`: `title`, `para`, `tag`, `chips`, `big` (one large number with a caption),
`bar` (a marked sentence), `bars` (compared quantities), `dots` (predictions met), `rule`, `src` (small source line), `gap`.
Put `"theme": "amber"` (or `violet`, `blue`, `rose`; default teal) in the first scene to change the accent colour.
`episodes/batch_2026-12-26.py` shows ten episodes written compactly.

## Two renderers

`make_ep.sh` builds with renderer 2 (`render2.py`: widescreen, every frame drawn, captions that follow the voice, charts that draw
themselves, sound cues) and falls back to renderer 1 (`frames.py` and `build.py`: square stills with short transitions) if that
fails. Both read the same episode file. Renderer 2 does not draw plain `para` elements; a `para` with `"font": "serif"` or
DEFAULT (the author, 29 December 2026): every video gets a full hour. The first complete build is a draft; the rest of the hour goes on judging it in writing and rebuilding it (one stronger idea, tighter claims, new pictures, labels inside pictures, a second look at the sources). One run makes one video. RULE (the author, 28 December 2026): do not reuse old animations without excellent cause. Every scene gets a picture coded for what that scene says, and it changes state as the scene goes on. A kind from an earlier video may return only when the subject returns or the picture is the subject; write the reason in the change log. Before sending a video, answer in writing: does it feel monotonous, was it eye-opening, what can be improved in content and presentation. House look since 27 December 2026: put `"look": "particles"` in the first scene and give every scene a built picture, `"viz": {"kind": ...}`, chosen for what the scene says. Kinds (functions `k_...` in `viz3.py`, each with a one-line description): `moon`, `globe`, `board`, `lattice`, `bell`, `atom`, `lanes`, `crowd`, `sand`, `pages`. A new subject gets a new kind: write a function that returns every grain's place in a small 3-D world, its colour and size, and the camera's turn and tilt. Use the test's own numbers in the picture where it has them, and say in the changelog which parts are invented. A scene with no `viz` falls back to its `icon` drawn in grains. Needs gcc and opencv. Drawings: give every scene `"icon": "name"`, picked for what the scene says; names are the `ic_` functions in `render2.py`. To add one, write a function of the loop phase (0 to 1) that returns strokes on a 100 by 100 grid and equals its resting pose at phase 0. `"keep": true` stays. It adds a `curve` element for real data: `{"t": "curve", "series": [{"name", "col", "pts": [[x, y], ...]}],
RULE (the author, 29 December 2026): the hour covers the research as well as the video, and nothing is uploaded that has not been through it. Order: research first (read the source past its abstract, read the other side, check each number); drafts on the free voice as a timing track; judge in writing; go back to the research for whatever is thin; one final take in the paid voice; upload last.
RULE (the author, 29 December 2026): one topic at a time, done properly. While the tools only carry one topic properly, only one video, idea or remake is in hand; the next starts when the first is finished and logged. This may change as the tools get better; that is the author's call. Videos uploaded before the one-hour rule form a remake queue, taken from the top, one per free hour, each replacing its old copy.
"logy": true, "xticks": [...], "yticks": [...], "xlabel": "..."}`. Every change is listed in `CHANGELOG.md`.

## Motion

Every change of picture inside a scene is carried by nine in-between frames (0.3 seconds): the new part rises into place as it
fades in, a bar grows to its length, a large number counts up to its value and prediction dots fill one by one. `frames.py` draws
them; `build.py` plays them before holding the still. Pictures used so far are drawn by the pipeline itself: no stock or copied images.

## Steps

1. Write the script and screen (`<id>.json`). Join the narration into one text, one paragraph per scene.
2. Voice it in ONE take, so the voice cannot change between scenes. Used so far: Gemini text-to-speech, voice Kore, through the
   Speko gateway, with these delivery notes: "A thoughtful, warm, youthful woman narrator who deeply understands the material and
   enjoys talking it through carefully with one listener. Measured pace, curious and intelligent, never bubbly, not over the top.
   Keep the same voice and pitch from the first word to the last. Leave a clear pause after every sentence and a longer pause
   between paragraphs." Save the audio as `<id>.wav`.
3. Transcribe the take with word timings (`<id>.words.json`, a JSON object with `words: [{text, start_ms, end_ms}]`).
4. `./make_ep.sh <id> <output name>` draws the stills, cuts the take into scenes at the word timings (`split_words.py`), checks
   it, and builds the video and its captions (`build.py`).
5. Read the check report (`python3 report.py <id>`):
   - every cut piece is transcribed again by a second, local transcriber and compared with the script. Numbers written as digits
     are expected differences. A sentence that both transcribers mishear gets reworded and the take is voiced again;
   - the pitch of every scene is measured. The narrator's scenes sit between about 144 and 210 Hz; a scene near 125 Hz is a
     different voice and the take is voiced again.
6. Look at the still sheet (`/tmp/recap/out/sheet.png`) before sending anything.

## Setup on a fresh machine

- Python packages: `pillow numpy soundfile sherpa-onnx`; `ffmpeg` on the path.
- Folders: `/tmp/recap/src` (these scripts), `/tmp/recap/out/frames`, `/tmp/recap/eps` (episode files), `/tmp/fonts`, `/tmp/recap/asr`.
- Fonts in `/tmp/fonts`: `Spectral-Regular.ttf`, `Spectral-SemiBold.ttf`, `IBMPlexMono-Medium.ttf` (from the Google Fonts repository on GitHub).
- Local transcriber: unpack `sherpa-onnx-whisper-tiny.en` (the k2-fsa/sherpa-onnx releases on GitHub) under `/tmp/recap/asr/`.
- `make_ep.sh` copies the finished video to `/home/claude/`; change that line to suit.

## House rules for the episodes

- **Start with why a person would care**, in one sentence, as a question where possible.
- **Let the viewer guess before the reveal** when the result is a number or a yes/no.
- **One number** per episode where possible. Relations are spoken ("but", "so").
- **Vary the shape.** Do not use the same shape twice in a row in one day's video. Shapes in use:
  1. *Guess first*: question, guess, reveal, catch, closing question.
  2. *Cold open*: the number first, then how it was found.
  3. *The bet I lost*: a wager written down, then the result that went against it.
  4. *Claim against measurement*: two bars and the gap between them.
  5. *Three quick facts*: for a new paper, in 45 to 60 seconds: what they did, what they report, why it matters.
  6. *Myth check*: what people say, then what the record shows.
  Vary length (45 to 110 seconds), scene count (4 to 6), accent colour (ideas teal, new papers amber, the day's main episode violet)
  and the ending (a yes/no question, a dare to guess the next result, one thing to watch for).
- **Trust in one breath, and only about the research.** No separate "how far to trust this" scene. Speak at most one short
  clause about the specific result ("one run", "a preprint, not yet refereed", "the authors report"). A specific catch that
  changes how the result should be read stays, in one sentence. Nothing spoken or on screen repeats that the video is AI-made
  and unchecked: short videos get watched back to back, and the repetition grates. That note lives in writing, on the end card
  and in the video's description: "Made with AI, which can make mistakes", with the sources linked.
- **Labels stay true.** A first look is "run once by the AI drafter, unchecked". A paper's results are what its authors report.
  Say on screen how a paper was read (abstract only, or full text through an automated reader).
- **No personal names** from data. Authors are named only as a citation. The one credit is the director's, on the end card and in the description.
- **Written for a stranger**, not for the author of this repository.

Added 27 December: scene kind `mirror` (options `only`, `spares`, `mirror`, `glue`) and screen element `{"t": "step", "pt": 13, "text": ...}` for a descending run of type sizes in the left pane (rungs 15, 14, 13, 12, 11, 10, 9, 8). Keep a ladder to a title and three rungs so it stays clear of the captions.

Added 27 December: `python3 free_voice.py <episode id> 3` voices an episode with the free voice and writes the `.wav` and `.words.json` that `make_ep.sh` expects. Scene 1 may carry `"series"` to replace the thumbnail's "RESEARCH LOG" line.

Added 27 December (later): scene kinds `pillar`, `cone`, `podium`; `"zoom": [a, b]` on any scene; `"layout": "hero"` or `"right"` on a scene. House rule: every daily episode is a custom build (see CHANGELOG 53).

Added 27 December (evening): in a scene's `viz`, `"enter": "burst" | "rain" | "swirl"`; on a title, `"reveal": "words"`; themes `green` and `silver`. Use a different entrance and theme from the day before.

Added 28 December (afternoon): the channel name signs the videos. `CHANNEL` at the top of `render2.py` is drawn small at the bottom right of every frame and on the thumbnail, in place of the old "AI-narrated, not checked by a person" line, and `END` seconds of end card (the wordmark growing letter by letter and putting out leaves, a rule, "Directed by" and `DIRECTOR`, then `AI_NOTE`: "Made with AI, which can make mistakes. Sources in the description.") follow the last scene. A scene may carry `"skip": [words dropped at the start, words dropped at the end]` to reuse a voice take without a line: the scene's audio, captions and timing are cut to the words that remain. Scene kind `stacks` (options `a`, `b` discs, `grow`, `show` or `show_at`): two stacks of discs, a claimed total beside a measured one.
