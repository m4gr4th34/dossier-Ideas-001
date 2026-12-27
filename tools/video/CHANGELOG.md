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

Known rough edges: a scene with two bar groups shows their two labels on the left, away from the bars; a scene whose words were
all plain paragraphs now shows little besides its title and the captions; thumbnails are a plain frame, not yet designed.
