An Open Dossier · **Ideas-001**

# The 72-Hour Idea Sprint

*Irfan Ali-Khan — Independent Researcher*

**CHAPTER 1 · THE LIST**

## 01 Guess first, then look

41 of the 95 ideas had a first test on public data. Each card asks what its test asked: make your call, then look. Every result was computed once by an AI system, and nobody has checked it.

### Idea 55 · AI for research

A chess engine’s ledger of accepted improvements adds up to about 2,900 rating points over thirteen years. Did the engine really gain that much?

**See what happened**

**No.** **850** rating points by the engine’s own yardstick: the ledger records 3.4 times what was measured (interval 2.8 to 4.2). The first run counted some changes twice; this is the corrected run. `●●●● 4 of 4 predictions written first were met` *First look, run once by the AI drafter. Nobody has checked it.*

**The idea behind it, with sources**

Each accepted change to one chess engine carries, in its commit message, the result of the sequential tests it passed [engine commit log], and the project separately measures the development version against its last release in fixed matches of tens of thousands of games [engine regression tests]. By one preprint, seen as an excerpt, language-model loops that keep a change when it scores better overstate their gains through selection under noise [winner’s curse in loops ’26]. In a test fixed in advance and unchecked, the engine’s recorded gains summed to 3.4 times its measured progress. We conjecture that the record can calibrate a correction for AI research loops. Three further looks on 29 December 2026, each run once and unchecked, tried to explain the gap away. It does not shrink just after a release, when the yardstick's scale is least compressed (3.49 in the closer half of the intervals, 3.34 in the farther). A second yardstick played with eight threads measures less progress, not more. Where the two kinds of test used the same kind of openings the ratio is 3.15, and counting only changes tested as gains 2.43 (1.97 to 2.98). The project's own notes say the estimates of passing changes are biased [fishtest notes, read ’26]. The preprint on language-model loops, now read as an abstract, reports that scoring on items never used for selection removes the average bias [Hu & Tang ’26]: the same cure as the engine's yardstick. In a textbook version of the test, simulated, a change worth half of what the test looks for is written down at 2.23 times its worth when it passes. Seven of nine new predictions were met.

`15 of 20 · below the bar · one unchecked first look · claims I55-C, I55-N, I55-E · chapter idea-055.html`

### Idea 72 · Particle physics

When physicists measure a particle property again, do fewer than 1 new value in 10 miss the earlier average by more than two error bars?

**See what happened**

**No.** **18.1%** of 9,779 new measurements sat more than two combined errors from the earlier average, and 9.0 percent more than three. `●●●○ 3 of 4 predictions written first were met` *First look, run once by the AI drafter. Nobody has checked it.*

**The idea behind it, with sources**

In a first look run once by the AI drafter on the Particle Data Group’s own database [PDG database ’26], 18.1 percent of 9,779 new measurements sat more than two combined errors from the average of the earlier ones, and properties in tension before 2001 moved 1.6 times as often as the rest; a guess about single-method properties failed; nobody has checked it. That scientific error bars have heavy tails is known from an all-pairs study [Not Normal ’16]. We conjecture that a dated, backtested watch list of today’s values is expected to pick out those most likely to move.

`16 of 20 · below the bar on upside · one unchecked first look · claims I72-C, I72-N, I72-E · chapter idea-072.html`

### Idea 54 · AI for research

Experts scored 43 research ideas, the ideas were carried out, and experts scored them again. Did the score before predict the score after?

**See what happened**

**No.** **+0.03** correlation between the score before and the score after. No correlation in the test could be told from zero. `●●○○ 2 of 4 predictions written first were met` *First look, run once by the AI drafter. Nobody has checked it.*

**The idea behind it, with sources**

A public repository holds expert reviews of the same research ideas before and after they were carried out [idea reviews repo]. By its abstract, seen as an excerpt, the scores of ideas written by a language model fell further after execution than those of ideas written by experts [Si ’25 execution]; the earlier study had found the model’s ideas judged more novel [Si ’24 ideation]. In a test fixed in advance, run once and unchecked, no score given before execution predicted the overall score after it across the 43 ideas; feasibility came closest at +0.18. We conjecture that a rubric fitted to outcomes is expected to weight feasibility above novelty.

`15 of 20 · below the bar · one unchecked first look · claims I54-C, I54-N, I54-E · chapter idea-054.html`

### Idea 69 · Science of science

For fifteen years about 170 people a year signed a newly computed term of a hard integer sequence. Was 2026 like the others?

**See what happened**

**No.** **462** people signed in 2026, 2.75 times the recent mean, and 321 of them were new. A control found that comments and formulas rose too, so the count shows a rise, not its cause. `●●●○○ 3 of 5 predictions written first were met` *First look, run once by the AI drafter. Nobody has checked it.*

**The idea behind it, with sources**

In a first look run once by the AI drafter on the encyclopedia’s public files [sequence data repository, extension notes], signed notes recording newly computed terms numbered 5,173 in 2026 against a yearly mean of 2,651 over 2021 to 2024, and 462 people signed them against a mean of 168; 321 of the 462 had never signed one before; nobody has checked it. The encyclopedia’s own page, seen as an excerpt, forbids text-generating AI in submissions [encyclopedia’s AI rule]. We conjecture that AI coding help lies behind the rise, which the count alone does not show.

`17 of 20 · cleared the bar · one unchecked first look · claims I69-C, I69-N, I69-E · chapter idea-069.html`

### Idea 61 · Mathematics

People sign their guesses in the integer-sequence encyclopedia, and others sign the proofs and the counterexamples. Is a settled guess wrong more than one time in ten?

**See what happened**

**Yes.** **22.6%** of recorded outcomes were refutations: 96 of 424, in a quarter of the encyclopedia’s files (interval 18.6 to 26.7 percent). The sorting is crude: reading 30 lines of each kind, the drafter judged 25 clearly right. `●●●● 4 of 4 predictions written first were met` *First look, run once by the AI drafter. Nobody has checked it.*

**The idea behind it, with sources**

A benchmark of 492 open conjectures from the integer-sequence encyclopedia reports that language models settled 147 of them at 50 dollars an attempt [OEIS Open ’26]. In a first look run once by the AI drafter on a quarter of the encyclopedia’s public files [sequence data repository], 424 conjecture lines carry a recorded outcome and 96 of them, 23 percent, are refutations; nobody has checked it. We conjecture that this ledger is expected to give AI systems a dated exam in knowing which patterns will break.

`16 of 20 · below the bar on upside · one unchecked first look · claims I61-C, I61-N, I61-E · chapter idea-061.html`

### Idea 57 · Quantum computing

Error correction assumes a quantum computer’s errors are independent. In 175,200 public shot records from four machines, did errors travel together?

**See what happened**

**No.** **0.987** times the spread that independence predicts (interval 0.973 to 1.003), across 392 circuits. A failure made a failure in the next shot no more likely. `○○ 0 of 2 predictions written first were met` *First look, run once by the AI drafter. Nobody has checked it.*

**The idea behind it, with sources**

A maker of trapped-ion quantum computers publishes the data behind its product data sheets, including every shot of benchmark circuits run in several gate zones at once [maker’s spec data]. By excerpts of its own papers, simultaneous benchmarking showed correlation errors between zones to be minimal [QCCD paper ’20]. In a test fixed in advance, run once and unchecked, 175,200 zone-shots with 21,218 failures showed no excess of shots in which several zones fail together, and no tendency for failures to follow failures. We conjecture that these records are expected to support a standing outside check of hardware claims.

`15 of 20 · below the bar · one unchecked first look · claims I57-C, I57-N, I57-E · chapter idea-057.html`

### Idea 58 · Research methods

Medicine fears that accepting ‘not worse’ again and again adds up to worse. A chess engine accepted 820 simplifications on exactly that test. Did it get weaker?

**See what happened**

**No.** **+0.10** rating points per accepted simplification (interval −0.08 to +0.28): no measurable cost. `●●○ 2 of 3 predictions written first were met` *First look, run once by the AI drafter. Nobody has checked it.*

**The idea behind it, with sources**

A simulation study in medicine, seen as an excerpt, warns that serial use of non-inferiority trials may approve treatments with meaningfully less benefit [bio-creep simulation ’15]. A chess engine’s record holds 899 accepted simplifications, each tested as not worse than a small margin [engine commit log], and regression tests that measure the engine’s true progress [engine regression tests]. In a test fixed in advance, run once and unchecked, each simplification changed the engine’s strength by +0.10 rating points (interval −0.08 to +0.28): no creep. We conjecture that creep is expected to depend on what is proposed, not on the test.

`16 of 20 · below the bar on upside · one unchecked first look · claims I58-C, I58-N, I58-E · chapter idea-058.html`

### Idea 56 · Science of science

Do newcomers bring the biggest ideas? Checked on 1,019 measured ideas from 146 contributors to a chess engine.

**See what happened**

**No.** **0.49** is where a contributor’s biggest idea fell in their run, on a scale where 0.5 is pure chance (interval 0.40 to 0.58). First ideas were no bigger than later ones. `○○○ 0 of 3 predictions written first were met` *First look, run once by the AI drafter. Nobody has checked it.*

**The idea behind it, with sources**

A 2016 study, seen as excerpts, found that a scientist’s highest-impact paper falls at random within their sequence of papers, measured by citations [Sinatra ’16]. A chess engine’s commit history records each accepted idea with the result of the test it passed, its author and its date [engine commit log]. In a test fixed in advance, run once and unchecked, the first accepted ideas of 68 contributors were no larger than their later ones, and the largest idea of each of 42 contributors fell at 0.485 of the way through their sequence, against 0.5 for chance. We conjecture that the rule is expected to hold wherever impact is measured directly.

`16 of 20 · below the bar on upside · one unchecked first look · claims I56-C, I56-N, I56-E · chapter idea-056.html`

### Idea 52 · Astronomy

The Moon is a lamp of known brightness. Does the faintest star a stargazer can see fall in step with how bright the Moon is?

**See what happened**

**Yes.** **−0.68** magnitudes with a bright Moon up, falling step by step as the Moon fills (150,789 watch periods, 5,140 observers). All five predictions about the Moon were met; a later comparison with a satellite atlas met one of three. `●●●●●●○○ 6 of 8 predictions written first were met` *First look, run once by the AI drafter. Nobody has checked it.*

**The idea behind it, with sources**

Meteor observers find the faintest star they can see by counting stars in set fields, several times a watch [IMO star-count tables]. A published model gives the light the Moon adds to any patch of sky [moonlight model code]. An old software package ships 27 years of these reports [MetFns tables]. In tests fixed in advance, run once and unchecked, the reported limit fell by 0.40 magnitudes for each magnitude per square arcsecond of predicted moonlight, and the response put the darkest sites 1.25 magnitudes per square arcsecond darker than the brightest. We conjecture that the method is expected to give sky brightness histories in physical units back to 1984. A second look on 29 December 2026 replaced the borrowed straight line with its author’s full curve and reran the dark-against-bright comparison with held-out groups and within the same observers. The ordering held, at 1.15 and 1.05 magnitudes per square arcsecond, and the gap to a satellite-based atlas closed at the darkest sites and widened at the brightest. A third look found the method consistent with itself under the curve (a dim Moon and a bright Moon give the same sky within 0.10) and found that neither haze nor the passage of time explains the gap at bright places. A fourth look put a size on what is left: the map and the method would agree if those watchers stood at the darkest place within roughly 17 to 33 kilometres of the place on record, which is not shown.

`17 of 20 · cleared the bar · one unchecked first look · claims I52-C, I52-N, I52-E · chapter idea-052.html`

### Idea 62 · Mathematics

Two number sequences agree on their first twenty terms. Laplace’s rule says they part at the next term 1 time in 22. Is the rule about right?

**See what happened**

**No.** **1 in 5** is nearer the measured rate by pairs in the integer-sequence encyclopedia, and 1 in 10 by groups: sequences part far more often than the rule says. `●●○○ 2 of 4 predictions written first were met` *First look, run once by the AI drafter. Nobody has checked it.*

**The idea behind it, with sources**

A 2016 paper on look-alike sequences records pairs that agree for thousands of terms before parting, and by an automated reader’s account gives no statistics on how often or how late that happens [Pisot sequences ’16]. In a first look run once by the AI drafter on the encyclopedia’s public files [sequence data repository, all files], two entries that agree on 20 terms part at the next one about one time in five counted by pairs and one in ten counted by groups, against Laplace’s 1 in 22; nobody has checked it. We conjecture that a measured break rate is expected to serve as the prior an AI conjecturer lacks.

`16 of 20 · below the bar on upside · one unchecked first look · claims I62-C, I62-N, I62-E · chapter idea-062.html`

### Idea 73 · Particle physics

‘Not found, at 90 percent confidence.’ If the label is honest, the limit should later be broken at most 1 time in 10. On decay rates, did the label hold?

**See what happened**

**Yes.** **7.7%** of 90 percent limits on decay rates were later exceeded, in a second run that was not blind. The first, blind run met one prediction of four, partly because search tables were miscounted. `●○○○ 1 of 4 predictions written first were met` *First look, run once by the AI drafter. Nobody has checked it.*

**The idea behind it, with sources**

In a first look run once by the AI drafter on the Particle Data Group’s own database [PDG database ’26], three of four written predictions failed, partly because search tables were miscounted; in a second run that was not blind, 7.7 percent of 847 branching-fraction limits at 90 percent confidence were later exceeded by the measured value; nobody has checked it. A 2026 study grades limits at the Large Hadron Collider against their own expected bands, not against later measurements [LHC limits meta-analysis ’26]. We conjecture that a survival table by kind of claim is expected to improve an AI referee’s calibration.

`16 of 20 · below the bar on upside · one unchecked first look · claims I73-C, I73-N, I73-E · chapter idea-073.html`

### Idea 70 · Mathematics

When an encyclopedia entry is defined as the running total or the step-by-step difference of another entry, a program can compute and compare. Among 1,500 such entries, did every one match?

**See what happened**

**No.** **9** did not match; 1,359 matched and 132 matched after a shift. The drafter’s reading of the nine is unchecked, and nothing was reported to the encyclopedia. `●●● 3 of 3 predictions written first were met` *First look, run once by the AI drafter. Nobody has checked it.*

**The idea behind it, with sources**

In a first look run once by the AI drafter on the encyclopedia’s public files [sequence data repository, names and terms], 1,500 entries whose whole name is ‘Partial sums of’ or ‘First differences of’ another entry were recomputed from that entry: 1,359 matched, 132 matched after a shift, and 9 did not; nobody has checked it. The encyclopedia’s own pages, seen as excerpts, already list consistency searches run by an editor [editor’s consistency page]. We conjecture that widening the check to every entry defined over other entries is expected to give editors a short list worth a second look.

`15 of 20 · below the bar · one unchecked first look · claims I70-C, I70-N, I70-E · chapter idea-070.html`

### Idea 64 · Peer review

‘That is beyond the scope of this paper.’ Do authors answer referees that way in more than a quarter of the articles that publish their reply?

**See what happened**

**Yes.** **46%** of articles with an author reply contain one of the ‘beyond the scope’ kind (1,400 articles of one journal). Of 30 such passages read by the drafter, 14 name a concrete request left undone. `●○○ 1 of 3 predictions written first were met` *First look, run once by the AI drafter. Nobody has checked it.*

**The idea behind it, with sources**

One journal publishes its articles with the reviews and the authors’ replies as machine-readable text in a public repository [journal article repository]. In a first look run once by the AI drafter on 1,400 of those articles, 46 percent of the ones with an author reply contain a reply of the kind ‘beyond the scope’ or ‘future work’; by the drafter’s own reading of 30 such passages, 14 name a concrete piece of work that was asked for and not done, and 4 need no laboratory; nobody has checked it. A 2026 study audits the promises authors make to reviewers and, by an automated reader’s account, does not look at what they decline [author promises ’26]. We conjecture that the declined, analysis-only requests are expected to form a queue an AI can work through.

`16 of 20 · cleared the bar · one unchecked first look · claims I64-C, I64-N, I64-E · chapter idea-064.html`

### Idea 53 · Astronomy

Maps of light pollution are computed from satellite images, not measured from the ground. Do five thousand stargazers under the Moon agree with the map across its whole range?

**See what happened**

**No.** **about 1** magnitude per square arcsecond apart at the darkest and at the brightest sites, and within 0.3 across the middle. A follow-up using the darkest point near each place did not close the gap. `●○○○○ 1 of 5 predictions written first were met` *First look, run once by the AI drafter. Nobody has checked it.*

**The idea behind it, with sources**

A widely used atlas of night-sky brightness is, by its author’s account, not based on direct measurements but computed from satellite images of ground lights [Lorenz atlas]. An old software package ships 27 years of meteor observers’ star counts, with places given to a tenth of a degree [MetFns tables]. An earlier check of the first such atlas used naked-eye reports made after the Moon had set [Kyba ’13]. In a test fixed in advance, run once and unchecked, Moon-inferred sky brightness agreed with the atlas within 0.3 magnitudes per square arcsecond in the middle of the range and missed by about 1 at both ends. We conjecture that exact coordinates are expected to narrow the gap.

`15 of 20 · below the bar · one unchecked first look · claims I53-C, I53-N, I53-E · chapter idea-053.html`

### Idea 50 · Astronomy

The night sky’s own glow brightens when the Sun is active. Do meteor watchers’ star counts pick that up?

**See what happened**

**No.** **−0.02** magnitudes per 100 units of solar radio flux, with an interval from −0.05 to +0.01 that includes zero. The record did not show a change the sky is known to make. `○ The one prediction written first was not met` *First look, run once by the AI drafter. Nobody has checked it.*

**The idea behind it, with sources**

Above a mountain observatory the yearly average night-sky brightness ranged over 0.6 magnitudes per square arcsecond across one sunspot cycle, the airglow part changing 4.5-fold [Krisciunas ’97]. Meteor observers log the faintest star they can see at every watch [IMO observing page], and 27 years of those logs ship with an old software package [MetFns tables]. We conjectured that the logs would show the cycle. A test fixed in advance, run once and unchecked, did not pass.

`16 of 20 · below the bar on upside · one unchecked first look · claims I50-C, I50-N, I50-E · chapter idea-050.html`

### Idea 49 · Astronomy

Meteor watchers have written down the faintest star they could see at every watch since 1984. Does that record show one clear trend in sky brightness up to 2011?

**See what happened**

**No.** **−0.17 to +0.03** magnitudes per decade, depending on how the observers’ growing experience is handled. 185,410 reports from 5,387 observers, and no single answer. `No prediction was written before this look` *First look, run once by the AI drafter. Nobody has checked it.*

**The idea behind it, with sources**

Visual meteor observers must log the faintest star they can see, found by counting stars in set fields, throughout every watch [IMO observing page]. By a research centre’s account, a citizen-science study found the night sky brightening by about 9.6 percent a year from 2011 to 2022 while satellites saw a slight fall [GFZ press ’23]. An old software package ships 27 years of the meteor reports [MetFns tables]; a first look at them, unchecked, found trends between −0.17 and +0.03 magnitudes per decade, depending on the controls. We conjecture that the full record is expected to test the brightening at dark sites.

`17 of 20 · cleared the bar · one unchecked first look · claims I49-C, I49-N, I49-E · chapter idea-049.html`

### Idea 71 · Claim checking

Fifteen earlier dossiers hold 1,222 claims. Are more than a quarter of them still open?

**See what happened**

**Yes.** **498** of 1,222 rows are open, 40.8 percent. Of 30 open rows read by the drafter, 4 could be tested within an hour on public data, against a predicted 8. `●○ 1 of 2 predictions written first were met` *First look, run once by the AI drafter. Nobody has checked it.*

**The idea behind it, with sources**

In a first look run once by the AI drafter on the claim ledgers of the author’s 15 earlier public dossiers [the earlier dossiers’ ledgers], 498 of 1,222 rows carry an open status; of 30 open rows read by the drafter, 4 could be tested within an hour on public data, fewer than predicted; nobody has checked it. Automated testing of stated hypotheses against data already exists as a method [POPPER ’25]. We conjecture that a sweep of the testable rows is expected to turn several dozen open claims into tested ones.

`15 of 20 · below the bar · one unchecked first look · claims I71-C, I71-N, I71-E · chapter idea-071.html`

### Idea 51 · AI for research

For 48 hours this sprint proposed ideas and tested none. When it started from data it could reach, did tests follow?

**See what happened**

**Yes.** **3 in 3 hours** one first look and two analyses in hours 49 to 51, after none in the first 48. The comparison of two idea generators, which would test the idea itself, has not been run. `No prediction was written before this look` *First look, run once by the AI drafter. Nobody has checked it.*

**The idea behind it, with sources**

A published discovery system chooses its own questions over datasets it is handed, and was evaluated on 21; it does not find its own data [AutoDiscovery ’25]. One public index lists 3,648 datasets that ship inside 104 software packages, with a median of 150 rows [Rdatasets index], and it does not list the 27 years of observer records this sprint found inside another package [MetFns tables]. We conjecture that an idea generator started from an index of reachable data is expected to turn out tested ideas at a rate the sprint’s first 48 hours never reached.

`15 of 20 · below the bar · one unchecked first look · claims I51-C, I51-N, I51-E · chapter idea-051.html`

### Idea 68 · Quantum optics

A Bell measurement built from beam splitters alone succeeds half the time. Does the program that will score new schemes get that right?

**See what happened**

**Yes.** **0.5** exactly, for the textbook scheme, and none of 1,000 random schemes scored above zero. This checks the referee, not the idea. `●●● 3 of 3 predictions written first were met` *First look, run once by the AI drafter. Nobody has checked it.*

**The idea behind it, with sources**

A 2018 study of Bell measurements helped by extra photons reports that its optimiser reached a success probability of 3/4 with four single photons, still 3/4 with six after more than 10,000 runs, could not reach eight photons, and for one helper state was beaten by a hand-built scheme, 7/12 against 5/9 [Olivo ’18]. We conjecture that a language-model search over structured schemes, each scored exactly, is expected to settle the six-photon case and reach the eight-photon one.

`16 of 20 · cleared the bar · one unchecked first look · claims I68-C, I68-N, I68-E · chapter idea-068.html`

### Idea 74 · AI research agents

When a paper about AI research agents claims a gain, does its abstract usually say the comparison had the same budget?

**See what happened**

**No.** **6.1%** of 326 abstracts claiming a gain named a control at matched budget. A count of words in 610 abstracts from 2026, not a reading of the papers. `●●●● 4 of 4 predictions written first were met` *First look, run once by the AI drafter. Nobody has checked it.*

**The idea behind it, with sources**

In a first look run once by the AI drafter on arXiv’s public listing [arXiv listing ’26], 326 of 610 abstracts about AI research agents posted in 2026 claimed a gain, and 20 of those 326 (6.1 percent) named a control given the same budget; 158 of 610 (25.9 percent) mentioned cost or budget at all. All four predictions written first were met. It is a count of words in abstracts, not a reading of the papers. A preprint posted this week shows what the control looks like: beside its headline gain it reports a plain variant given equal steps [self-editing agents ’26].

`15 of 20 · below the bar · one unchecked first look · claims I74-C, I74-N, I74-E · chapter idea-074.html`

### Idea 75 · Quantum forecasting

Could a straight line drawn at the end of 2023 have predicted the size of 2026’s largest quantum error-correction experiment to within a factor of two?

**See what happened**

**Yes.** **1.91×** is how far the listed 2026 record of 97 qubits sits above the 50.9 the line predicted. Inside the factor of two written first; two of four predictions met. `●●○○ 2 of 4 predictions written first were met` *First look, run once by the AI drafter. Nobody has checked it.*

**The idea behind it, with sources**

In a first look run once by the AI drafter on a public list of error-correction experiments [QEC experiments list ’26], a straight line fitted to the record number of qubits in one experiment for 2011 to 2023 predicted 50.9 qubits for 2026; the listed record is 97, a ratio of 1.91, inside the factor of 2 written first. Two of four predictions were met: the doubling time on the line was 3.26 years, outside the predicted 1.5 to 3, and the code-distance forecast missed because the script read only the first code in each row. The list’s own paper fits such trends by platform [QEC progress review ’25]; in the excerpt seen it does not hold years out.

`14 of 20 · below the bar · one unchecked first look · claims I75-C, I75-N, I75-E · chapter idea-075.html`

### Idea 76 · AI-written proofs

An AI system published 223 research notes, most with machine-checked proofs. Do their front pages say what the proof does not show?

**See what happened**

**Yes.** **33 of 40** front pages, read, name a concrete thing the result does not establish, but mostly lower down: 25 of those 33 say it only below the top third of the page, and 5 of the 32 that mention a machine proof say what it leaves out. A first count of headings had said 39 of 223. One AI reader, the same family of model as the notes' author; front pages only. `●●●●●○○○○ 5 of 9 predictions written first were met` *First look, run once by the AI drafter. Nobody has checked it.*

**The idea behind it, with sources**

A first look on 27 December 2026 counted headings on the front page of every note in a public release [AI notes release ’26]: 179 of 223 mention a Lean proof and 39 of 223 (17.5 percent) have a section on limits; one of four predictions was met. A second look on 31 December drew 40 of the 222 notes at random and the AI drafter read, once, the headings and up to four passages around limiting words on each front page, with five predictions written first. 33 of the 40 name at least one concrete thing the result does not establish (82.5 percent; the draw allows about 67 to 93); 5 hedge only in general terms and 2 show nothing in the passages kept. Of the 33, 8 state their first specific limit in the top third of the page and 25 only later. Of the 32 drawn notes that mention Lean, 5 say what is not machine-checked or what the Lean statement leaves out. Of the 33 drawn notes without a limits heading, 26 still state a specific limit, so the heading count understated badly. Four of five predictions were met. A consultancy's review calls the release's proof labels misleading and lists ten worst cases [outside review ’26]; a press report of that review says many of the limits it lists come from the notes' own documents [press on the review ’26], which fits: the limits are there, and they are not where a reader starts.

`15 of 20 · below the bar · one unchecked first look · claims I76-C, I76-N, I76-E · chapter idea-076.html`

### Idea 77 · AI in quantum physics

Do quantum physics papers say inside what their abstracts leave out: that an AI tool helped make them?

**See what happened**

**Yes.** **58 of 120** papers drawn from December 2026 state in their text that an AI tool helped make them; a year earlier it was 8 of 120. In the abstracts of the same month, 23 of 2,276 mention a language model or an AI agent. One AI reader, a small draw (about 40 to 57 percent), and a tracker that reads every paper already exists. Four of eight predictions met. `●●●●○○○○ 4 of 8 predictions written first were met` *First look, run once by the AI drafter. Nobody has checked it.*

**The idea behind it, with sources**

In a first look run once by the AI drafter on arXiv's public counts [arXiv counts ’26], 23 of 2,276 quant-ph abstracts in December 2026 (1.01 percent) mention a language model or an AI agent, against 4 of 1,606 (0.25 percent) a year earlier; one of four predictions written first was met. In a second look on 30 December 2026 [paper text draw ’26], the drafter drew 120 papers at random from each of the two Decembers, fetched their source text and read every kept passage that names an AI tool: 58 of 120 in December 2026 (48 percent) state that such a tool helped make the paper, against 8 of 120 (7 percent) in December 2025; three of four predictions were met, one of them a guess of at least 12 that fell far short of the 58 found. Of the 58, 38 name research content, 34 name code, 8 name wording alone, and 3 have one of the first look's phrases in the abstract. A research group's tracker reads the full text of every arXiv paper for such statements [AI use tracker ’26]; its page gives no figure for quantum physics in text, so the two were not compared.

`13 of 20 · below the bar · one unchecked first look · claims I77-C, I77-N, I77-E · chapter idea-077.html`

### Idea 78 · Solo authors

Is the share of single-author quantum physics papers on arXiv higher in October 2026 than in October 2024?

**See what happened**

**Yes.** **15.83%** of 2,249 quant-ph papers in October 2026 list one author, against 10.85 percent two years earlier and 14.30 percent in 2019. One month a year; wider studies report the same turn. `●●●● 4 of 4 predictions written first were met` *First look, run once by the AI drafter. Nobody has checked it.*

**The idea behind it, with sources**

In a first look run once by the AI drafter on the author lists of every quant-ph paper first submitted in eight Octobers [arXiv author lists ’26], the single-author share fell from 14.30 percent in October 2019 to 10.22 percent in October 2023, then rose to 15.83 percent in October 2026: 356 of 2,249 papers, against 141 of 1,300 in October 2024. The mean number of authors per paper went from 4.27 to 3.87. Four of four predictions written first were met. The question is taken: a preprint whose abstract was read reports single-author papers up 70 percent within a year in mathematics and in condensed matter [solo papers by field ’26]. A second look on 29 December 2026, run once by the AI drafter and unchecked, found the rise among papers whose home category is quant-ph (10.37 to 15.76 percent), found every month from December 2025 above every month of 2024, and found the single-author papers that state a length longer than before, and found 259 different author names behind the 276 single-author home papers of October 2026; nine of its thirteen predictions were met.

`14 of 20 · below the bar · one unchecked first look · claims I78-C, I78-N, I78-E · chapter idea-078.html`

### Idea 79 · The drafter's record

Were fewer than half of the AI drafter's written-first predictions met?

**See what happened**

**No.** **56.4%** of 78 predictions written before 21 first looks were met: 44. The drafter chose the predictions and counted its own record. `●●○○ 2 of 4 predictions written first were met` *First look, run once by the AI drafter. Nobody has checked it.*

**The idea behind it, with sources**

A tally run once by the AI drafter over the 23 cards in this repository before idea 78 was added [this dossier's cards ’26] finds that 21 first looks carried 78 predictions written down first, and 44 were met: 56.4 percent. Five ideas met every prediction and three met none. Ideas the drafter scored 15 or more met 41 of 70; the two scored below met 3 of 8. The four daily-engine ideas met 8 of 16, the sprint ideas 36 of 62. Two of four predictions about this tally were met. A benchmark reports that language models predict the outcomes of real experiments 14 to 26 percent of the time, that human experts manage about 20, and that only the experts can tell their good guesses from their bad ones [Sehwag et al. ’26]. A second and a third look on 29 December 2026, each run once and unchecked: 18 of the 21 cards can be traced to verdicts printed by the scripts and all 18 agree; resampling whole ideas puts the share met between 41.9 and 69.5 percent, which includes a coin. The 29 predictions that have carried a probability since idea 78 were met 75.9 percent of the time against a mean stated 63.4 percent, and those given 60 percent or more were met less often than those given less (16 of 23 against 6 of 6), though five of those six belong to one idea; the safe reading is that the probabilities sorted nothing. Six of the eight predictions about these two looks were met. A fourth look set the stated probabilities against the running hit rate of all earlier verdicts, a rule needing no judgment: 0.201 against 0.207, a difference of 0.006.

`15 of 20 · below the bar · one unchecked first look · claims I79-C, I79-N, I79-E · chapter idea-079.html`

### Idea 80 · Paper length

Is the median stated length of a quantum physics paper on arXiv at least two pages greater in October 2026 than in October 2023?

**See what happened**

**Yes.** **18 pages** is the median in October 2026, against 14 in October 2023 and 11 in October 2019; a quarter of papers now state thirty pages or more. Lengths were already rising before 2023. About six papers in ten state a length. `●●○○ 2 of 4 predictions written first were met` *First look, run once by the AI drafter. Nobody has checked it.*

**The idea behind it, with sources**

In a first look run once by the AI drafter on the page counts typed in the comment field of every quant-ph paper of eight Octobers [arXiv page counts ’26], the median stated length rose from 11 pages in October 2019 to 14 in October 2023 and 18 in October 2026, and the length that one paper in ten exceeds rose from 27 to 46 pages. Two of four predictions written first were met: the rise since 2023 and the faster growth of the longest papers; the drafter expected flat medians before 2023 and they were not flat. A study of computer science papers, seen as an excerpt, reports more model-modified text in shorter papers than in longer ones [length and model use ’25], which points the other way. About six papers in ten state a length, and a stated length can include appendices.

`15 of 20 · below the bar · one unchecked first look · claims I80-C, I80-N, I80-E · chapter idea-080.html`

### Idea 81 · Abstract length

Did the share of quantum physics abstracts within about a tenth of arXiv's length limit at least double between October 2022 and October 2026?

**See what happened**

**Yes.** **15.02%** of abstracts in October 2026 have 1,700 characters or more, against 5.53 percent in October 2022; the limit is 1,920. Abstracts were already lengthening before 2022, and longer papers may explain part of it. `●●●○ 3 of 4 predictions written first were met` *First look, run once by the AI drafter. Nobody has checked it.*

**The idea behind it, with sources**

In a first look run once by the AI drafter on the abstracts of every quant-ph paper of eight Octobers [arXiv abstract lengths ’26], the share of abstracts of 1,700 characters or more, within about a tenth of arXiv's limit of 1,920, went from 5.53 percent in October 2022 to 15.02 percent in October 2026, most of it in the last year; the mean went from 157.1 to 179.8 words and the spread of lengths narrowed. Three of four predictions written first were met; the drafter expected a flat mean from 2019 to 2022 and it rose by 12.7 words. An experiment reports abstracts rewritten by a model shorter than human ones and more alike in length [Akpinar et al. ’26]: the second half fits, the first does not. A second look the same day, run once and unchecked, found every month from December 2025 above every month of 2024, and single-author abstracts nearer the limit than the rest (19.20 against 14.24 percent in October 2026); its four predictions were met. A third look held the paper's stated length fixed: among papers of 10 to 20 pages the share went from 5.61 to 12.01 percent, so longer papers account for about a third of the rise; its four predictions were met.

`16 of 20 · below the bar on upside · one unchecked first look · claims I81-C, I81-N, I81-E · chapter idea-081.html`

### Idea 82 · Meteor counts

When the Moon takes a magnitude off the faintest star a watcher can see, does the watcher’s meteor count fall by a factor between 2 and 4?

**See what happened**

**Yes.** **2.35×** fewer sporadic meteors for each magnitude of limit the Moon takes (921,472 meteors, 5,111 observers), where the standard correction assumes about 3. Read from the limits watchers wrote down, the factor was 1.79. Three of five predictions met. `●●●○○ 3 of 5 predictions written first were met` *First look, run once by the AI drafter. Nobody has checked it.*

**The idea behind it, with sources**

Meteor watchers scale a count to a standard sky by multiplying it by a population index raised to the magnitudes of limit lost [ZHR formula ’02], and for sporadic meteors the index is usually taken as about 3 [IMC slides ’13]. In a first look run once by the AI drafter on 27 years of visual counts [MetFns rate tables], the sporadic count fell by a factor of 2.35 per magnitude of limit taken by the Moon (2.21 to 2.43), and by 1.79 per magnitude of limit as written down (1.70 to 1.87). The written limit moved 0.97 magnitudes for each magnitude the Moon model predicted. Three of five predictions written first were met; both misses were guesses that the plain factor would be near 3. A second look the same day survived three checks written first: a placebo with the Moon below the horizon (0.95), eight independent parts of the data (2.26 to 2.46), and small against large losses (2.37 and 2.34). Published values of the index for sporadic meteors, read in one 2024 paper, run from 2.2 to 2.95, so 2.35 lies inside the range, at its lower end. A third look at the same watchers’ brightness tallies could have contradicted the Moon’s factor and did not.

`16 of 20 · below the bar on upside · one unchecked first look · claims I82-C, I82-N, I82-E · chapter idea-082.html`

### Idea 83 · Code sharing

Does the share of machine-learning abstracts that name a code host rise at every step from October 2018 to October 2026?

**See what happened**

**No.** **9.6%** name a code host in October 2026, down from 14.0 percent in 2024 after rising from 2.0 percent in 2018 (first 1,000 cs.LG papers of each October). The sample is the first few days of each October, which may sit differently against conference deadlines. One of four predictions met. `●○○○ 1 of 4 predictions written first were met` *First look, run once by the AI drafter. Nobody has checked it.*

**The idea behind it, with sources**

In a first look run once by the AI drafter on the abstracts of the first 1,000 cs.LG papers submitted from 1 October in 2018, 2020, 2022, 2024 and 2026 [arXiv cs.LG abstracts ’26], the share that names a code host was 2.0, 5.5, 10.0, 14.0 and 9.6 percent. Counting any statement that code is available, the shares were 2.8, 7.3, 12.4, 16.1 and 12.3 percent. Promises of a later release were rare, 5 of 123 statements in 2026. One of four predictions written first was met: the share is higher in 2026 than in 2018. It did not rise at every step and it did not reach 20 percent. A third look read every cs.LG abstract of October 2024 and October 2026: 13.1 percent against 8.5 percent name a code host, so the fall holds over the whole month and is not an effect of the first days. A fourth look found the same fall among papers whose home category is cs.LG (13.0 to 8.3 percent) and in abstracts with any web address at all (13.7 to 9.2 percent). A fifth look dated it: October 2024 was a high point at 14.0 percent, and since January 2025 the share has run between 8 and 12 percent, lower in 2026 than in 2025.

`15 of 20 · below the bar · one unchecked first look · claims I83-C, I83-N, I83-E · chapter idea-083.html`

### Idea 84 · Claims in titles

When a quantum-physics paper is revised and its title changes, does the later title claim less more often than it claims more?

**See what happened**

**Yes.** **39 to 30** is how a blind sort of 133 changed titles came out: 39 later titles claim less, 30 claim more (first 1,000 quant-ph papers from 1 October 2024; 133 of 565 revised papers, 23.5 percent, changed title). One reader, the AI that drafted the idea, and the lean is within chance. A word-list count had found 8 against 8. Four of seven predictions met. `●●●●○○○ 4 of 7 predictions written first were met` *First look, run once by the AI drafter. Nobody has checked it.*

**The idea behind it, with sources**

In a first look run once by the AI drafter on the first 1,000 quant-ph papers submitted from 1 October 2024 [arXiv quant-ph titles ’24], 565 had been revised and 133 of those (23.5 percent) carry a different title in their latest version. By a fixed list of strong and hedging words, 8 titles got weaker, 8 got stronger and 117 did not move. Two of four predictions were met. Because the lists could not read most changes, the drafter then sorted all 133 pairs blind, not knowing which title came first: in 39 the later title claims less, in 30 it claims more, in 30 the framing differs and in 34 the claim is the same in other words. Thirty-nine against thirty is a lean that chance could produce. One reader, the AI that drafted the idea; nothing was checked by a person.

`15 of 20 · below the bar · one unchecked first look · claims I84-C, I84-N, I84-E · chapter idea-084.html`

### Idea 85 · Kept promises

When a machine-learning abstract promises that code will be released, do fewer than half show a link two years later?

**See what happened**

**Yes.** **7 of 17** abstracts that promised code in October 2024 name a code host in their latest abstract or comment: fewer than half, but on only 17 papers. 5 still promise and 5 say nothing (all 4,832 cs.LG papers of that month). The 95 percent range on 7 of 17 is 18 to 65 percent, and the link may sit inside the paper. Two of four predictions met. `●●○○ 2 of 4 predictions written first were met` *First look, run once by the AI drafter. Nobody has checked it.*

**The idea behind it, with sources**

In a first look run once by the AI drafter on all 4,832 papers listed in cs.LG in October 2024 [arXiv cs.LG versions ’24], 17 first versions promised code and gave no link. Two years on, 7 of the 17 show a link to a code host in their latest abstract or comment, 5 still carry the promise and 5 say nothing. Two of four predictions were met. Seventeen papers is a small count, and nothing was checked by a person.

`14 of 20 · below the bar · one unchecked first look · claims I85-C, I85-N, I85-E · chapter idea-085.html`

### Idea 86 · Twin results

Do at least 5 in 1,000 quantum-physics papers say, in the abstract or comment, that someone else got there at the same time?

**See what happened**

**No.** **7 of 10,746** papers carry such wording in the abstract or comment: fewer than 1 in 1,000 (quant-ph and cs.LG, Octobers of 2016, 2020 and 2024). In quant-ph in 2024 it was 2 of 1,300. The count sank at the mark written first; the notice is expected to sit in the body of papers, which was not read. Two of four predictions met, on a handful of papers. `●●○○ 2 of 4 predictions written first were met` *First look, run once by the AI drafter. Nobody has checked it.*

**The idea behind it, with sources**

In a first look run once by the AI drafter on all 10,746 papers listed in quant-ph and cs.LG in the Octobers of 2016, 2020 and 2024 [arXiv twin notices ’16–’24], 7 carry wording that says another work arrived at the same time: fewer than 1 in 1,000. The sink mark written before the run, fewer than 10 papers, was triggered. Two of four predictions were met, both on counts too small to mean anything. Nothing was checked by a person.

`14 of 20 · below the bar · one unchecked first look · claims I86-C, I86-N, I86-E · chapter idea-086.html`

### Idea 87 · Author-labelled errors

When a paper is revised, do fewer than 5 in 100 authors say they fixed an error?

**See what happened**

**Yes.** **45 of 2,412** revised papers carry an author's note admitting an error in an earlier version: about 1 in 54. Per 100 revised papers: 2.8 in combinatorics, 2.5 in quantum physics, 0.4 in machine learning; 24 of the 45 say where the error was. A wording rule marked 52 comments and the AI drafter read each one. Others have mined such notes before; the rate and the field gap are what is offered here. Six of ten predictions met. `●●●●●●○○○○ 6 of 10 predictions written first were met` *First look, run once by the AI drafter. Nobody has checked it.*

**The idea behind it, with sources**

In three looks run once each by the AI drafter on the first 1,500 papers each of quant-ph, cs.LG and math.CO from 1 October 2024 [arXiv revision comments ’24], 2,412 had been revised. A wording rule marked 52 comment fields as admitting an error; the drafter read all 52 and judged 45 to be real admissions about the paper's own earlier version: about 1 revised paper in 54. Per 100 revised papers that is 2.8 in combinatorics, 2.5 in quantum physics and 0.4 in machine learning; 24 of the 45 say where the error was. Six of ten predictions were met. Others have already mined such notes for mathematics [Barkallah et al. ’26] and for withdrawn papers [Zhang & Abernethy ’25]. Nothing was checked by a person.

`15 of 20 · below the bar · one unchecked first look · claims I87-C, I87-N, I87-E · chapter idea-087.html`

### Idea 88 · AI in quantum physics

Does the rise in quantum physics papers that say an AI tool helped them have a date in 2026?

**See what happened**

**Yes.** **August 2026** is the first month in which a tracker that reads every quantum physics paper finds one in five declaring AI help (289 of 1,344); a month later it is one in three. The dossier's own draw of 30 papers a month said June, met all five of its predictions, and agrees with the tracker in ten of eleven months. June is the one that does not, by about a seventh of a point. Thirty a month was too coarse to carry a date; one AI reader, and the tracker's file was read by an automated reader. `●●●●● 5 of 5 predictions written first were met` *First look, run once by the AI drafter. Nobody has checked it.*

**The idea behind it, with sources**

On 31 December 2026 the AI drafter drew 30 quant-ph papers at random from each month of January to November 2026, fetched their source text and read, once, every kept passage that a wording net flagged as a possible statement of AI help [monthly text draw ’26]. Papers stating that an AI tool helped make them, of 30 a month: 3, 1, 1, 1, 1, 6, 4, 9, 6, 9, 13. All five predictions written before the fetch were met, and the draw put the first month at one in five in June. The idea was published with one rule for its next step: if a full-text tracker's series disagreed by more than the draw's range, one of the two instruments was wrong. The tracker's file was then opened [Epoch monthly file ’26]. For papers whose primary category is quant-ph it reports 36 of 976 in January, 95 of 1,256 in June (7.6 percent), 289 of 1,344 in August (21.5 percent), 627 of 1,807 in September (34.7 percent) and 667 of 1,650 in November (40.4 percent). The tracker's share lies inside the draw's 95 percent range in ten of eleven months and just outside it in June: the draw's range there is 7.71 to 38.57 percent and the tracker's share is 7.56, a miss of 0.15 of a point. By the tracker the first month at one in five is August, and the largest one-month rise, 13.2 points, is August to September. The two Decembers on either side come from an earlier look in this dossier, 8 of 120 and 58 of 120 [two Decembers ’25–’26]; the tracker's December 2025 is 40 of 1,184. The tracker's method is described on its own pages [AI use tracker ’26].

`14 of 20 · below the bar · one unchecked first look · claims I88-C, I88-N, I88-E · chapter idea-088.html`

### Idea 89 · Who turned first

Did theory fields start declaring AI help before the laboratory did?

**See what happened**

**Yes.** **36% vs 18%** of November 2026 physics papers acknowledge a language model in theory categories against bench categories (pooled, by a tracker's file). High-energy theory: 372 of 666. High-energy experiment: 11 of 94. Mathematics as a whole: 53.7 percent. The lists were sorted by name before any figure was read, and all eight predictions were met, which mostly says they were too easy. A note is what authors tell: collaborations may simply declare less. `●●●●●●●● 8 of 8 predictions written first were met` *First look, run once by the AI drafter. Nobody has checked it.*

**The idea behind it, with sources**

On 31 December 2026 the AI drafter downloaded a tracker's monthly file of preprints acknowledging language-model use [Epoch file by field ’26], having sorted physics categories by name alone into a THEORY list (work mainly reasoning on paper: hep-th, gr-qc, math-ph, quant-ph, nucl-th, hep-ph and three condensed-matter theory categories) and a BENCH list (work mainly instruments, experiments or observations: hep-ex, nucl-ex, instruments, optics, materials, four astronomy categories and others), and having written eight predictions. For November 2026, among categories with at least 100 papers examined, the THEORY list's median share is 28.6 percent and the BENCH list's 16.9 percent, a ratio of 1.69; pooled, 1,657 of 4,562 against 439 of 2,478. High-energy theory stands at 372 of 666 and high-energy experiment at 11 of 94; nuclear theory at 24 of 169 and nuclear experiment at 3 of 43. Mathematics as a whole is at 4,560 of 8,490 (53.7 percent), physics at 2,794 of 10,290 (27.2 percent), statistics at 267 of 926. All eight predictions were met. The sorting is crude: one bench category, astronomy instrumentation and methods, is at 27.9 percent, and one theory category, nuclear theory, at 14.2. The tracker's method is on its own pages [AI use tracker ’26]; its earlier report on mathematics gave 25 percent for August [maths acknowledgements ’26].

`15 of 20 · below the bar · one unchecked first look · claims I89-C, I89-N, I89-E · chapter idea-089.html`

### Idea 90 · What the AI was used for

Theory fields declare more AI help than bench fields. Is the gap widest for research use, as real help would predict?

**See what happened**

**Yes.** **4.4 to 1** is theory's lead over the bench in papers that credit a language model with research (23.0 against 5.2 percent, November 2026). For writing help the lead is 1.9 to 1. Help and habit predict different gaps, and this is the gap help predicts. Four of seven predictions met: writing is still the commonest declared use everywhere. A model sorted the acknowledgements. `●●●●○○○ 4 of 7 predictions written first were met` *First look, run once by the AI drafter. Nobody has checked it.*

**The idea behind it, with sources**

On 31 December 2026 the AI drafter ran one count on a tracker's file that sorts each acknowledgement of language-model use by purpose [Epoch file by use ’26], using the same two lists of physics categories as the dossier's earlier look [Epoch file by field ’26] and seven predictions written first. In November 2026, pooled over categories with at least 100 papers, research use is acknowledged in 1,048 of 4,562 theory papers (23.0 percent) and 130 of 2,478 bench papers (5.2 percent), a lead of 4.38; writing in 1,250 and 351 (27.4 and 14.2 percent), a lead of 1.93; literature review 332 and 56 (lead 3.22); code and computation 887 and 292 (lead 1.65). For mathematics as a whole, 3,339 of 8,490 papers acknowledge research use and 3,510 writing. In quantum physics, papers acknowledging research use went from 5 of 976 in January to 443 of 1,650 in November. Four of seven predictions were met. The tracker's method, a model sorting acknowledgements, is described on its pages [AI use tracker ’26].

`15 of 20 · below the bar · one unchecked first look · claims I90-C, I90-N, I90-E · chapter idea-090.html`

### Idea 91 · The paper flood

Did the fields where the most papers declare AI help also grow the most in 2026?

**See what happened**

**Yes.** **0.90** is the rank correlation, across 48 arXiv fields, between the share of papers declaring AI help and growth in papers from the first quarter of 2026 to September through November. Mathematics grew 2.2 times; 83 percent of its extra papers declare help. Three of five predictions met: silent papers grew too. A count of papers is not a count of results, and fields can grow and declare for separate reasons. `●●●○○ 3 of 5 predictions written first were met` *First look, run once by the AI drafter. Nobody has checked it.*

**The idea behind it, with sources**

On 31 December 2026 the AI drafter ran one count on a tracker's monthly file [Epoch file by field ’26], comparing January to March 2026 with September to November for every arXiv category in physics, mathematics and statistics with enough papers (48 of 81), with five predictions written first. The rank correlation between a category's late share of papers acknowledging language-model use and its growth in papers is 0.90. The top third of categories by share grew by a median factor of 2.31 and the bottom third by 1.23. Mathematics as a whole went from 11,514 papers to 25,535 (2.22 times) and from 317 acknowledging papers to 11,953, so 11,636 of the 14,021 extra papers acknowledge use; physics went from 22,125 to 30,795, with 6,183 of 8,670 extra papers acknowledging. Papers that acknowledge nothing rose too: 11,197 to 13,582 in mathematics and 21,490 to 23,977 in physics. A follow-up that was not blind found the relation inside each field as well: 0.59 across 19 mathematics categories and 0.73 across 26 in physics. Three of five predictions were met. The tracker's method is on its own pages [AI use tracker ’26]; its September report had put mathematics at 25 percent in August [maths acknowledgements ’26].

`16 of 20 · cleared the bar · one unchecked first look · claims I91-C, I91-N, I91-E · chapter idea-091.html`

### Idea 92 · Machine-checked maths

In a release of 386 machine-written results, are the counterexamples machine-checked more often than the proofs of conjectures?

**See what happened**

**Yes.** **78 vs 62** percent of families carry the release's own machine-check mark: those that build or disprove something against those that prove a statement. Overall 258 of 386, two in three. The guess that failed: the newest are the most marked, 11 of the 12 December families. Three of six predictions met. A mark says a proof file exists; none was run here. `●●●○○○ 3 of 6 predictions written first were met` *First look, run once by the AI drafter. Nobody has checked it.*

**The idea behind it, with sources**

On 1 January 2027 the AI drafter ran one count on the table of contents of a public release of machine-written mathematics [OpenAI maths release ’26], with six predictions written first. Of 386 result families, 258 (66.8 percent) carry the release's mark that a note on a machine-checked proof exists. Sorted by the first sentence with the mark removed: families that construct or disprove carry it 59 times in 76 (77.6 percent); families that prove or resolve a statement 131 in 212 (61.8 percent). Families whose first sentence names a conjecture carry it 125 in 200 (62.5 percent), the rest 133 in 186 (71.5 percent). By date the guess was wrong: families with only September manuscripts carry it 194 in 275 (70.5 percent), families with a December manuscript 11 in 12 (91.7 percent). All five families of the last update carry it, and their notes state in prose what the proof checker is said to prove. The release's own figure, about 42 percent, counts top-line results, not families. Lists of such claims now record how each was checked [Checked-claims list ’26].

`17 of 20 · cleared the bar · one unchecked first look · claims I92-C, I92-N, I92-E · chapter idea-092.html`

### Idea 93 · A referee for ciphers

Scored only by a key-rate solver, does a blind search find the 1984 protocol's rate without ever being paid more?

**See what happened**

**Yes.** **0.4272** is the best score in 1,501 tries, equal to the textbook rate of the 1984 protocol BB84 at 5 percent errors; nothing scored higher. The surprise: the winner is not BB84. Its second directions are 48 degrees off and it earns the same. Five of six predictions met. Smallest setting, ideal devices; the solver's answers are not certified bounds. `●●●●●○ 5 of 6 predictions written first were met` *First look, run once by the AI drafter. Nobody has checked it.*

**The idea behind it, with sources**

On 1 January 2027 the AI drafter ran two scripts once each, with predictions written first. The first checked an open solver [QICS solver ’24] against textbook rates: for BB84, the six-state protocol and a four-level two-basis protocol it agrees to six decimals, and a protocol that never checks a second basis gets zero (five of five predictions met, which says the test was easy). The second let two blind searches, random draws and a simple climb, choose three measurement angles for two parties sharing noisy entangled pairs with 5 percent errors, scored only by the solver. At the BB84 angles the solver returns 0.427206, the textbook value. Over 1,501 evaluations the highest score is 0.427206 and none is above BB84. The random search's median best over five seeds is 0.4271 and the climb's 0.4272. The best protocol has Bob's first direction aligned with Alice's to 0.0 degrees, and the second directions 9.7 and 47.7 degrees off BB84's. 47.5 percent of random protocols score zero or less. The method that makes such a referee safe, a second step that turns any answer into a valid lower bound [Winick ’18], is not in this solver and was not added. Designs scored by key rate exist already [Key-rate design patent] [Automated DIQKD design ’22].

`15 of 20 · below the bar · one unchecked first look · claims I93-C, I93-N, I93-E · chapter idea-093.html`

### Idea 94 · Checked statements

Do most machine-checked statements in the release stand on definitions written for the occasion?

**See what happened**

**Yes.** **12** home-made declarations stand in front of the median checked statement, in files that import only the shared library. 34 of 560 statements have none; one in ten has fifty or more; the largest has 1,155. Two guesses failed: the newest families and those naming a conjecture have fewer, not more. Three of six predictions met, on a second count after the first fell under its own floor. A count of text: no definition was read. `●●●○○○ 3 of 6 predictions written first were met` *First look, run once by the AI drafter. Nobody has checked it.*

**The idea behind it, with sources**

On 1 January 2027 the AI drafter counted text in the statement files of a public release of machine-written mathematics [OpenAI maths release ’26]. Each of 258 result families with a machine-checked part has a page with a table of comparator statements, and each statement is a Lean file that states a theorem with its proof left out [Checked statement files ’26]. Six predictions were written first. The first count took a statement to be a link with a line range, found 138 in 17 families and fell under its own floor of 200, so it does not count. The second count changed one definition (a statement is any linked file; where no line is given it begins at the file's first theorem line) and kept the guesses. It placed 560 statements in 497 files. The median number of home-made declarations before a statement is 12 (quartiles 5 and 22; largest 1,155). 34 statements (6.1 percent) have none; 330 (58.9 percent) have ten or more; 59 (10.5 percent) have fifty or more. 494 of 497 files import only the shared library, 70 of them with no import line at all. The median family value is 6.5 for the 11 December families against 11.5 for 194 September-only families, and 10 for families naming a conjecture against 12.5 for the rest. Where a line range is given (124 statements) the median statement is 9 lines long.

`17 of 20 · cleared the bar · one unchecked first look · claims I94-C, I94-N, I94-E · chapter idea-094.html`

### Idea 95 · Noise on purpose

Does an honest key-rate referee pay a sender for flipping her own key bits at random?

**See what happened**

**Yes.** **11.0 to 12.4** percent errors: where the 1984 protocol BB84 is expected to stop giving a key, without and with the knob. For the six-state protocol, 12.6 to 14.1. The knob is worth nothing up to about 6 percent errors and reaches a third of all bits near the end. Six of six predictions met. Not new: reported in 2005, and matched here to figures the drafter remembered, since the abstracts give none. Ideal devices, endless keys. `●●●●●● 6 of 6 predictions written first were met` *First look, run once by the AI drafter. Nobody has checked it.*

**The idea behind it, with sources**

On 1 January 2027 the AI drafter wrote the secret key rate of two textbook protocols as a closed formula with one extra knob, q, the chance that the sender flips each of her own key bits before error correction, and ran it once with six predictions written first. Two papers of 2005 reported that such added noise makes these protocols more robust against noise in the channel [Kraus ’05] [Renner ’05]; their abstracts give no figures. With the knob at zero the formula returns the textbook rate of BB84 to eight decimals and the known ends of range: 11.003 percent errors for BB84 and 12.619 for the six-state protocol. With the knob free the ends move to 12.412 and 14.112 percent. At 11 percent errors BB84's rate is 0.0002 with the knob at zero and 0.0298 with q at 0.078. The best q is zero at 1, 3 and 5 percent errors, first leaves zero at 6.3 percent on this grid, and is 0.13 at 11.5 percent, 0.22 at 12 and 0.34 at 12.3. All six predictions were met against 4.25 expected; the two ends of range with the knob match what the drafter remembered from the papers' bodies, 12.4 and 14.1 percent.

`14 of 20 · below the bar · one unchecked first look · claims I95-C, I95-N, I95-E · chapter idea-095.html`

> **OPEN-UNVERIFIED** — **Honest label:** every result in these cards was computed once by the AI system that proposed the idea, usually within the hour and usually with predictions written down before the numbers came in, and nobody has checked it. A card reports a first look, not a finding. Its headline is one number from that look; the idea’s own page gives the rest, including what failed. The scripts and their printed outputs are in the repository, in `ideas/first-looks`. That these looks were run once and are unchecked is claim `G3` in the public ledger.

*Each card is one run by one machine. Rerun one, and the next version names you.*

**One idea an hour, for 72 hours. Almost all of them untested.** For 72 hours from 17 December 2026 an AI system proposed one research idea an hour, from any discipline; that sprint ended at idea 73. By the author’s direction of 26 December 2026 a daily engine continues from idea 74, a few tested ideas a day. Each has to name a first experiment that is expected to return real data within about two weeks on what one person can afford. Every idea is a conjecture, labelled OPEN-UNVERIFIED. Ideas 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 61, 62, 64, 68, 69, 70, 71, 72, 73, 74, 75, 76, 77, 78, 79, 80, 81, 82, 83, 84, 85, 86, 87, 88, 89, 90, 91, 92, 93, 94 and 95 have had a first look, run once by the AI drafter and checked by nobody; no other idea has been tried. The scores are the AI drafter’s judgments, and the author has not reviewed the list. A script recomputes the arithmetic on this page; it checks the sums, not the inputs. **Don't trust this paper — run it.**

## 02 The other 54: proposed, not tested

These 54 ideas were written up and nothing in them has been tried. They are in the order they were proposed. Each has its own chapter page with the full argument and its sources.

> **OPEN-UNVERIFIED** — **Honest label:** every idea on this page is a proposal. Ideas 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 61, 62, 64, 68, 69, 70, 71, 72, 73, 74, 75, 76, 77, 78, 79, 80, 81, 82, 83, 84, 85, 86, 87, 88, 89, 90, 91, 92, 93, 94 and 95 have had a first look, run once by the AI drafter and checked by nobody; no other idea has been tried. For each one, feasibility, novelty and scores are separate claims in the public ledger, named on the idea’s own line: `C` for feasibility, `N` for novelty, `E` for the scores. **The first person to confirm or refute one of them gets named credit in the next version.**

### Idea 1 — An AI physicist with real photons in the loop

The agent does not stop at a design. It is told what the photons did.

`16 of 20 · below the bar on upside · untested: claims I1-C, I1-N, I1-E · chapter idea-001.html`

**The case in one paragraph, with sources**

Build an agent that invents quantum-optics experiments, runs them on a public photonic quantum processor, and revises its ideas from the measured counts. An LLM agent that proposes such experiments already exists, but its abstract reports no laboratory run [Arlt ’25]. A photonic processor with 12 photons in 24 modes is, by its maker’s account, open to cloud users now [Quandela ’26], and agents have already driven cloud hardware of another kind [Dalyac ’26]. We conjecture the pieces can be joined by one person in two weeks.

### Idea 2 — A hunt for dark compact objects in Gaia’s star tracks

The experiment has already been run. The data arrived this month.

`14 of 20 · below the bar · untested: claims I2-C, I2-N, I2-E · chapter idea-002.html`

**The case in one paragraph, with sources**

Search the newly public Gaia star-position time series for blips: brief bends in a star’s apparent path caused by an unseen massive object passing in front of it. The fourth Gaia release is the first with time-resolved positions for all sources [Gaia Collab. ’26]. The method was proposed in 2018 [Van Tilburg ’18] and a pipeline was designed for this release in 2023 [Chen ’23], so the novelty is low; the data, though, is free and already public. We conjecture that a search of one dense field can be run by one person in two weeks.

### Idea 3 — A few-hundred-dollar robot arm that builds and aligns optics experiments

The expensive part of an optics lab is the patient hands. This idea tries to buy them for the price of a phone.

`15 of 20 · below the bar · untested: claims I3-C, I3-N, I3-E · chapter idea-003.html`

**The case in one paragraph, with sources**

Rebuild a robotic optics laboratory as an open kit around a hobby robot arm. A group at MIT has shown a robot assembling and aligning a tabletop laser cavity from scattered parts [Choi ’26]. An open robot arm is reported to sell for $100 to about $500 [TechCrunch ’25], and fine alignment on motorised mirrors has been learned on a real bench to the level of a human expert [Richtmann ’24]. We conjecture that the cheap arm can do the coarse placing and leave the fine work to motors and feedback.

### Idea 4 — A lab economy for a basic-income currency

A currency rule is a claim about how people will behave. People can be asked.

`15 of 20 · below the bar · untested: claims I4-C, I4-N, I4-E · chapter idea-004.html`

**The case in one paragraph, with sources**

Run a proposed currency rule as a real-money online game with paid participants, after writing down what theory and LLM-simulated players predict. Laboratory economies have already shown theory failing: tokens that carried a small reward or penalty did worse than plain tokens, though theory said they should help [Camera ’20]. LLMs are reported to predict survey experiments well [Ashokkumar ’26], and a credit-like mechanism has been tested with an online panel [Elokda ’24]. We conjecture that a basic-income token can be put through the same kind of test by one person.

### Idea 5 — Graded by the sky: a fresh data release as a blind exam for AI hypotheses

Ask the model what the sky will say, then ask the sky.

`16 of 20 · cleared the bar · untested: claims I5-C, I5-N, I5-E · chapter idea-005.html`

**The case in one paragraph, with sources**

Use a data release the model has never seen as an exam. A model whose training ended before the release writes falsifiable statements about the new data, each with a probability, and a script tests every one against the archive. Models are reported to have little idea when their scientific predictions are reliable [Sehwag ’26], and the systems that generate and test hypotheses on data score surprise against the model’s own beliefs [Agarwal ’25]. The fourth Gaia release, public since this month, supplies billions of measurements no earlier model has seen [Gaia DR4 ’26]. We conjecture that this yields a calibration curve for AI hypotheses graded by nature.

### Idea 6 — Problems with a referee built in: agents on open bounds in quantum communication

Pick problems where being right can be checked by a machine, then let the machines try.

`16 of 20 · cleared the bar · untested: claims I6-C, I6-N, I6-E · chapter idea-006.html`

**The case in one paragraph, with sources**

Write open problems from one’s own subfield as task cards that a program can check, decide in advance what improvement would matter, and let autonomous agents attack them. A benchmark posted a week before this page reports agents going beyond the literature on 30 of 41 open physics problems, each scored by a programmatic verifier [Chen ’26]. High-dimensional quantum key distribution is a natural target: its key rates are computed as bounds from the dual of an optimisation problem, the kind of statement a certificate can prove [Kanitschar ’24]. We conjecture that a short, expert-chosen list of such problems will yield at least one verified new bound within two weeks.

### Idea 7 — The unwritten half: a failure-and-know-how corpus for one experimental subfield

The literature records what worked. The corridor remembers what did not.

`15 of 20 · below the bar · untested: claims I7-C, I7-N, I7-E · chapter idea-007.html`

**The case in one paragraph, with sources**

Collect what experimentalists know and never publish. An AI interviewer asks working physicists in one subfield what failed, what every newcomer gets wrong and what they check first, and the consented transcripts become an open corpus. A position paper argues that exactly this tacit and failure knowledge is missing from what models are trained on [Bisht ’26]. Tools to capture it inside one research group exist, without a reported measured benefit [Stark ’26], and agents already keep a memory of their own failures [Wang ’26]. We conjecture that the corpus yields a measurable improvement on questions drawn from an expert it has never heard from.

### Idea 8 — Comment and Reply: published physics disputes as an exam for AI referees

Experts have been writing the answer key for decades, one dispute at a time.

`17 of 20 · cleared the bar · untested: claims I8-C, I8-N, I8-E · chapter idea-008.html`

**The case in one paragraph, with sources**

Physics journals publish formal Comments: short refereed notes in which one group criticises a specific paper, often with a Reply from the authors. By the publisher’s own description, a Comment in one leading journal corrects or criticises a specific Letter, and the authors may answer [APS policy ’11]. Existing tests of AI referees use small sets of errata and retractions [Son ’25], or find that most real critiques only surface after rerunning a paper’s calculations [Huang ’26]. We conjecture that the Comment literature can be turned into a larger exam with a fresh, unmemorised portion every month: show a model the criticised paper alone, and score whether it raises the objection an expert went on to publish.

### Idea 9 — The unperformed-experiments ledger: old proposals that have become cheap

These are ideas that already passed peer review. They are waiting only for someone to notice the price dropped.

`16 of 20 · cleared the bar · untested: claims I9-C, I9-N, I9-E · chapter idea-009.html`

**The case in one paragraph, with sources**

Physics journals are full of papers that propose an experiment. Some were performed; many were not, and nobody keeps the list. Machine-built collections of open problems exist for mathematics [Zámečník ’26], and agents that invent new experiments exist for quantum optics [Arlt ’25]. A catalogue of experiments already proposed by physicists, already refereed, and still unperformed was not found. One such gap is stated in the literature itself: a 2018 paper notes that the first proposed time crystal, atoms bouncing on an oscillating mirror, still awaited demonstration [Giergiel ’18]. We conjecture that a ledger of these can be built from public citation data, tested against answer keys, and used to pick one experiment to run.

### Idea 10 — The logbook exam: a working observatory’s public log as a daily test of experimental judgment

Some of the best experimentalists in the world set a new problem every day and post the answer a few days later.

`16 of 20 · cleared the bar · untested: claims I10-C, I10-N, I10-E · chapter idea-010.html`

**The case in one paragraph, with sources**

The LIGO Hanford observatory keeps a logbook that anyone can read, in which staff record what broke, what they tried and what fixed it; its feed showed an entry from this evening and more than ninety-three thousand reports [LIGO aLOG ’26]. Language models have been pointed at such logbooks as search assistants [Mukund ’26], and in a simulated optics laboratory the best model passes only about half the tasks [Qian ’26]. We conjecture that the logbook can serve as an exam instead: give a model a fault report, ask what the staff will find, and check against what they wrote next.

### Idea 11 — Instrument-first ideas: an atlas of what one person can rent, borrow or build, and a test of whether it helps

Start from what can be measured this month, and let the ideas come from there.

`16 of 20 · below the bar on upside · untested: claims I11-C, I11-N, I11-E · chapter idea-011.html`

**The case in one paragraph, with sources**

Every idea in this dossier promises a first experiment within two weeks on one person’s budget, and every such promise so far is an unchecked guess. Idea generators have been tested under budgets of computing time and money [Zhou ’26], not against the physical instruments a person can actually get. Those exist and have prices: quantum processors rented by the shot [AWS pricing ’26], and open-hardware instruments whose parts cost is published because their journal requires it [Pearce ’20]. We conjecture that collecting them into one dated atlas, and putting the atlas in front of the generator, measurably raises the share of ideas whose first experiment can be booked.

### Idea 12 — The language blind spot: are machine novelty checks only reading English?

New to our knowledge has so far meant new in English.

`15 of 20 · below the bar · untested: claims I12-C, I12-N, I12-E · chapter idea-012.html`

**The case in one paragraph, with sources**

Every idea in this dossier is called new only after a search for prior work, and every one of those searches was run in English. The systems built to check novelty by machine are tested on English-language papers; one is scored on disguised copies of published papers [Liu, Zhao ’26], and the abstract of another does not say which languages its search covers [Shahid ’25]. Geoscientists have argued this year that ideas and data sit unread in Russian and Chinese papers and that machine translation could bring them back [Robakiewicz ’26]. We conjecture that the miss rate can be measured directly, by disguising papers that exist only in another language and seeing whether a novelty check finds them.

### Idea 13 — The kitchen loop: does real experimental feedback teach a model what it does not know?

Ten real experiments a week, each one a lesson the model cannot have memorised.

`17 of 20 · cleared the bar · untested: claims I13-C, I13-N, I13-E · chapter idea-013.html`

**The case in one paragraph, with sources**

Models are poor at knowing which of their experimental predictions to trust. On a benchmark of 405 real experiments their accuracy stayed near 20 percent whatever confidence they stated, while human experts’ accuracy tracked their confidence [Sehwag ’26]. Loops in which a model proposes and runs real fluid experiments have been built around a robotic water tunnel [Feng ’25], and tested in simulation for optics [Qian ’26]. We conjecture that the missing piece can be tested in a kitchen: seal the model’s predictions, run the experiment on video, show it the result, and measure whether its confidence starts to mean something.

### Idea 14 — Every laptop is a laboratory: a real-hardware exam for experimental agents, with a speaker and a microphone

Real waves, real noise, a ruler for an answer key, and no laboratory.

`16 of 20 · cleared the bar · untested: claims I14-C, I14-N, I14-E · chapter idea-014.html`

**The case in one paragraph, with sources**

The exams that test whether an AI agent can run an experiment are simulated: the newest one models an optics bench in software and uses real hardware only to validate the model [Qian ’26]. Real loops need a laboratory, or at least a person’s hands. A laptop is neither: it can play any sound and record what comes back. People already measure the speed of sound to within 3 percent with a phone and a cardboard tube [Hellesund ’19], and one hobby project has a language model probe a room through the sound card to guess what kind of room it is [sound-card harness ’26]. We conjecture that this can be made into a proper exam: physical quantities to measure, with error bars, checked against a ruler.

### Idea 15 — Listening for falling satellites: a census of re-entry sonic booms in public seismic and citizen-sensor data

The method was proved on one falling spacecraft. Nobody has yet counted the rest.

`15 of 20 · below the bar · untested: claims I15-C, I15-N, I15-E · chapter idea-015.html`

**The case in one paragraph, with sources**

In January 2026 two researchers showed that earthquake sensors can track a falling spacecraft: they reconstructed the path, speed and break-up of a 2024 re-entry over California from its sonic booms [Imperial news ’26]. That was one event, on a professional network. Large pieces of debris are reported to fall about three times a day [Space.com ’26], and a low-cost citizen instrument has recorded a returning capsule [capsule paper ’24]. We conjecture that a search of public archives for many past re-entries would return a first count of how many were heard, and by which sensors.

### Idea 16 — Scores you can lose: sealed, independently timestamped predictions in place of an AI drafter’s opinion scores

A score is an opinion. A sealed prediction is a bet the drafter can lose in public.

`15 of 20 · below the bar · untested: claims I16-C, I16-N, I16-E · chapter idea-016.html`

**The case in one paragraph, with sources**

Every idea in this dossier carries four scores out of five, and every one is an opinion that can never be shown wrong. A position paper on AI scientists asks for something stronger: a central register in which every machine-generated hypothesis is recorded before it is tested [Bisht ’26]. Templates for registering experiments with AI agents in advance now exist [Vaccaro ’26], and at least one study that registered its own predictions admits that its timestamps come from its own computer and prove nothing to an outsider [hypothesis study ’26]. We conjecture that the missing piece is small: sealed predictions about real first experiments, stamped by a third party, and scored when the experiments are run.

### Idea 17 — The pattern nobody has shaken: a self-tuning rig built from audio parts hunts a fourteen-fold quasipattern

The drive is a sound file. The detector is a webcam. The search is thirteen settings wide, which is too many for a hand and few enough for a program.

`15 of 20 · below the bar · untested: claims I17-C, I17-N, I17-E · chapter idea-017.html`

**The case in one paragraph, with sources**

Shake a dish of liquid up and down and its surface breaks into standing waves: stripes, squares, hexagons and, with the right drive, patterns with the forbidden symmetries of quasicrystals. Theorists worked out how the mix of frequencies in the drive selects the pattern [Topaz ’04], and a computer model then produced a pattern with fourteen-fold symmetry [Rucklidge ’07]. A teaching rig built around a commercial audio shaker already makes these waves [Pedersen ’23]. We conjecture that a program that tunes the drive against what a camera sees is the missing piece, because the recipe for fourteen-fold order has more settings than a person can tune by hand.

### Idea 18 — Nature keeps running the experiment: re-testing published anomalies on the data that arrived after they were published

The data stream did not stop when the paper was published. Neither did the experiment.

`17 of 20 · cleared the bar · untested: claims I18-C, I18-N, I18-E · chapter idea-018.html`

**The case in one paragraph, with sources**

Some published discoveries are patterns in a data stream that never stopped: earthquake catalogues, cosmic-ray monitors, sunspot counts. For these, nature has been running the replication ever since. A 2023 paper reported that changes in cosmic-ray rates are followed about two weeks later by changes in global earthquake activity, at more than six standard deviations after tuning that its own authors flag [Homola ’23]. Finance has tested its published anomalies on later data for a decade and found that they shrink [McLean ’16], and AI agents now rebuild published social-science analyses from the papers alone [Kohler ’26]. We conjecture that the two can be joined for the natural sciences, where no trader can erase an effect, so any shrinkage is expected to measure how much of the original was tuning.

### Idea 19 — The scorekeeper: a dated ledger of what theorists predicted before the measurement came in

Every prediction that was later measured is a completed experiment on the method that made it. Nobody has collected the results.

`17 of 20 · cleared the bar · untested: claims I19-C, I19-N, I19-E · chapter idea-019.html`

**The case in one paragraph, with sources**

In 2006 two theorists tabulated what 63 published models predicted for a property of neutrinos that had not yet been measured, and noted that about half put it within reach of the coming reactor experiments [Albright ’06]. In 2012 the measurement came in, well above that threshold [Daya Bay ’12]. Elsewhere, three lattice calculations were published before experiments confirmed them [Kronfeld ’05]. Cases like these are scattered through the literature, each known to its own subfield. We conjecture that an AI agent can gather them into one dated ledger of prediction, stated range, method and outcome, and that the ledger is expected to give something physics does not have: a calibration curve for theory.

### Idea 20 — The lost-and-found office: oddities that citizen-science volunteers flagged and nobody followed up

The discoveries are already written down, by the people who made them, in threads nobody was assigned to read.

`16 of 20 · cleared the bar · untested: claims I20-C, I20-N, I20-E · chapter idea-020.html`

**The case in one paragraph, with sources**

Some of the best-known finds in citizen science began as a volunteer’s remark on a project’s discussion board, not as an answer to the question the project asked [PNAS perspective ’19]. In one project the board became one of the two main routes by which candidate objects were identified at all [Chasing Tails ’22]. In another, volunteers tagged about 3,000 images, and the paper says that expert checking of what they flagged was beyond its scope and that some of the volunteers’ own lists had not yet appeared in any publication [Mantha ’24]. We conjecture that such unclaimed reports are common, because a science team reads its board for the thing it set out to find, and that an AI agent can now read all of the boards for everything else.

### Idea 21 — Beat the errata page: an outside agent audits a fresh data release and is scored as the official list of known issues grows

The answer key has not been written yet, and the people who will write it are not taking part.

`15 of 20 · below the bar · untested: claims I21-C, I21-N, I21-E · chapter idea-021.html`

**The case in one paragraph, with sources**

When a large survey publishes its data, it also opens a page of known issues, and that page grows for years as faults are found. The previous release of one star-mapping mission has 14 entries, five of them posted in the first month and the latest three years later [DR3 issues page]. The next release is now in the public archive, with its own list of issues promised [DR4 contents page]. A method for having language-model agents test a dataset against its documentation has just been published [doc-tests paper ’26]. We conjecture that pointing such an agent at the new release, sealing what it finds, and watching the official page is a clean test of whether machines can check data, not just text.

### Idea 22 — Finish the abandoned experiment: telescope programmes that won their time, took their data and never published

The idea passed review, the telescope did its part, and the data are public. Only the answer is missing.

`16 of 20 · cleared the bar · untested: claims I22-C, I22-N, I22-E · chapter idea-022.html`

**The case in one paragraph, with sources**

Getting time on a large telescope means writing a proposal with a hypothesis and winning a contest that most applicants lose. Yet at one major observatory, 47 percent of the programmes in a studied sample had produced no refereed paper years later, and when asked why, their leaders most often said they were still working, that the result was null or inconclusive, or that they lacked the resources [Patat ’18]. At a second observatory about 70 percent of observed projects have been published, which leaves about three in ten [Stoehr ’26], and at two space telescopes about a tenth of the data were unpublished a decade on [Spitzer statistics ’22]. The data are in public archives. We conjecture that these are the cheapest experiments in science: already chosen, already paid for and already performed.

### Idea 23 — Enter the blind test: an AI agent in the contests where engineers predict an experiment before they are shown the result

Engineers already built the exam and already sat it. The agent only has to turn up.

`15 of 20 · below the bar · untested: claims I23-C, I23-N, I23-E · chapter idea-023.html`

**The case in one paragraph, with sources**

In a blind prediction challenge, experimenters describe a test piece and its material, keep the result from the entrants, and ask modelling groups to predict what happens. In the third round of one long-running fracture challenge, 21 teams predicted how a 3D-printed steel part would deform and break [Kramer ’19]. In a carbon-storage study, nine groups forecast a laboratory experiment whose outcome was then treated as the truth [Flemisch ’23]. Benchmarks for AI agents that predict experimental outcomes have appeared in chemistry, materials science, biology and medicine [Tu ’26]. We conjecture that the engineering contests are a missing exam: the same packet, the same deadline, a measured truth and a human field to rank against. Past contests can only be a rehearsal, because their results are published and a model may remember them.

### Idea 24 — Try again: experiments that failed at the synchrotron for a reason that has since been removed

A failed experiment with a dated reason is a proposal waiting for the reason to expire.

`16 of 20 · cleared the bar · untested: claims I24-C, I24-N, I24-E · chapter idea-024.html`

**The case in one paragraph, with sources**

After every publicly funded session at the European synchrotron in Grenoble, the team must file a two-page report on what it measured, the results and the level of success. By the facility’s rules these become public after three years [ESRF reports page]. A 2026 study gathered the reports behind 5,384 proposals and used them to sort proposals by topic; in the part of it that was read, it did not analyse how the experiments went [Tan ’26]. In 2020 the facility reopened with a new storage ring that, by its own account, raised the brilliance and coherence of its beams a hundredfold [ESRF upgrade page]. We conjecture that the reports hold two things nobody has extracted: the base rates of why real experiments fail, and a list of experiments that failed for a reason the rebuild removed.

### Idea 25 — Experiments that never happened: how often AI research agents report a patent’s made-up example as a measured result

One experiment in six in these patents was never run. The question is how many of them an AI will vouch for.

`16 of 20 · below the bar on upside · untested: claims I25-C, I25-N, I25-E · chapter idea-025.html`

**The case in one paragraph, with sources**

A patent may describe an experiment that was never performed, with specific numbers for its results, provided the wording follows a convention of tense [Science policy forum ’19]. A study of more than two million patents and applications in the biological and chemical industries found that at least 17 percent of the experiments in them, about one in six, are fictional, and that 99 percent of scientific articles citing such examples cite them as if they reported real results [Freilich ’19]. Language models are now applied across the patent literature [Jiang, Goetz ’24]. We conjecture that an AI research agent asked what has been shown experimentally is expected to hand back some of these invented results as measurements. Nobody was found to have measured how often.

### Idea 26 — What made it convincing: the revisions that moved expert-graded evidence up a notch, as a school for AI experiment planners

A grade, a list of requests, a reply, a new grade. That is one worked example of how evidence gets stronger, and there are hundreds.

`16 of 20 · cleared the bar · untested: claims I26-C, I26-N, I26-E · chapter idea-026.html`

**The case in one paragraph, with sources**

One life-science journal attaches to every reviewed paper a short assessment that grades the strength of its evidence with one of six fixed words, from inadequate to exceptional, and grades the paper again after revision. By the journal’s own count, across 2,051 articles the grade rose between the first and final version in 43.8 percent of cases, and among papers that started as incomplete it rose in 76.6 percent [Adamson ’26]. The reviews and the authors’ replies are public alongside [eLife editorial ’22]. An independent study found that readers often misorder the six words, which is a warning about how sharp the grades are [Hardwicke ’24]. We conjecture that the upgraded cases can be sorted by what the authors did, and that the result is a rare thing: expert-graded evidence before and after a specific piece of added work.

### Idea 27 — Recall notices for science: when a numerical library fixes a wrong-answer bug, find the published results that were exposed

The bug is public, the fix is public and the research code is public. Only the letter to the authors is missing.

`16 of 20 · cleared the bar · untested: claims I27-C, I27-N, I27-E · chapter idea-027.html`

**The case in one paragraph, with sources**

When a car part is found faulty, owners get a recall notice. When a numerical library fixes a bug that returned wrong answers, nobody tells the scientists who used it. One study of numerical libraries catalogued 269 such bugs [numerical bug study ’17]. An analysis of a scientific software ecosystem found 1,132 downstream modules affected by known upstream bugs, of which only 49 had been reported [cross-project bug study ’20]. And in one well-known case, a script whose output depended on the operating system was said by a news headline to have put more than a hundred studies in doubt; a careful look at ten of them found that six were not affected and four might be, depending on details their papers did not state [Fu, Schneider ’20]. We conjecture that an agent can do this tracing routinely, and carry it one step further than anyone was found to have done: to the published result.

### Idea 28 — Snow, timed: a ten-dollar lidar chip as a probe of snow density and grain size

The laboratory proved the physics. The phone industry built the detector. Nobody has introduced them.

`16 of 20 · cleared the bar · untested: claims I28-C, I28-N, I28-E · chapter idea-028.html`

**The case in one paragraph, with sources**

Light that enters snow scatters from grain to grain and leaks back out over a few billionths of a second. A 2024 study showed that the shape of that delayed glow carries the snow’s density and grain size, and recovered both from measurements with a laboratory photon-counting lidar, at the price of 40 minutes to several hours per sample [Henley ’24]. Its authors point to a portable field instrument as the next step and note that components like those in a recent phone could make it feasible [Henley ’24]. Meanwhile computer-vision researchers have been reading raw photon-timing histograms out of a proximity sensor that retails for ten dollars [Mu ’24], and others have used a chip of the same family to tell plastics apart by the light scattered beneath their surface [plastics study ’23]. Nobody was found to have pointed one at snow.

### Idea 29 — Entanglement on a stargazer’s budget: can a hobby astronomy camera catch photon pairs arriving together?

The paradox has been photographed with a lab camera. Nobody was found to have tried the one from the telescope shop.

`15 of 20 · below the bar · untested: claims I29-C, I29-N, I29-E · chapter idea-029.html`

**The case in one paragraph, with sources**

Shine a laser through the right crystal and now and then one photon splits into two that are born together and fly apart in step. Seeing that pairing has always taken detectors that register single photons. A recent experiment did it differently: it let a couple of hundred photons fall on every pixel of a conventional scientific camera, took 1,500 frames, and pulled the pairing out of the statistics of the noise [McFadden ’25]. Its authors argue the approach works with standard imaging hardware [McFadden ’25]. Meanwhile a monochrome astronomy camera with less than one electron of read noise is reported to sell for a few hundred dollars [camera review], and the usual recipe for the pairs needs only a 405 nanometre laser and a thin crystal [Cameron ’24]. The question is whether the hobby camera is good enough.

### Idea 30 — The lithium flash: can a 3D-printed spectrograph watch falling rockets stain the sky?

The sky has a lithium line. Rockets are adding to it. One laser is watching.

`15 of 20 · below the bar · untested: claims I30-C, I30-N, I30-E · chapter idea-030.html`

**The case in one paragraph, with sources**

Ninety kilometres up there is a thin layer of lithium atoms. When the Sun has set on the ground but still lights that layer, the atoms glow red at 670.8 nanometres; the layer was first seen that way, with twilight photometers, in 1958 [Leeds project page]. Lithium is scarce in meteors and common in spacecraft. In February 2025 a laser instrument in Germany caught a lithium cloud about ten times the usual density, traced to a rocket stage that was falling back at the time [Gerding ’26]. One such stage is reported to carry about 30 kilograms of lithium, against about 80 grams a day arriving naturally [Physics World ’26]. The optics for a 3D-printed spectrograph that resolves 0.03 nanometres are sold as a kit for about 400 euros [Shelyak kit page]. The question is whether that spectrograph and a hobby camera can see the lithium glow at dusk.

### Idea 31 — Proof on trial: can AI provers machine-check the security of large-alphabet quantum key distribution?

Three proofs checked by machine in ten weeks. Each one coughed up an assumption nobody had written down.

`16 of 20 · cleared the bar · untested: claims I31-C, I31-N, I31-E · chapter idea-031.html`

**The case in one paragraph, with sources**

A security proof for quantum cryptography is a long chain of theorems, checked by tired humans. In October 2026 a team had AI agents translate the proof for the textbook protocol into the Lean proof assistant, where a small trusted program checks every step; the exercise exposed hidden assumptions in the cited literature, and the same pipeline then found a tighter bound that improves the key rate [Ben-Shahar ’26]. A second team did the same protocol in another proof assistant and found a missing branch in the published argument [Deng ’26]. Large-alphabet protocols based on photon timing have a rigorous paper proof for general attacks with finite data [Niu ’16], and no machine-checked one was found. The question is whether the same method, pointed at that proof by one person, gets anywhere.

### Idea 32 — The butterfly test: fork an AI agent mid-task, nudge one copy, and see if its jumpiness predicts its half-life

A lake cannot be copied. An agent can. Kick one copy and watch.

`15 of 20 · below the bar · untested: claims I32-C, I32-N, I32-E · chapter idea-032.html`

**The case in one paragraph, with sources**

How long a task an AI agent can finish is now a headline measure of progress, and the fall-off of success with task length has been modelled as a constant chance of failing per minute, a half-life [Ord ’25]. Separately, a 2026 study has shown that a small language model’s reasoning is sensitive to tiny perturbations, with nearby runs jumping apart, but without tying that to whether the task succeeds [Jaca ’26]. A November 2026 analysis of agent failure rates uses repeated runs and checkpoints and no perturbations at all [Zhao ’26]. The two lines of work have not been joined on the searches made here. The question is whether one cheap number, how often a harmless nudge flips the outcome, predicts the expensive one.

### Idea 33 — The optics netlist: turn the literature’s setup figures into machine-readable beam paths

Every optics paper draws its experiment. No machine can read the drawing.

`17 of 20 · cleared the bar · untested: claims I33-C, I33-N, I33-E · chapter idea-033.html`

**The case in one paragraph, with sources**

The best-known AI system that designs optical setups learned its trade from synthetic variants of four reference layouts, not from the literature [Uddin ’25, methods]. Electronics already has benchmarks that score models on turning schematic images into netlists [OmniSch ’26]. We conjecture that the same can be done for optics: a model reading a published setup figure and its caption is expected to return a graph of components and beam paths, and a hand-checked set of a few hundred such graphs is expected to show where today’s models fail. No such corpus for free-space optics was found on three searches.

### Idea 34 — The eye as a detector: one observer’s few-photon accuracy curve, measured at home

Can you see a single photon? Decades on, the answer is still disputed. Be the detector.

`13 of 20 · below the bar · untested: claims I34-C, I34-N, I34-E · chapter idea-034.html`

**The case in one paragraph, with sources**

A 2016 experiment reported that people detect a single photon at the cornea more often than chance [Tinsley ’16], and a later correspondence is titled as finding still no evidence for it [Holmes ’18]. A 2023 feasibility study showed, in simulation only, that weak ordinary light pulses and at least 5,000 forced-choice trials are expected to recover how accurate one observer is at each small photon number [van der Reep ’23]. We conjecture that a single trained observer can run that experiment at home in two weeks and publish the first such curve. On two searches no human data from this method was found.

### Idea 35 — The nasty bench: turn up real hardware faults until the AI experimenter breaks

AI aces the simulated lab and flunks the real one. Build the bench that shows which fault does it.

`16 of 20 · below the bar on upside · untested: claims I35-C, I35-N, I35-E · chapter idea-035.html`

**The case in one paragraph, with sources**

An open network of automated laboratories ran 4,303 real experiments proposed by nine language models and reports that optimisation success fell from 87 percent in simulation to 7 percent on hardware [AISLE ’26]. A teaching rig built from a microcontroller, LEDs and a light sensor closes the same kind of loop for under a hundred dollars [Baird ’23]. We conjecture that this rig, with real saturation, noise and drift dialled up step by step, is expected to locate the fault that breaks the models and to test whether telling them to characterise the instrument first repairs it. A nearby real-hardware comparison of agents and classical optimisers exists [colour testbed ’26]; this causal sweep was not found.

### Idea 36 — The unlabelled sentence: do honest labels on some claims make readers over-trust the rest?

Label the shaky claims, and readers may quietly promote everything else to fact.

`15 of 20 · below the bar · untested: claims I36-C, I36-N, I36-E · chapter idea-036.html`

**The case in one paragraph, with sources**

Warnings attached to some false headlines make the headlines without warnings look more accurate, the implied truth effect [Pennycook ’20]. A document-level provenance indicator on short academic-style summaries widened the gap readers saw between grounded and fabricated text, but claim-level labels were not put before readers and spillover onto unlabelled sentences was not studied [Zhang ’26, provenance]. We conjecture that inside one AI-drafted research page, labelling only the unverified claims is expected to inflate belief in the rest. Citations alone are already known to raise trust even when they are random [Ding ’25, trust].

### Idea 37 — The tide test: does a fault grow sensitive to the tides before it breaks? Check every fault with public data

One fault fell into step with the tides before it broke. Check every other fault we have the data for.

`14 of 20 · below the bar · untested: claims I37-C, I37-N, I37-E · chapter idea-037.html`

**The case in one paragraph, with sources**

Seismicity along the Ridgecrest fault showed enhanced sensitivity to tidal stress from about 1.5 years before the 2019 magnitude 7.1 earthquake, in a purpose-built catalogue of 191,569 events that is public; the paper tested no other sequence and offers its workflow for other fault systems [Beaucé ’23]. A template-matching catalogue of more than 1.81 million southern California earthquakes from 2008 to 2017 is also public [QTM catalogue page]. We conjecture that the same pre-registered test with placebo regions, run before each large earthquake those catalogues cover, is expected to show whether the signal generalises. Tidal effects elsewhere are mixed: absent in one declustered catalogue of induced earthquakes [Glasgow ’25].

### Idea 38 — The next STEVE: search the citizen aurora archive for sky phenomena nobody has named

The last new auroral forms were already sitting in amateurs’ photos. The next one probably is too.

`16 of 20 · cleared the bar · untested: claims I38-C, I38-N, I38-E · chapter idea-038.html`

**The case in one paragraph, with sources**

Citizen photographers brought STEVE, the auroral dunes and several new halos to scientists’ attention, and a volunteer following a live classification stream led to a dawnside counterpart of STEVE [Grandin ’25, review]. A public, moderated archive with an open interface holds more than 10,000 open-access observations, and a 2026 study of the May 2024 superstorm describes no automated search of the photographs [Grandin ’26, storm]. We conjecture that an unsupervised search of that archive for outlying skies is expected to produce candidates worth an expert’s look, and that hiding the names and rewinding the dates is expected to measure whether it would have caught the dunes, first photographed in October 2018 [Palmroth ’20].

### Idea 39 — The reject bin: how many real extremes did quality control throw away?

Errors are lonely. Real storms have neighbours. Some of the weather record’s rejects were real.

`15 of 20 · below the bar · untested: claims I39-C, I39-N, I39-E · chapter idea-039.html`

**The case in one paragraph, with sources**

Quality checks have rejected real events before: unusually warm sea temperatures during the 1982/83 El Niño, and a 488 mm rainfall total that coincided with a hurricane and was corroborated by nearby stations [Durre ’08]. The daily weather archive flags 0.24 percent of its observations, about 3.6 million values [Durre ’10]. We conjecture that checking each flagged extreme against neighbours, storm records and radar, with an AI system reading the reports for the ambiguous ones, is expected to yield a list of rejected values that were real. The keepers’ own estimate, from manual samples, is that few are [Durre ’08].

### Idea 40 — The blind analyst: hide the answer from the machine

Tell an AI analyst the expected answer and it drifts there. Physics has a cure for that: don’t let it see.

`16 of 20 · below the bar on upside · untested: claims I40-C, I40-N, I40-E · chapter idea-040.html`

**The case in one paragraph, with sources**

AI analysts move toward the answer they are asked for. In one study fourteen models’ estimates shifted when the prompt signalled a desired result, and no fix was tested [Allen ’26]. Physics blinds its human analysts for the same reason, by hiding the result behind a secret offset until the analysis is settled [MacCoun ’17]. We conjecture that a hidden transform is expected to remove the bend in AI analysts. The nearest published blinding for AI hides names and leaves the numbers untouched [Cuccarese ’26].

### Idea 41 — The hum overhead: satellite radio leakage in open solar-radio archives

Satellites hum. A network built to watch the Sun has been recording that hum for years, in the open. Nobody has stacked it.

`16 of 20 · cleared the bar · untested: claims I41-C, I41-N, I41-E · chapter idea-041.html`

**The case in one paragraph, with sources**

Big radio telescopes have measured unintended radio leakage from internet satellites, as bright as 15 to 1,300 Jy between 56 and 66 MHz for the newer generation [Bassa ’24], with 1,806 different satellites caught in one survey [Grigg ’25]. A network of more than 150 cheap solar spectrometers records from 45 MHz upward every quarter second [Singh ’19]. We conjecture that stacking its public files on predicted satellite passes is expected to reveal the leak, and that files from before the launches are expected to show none.

### Idea 42 — The launch dent: do weekly rockets knock out shortwave radio?

Every launch eats a hole in the ionosphere. Nobody has checked what that does to radio since 1979.

`15 of 20 · below the bar · untested: claims I42-C, I42-N, I42-E · chapter idea-042.html`

**The case in one paragraph, with sources**

Rocket exhaust can eat a hole about 900 km wide in the ionosphere, with 10 to 70 percent of the electrons gone [Chou ’18]. The only test of what that does to shortwave radio followed 86 paths after one launch in 1979 and found a negligible effect [Sarrazin ’82]. Amateur beacons now log more than 3 million receptions a day in a public database [WSPR poster ’24]. We conjecture that stacking them on every launch is expected to settle the question either way.

### Idea 43 — Noise wanted: mine every instrument’s nuisance list for another field’s signal

Every observatory keeps a list of what ruins its data. Each entry is a detection of something. Read the lists.

`16 of 20 · cleared the bar · untested: claims I43-C, I43-N, I43-E · chapter idea-043.html`

**The case in one paragraph, with sources**

The reflections that spoiled precise GPS positions turned out to measure soil moisture and snow depth [Larson profile]. One observatory has sorted more than 600,000 of its glitches into named classes, in the open [Glanzer ’23]. Machine idea generators with a historical backtest draw their questions from published papers, and one that was checked uses no instrument documentation or artefact catalogues [Mao ’26, sources]. We conjecture that an AI system reading nuisance lists is expected to find signals that another field would want.

### Idea 44 — The radar knows: weather-radar clutter as a public record of when wind farms stop

A wind farm shows on weather radar while its blades turn and fades when they stop. The archive goes back years. Nobody reads it that way.

`16 of 20 · cleared the bar · untested: claims I44-C, I44-N, I44-E · chapter idea-044.html`

**The case in one paragraph, with sources**

Weather-radar filters remove returns with little or no motion, and rotating turbine blades get processed as weather [radar operations page]. A 2026 study with operator data found clutter power near −50 dB when a turbine turned at under 1 rpm and mostly −25 to 0 dB above about 5 rpm; it did not use the clutter to monitor turbines [Frech ’26]. We conjecture that the public radar archive, read backwards, is expected to show when each wind farm in view was turning and when it stopped.

### Idea 45 — The bugs in the blanks: night insects in the frames wildlife cameras throw away

Wildlife cameras flash the night air millions of times a year. The insects in those frames get thrown away with the blanks.

`16 of 20 · cleared the bar · untested: claims I45-C, I45-N, I45-E · chapter idea-045.html`

**The case in one paragraph, with sources**

A camera-trapping manual says insects may not trigger the heat sensor, so they ride along in frames set off by something else [camera-trap manual ’12]. One public survey logged about 1.2 million image sets from 225 cameras, roughly 73 percent of them empty [Swanson ’15]. Long-term data on insect abundance are scarce [insect monitoring review ’21]. We conjecture that counting the bright smears in night frames is expected to give an activity index for night-flying insects where no survey exists.

### Idea 46 — Dim stars: a thousand meteor cameras as a night-time haze network

A thousand meteor cameras measure how dim the stars are, every night. They file the answer under calibration.

`16 of 20 · cleared the bar · untested: claims I46-C, I46-N, I46-E · chapter idea-046.html`

**The case in one paragraph, with sources**

Star photometers for night-time haze number about five worldwide, and a 2025 study showed that all-sky cameras can do the job from starlight to a precision of 0.03 to 0.04 in optical depth [Román ’25]. A volunteer meteor network had 1,365 cameras operational in 2025 [GMN report ’25], and its own flux paper says the star calibration offset can swing by a magnitude in a night as the sky changes [GMN flux ’22]. We conjecture that this by-product is expected to serve as a night-time haze record.

### Idea 47 — Taken for granted: the constants in an instrument’s code as a list of hidden sensors

Every instrument’s code is full of numbers somebody typed in because they could not be measured. Each one is a sensor nobody named.

`16 of 20 · cleared the bar · untested: claims I47-C, I47-N, I47-E · chapter idea-047.html`

**The case in one paragraph, with sources**

Three public pipelines read this hour each hard-code a quantity that varies: a positioning library fixes sea-level temperature at 15 degrees [RTKLIB code], a radar toolkit bends its beam through a standard atmosphere [Py-ART code], and a meteor-camera pipeline gives the haze a fixed value [RMS code]. The atmospheric delay in satellite positioning became a water-vapour measurement in 1992 [Bevis ’92]. We conjecture that an AI system reading code for such stand-ins is expected to find hidden sensors that nobody has named.

### Idea 48 — Every photo is a light reading: exposure settings of citizen plant photos as a map of where species grow

Every phone photo of a wild plant records how bright it was where the plant grew. Nobody reads that number.

`16 of 20 · cleared the bar · untested: claims I48-C, I48-N, I48-E · chapter idea-048.html`

**The case in one paragraph, with sources**

Botanists score how much light a plant needs on a nine-step scale, and a harmonised table gives that score for 8,168 European species [Tichý ’23]. Elsewhere such values are thin: one North American index covers 347 understory species, seen as an excerpt [shade index, N. America]. On a large nature-photo site the exposure data are stripped from downloads but shown on each photo’s page [photo-site forum ’22]. We conjecture that those settings are expected to work as a light meter for where each species grows.

### Idea 59 — The house that does physics: a home already wired with sensors and switches as a self-driving lab for an AI experimenter

An AI can propose a thousand experiments and run none. A smart home is a lab it could run today: real switches, real sensors, a few dozen experiments a day.

`16 of 20 · cleared the bar · untested: claims I59-C, I59-N, I59-E · chapter idea-059.html`

**The case in one paragraph, with sources**

A leading test for smart-home AI agents runs entirely in a simulator and reports no real-world trial [SimuHome ’26]. A small real instrument for practising laboratory automation exists, with one lamp and one light sensor [Claude-Light ’25]. We conjecture that an AI agent given a short list of safe switches in a home with an open automation hub is expected to run real experiments on the house itself, such as how fast a room clears humidity with its fan on and off, and to predict the results better as the days go by.

### Idea 60 — Fading or nose-blind? Telling a perfume’s evaporation from the wearer’s adaptation with a hobby gas sensor

Your perfume ‘faded’ after half an hour. Did it evaporate, or did your nose stop reporting it? A hobby gas sensor is the one witness that does not adapt.

`15 of 20 · below the bar · untested: claims I60-C, I60-N, I60-E · chapter idea-060.html`

**The case in one paragraph, with sources**

A review of fragrance perception reports that makers often hear a product’s scent fades quickly, and attributes this to olfactory adaptation: continued exposure lowers an odour’s perceived intensity [Dalton ’00]. By a perfume seller’s summary of the research, seen as an excerpt, more than half of the adaptation can occur within two minutes [perfume seller’s blog]. We conjecture that a hobby gas sensor above a scented strip, logged beside the wearer’s ratings and a rested nose, is expected to show how much of the fading is the perfume and how much is the wearer.

### Idea 63 — Does every plastic remember? A bench test of the contact-history rule of static electricity

Silicone remembers how often it has been touched, and charges negative for it. One material was tested. A press, a metal can and a charge amplifier could say whether rubber, latex and polyurethane remember too.

`15 of 20 · below the bar · untested: claims I63-C, I63-N, I63-E · chapter idea-063.html`

**The case in one paragraph, with sources**

A 2025 paper reports that identical silicone samples order themselves into a triboelectric series, the more-contacted sample charging negative; only that material was tested, and the authors leave open whether the effect is widespread across polymers [Sobarzo ’25, full article]. A referee, in the published review file seen as an excerpt, made the same point [referee report ’25]. We conjecture that a tapping rig on a home bench is expected to show within two weeks whether other soft polymers carry the same memory.

### Idea 65 — Can your brain feel north? A home replication of the human magnetic-sense brainwave result

A 2019 lab reported that human brainwaves drop when the Earth-strength field around the head is swung counter-clockwise, and not when it is swung clockwise. The mirror-image swing is a free control. Two coil pairs and a hobby brainwave recorder can look for it.

`13 of 20 · below the bar · untested: claims I65-C, I65-N, I65-E · chapter idea-065.html`

**The case in one paragraph, with sources**

A 2019 paper reports that rotating an Earth-strength magnetic field around seated people made their alpha brainwaves drop by up to about 50 percent within a second; counter-clockwise rotations did it, clockwise ones did not, and sham runs showed no major change [Wang ’19, magnetic sense]. We conjecture that a pair of coil sets around a chair and a hobby brainwave recorder are expected to be enough to look for that asymmetry at home in one person.

### Idea 66 — Evolve the protocol: a program search for quantum key distribution schemes, refereed by a solver that can only underestimate

Let a language model evolve quantum key distribution protocols as programs, scored by a solver whose every answer is a guaranteed lower bound. The scorer can be pessimistic; it cannot be fooled upward.

`16 of 20 · cleared the bar · untested: claims I66-C, I66-N, I66-E · chapter idea-066.html`

**The case in one paragraph, with sources**

A 2018 method computes key rates for quantum key distribution protocols in two steps, built so that every output is a valid lower bound even when its first step does not reach the optimum; in three examples it gave higher key rates than earlier analyses [Winick ’18]. We conjecture that a language-model program search over protocols, refereed by such a solver, is expected to find protocols that beat standard ones under the same assumptions.

### Idea 67 — The floor is rising: a public gigawatt meter for data centres, read from the lowest hours of electricity demand

A data centre runs all night. So the quietest hour of the year in a grid region is where its power shows up undiluted. Read the rise of that floor, region by region, from public hourly data.

`16 of 20 · cleared the bar · untested: claims I67-C, I67-N, I67-E · chapter idea-067.html`

**The case in one paragraph, with sources**

A national energy agency reports that commercial electricity sales in Virginia rose by nearly 30.0 million megawatt-hours between 2019 and 2025, driven largely by data centres, and that the zone’s summer peak in 2025 was 23 percent above 2019; by an automated reader’s account the article reports no minimum loads and does not estimate data-centre load from the hourly shape [energy agency, Virginia ’26]. We conjecture that the rise of the floor of hourly demand is expected to work as a public meter for always-on load, region by region.

*Every entry above is a bet. The first experiment is how each one gets settled.*

## 03 Why a sprint

The earlier dossiers in this series were desk research: surveys, error budgets and attempted blueprints, all assembled from what is public. They kept arriving at the same wall. Without measurements coming back, each further round was argument about argument. The author’s verdict was that research without a steady stream of experimental feedback is close to philosophy.

So this sprint has one rule. An idea counts only if it names a first experiment that is expected to return real data within about two weeks, on what one person can afford. The data can come from a machine rented by the second, from a public archive, or from a bench at home. It cannot come from more reading.

The second rule is speed. One idea is proposed each hour and published as it is made, the weak ones included. Ideas 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 61, 62, 64, 68, 69, 70, 71, 72, 73, 74, 75, 76, 77, 78, 79, 80, 81, 82, 83, 84, 85, 86, 87, 88, 89, 90, 91, 92, 93, 94 and 95 have had a first look, run once by the AI drafter and checked by nobody; no other idea has been tried. Most of it will not survive contact with a first experiment. The point of the list is to find the few ideas that deserve one.

*An idea without a first measurement does not make the list.*

## 04 How an idea is built and scored

Each hour the AI system searches the web, settles on one idea, checks whether someone has already done it, and writes it up in a fixed shape: the idea, why it may be timely, the first experiment, what would make it matter, and what would kill it. When the check finds the ground already taken, the idea is dropped or narrowed, and the chapter says so.

Each idea then gets four scores from 1 to 5. **Upside** is how large the result would be if it worked. **Novelty** is how unoccupied the ground looked after the check. **Data speed** is how soon real measurements are expected. **Solo fit** is how feasible it is for one physicist with an AI system, a laptop and a small budget. The four are added to a total out of 20, and the console at the foot of this page recomputes every total.

> **OPEN-UNVERIFIED** — **Honest label:** every score on this page is a judgment made by the AI system that drafted it, in minutes, from a web search. None is a measurement and the author has not signed any of them. This is claim `G2` in the public ledger. The console checks only that each total is the sum of its four parts.

*The scores are opinions. The labels are promises.*

## 05 How far to trust this

Not far yet. Every idea was researched and written by an AI system inside one hour. Its sources were fetched by an automated reader, most of them once and many only as an abstract page; a few were seen only as search-engine excerpts, and the audit trail says which. No person has opened any of them.

No hostile referee has read any idea. The plan is one such pass a day on the highest-scoring ideas, with every finding published. The novelty checks are short web searches, so an idea called new here is new only to our knowledge. The author has not reviewed the list.

*Read this as a notebook kept in public, not as a set of results.*

## 06 Every idea, ranked, and the checks

The cards below show all 95 ideas ranked by the AI drafter’s total score. Under them, the console recomputes each total from its four parts.

## Avenues

| Avenue | Thesis | Status | Forecast | Sources |
|---|---|---|---|---|
| Idea 8 · Comment and Reply | Experts have been writing the answer key for decades, one dispute at a time. Untested conjecture, scored 17 of 20. | OPEN-UNVERIFIED | — | apscomments, son2025, huang2026 |
| Idea 13 · The kitchen loop | Ten real experiments a week, each one a lesson the model cannot have memorised. Untested conjecture, scored 17 of 20. | OPEN-UNVERIFIED | — | sehwag2026, feng2025, qian2026 |
| Idea 18 · Nature keeps running the experiment | The data stream did not stop when the paper was published. Neither did the experiment. Untested conjecture, scored 17 of 20. | OPEN-UNVERIFIED | — | homola2023, mclean2016, kohler2026 |
| Idea 19 · The scorekeeper | Every prediction that was later measured is a completed experiment on the method that made it. Nobody has collected the results. Untested conjecture, scored 17 of 20. | OPEN-UNVERIFIED | — | albright2006, dayabay2012, kronfeld2005 |
| Idea 33 · The optics netlist | Every optics paper draws its experiment. No machine can read the drawing. Untested conjecture, scored 17 of 20. | OPEN-UNVERIFIED | — | uddin2025methods, omnisch2026 |
| Idea 49 · How faint can you see | Meteor watchers have written down the faintest star they could see, at every watch, since 1984. Nobody has read it as a record of the sky. Conjecture with one unchecked first look, scored 17 of 20. | OPEN-UNVERIFIED | — | imoobs, kybapress, metfnsdata |
| Idea 52 · The Moon as a standard lamp | The Moon is a lamp of known brightness. Watch how a stargazer’s limit falls under it and you can read the brightness of their sky. Five predictions written first, five met. Conjecture with one unchecked first look, scored 17 of 20. | OPEN-UNVERIFIED | — | imolmtables, specsimks, metfnsdata |
| Idea 69 · Count the newcomers | New terms of hard integer sequences must be computed and pass an editor. For fifteen years about 170 people a year signed such a note. In 2026, 462 did, and 321 of them were new. Conjecture with one unchecked first look, scored 17 of 20. | OPEN-UNVERIFIED | — | oeisdataext, oeisaipolicy |
| Idea 92 · Which machine-made proofs got a machine check? Counterexamples more than conjectures, and the newest most of all | Two in three of 386 machine-made results carry a machine-check mark: 78 percent of the counterexamples, 62 percent of the conjecture proofs, and 11 of the 12 newest. Conjecture with one unchecked first look, scored 17 of 20. | OPEN-UNVERIFIED | — | oaimath2026, cairnlist2026 |
| Idea 94 · A machine-checked proof rests on definitions written for the occasion: a dozen of them, in the median | Twelve home-made declarations stand in front of the median checked statement; only 34 of 560 statements stand on the shared library alone. Conjecture with one unchecked first look, scored 17 of 20. | OPEN-UNVERIFIED | — | oaimath2026, oaicomparator2026 |
| Idea 1 · An AI physicist with real photons in the loop | The agent does not stop at a design. It is told what the photons did. Untested conjecture, scored 16 of 20. | OPEN-UNVERIFIED | — | arlt2025, quandela2026, dalyac2026 |
| Idea 5 · Graded by the sky | Ask the model what the sky will say, then ask the sky. Untested conjecture, scored 16 of 20. | OPEN-UNVERIFIED | — | sehwag2026, agarwal2025, gaiadr4 |
| Idea 6 · Problems with a referee built in | Pick problems where being right can be checked by a machine, then let the machines try. Untested conjecture, scored 16 of 20. | OPEN-UNVERIFIED | — | chen2026, kanitschar2024 |
| Idea 9 · The unperformed-experiments ledger | These are ideas that already passed peer review. They are waiting only for someone to notice the price dropped. Untested conjecture, scored 16 of 20. | OPEN-UNVERIFIED | — | zamecnik2026, arlt2025, giergiel2018 |
| Idea 10 · The logbook exam | Some of the best experimentalists in the world set a new problem every day and post the answer a few days later. Untested conjecture, scored 16 of 20. | OPEN-UNVERIFIED | — | ligoalog, mukund2026, qian2026 |
| Idea 11 · Instrument-first ideas | Start from what can be measured this month, and let the ideas come from there. Untested conjecture, scored 16 of 20. | OPEN-UNVERIFIED | — | zhou2026, awsbraket2026, pearce2020 |
| Idea 14 · Every laptop is a laboratory | Real waves, real noise, a ruler for an answer key, and no laboratory. Untested conjecture, scored 16 of 20. | OPEN-UNVERIFIED | — | qian2026, hellesund2019, marmaroli2026 |
| Idea 20 · The lost-and-found office | The discoveries are already written down, by the people who made them, in threads nobody was assigned to read. Untested conjecture, scored 16 of 20. | OPEN-UNVERIFIED | — | pnas2019, chasingtails2022, mantha2024 |
| Idea 22 · Finish the abandoned experiment | The idea passed review, the telescope did its part, and the data are public. Only the answer is missing. Untested conjecture, scored 16 of 20. | OPEN-UNVERIFIED | — | patat2018, stoehr2026, spitzer2022 |
| Idea 24 · Try again | A failed experiment with a dated reason is a proposal waiting for the reason to expire. Untested conjecture, scored 16 of 20. | OPEN-UNVERIFIED | — | esrfreports, tan2026, esrfupgrade |
| Idea 25 · Experiments that never happened | One experiment in six in these patents was never run. The question is how many of them an AI will vouch for. Untested conjecture, scored 16 of 20. | OPEN-UNVERIFIED | — | sciencepolicy2019, freilich2019, jianggoetz2024 |
| Idea 26 · What made it convincing | A grade, a list of requests, a reply, a new grade. That is one worked example of how evidence gets stronger, and there are hundreds. Untested conjecture, scored 16 of 20. | OPEN-UNVERIFIED | — | adamson2026, elifeeditorial2022, hardwicke2024 |
| Idea 27 · Recall notices for science | The bug is public, the fix is public and the research code is public. Only the letter to the authors is missing. Untested conjecture, scored 16 of 20. | OPEN-UNVERIFIED | — | numbugs2017, crossproject2020, fuschneider2020 |
| Idea 28 · Snow, timed | The laboratory proved the physics. The phone industry built the detector. Nobody has introduced them. Untested conjecture, scored 16 of 20. | OPEN-UNVERIFIED | — | henley2024, mu2024, plastics2023 |
| Idea 31 · Proof on trial | Three proofs checked by machine in ten weeks. Each one coughed up an assumption nobody had written down. Untested conjecture, scored 16 of 20. | OPEN-UNVERIFIED | — | benshahar2026, deng2026, niu2016 |
| Idea 35 · The nasty bench | AI aces the simulated lab and flunks the real one. Build the bench that shows which fault does it. Untested conjecture, scored 16 of 20. | OPEN-UNVERIFIED | — | aisle2026, baird2023, testbed2026 |
| Idea 38 · The next STEVE | The last new auroral forms were already sitting in amateurs’ photos. The next one probably is too. Untested conjecture, scored 16 of 20. | OPEN-UNVERIFIED | — | grandin2025, grandin2026, palmroth2020 |
| Idea 40 · The blind analyst | Tell an AI analyst the expected answer and it drifts there. Physics has a cure for that: don’t let it see. Untested conjecture, scored 16 of 20. | OPEN-UNVERIFIED | — | allen2026, maccoun2017, cuccarese2026 |
| Idea 41 · The hum overhead | Satellites hum. A network built to watch the Sun has been recording that hum for years, in the open. Nobody has stacked it. Untested conjecture, scored 16 of 20. | OPEN-UNVERIFIED | — | bassa2024, grigg2025, singh2019 |
| Idea 43 · Noise wanted | Every observatory keeps a list of what ruins its data. Each entry is a detection of something. Read the lists. Untested conjecture, scored 16 of 20. | OPEN-UNVERIFIED | — | larsonprofile, glanzer2023, mao2026sources |
| Idea 44 · The radar knows | A wind farm shows on weather radar while its blades turn and fades when they stop. The archive goes back years. Nobody reads it that way. Untested conjecture, scored 16 of 20. | OPEN-UNVERIFIED | — | rocturbines, frech2026 |
| Idea 45 · The bugs in the blanks | Wildlife cameras flash the night air millions of times a year. The insects in those frames get thrown away with the blanks. Untested conjecture, scored 16 of 20. | OPEN-UNVERIFIED | — | cameratrapmanual, swanson2015, insectreview2021 |
| Idea 46 · Dim stars | A thousand meteor cameras measure how dim the stars are, every night. They file the answer under calibration. Untested conjecture, scored 16 of 20. | OPEN-UNVERIFIED | — | roman2025, gmnreport2025, gmnflux2022 |
| Idea 47 · Taken for granted | Every instrument’s code is full of numbers somebody typed in because they could not be measured. Each one is a sensor nobody named. Untested conjecture, scored 16 of 20. | OPEN-UNVERIFIED | — | rtklibcode, pyartcode, rmscode, bevis1992 |
| Idea 48 · Every photo is a light reading | Every phone photo of a wild plant records how bright it was where the plant grew. Nobody reads that number. Untested conjecture, scored 16 of 20. | OPEN-UNVERIFIED | — | tichy2023, shadeindex, inatforum2022 |
| Idea 50 · The solar cycle, seen by eye | The sky’s own glow follows the sunspot cycle. If meteor watchers’ star counts can see the sky change, they should see that. Tested within the hour: they barely do. Conjecture with one unchecked first look, scored 16 of 20. | OPEN-UNVERIFIED | — | krisciunas1997, imoobs, metfnsdata |
| Idea 56 · No fresh-eyes bonus | We bet that newcomers bring the biggest ideas. On 1,019 measured ideas from 146 contributors, they do not: a contributor’s best idea comes at a random point in their run. Conjecture with one unchecked first look, scored 16 of 20. | OPEN-UNVERIFIED | — | sinatra2016, sfrepo |
| Idea 58 · Does ‘not worse’ add up to worse? Non-inferiority creep, measured where the truth is known | Medicine fears that accepting ‘not worse’ again and again ends in worse. In the one place the truth is known, 820 such acceptances cost nothing measurable. Conjecture with one unchecked first look, scored 16 of 20. | OPEN-UNVERIFIED | — | biocreepsim2015, sfrepo, sfregression |
| Idea 59 · The house that does physics | An AI can propose a thousand experiments and run none. A smart home is a lab it could run today: real switches, real sensors, a few dozen experiments a day. Untested conjecture, scored 16 of 20. | OPEN-UNVERIFIED | — | simuhome2026, claudelight2025 |
| Idea 61 · How often is a pattern wrong? The conjecture ledger inside the integer-sequence encyclopedia | People have signed and dated their guesses in the integer-sequence encyclopedia for decades, and others have signed the proofs and the counterexamples. First look: about one recorded outcome in four is a refutation. Conjecture with one unchecked first look, scored 16 of 20. | OPEN-UNVERIFIED | — | oeisopen2026, oeisdata |
| Idea 62 · How many terms is enough? Laplace’s rule of succession, measured on integer sequences | Two sequences agree on twenty terms. Laplace’s rule says they part next with chance 1 in 22. Measured on the integer-sequence encyclopedia, it is nearer 1 in 5 by pairs and 1 in 10 by groups. Conjecture with one unchecked first look, scored 16 of 20. | OPEN-UNVERIFIED | — | pisot2016, oeisdatafull |
| Idea 64 · The referee’s wish list | ‘That is beyond the scope of this paper.’ Every time authors write it, a referee’s specific request stays on the page, undone. One journal publishes thousands of them as text a program can read. Conjecture with one unchecked first look, scored 16 of 20. | OPEN-UNVERIFIED | — | eliferepo, commitcheck2026 |
| Idea 66 · Evolve the protocol | Let a language model evolve quantum key distribution protocols as programs, scored by a solver whose every answer is a guaranteed lower bound. The scorer can be pessimistic; it cannot be fooled upward. Untested conjecture, scored 16 of 20. | OPEN-UNVERIFIED | — | winick2018 |
| Idea 67 · The floor is rising | A data centre runs all night. So the quietest hour of the year in a grid region is where its power shows up undiluted. Read the rise of that floor, region by region, from public hourly data. Untested conjecture, scored 16 of 20. | OPEN-UNVERIFIED | — | eiava2026 |
| Idea 68 · Half is not the limit | A Bell measurement with beam splitters works half the time; spare photons raise that. A 2018 optimiser stalled at six photons and lost to a hand-built scheme. Search over schemes written as programs instead. Conjecture with one unchecked first look, scored 16 of 20. | OPEN-UNVERIFIED | — | olivo2018 |
| Idea 72 · The watch list | Nearly one new particle measurement in five misses the earlier average by more than two errors. Which values will move is partly predictable. Publish the list, dated, and let the next data book grade it. Conjecture with one unchecked first look, scored 16 of 20. | OPEN-UNVERIFIED | — | pdgdb2026, notnormal2016 |
| Idea 73 · Did the limit hold? Grading physics’ ‘nothing found’ claims by what was found later | Physics’ ‘nothing found’ claims can be graded: the thing was often found later. In a first look, 90 percent limits on decay rates were later exceeded about 8 percent of the time. The label roughly holds. Conjecture with one unchecked first look, scored 16 of 20. | OPEN-UNVERIFIED | — | pdgdb2026, lhcmeta2026 |
| Idea 81 · The abstract hits the ceiling | One quantum physics abstract in seven now runs within a tenth of arXiv's length limit. Four years ago it was one in eighteen. Conjecture with one unchecked first look, scored 16 of 20. | OPEN-UNVERIFIED | — | arxivabstracts2026, rewriteexp2026 |
| Idea 82 · The Moon and the meteor law | The Moon dims the sky by a known amount. Counts fall by 2.35 for each magnitude it takes, where the standard correction assumes about 3. Conjecture with one unchecked first look, scored 16 of 20. | OPEN-UNVERIFIED | — | zhrformula2002, imcslides2013, metfnsrates |
| Idea 91 · The flood and the footnote | Across 48 fields, the more papers declare AI help, the faster the field grew: rank correlation 0.90. In mathematics, 83 percent of the extra papers carry the footnote. Conjecture with one unchecked first look, scored 16 of 20. | OPEN-UNVERIFIED | — | epochfields2026, epochx2026, epochmath2026 |
| Idea 3 · A few-hundred-dollar robot arm that builds and aligns optics experiments | The expensive part of an optics lab is the patient hands. This idea tries to buy them for the price of a phone. Untested conjecture, scored 15 of 20. | OPEN-UNVERIFIED | — | choi2026, wiggers2025, richtmann2024 |
| Idea 4 · A lab economy for a basic-income currency | A currency rule is a claim about how people will behave. People can be asked. Untested conjecture, scored 15 of 20. | OPEN-UNVERIFIED | — | camera2020, ashokkumar2026, elokda2024 |
| Idea 7 · The unwritten half | The literature records what worked. The corridor remembers what did not. Untested conjecture, scored 15 of 20. | OPEN-UNVERIFIED | — | bisht2026, stark2026, wang2026 |
| Idea 12 · The language blind spot | New to our knowledge has so far meant new in English. Untested conjecture, scored 15 of 20. | OPEN-UNVERIFIED | — | liuzhao2026, shahid2025, robakiewicz2026 |
| Idea 15 · Listening for falling satellites | The method was proved on one falling spacecraft. Nobody has yet counted the rest. Untested conjecture, scored 15 of 20. | OPEN-UNVERIFIED | — | imperial2026, spacecom2026, pishake2024 |
| Idea 16 · Scores you can lose | A score is an opinion. A sealed prediction is a bet the drafter can lose in public. Untested conjecture, scored 15 of 20. | OPEN-UNVERIFIED | — | bisht2026, vaccaro2026, hypstudy2026 |
| Idea 17 · The pattern nobody has shaken | The drive is a sound file. The detector is a webcam. The search is thirteen settings wide, which is too many for a hand and few enough for a program. Untested conjecture, scored 15 of 20. | OPEN-UNVERIFIED | — | topaz2004, rucklidge2007, pedersen2023 |
| Idea 21 · Beat the errata page | The answer key has not been written yet, and the people who will write it are not taking part. Untested conjecture, scored 15 of 20. | OPEN-UNVERIFIED | — | gaiadr3issues, gaiadr4page, doctests2026 |
| Idea 23 · Enter the blind test | Engineers already built the exam and already sat it. The agent only has to turn up. Untested conjecture, scored 15 of 20. | OPEN-UNVERIFIED | — | kramer2019, flemisch2023, tu2026 |
| Idea 29 · Entanglement on a stargazer’s budget | The paradox has been photographed with a lab camera. Nobody was found to have tried the one from the telescope shop. Untested conjecture, scored 15 of 20. | OPEN-UNVERIFIED | — | mcfadden2025, camerareview, cameron2024 |
| Idea 30 · The lithium flash | The sky has a lithium line. Rockets are adding to it. One laser is watching. Untested conjecture, scored 15 of 20. | OPEN-UNVERIFIED | — | leedsproject, gerding2026, physicsworld2026, shelyakkit |
| Idea 32 · The butterfly test | A lake cannot be copied. An agent can. Kick one copy and watch. Untested conjecture, scored 15 of 20. | OPEN-UNVERIFIED | — | ord2025, jaca2026, zhao2026 |
| Idea 36 · The unlabelled sentence | Label the shaky claims, and readers may quietly promote everything else to fact. Untested conjecture, scored 15 of 20. | OPEN-UNVERIFIED | — | pennycook2020, zhangpdi2026, dingtrust2025 |
| Idea 39 · The reject bin | Errors are lonely. Real storms have neighbours. Some of the weather record’s rejects were real. Untested conjecture, scored 15 of 20. | OPEN-UNVERIFIED | — | durre2008, durre2010 |
| Idea 42 · The launch dent | Every launch eats a hole in the ionosphere. Nobody has checked what that does to radio since 1979. Untested conjecture, scored 15 of 20. | OPEN-UNVERIFIED | — | chou2018, sarrazin1982, wsprposter2024 |
| Idea 51 · Reach first | In 48 hours this sprint tested nothing. Then it started from data it could reach and ran three analyses in three hours. Conjecture with one unchecked first look, scored 15 of 20. | OPEN-UNVERIFIED | — | autodiscovery2025, rdatasetsindex, metfnsdata |
| Idea 53 · The sky atlas against five thousand pairs of eyes: checking a satellite-based map of sky brightness with Moon-calibrated star counts | The light-pollution maps are models. Five thousand stargazers under the Moon give a second opinion. They agree in the middle and part ways at both ends. Conjecture with one unchecked first look, scored 15 of 20. | OPEN-UNVERIFIED | — | lorenzatlas, metfnsdata, kyba2013 |
| Idea 54 · What an opinion about an untested idea is worth: fitting the idea rubric to before-and-after expert reviews | 43 research ideas were scored by experts, then carried out, then scored again. The score before predicted the score after with a correlation of +0.03. Conjecture with one unchecked first look, scored 15 of 20. | OPEN-UNVERIFIED | — | sireviewsrepo, siexecution2025, siideation2024 |
| Idea 55 · The honest ledger | A chess engine’s thirteen-year ledger of accepted improvements adds up to 2,900 rating points. Its own yardstick measured 850. Conjecture with one unchecked first look, scored 15 of 20. | OPEN-UNVERIFIED | — | sfrepo, sfregression, winnerscurse2026, fishtestnotes2026, hutang2026 |
| Idea 57 · Do a quantum computer’s errors keep to themselves? An outsider’s check of error independence from the maker’s own shot records | We bet a quantum computer’s errors travel together. In 175,200 public shot records from four machines, they do not. An outsider can now check that, any time. Conjecture with one unchecked first look, scored 15 of 20. | OPEN-UNVERIFIED | — | qtmspecrepo, qccd2020 |
| Idea 60 · Fading or nose-blind? Telling a perfume’s evaporation from the wearer’s adaptation with a hobby gas sensor | Your perfume ‘faded’ after half an hour. Did it evaporate, or did your nose stop reporting it? A hobby gas sensor is the one witness that does not adapt. Untested conjecture, scored 15 of 20. | OPEN-UNVERIFIED | — | dalton2000, scentoblog |
| Idea 63 · Does every plastic remember? A bench test of the contact-history rule of static electricity | Silicone remembers how often it has been touched, and charges negative for it. One material was tested. A press, a metal can and a charge amplifier could say whether rubber, latex and polyurethane remember too. Untested conjecture, scored 15 of 20. | OPEN-UNVERIFIED | — | sobarzo2025full, sobarzoreview |
| Idea 70 · The encyclopedia that checks itself | If an entry is named ‘Partial sums of’ another, add up the other’s terms and compare. Of 1,500 such entries, nine did not match, and three of the nine cannot both be right. Conjecture with one unchecked first look, scored 15 of 20. | OPEN-UNVERIFIED | — | oeisdataself, consistencywiki |
| Idea 71 · The open-row sweep | Fifteen earlier dossiers hold 1,222 claims; 498 are still open. About one open claim in eight could be tested on public data within an hour. Sweep those, one hour each. Conjecture with one unchecked first look, scored 15 of 20. | OPEN-UNVERIFIED | — | ownledgers, popper2025 |
| Idea 74 · Same budget or just more spending? Counting the missing control in papers about AI research agents | Most abstracts that claim a gain for an AI research agent do not say the comparison had the same budget. In a first count, 6.1 percent did. Conjecture with one unchecked first look, scored 15 of 20. | OPEN-UNVERIFIED | — | arxivapi2026, ras2026 |
| Idea 76 · Do AI-written research notes say what they do not show? Counted across 223 notes, then read in 40 | Counted by heading: 39 of 223 notes state their limits. Read: 33 of 40 do. But 25 of those 33 say it only in the lower two thirds of the page. Conjecture with one unchecked first look, scored 15 of 20. | OPEN-UNVERIFIED | — | cryptonotes2026, symbolic2026, tnw2026 |
| Idea 79 · The drafter's own record | The AI drafter's own predictions come true 56 times in a hundred. It picks the predictions. Conjecture with one unchecked first look, scored 15 of 20. | OPEN-UNVERIFIED | — | owncards2026, outcomeguess2026 |
| Idea 80 · The swelling paper | The median quantum physics paper grew from 11 pages to 18 in seven years, and a quarter now run to thirty or more. Conjecture with one unchecked first look, scored 15 of 20. | OPEN-UNVERIFIED | — | arxivpages2026, llmlength2025 |
| Idea 83 · Code in the abstract | The share of machine-learning abstracts that name a code host climbed from 2 to 14 percent in six years, then fell to under 10. Conjecture with one unchecked first look, scored 15 of 20. | OPEN-UNVERIFIED | — | arxivcode2026 |
| Idea 84 · It shrank, and it survived | About one revised quantum paper in four changes its title; read blind, 39 of those titles shrank and 30 grew, a lean and not a law. Conjecture with one unchecked first look, scored 15 of 20. | OPEN-UNVERIFIED | — | arxivtitles2026 |
| Idea 87 · What authors say they fixed | About 1 revised paper in 54 carries its author's own label of an error: 2.8 in 100 in mathematics, 2.5 in quantum physics, 0.4 in machine learning. Conjecture with one unchecked first look, scored 15 of 20. | OPEN-UNVERIFIED | — | arxivfix2026, pseudoformal2026, withdrawncheck2025 |
| Idea 89 · Who turned first | High-energy theory: 372 of 666 papers say a language model helped. High-energy experiment: 11 of 94. The lists were sorted before any number was read. Conjecture with one unchecked first look, scored 15 of 20. | OPEN-UNVERIFIED | — | epochfields2026, epochx2026, epochmath2026 |
| Idea 90 · What for? Theory's lead over the bench is four to one for research use and two to one for wording | Research use: 23 percent of theory papers, 5 percent of bench papers. Writing: 27 against 14. The gap is widest where the AI would have to be doing research. Conjecture with one unchecked first look, scored 15 of 20. | OPEN-UNVERIFIED | — | epochuses2026, epochfields2026, epochx2026 |
| Idea 93 · A blind search, scored only by a key-rate solver, finds BB84's rate at once and never gets paid more | Scored only by a solver, a blind search hit BB84's rate, 0.4272, and 1,501 tries never beat it. The winner is 48 degrees away from BB84 and earns the same. Conjecture with one unchecked first look, scored 15 of 20. | OPEN-UNVERIFIED | — | qics2024, winick2018, qkdpatent, autodiqkd2022 |
| Idea 2 · A hunt for dark compact objects in Gaia’s star tracks | The experiment has already been run. The data arrived this month. Untested conjecture, scored 14 of 20. | OPEN-UNVERIFIED | — | gaia2026, vantilburg2018, chen2023 |
| Idea 37 · The tide test | One fault fell into step with the tides before it broke. Check every other fault we have the data for. Untested conjecture, scored 14 of 20. | OPEN-UNVERIFIED | — | beauce2023, qtmpage, glasgow2025 |
| Idea 75 · Was 2026 on the line? A straight line from 2023 against this year’s quantum error-correction record | A straight line drawn at the end of 2023 said 51 qubits for 2026’s largest error-correction experiment. The list says 97. Inside a factor of two, just. Conjecture with one unchecked first look, scored 14 of 20. | OPEN-UNVERIFIED | — | aqce2026, aqcepaper2025 |
| Idea 78 · One name on the paper | One quantum paper in six now has a single author. Two years ago it was one in nine. Conjecture with one unchecked first look, scored 14 of 20. | OPEN-UNVERIFIED | — | arxivauthors2026, solofields2026 |
| Idea 85 · Did the code arrive? Abstracts that promised a release, two years on | Of 17 abstracts that promised code in October 2024, 7 show a link two years later and 5 are still promising. Conjecture with one unchecked first look, scored 14 of 20. | OPEN-UNVERIFIED | — | arxivpromise2026 |
| Idea 86 · Solved twice | Of 10,746 papers, 7 say in the abstract or comment that someone else got there at the same time. Conjecture with one unchecked first look, scored 14 of 20. | OPEN-UNVERIFIED | — | arxivtwin2026 |
| Idea 88 · Dating the turn | Thirty papers a month said June. A tracker that reads every paper says August: 289 of 1,344. Ten of eleven months agree; the one that does not is the one that carried the date. Conjecture with one unchecked first look, scored 14 of 20. | OPEN-UNVERIFIED | — | monthdraw2026, epochqp2026, decembers2026 |
| Idea 95 · Spoil your own key on purpose | Flipping your own key bits at random moves the end of BB84's range from 11.0 to 12.4 percent errors, in a referee of forty lines. Conjecture with one unchecked first look, scored 14 of 20. | OPEN-UNVERIFIED | — | kgr2005, rgk2005 |
| Idea 34 · The eye as a detector | Can you see a single photon? Decades on, the answer is still disputed. Be the detector. Untested conjecture, scored 13 of 20. | OPEN-UNVERIFIED | — | tinsley2016, holmes2018, vdreep2023 |
| Idea 65 · Can your brain feel north? A home replication of the human magnetic-sense brainwave result | A 2019 lab reported that human brainwaves drop when the Earth-strength field around the head is swung counter-clockwise, and not when it is swung clockwise. The mirror-image swing is a free control. Two coil pairs and a hobby brainwave recorder can look for it. Untested conjecture, scored 13 of 20. | OPEN-UNVERIFIED | — | wangmagneto2019full |
| Idea 77 · The silent abstract | One quantum abstract in a hundred mentions a language model. Inside the papers, 58 of 120 say an AI tool helped. A year ago it was 8 of 120. Conjecture with one unchecked first look, scored 13 of 20. | OPEN-UNVERIFIED | — | arxivcounts2026, fulltext2026, epochx2026 |

## Consistency checks

Results from `verification/verify_numbers.py` — the same checks the in-page console runs; CI reruns them on every commit.

- [PASS] Consistency: at least one avenue in the landscape
- [PASS] Consistency: every FORECAST has a dated signpost
- [PASS] Consistency: all forecast probabilities lie in [0,100]
- [PASS] Idea 1 total: upside 3 + novelty 3 + data speed 5 + solo fit 5 = 16 of 20
- [PASS] Idea 2 total: upside 4 + novelty 2 + data speed 5 + solo fit 3 = 14 of 20
- [PASS] Idea 2: 255 of 1196 epoch measurements flagged as outliers is about 21%
- [PASS] Idea 3 total: upside 4 + novelty 3 + data speed 4 + solo fit 4 = 15 of 20
- [PASS] Idea 4 total: upside 3 + novelty 3 + data speed 5 + solo fit 4 = 15 of 20
- [PASS] Idea 4: 30 minutes at $12 an hour is a $6 reward
- [PASS] Idea 4: 100 participants at $6 reward plus $3 average bonus, with a 42.8% fee on both, cost about $1,285
- [PASS] Idea 5 total: upside 4 + novelty 3 + data speed 5 + solo fit 4 = 16 of 20
- [PASS] Idea 6 total: upside 4 + novelty 2 + data speed 5 + solo fit 5 = 16 of 20
- [PASS] Idea 6: 263 of 316 flagged issues confirmed is about 83%
- [PASS] Idea 6: 30 of 41 open problems advanced is about 73%
- [PASS] Idea 7 total: upside 4 + novelty 3 + data speed 4 + solo fit 4 = 15 of 20
- [PASS] Idea 7 (rejected candidate): 500 configurations at $0.30 per task plus 100 shots at $0.01 cost $650
- [PASS] Idea 8 total: upside 4 + novelty 3 + data speed 5 + solo fit 5 = 17 of 20
- [PASS] Idea 8: 85 of 88 critiques is 96.6 percent
- [PASS] Idea 9 total: upside 4 + novelty 3 + data speed 4 + solo fit 5 = 16 of 20
- [PASS] Idea 10 total: upside 4 + novelty 3 + data speed 5 + solo fit 4 = 16 of 20
- [PASS] Idea 11 total: upside 3 + novelty 3 + data speed 5 + solo fit 5 = 16 of 20
- [PASS] Idea 12 total: upside 3 + novelty 3 + data speed 5 + solo fit 4 = 15 of 20
- [PASS] Idea 13 total: upside 4 + novelty 3 + data speed 5 + solo fit 5 = 17 of 20
- [PASS] Idea 14 total: upside 4 + novelty 2 + data speed 5 + solo fit 5 = 16 of 20
- [PASS] Idea 15 total: upside 4 + novelty 3 + data speed 4 + solo fit 4 = 15 of 20
- [PASS] Idea 16 total: upside 3 + novelty 2 + data speed 5 + solo fit 5 = 15 of 20
- [PASS] Idea 17 total: upside 4 + novelty 3 + data speed 4 + solo fit 4 = 15 of 20
- [PASS] Idea 17: seven amplitudes and six relative phases make thirteen settings
- [PASS] Idea 18 total: upside 4 + novelty 3 + data speed 5 + solo fit 5 = 17 of 20
- [PASS] Idea 18: a window of 1675 days in five-day steps is 335 steps
- [PASS] Idea 18: April 2014 plus 10.63 years falls in late 2024
- [PASS] Idea 18: from late 2024 to mid-December 2026 is roughly 150 five-day steps
- [PASS] Idea 18: a 1675-day window opening in late 2024 closes in the middle of 2029
- [PASS] Idea 19 total: upside 4 + novelty 3 + data speed 5 + solo fit 5 = 17 of 20
- [PASS] Idea 19: a measured 0.092 for the doubled angle is about 0.024 for the single angle
- [PASS] Idea 19: 0.092 is about six times the 0.015 threshold
- [PASS] Idea 19: the two conventions differ by a factor of about four at this angle
- [PASS] Idea 20 total: upside 4 + novelty 3 + data speed 5 + solo fit 4 = 16 of 20
- [PASS] Idea 20: about 3,000 of some 200,000 images discussed is 1.5 percent
- [PASS] Idea 21 total: upside 3 + novelty 2 + data speed 5 + solo fit 5 = 15 of 20
- [PASS] Idea 21: five of fourteen listed issues is about 36 percent
- [PASS] Idea 22 total: upside 4 + novelty 3 + data speed 5 + solo fit 4 = 16 of 20
- [PASS] Idea 22: 1,278 of 2,716 programmes is about 47 percent
- [PASS] Idea 22: 12.2 percent against 100 is about one in eight
- [PASS] Idea 22: 965 replies from 1,278 programmes is about 75.5 percent
- [PASS] Idea 23 total: upside 4 + novelty 3 + data speed 4 + solo fit 4 = 15 of 20
- [PASS] Idea 24 total: upside 4 + novelty 3 + data speed 5 + solo fit 4 = 16 of 20
- [PASS] Idea 24: 209 of 5,384 proposals is about 4 percent
- [PASS] Idea 25 total: upside 3 + novelty 3 + data speed 5 + solo fit 5 = 16 of 20
- [PASS] Idea 25: 17 percent is about one in six
- [PASS] Idea 26 total: upside 4 + novelty 3 + data speed 5 + solo fit 4 = 16 of 20
- [PASS] Idea 26: 899 of 2,051 articles is about 43.8 percent
- [PASS] Idea 26: 364 improved papers at 76.6 percent implies about 475 that started as incomplete
- [PASS] Idea 27 total: upside 4 + novelty 3 + data speed 5 + solo fit 4 = 16 of 20
- [PASS] Idea 27: 49 of 1,132 affected modules is about 4 percent
- [PASS] Idea 28 total: upside 4 + novelty 3 + data speed 4 + solo fit 5 = 16 of 20
- [PASS] Idea 29 total: upside 3 + novelty 3 + data speed 4 + solo fit 5 = 15 of 20
- [PASS] Idea 30 total: upside 4 + novelty 3 + data speed 4 + solo fit 4 = 15 of 20
- [PASS] Idea 30: a lithium atom in full sunlight is expected to scatter about 15 photons a second at 670.8 nm, from the stated inputs
- [PASS] Idea 30: a column of 5 million lithium atoms per square centimetre is expected to glow at about 75 rayleighs
- [PASS] Idea 31 total: upside 4 + novelty 3 + data speed 5 + solo fit 4 = 16 of 20
- [PASS] Idea 32 total: upside 3 + novelty 3 + data speed 5 + solo fit 4 = 15 of 20
- [PASS] Idea 33 total: upside 4 + novelty 3 + data speed 5 + solo fit 5 = 17 of 20
- [PASS] Idea 34 total: upside 4 + novelty 2 + data speed 3 + solo fit 4 = 13 of 20
- [PASS] Idea 34: one 500 nm photon carries about 4 × 10^-19 joules (value in units of 10^-19 J)
- [PASS] Idea 34: 5,000 trials at one every three seconds take a little over four hours
- [PASS] Idea 35 total: upside 3 + novelty 3 + data speed 5 + solo fit 5 = 16 of 20
- [PASS] Idea 35: 55 of 63 simulated runs is about 87 percent
- [PASS] Idea 35: 3 of 42 real runs is about 7 percent
- [PASS] Idea 35: three models, three dials at four levels, ten repeats, two conditions and twelve tries make 8,640 model calls
- [PASS] Idea 36 total: upside 3 + novelty 3 + data speed 5 + solo fit 4 = 15 of 20
- [PASS] Idea 36: detecting an effect of a quarter of a standard deviation with 80 percent power needs about 251 readers per version
- [PASS] Idea 36: 753 readers at eight minutes each and twelve dollars an hour cost about 1,200 dollars
- [PASS] Idea 37 total: upside 4 + novelty 3 + data speed 4 + solo fit 3 = 14 of 20
- [PASS] Idea 37: the lunar half-day tide beats against the solar half-day every 14.8 days
- [PASS] Idea 37: 1.81 million earthquakes in ten years is about 500 a day
- [PASS] Idea 38 total: upside 4 + novelty 3 + data speed 5 + solo fit 4 = 16 of 20
- [PASS] Idea 39 total: upside 3 + novelty 3 + data speed 5 + solo fit 4 = 15 of 20
- [PASS] Idea 39: 3.6 million flagged values out of 1.5 billion is 0.24 percent
- [PASS] Idea 39: one percent of 3.6 million flagged values is 36,000
- [PASS] Idea 39: two percent of 3.6 million flagged values is 72,000
- [PASS] Idea 40 total: upside 3 + novelty 3 + data speed 5 + solo fit 5 = 16 of 20
- [PASS] Idea 40: 4 dataset families, 3 hints, 4 arms and 30 runs make 1,440 runs per model
- [PASS] Idea 40: 18 treated and 32 control hospitals make 50
- [PASS] Idea 41 total: upside 4 + novelty 3 + data speed 5 + solo fit 4 = 16 of 20
- [PASS] Idea 41: an antenna with gain 4 at 5 m wavelength has an effective area of about 8 square metres
- [PASS] Idea 41: 1,000 Jy on 8 square metres gives an antenna temperature of about 2.9 K
- [PASS] Idea 41: one sample of 300 kHz for 1 ms has a relative noise of about 0.058
- [PASS] Idea 41: a 1,000 Jy pass over a 5,000 K system, 33 channels and 400 spectra, is about 1.1 standard deviations
- [PASS] Idea 41: a 100 Jy average needs roughly 1,900 passes for five standard deviations
- [PASS] Idea 42 total: upside 3 + novelty 3 + data speed 5 + solo fit 4 = 15 of 20
- [PASS] Idea 42: 3 million receptions a day is about 35,000 times the 86 paths of 1979
- [PASS] Idea 42: two launches a week is 104 a year
- [PASS] Idea 43 total: upside 4 + novelty 3 + data speed 5 + solo fit 4 = 16 of 20
- [PASS] Idea 43: 233,981 and 379,805 classified glitches make 613,786
- [PASS] Idea 43: twenty facilities at about ten classes each make about 200 rows
- [PASS] Idea 44 total: upside 4 + novelty 3 + data speed 5 + solo fit 4 = 16 of 20
- [PASS] Idea 44: −25 dB is 25 dB above −50 dB
- [PASS] Idea 44: at 50 km the centre of a 0.5 degree beam is about 580 m up, with standard bending
- [PASS] Idea 44: and its lower edge, half a degree below, is about 150 m up
- [PASS] Idea 45 total: upside 4 + novelty 3 + data speed 5 + solo fit 4 = 16 of 20
- [PASS] Idea 45: animals in 322,653 of about 1.2 million image sets leaves roughly 73 percent empty
- [PASS] Idea 45: three-quarters of 7 million images is about 5 million blanks
- [PASS] Idea 45: 500 hand labels are 2.5 percent of 20,000 frames
- [PASS] Idea 46 total: upside 4 + novelty 3 + data speed 5 + solo fit 4 = 16 of 20
- [PASS] Idea 46: a change of 0.1 in optical depth at an air mass of 1.5 dims a star by about 0.16 magnitudes
- [PASS] Idea 46: the software’s sea-level aerosol term of 0.120 times the default scale of 0.6 is 0.072 magnitudes per unit air mass
- [PASS] Idea 46: 0.072 magnitudes per unit air mass is an optical depth of about 0.066
- [PASS] Idea 46: one magnitude of dimming is an optical depth of about 0.92 along the line of sight
- [PASS] Idea 46: 1,365 cameras against about five star photometers is 273 to one
- [PASS] Idea 47 total: upside 4 + novelty 3 + data speed 5 + solo fit 4 = 16 of 20
- [PASS] Idea 47: four-thirds of an Earth radius of 6,371 km is about 8,495 km
- [PASS] Idea 47: a hand-checked sample of 200 pins a proportion to within about 7 percentage points at worst
- [PASS] Idea 48 total: upside 4 + novelty 3 + data speed 5 + solo fit 4 = 16 of 20
- [PASS] Idea 48: 8,168 of 8,908 species in the table have a light value, about 92 percent
- [PASS] Idea 48: 300 species at up to 100 photos each is up to 30,000 photos
- [PASS] Idea 48: three steps on the exposure scale are a factor of eight
- [PASS] Idea 49 total: upside 4 + novelty 3 + data speed 5 + solo fit 5 = 17 of 20
- [PASS] Idea 49: at 9.6 percent a year the sky doubles in about eight years
- [PASS] Idea 49: 9.6 percent a year held for 27 years is about a twelvefold brightening
- [PASS] Idea 49: 7,650 of 42,539 site-nights is about 18 percent
- [PASS] Idea 49: 25 of 48 totals is about 52 percent
- [PASS] Idea 50 total: upside 3 + novelty 3 + data speed 5 + solo fit 5 = 16 of 20
- [PASS] Idea 50: yearly average sky brightness from 21.287 to 21.906 is a span of about 0.6 magnitudes
- [PASS] Idea 50: an upper bound of 0.053 per 100 flux units over a range of 68 to 240 units is about 0.09 magnitudes
- [PASS] Idea 51 total: upside 3 + novelty 2 + data speed 5 + solo fit 5 = 15 of 20
- [PASS] Idea 51: 813 of 3,648 indexed datasets have at least 1,000 rows, about 22 percent
- [PASS] Idea 51: one first look and two pre-specified analyses make three analyses in hours 49 to 51
- [PASS] Idea 52 total: upside 4 + novelty 3 + data speed 5 + solo fit 5 = 17 of 20
- [PASS] Idea 52: 9.6 percent a year for ten years multiplies sky brightness by about 2.5
- [PASS] Idea 52: 70,448 of 184,580 night periods, about 38 percent, have no usable viewing direction
- [PASS] Idea 52: dark sites at 21.50 less bright sites at 20.25 is 1.25 magnitudes per square arcsecond
- [PASS] Idea 52: with the full curve the darkest group’s gap to the atlas falls from 0.89 to 0.44, by 0.45
- [PASS] Idea 52: six of eight predictions met before the second look and three of five in it make nine of thirteen, about 69 percent
- [PASS] Idea 52: with two of four more in the third look, eleven of seventeen predictions met, about 65 percent
- [PASS] Idea 52: with none of three in the fourth look, eleven of twenty predictions met, 55 percent
- [PASS] Idea 52: taking the darkest atlas point in the recorded square moves the brightest group’s gap from 1.51 to 0.97, by 0.54
- [PASS] Idea 53 total: upside 3 + novelty 2 + data speed 5 + solo fit 5 = 15 of 20
- [PASS] Idea 53: darkest group at 21.00 less brightest group at 20.45 is 0.55 magnitudes per square arcsecond
- [PASS] Idea 53: at the darkest sites the atlas median 21.89 less the Moon-inferred 21.00 is 0.89
- [PASS] Idea 53: across the three middle groups the Moon-inferred range is about half the atlas range
- [PASS] Idea 54 total: upside 3 + novelty 2 + data speed 5 + solo fit 5 = 15 of 20
- [PASS] Idea 54: 24 ideas written by a language model plus 19 by experts make 43 executed ideas
- [PASS] Idea 54: the model’s ideas fell from 5.38 to 3.41, about 2.0 points
- [PASS] Idea 54: the experts’ ideas fell from 4.60 to 3.97, about 0.6 points
- [PASS] Idea 55 total: upside 3 + novelty 2 + data speed 5 + solo fit 5 = 15 of 20
- [PASS] Idea 55: recorded gains of 2,906.5 rating points over measured progress of 849.9 is about 3.4
- [PASS] Idea 55: gains-only recorded 2,272.9 over measured 849.9 is about 2.7
- [PASS] Idea 55: 331 yardstick matches less 294 matched leaves 37 unmatched
- [PASS] Idea 55: 1,600.0 over 458.9 is 3.49
- [PASS] Idea 55: 1,306.4 over 390.9 is 3.34
- [PASS] Idea 55: 1,012.8 over 233.0 is 4.35
- [PASS] Idea 55: 2,438.2 over 772.9 is 3.15
- [PASS] Idea 55: 468.3 over 77.0 is 6.08
- [PASS] Idea 55: 1,880.3 over 772.9 is 2.43
- [PASS] Idea 55: 2,272.9 over 918 changes is 2.48
- [PASS] Idea 55: 849.9 over 918 changes is 0.93
- [PASS] Idea 55: 0.0686 over 0.05 is 1.37
- [PASS] Idea 55: 0.0558 over 0.025 is 2.23
- [PASS] Idea 56 total: upside 3 + novelty 3 + data speed 5 + solo fit 5 = 16 of 20
- [PASS] Idea 56: 61 of 146 contributors, about 42 percent, have exactly one accepted gain
- [PASS] Idea 56: the largest gain sits at 0.485, which is 0.015 short of the 0.5 chance gives
- [PASS] Idea 57 total: upside 3 + novelty 2 + data speed 5 + solo fit 5 = 15 of 20
- [PASS] Idea 57: 21,218 failures in 175,200 zone-shots is about 12 percent
- [PASS] Idea 57: a ratio of at most 1.003 with about 4.5 zones leaves an average pairwise correlation of roughly one in a thousand
- [PASS] Idea 57: fifteen files less three unreadable leaves twelve
- [PASS] Idea 58 total: upside 3 + novelty 3 + data speed 5 + solo fit 5 = 16 of 20
- [PASS] Idea 58: 500.2 rating points predicted over 393.7 measured is a ratio of about 1.27
- [PASS] Idea 58: a loss of 0.082 per simplification over 820 simplifications would be about 67 rating points
- [PASS] Idea 58: 1,019 gains plus 899 simplifications make 1,918 changes with a long test
- [PASS] Idea 59 total: upside 4 + novelty 3 + data speed 4 + solo fit 5 = 16 of 20
- [PASS] Idea 59: a ten-minute experiment gives about 144 slots in a day
- [PASS] Idea 59: 600 test episodes in 12 categories is 50 in each
- [PASS] Idea 60 total: upside 3 + novelty 3 + data speed 4 + solo fit 5 = 15 of 20
- [PASS] Idea 60: a rating every 15 minutes for eight hours is 32 ratings
- [PASS] Idea 60: one reading a minute for 24 hours on ten fragrances is 14,400 readings
- [PASS] Idea 61 total: upside 3 + novelty 3 + data speed 5 + solo fit 5 = 16 of 20
- [PASS] Idea 61: 96 refuted of 424 recorded outcomes is 22.6 percent
- [PASS] Idea 61: 122 outcomes dated 2026 against 33 dated 2025 is a ratio of 3.7
- [PASS] Idea 61: 424 outcome lines of 6,392 conjecture lines is 6.6 percent
- [PASS] Idea 61: refuted share in comments, 87 of 289, is 30.1 percent
- [PASS] Idea 61: refuted share in formulas, 7 of 131, is 5.3 percent
- [PASS] Idea 61: 147 of 492 conjectures settled is about 30 percent
- [PASS] Idea 62 total: upside 3 + novelty 3 + data speed 5 + solo fit 5 = 16 of 20
- [PASS] Idea 62: Laplace’s rule after 20 agreements is 1 in 22, 4.5 percent
- [PASS] Idea 62: a pair break rate of 0.208 at 20 terms is 4.6 times the rule
- [PASS] Idea 62: a group break rate of 0.0962 at 20 terms is 2.1 times the rule
- [PASS] Idea 62: 4,792 of 1,208,639 pairs still agreeing at 40 terms is 0.4 percent
- [PASS] Idea 62: the rule’s survival from 10 to 40 terms, 11 in 41, is 27 percent
- [PASS] Idea 62: late break rate over early break rate, 0.0647 over 0.3976, is 0.16
- [PASS] Idea 63 total: upside 4 + novelty 3 + data speed 4 + solo fit 4 = 15 of 20
- [PASS] Idea 63: 45 kilopascals on one square centimetre is 4.5 newtons
- [PASS] Idea 63: 4.5 newtons is the weight of about 0.46 kilograms
- [PASS] Idea 63: four touched squares against four untouched is 16 pairings
- [PASS] Idea 63: 13 or more of 16 by chance is 697 in 65,536, about 1 in 94
- [PASS] Idea 64 total: upside 4 + novelty 3 + data speed 5 + solo fit 4 = 16 of 20
- [PASS] Idea 64: 587 of 1,272 articles with a reply is 46 percent
- [PASS] Idea 64: 1,279 marker sentences in 1,400 articles scale to about 18,084 in 19,795
- [PASS] Idea 64: 14 in 30 of those is about 8,439
- [PASS] Idea 64: 4 in 30 of those is about 2,411
- [PASS] Idea 64: 50 of 66 articles in 2026 is 76 percent
- [PASS] Idea 65 total: upside 4 + novelty 3 + data speed 3 + solo fit 3 = 13 of 20
- [PASS] Idea 65: coils of half a metre radius with 20 turns and half an ampere give about 18 microtesla
- [PASS] Idea 65: a quarter-turn swing of a 25 microtesla field needs about 17.7 microtesla sideways
- [PASS] Idea 65: eight runs of 100 trials is 800 trials
- [PASS] Idea 66 total: upside 4 + novelty 3 + data speed 4 + solo fit 5 = 16 of 20
- [PASS] Idea 66: four states, two settings and two outcomes give 16 observable frequencies
- [PASS] Idea 66: eight states, two settings and four outcomes give 64 observable frequencies
- [PASS] Idea 67 total: upside 4 + novelty 3 + data speed 4 + solo fit 5 = 16 of 20
- [PASS] Idea 67: 30.0 million megawatt-hours over a year of 8,760 hours is about 3,425 megawatts
- [PASS] Idea 67: a summer peak of 23,905 megawatts that is 23 percent above 2019 has risen by about 4,470 megawatts
- [PASS] Idea 67: a winter peak of 25,413 megawatts that is 45 percent above has risen by about 7,887 megawatts
- [PASS] Idea 68 total: upside 4 + novelty 3 + data speed 4 + solo fit 5 = 16 of 20
- [PASS] Idea 68: ten photons in 20 modes give 20,030,010 detection patterns
- [PASS] Idea 68: 49/64 is 0.766
- [PASS] Idea 68: 25/32 is 0.781
- [PASS] Idea 68: 7/12 is 0.583 and 5/9 is 0.556, a gap of 0.028
- [PASS] Idea 69 total: upside 4 + novelty 3 + data speed 5 + solo fit 5 = 17 of 20
- [PASS] Idea 69: the 2021 to 2024 yearly mean of extension notes is 2,651
- [PASS] Idea 69: 5,173 notes in 2026 is 1.95 times that mean
- [PASS] Idea 69: for hard entries, 2,722 against a mean of 1,148 is 2.37 times
- [PASS] Idea 69: 462 signers against a mean of 168 is 2.75 times
- [PASS] Idea 69: 321 newcomers of 462 signers is 69 percent
- [PASS] Idea 69: 1,144 notes by newcomers of 5,173 is 22 percent
- [PASS] Idea 69: 16,127 signed comments and formulas in 2026 is 1.69 times their 2021 to 2024 mean of 9,565
- [PASS] Idea 69: 878 signers of comments and formulas in 2026 is 1.85 times their mean of 475
- [PASS] Idea 70 total: upside 3 + novelty 2 + data speed 5 + solo fit 5 = 15 of 20
- [PASS] Idea 70: 1,359 matches of 1,500 testable entries is 90.6 percent
- [PASS] Idea 70: 1,359 plus 132 of 1,500 is 99.4 percent
- [PASS] Idea 70: 1,359 + 132 + 9 is 1,500
- [PASS] Idea 71 total: upside 3 + novelty 2 + data speed 5 + solo fit 5 = 15 of 20
- [PASS] Idea 71: 498 open rows of 1,222 is 40.8 percent
- [PASS] Idea 71: 219 open rows of 288 in one dossier is 76 percent
- [PASS] Idea 71: 4 in 30 of 498 open rows is about 66
- [PASS] Idea 72 total: upside 3 + novelty 3 + data speed 5 + solo fit 5 = 16 of 20
- [PASS] Idea 72: 18.1 percent is about four times the 4.55 percent a normal distribution gives
- [PASS] Idea 72: 143 of 527 properties moved, 27.1 percent
- [PASS] Idea 72: 75 of 215 is 34.9 percent
- [PASS] Idea 72: 68 of 312 is 21.8 percent
- [PASS] Idea 72: the ratio of those two shares is 1.60
- [PASS] Idea 72: single-technique ratio, 9 of 45 against 123 of 443, is 0.72
- [PASS] Idea 73 total: upside 3 + novelty 3 + data speed 5 + solo fit 5 = 16 of 20
- [PASS] Idea 73: 122 of 958 limits is 12.7 percent
- [PASS] Idea 73: 56 of 463 is 12.1 percent
- [PASS] Idea 73: 80 of 958 is 8.4 percent
- [PASS] Idea 73: 78 of 222 is 35.1 percent
- [PASS] Idea 73: 65 of 847 is 7.7 percent
- [PASS] Idea 73: 51 of 431 is 11.8 percent
- [PASS] Idea 73: 26 of 847 is 3.1 percent
- [PASS] Idea 73: 21 of 431 is 4.9 percent
- [PASS] Idea 74 total: upside 3 + novelty 2 + data speed 5 + solo fit 5 = 15 of 20
- [PASS] Idea 74: 326 of 610 abstracts is 53.4 percent
- [PASS] Idea 74: 20 of 326 is 6.1 percent
- [PASS] Idea 74: 158 of 610 is 25.9 percent
- [PASS] Idea 74: 18 of 357 is 5.0 percent
- [PASS] Idea 74: 6 of 253 is 2.4 percent
- [PASS] Idea 75 total: upside 2 + novelty 2 + data speed 5 + solo fit 5 = 14 of 20
- [PASS] Idea 75: 97 qubits over a forecast of 50.9 is a ratio of 1.91
- [PASS] Idea 75: 95 rows less 51 with a qubit count is 44
- [PASS] Idea 76 total: upside 3 + novelty 2 + data speed 5 + solo fit 5 = 15 of 20
- [PASS] Idea 76: 39 of 223 front pages is 17.5 percent
- [PASS] Idea 76: 179 of 223 is 80.3 percent
- [PASS] Idea 76: 33 of 179 is 18.4 percent
- [PASS] Idea 76: 85 of 223 is 38.1 percent
- [PASS] Idea 76: 160 of 184 is 87.0 percent
- [PASS] Idea 76: 33 of 40 read is 82.5 percent
- [PASS] Idea 76: 33 and 5 and 2 make the 40 read
- [PASS] Idea 76: 8 and 25 make 33
- [PASS] Idea 76: 25 of 33 is 75.8 percent
- [PASS] Idea 76: 5 of 32 is 15.6 percent
- [PASS] Idea 76: 26 of 33 is 78.8 percent
- [PASS] Idea 76: 7 and 33 make the 40 drawn
- [PASS] Idea 77 total: upside 2 + novelty 1 + data speed 5 + solo fit 5 = 13 of 20
- [PASS] Idea 77: 23 of 2,276 abstracts is 1.01 percent
- [PASS] Idea 77: 4 of 1,606 abstracts is 0.25 percent
- [PASS] Idea 77: the December share rose 4.06 times
- [PASS] Idea 77: 22,202 papers over 16,002 is 1.39
- [PASS] Idea 77: second half of 2026, 136 of 12,783 is 1.06 percent
- [PASS] Idea 77: 58 of 120 papers is 48.3 percent
- [PASS] Idea 77: 8 of 120 papers is 6.7 percent
- [PASS] Idea 77: 58 over 8 is 7.25
- [PASS] Idea 77: 22 of 2,404 abstracts is 0.92 percent
- [PASS] Idea 77: the purposes named in 58 papers, 38 research and 34 code, with 8 wording only
- [PASS] Idea 77: 58 and 8 declaring papers make 66
- [PASS] Idea 77: predictions met, 1 of 4 and 3 of 4, make 4 of 8
- [PASS] Idea 78 total: upside 3 + novelty 1 + data speed 5 + solo fit 5 = 14 of 20
- [PASS] Idea 78: 356 of 2,249 papers is 15.83 percent
- [PASS] Idea 78: 141 of 1,300 papers is 10.85 percent
- [PASS] Idea 78: the share rose by 4.98 points
- [PASS] Idea 78: 356 over 141 is 2.52
- [PASS] Idea 78: 109 of 762 papers is 14.30 percent
- [PASS] Idea 78: 276 of 1,751 papers is 15.76 percent
- [PASS] Idea 78: 100 of 964 papers is 10.37 percent
- [PASS] Idea 78: 276 over 100 is 2.76
- [PASS] Idea 78: 314 of 1,682 papers is 18.67 percent
- [PASS] Idea 78: 1,475 over 864 is 1.71
- [PASS] Idea 78: 276 papers over 259 names is 1.07
- [PASS] Idea 78: 259 names over 94 is 2.76
- [PASS] Idea 79 total: upside 3 + novelty 2 + data speed 5 + solo fit 5 = 15 of 20
- [PASS] Idea 79: 44 of 78 predictions is 56.4 percent
- [PASS] Idea 79: 41 of 70 is 58.6 percent
- [PASS] Idea 79: 3 of 8 is 37.5 percent
- [PASS] Idea 79: 36 of 62 is 58.1 percent
- [PASS] Idea 79: 41 and 3 make 44; 70 and 8 make 78
- [PASS] Idea 79: 22 of 29 is 75.9 percent
- [PASS] Idea 79: 16 of 23 is 69.6 percent
- [PASS] Idea 79: 71 of 112 is 63.4 percent
- [PASS] Idea 79: 28 of 37 is 75.7 percent
- [PASS] Idea 79: 0.221 less 0.201 is 0.020
- [PASS] Idea 79: 16 and 6 make 22; 23 and 6 make 29
- [PASS] Idea 79: 49 of 83 is 59.0 percent
- [PASS] Idea 79: 0.207 less 0.201 is 0.006
- [PASS] Idea 80 total: upside 3 + novelty 2 + data speed 5 + solo fit 5 = 15 of 20
- [PASS] Idea 80: 18 pages less 14 pages is 4 pages
- [PASS] Idea 80: 46 pages less 32 pages is 14 pages
- [PASS] Idea 80: 18 pages over 11 pages is 1.64
- [PASS] Idea 81 total: upside 3 + novelty 3 + data speed 5 + solo fit 5 = 16 of 20
- [PASS] Idea 81: 179.8 words less 157.1 words is 22.7 words
- [PASS] Idea 81: 15.02 percent over 5.53 percent is 2.72
- [PASS] Idea 81: 1,700 characters is 88.5 percent of 1,920
- [PASS] Idea 81: 179.8 words less 164.5 words is 15.3 words
- [PASS] Idea 81: 164.5 words less 144.4 words is 20.1 words
- [PASS] Idea 81: 174.3 words less 147.6 words is 26.7 words
- [PASS] Idea 81: 180.9 words less 160.9 words is 20.0 words
- [PASS] Idea 81: 144.4 words times 0.365 is 52.7 words
- [PASS] Idea 81: 179.8 words times 0.279 is 50.2 words
- [PASS] Idea 81: 12.01 percent over 5.61 percent is 2.14 times
- [PASS] Idea 81: 15.89 less 12.83, over 15.89 less 6.45, is 0.32
- [PASS] Idea 82 total: upside 3 + novelty 3 + data speed 5 + solo fit 5 = 16 of 20
- [PASS] Idea 82: a factor of 3 against a factor of 2.35 is 1.28 times too much for each magnitude lost
- [PASS] Idea 82: 921,472 sporadic meteors in 117,803 hours is 7.8 an hour
- [PASS] Idea 82: three of five predictions met is 60 percent
- [PASS] Idea 82: three of five and then three of three is six of eight predictions met, 75 percent
- [PASS] Idea 82: with one of two in the third look, seven of ten predictions met, 70 percent
- [PASS] Idea 82: 9,785 sporadic meteors of magnitude 0 against 3,938 of magnitude -1 is a ratio of 2.48
- [PASS] Idea 82: 3,938 of magnitude -1 against 1,612 of magnitude -2 is a ratio of 2.44
- [PASS] Idea 83 total: upside 3 + novelty 2 + data speed 5 + solo fit 5 = 15 of 20
- [PASS] Idea 83: 14.0 percent less 9.6 percent is 4.4 points
- [PASS] Idea 83: 5 promises among 123 statements is 4.1 percent
- [PASS] Idea 83: 1,000 of 7,010 papers a month is about 4.4 days of 31
- [PASS] Idea 83: 632 of 4,832 abstracts in October 2024 is 13.1 percent
- [PASS] Idea 83: 599 of 7,010 abstracts in October 2026 is 8.5 percent
- [PASS] Idea 83: one of four, two of three and one of three is four of ten predictions met, 40 percent
- [PASS] Idea 83: with two of two in the fourth look, six of twelve predictions met, 50 percent
- [PASS] Idea 83: with one of two in the fifth look, seven of fourteen predictions met, 50 percent
- [PASS] Idea 84 total: upside 3 + novelty 2 + data speed 5 + solo fit 5 = 15 of 20
- [PASS] Idea 84: 133 of 565 revised papers is 23.5 percent
- [PASS] Idea 84: 565 of 1,000 papers is 56.5 percent
- [PASS] Idea 84: 68 of 301 is 22.6 percent
- [PASS] Idea 84: 65 of 264 is 24.6 percent
- [PASS] Idea 84: 8 and 8 and 117 make 133
- [PASS] Idea 84: 301 and 264 make 565
- [PASS] Idea 84: 9.96 words less 9.49 is 0.47
- [PASS] Idea 84: 39 and 30 and 30 and 34 make 133
- [PASS] Idea 84: 39 of 133 is 29 percent
- [PASS] Idea 84: 30 of 133 is 23 percent
- [PASS] Idea 84: 39 of 565 revised papers is about 7 in 100
- [PASS] Idea 84: 30 of 565 revised papers is about 5 in 100
- [PASS] Idea 84: 39 of 69 is 1.1 standard deviations above an even split
- [PASS] Idea 85 total: upside 2 + novelty 2 + data speed 5 + solo fit 5 = 14 of 20
- [PASS] Idea 85: 7 of 17 is 41 percent
- [PASS] Idea 85: 17 of 4,832 is 0.35 percent
- [PASS] Idea 85: 587 of 4,832 is 12.1 percent
- [PASS] Idea 85: 3 of 17 is 18 percent
- [PASS] Idea 85: 7 of 14 is 50 percent
- [PASS] Idea 85: 7 and 5 and 5 make 17
- [PASS] Idea 86 total: upside 2 + novelty 2 + data speed 5 + solo fit 5 = 14 of 20
- [PASS] Idea 86: 7 of 10,746 is 0.65 in 1,000
- [PASS] Idea 86: 2 of 1,300 is 1.5 in 1,000
- [PASS] Idea 86: 1 of 4,832 is 0.2 in 1,000
- [PASS] Idea 86: the six samples make 10,746 papers
- [PASS] Idea 86: the marked papers make 7
- [PASS] Idea 87 total: upside 3 + novelty 2 + data speed 5 + solo fit 5 = 15 of 20
- [PASS] Idea 87: 847 and 827 and 738 revised papers make 2,412
- [PASS] Idea 87: 28 and 24 marked comments make 52
- [PASS] Idea 87: 21 and 3 and 21 admissions make 45
- [PASS] Idea 87: 2,412 over 45 is about 54
- [PASS] Idea 87: 21 of 847 is 2.5 in 100
- [PASS] Idea 87: 3 of 827 is 0.4 in 100
- [PASS] Idea 87: 21 of 738 is 2.8 in 100
- [PASS] Idea 87: 24 of 738 is 3.3 in 100
- [PASS] Idea 87: 28 of 1,674 is 1.67 percent
- [PASS] Idea 87: 561 of 1,674 is 33.5 percent
- [PASS] Idea 87: 15 and 9 that say where make 24
- [PASS] Idea 87: 57 and 7 typo notes make 64
- [PASS] Idea 87: 45 in 2,412 is about 1,900 in 100,000
- [PASS] Idea 88 total: upside 3 + novelty 1 + data speed 5 + solo fit 5 = 14 of 20
- [PASS] Idea 88: eleven months of 30 papers make 330
- [PASS] Idea 88: January to May, 3 and 1 and 1 and 1 and 1 make 7
- [PASS] Idea 88: June to November, 6 and 4 and 9 and 6 and 9 and 13 make 47
- [PASS] Idea 88: July to November, 4 and 9 and 6 and 9 and 13 make 41
- [PASS] Idea 88: 7 and 47 declaring papers make 54
- [PASS] Idea 88: 13 of 30 is 43 percent
- [PASS] Idea 88: 6 of 30 is 20 percent
- [PASS] Idea 88: 41 is more than three times 7
- [PASS] Idea 88: 54 and 1 and 1 and 1 read papers make 57 flagged
- [PASS] Idea 88: the tracker's August, 289 of 1,344, is 21.5 percent
- [PASS] Idea 88: the tracker's June, 95 of 1,256, is 7.6 percent
- [PASS] Idea 88: the tracker's September, 627 of 1,807, is 34.7 percent
- [PASS] Idea 88: the tracker's November, 667 of 1,650, is 40.4 percent
- [PASS] Idea 88: the tracker's rise from August to September is 13.2 points
- [PASS] Idea 88: the tracker's January to May, 257 of 5,893, is 4.4 percent
- [PASS] Idea 88: the tracker's July to November, 2,440 of 8,066, is 30.3 percent
- [PASS] Idea 88: a chance of 0.023 is about 1 in 43
- [PASS] Idea 88: June's miss, 7.71 percent less 95 of 1,256, is about 0.15 of a point
- [PASS] Idea 89 total: upside 3 + novelty 2 + data speed 5 + solo fit 5 = 15 of 20
- [PASS] Idea 89: hep-th, 372 of 666, is 55.9 percent
- [PASS] Idea 89: hep-ex, 11 of 94, is 11.7 percent
- [PASS] Idea 89: nucl-th, 24 of 169, is 14.2 percent
- [PASS] Idea 89: nucl-ex, 3 of 43, is 7.0 percent
- [PASS] Idea 89: the THEORY list pooled, 1,657 of 4,562, is 36.3 percent
- [PASS] Idea 89: the BENCH list pooled, 439 of 2,478, is 17.7 percent
- [PASS] Idea 89: the THEORY median is 28.6 percent
- [PASS] Idea 89: the BENCH median, 106 of 626, is 16.9 percent
- [PASS] Idea 89: the ratio of the medians is 1.69
- [PASS] Idea 89: mathematics, 4,560 of 8,490, is 53.7 percent
- [PASS] Idea 89: physics, 2,794 of 10,290, is 27.2 percent
- [PASS] Idea 89: mathematics more than doubled, 8,490 against 3,647
- [PASS] Idea 89: the stated probabilities add to 5.2
- [PASS] Idea 90 total: upside 3 + novelty 2 + data speed 5 + solo fit 5 = 15 of 20
- [PASS] Idea 90: research use in theory, 1,048 of 4,562, is 23.0 percent
- [PASS] Idea 90: research use on the bench, 130 of 2,478, is 5.2 percent
- [PASS] Idea 90: the research lead is 4.38
- [PASS] Idea 90: writing in theory, 1,250 of 4,562, is 27.4 percent
- [PASS] Idea 90: writing on the bench, 351 of 2,478, is 14.2 percent
- [PASS] Idea 90: the writing lead is 1.93
- [PASS] Idea 90: the code lead is 1.65
- [PASS] Idea 90: the literature-review lead is 3.22
- [PASS] Idea 90: quantum physics research use in November, 443 of 1,650, is 26.8 percent
- [PASS] Idea 91 total: upside 4 + novelty 2 + data speed 5 + solo fit 5 = 16 of 20
- [PASS] Idea 91: mathematics grew 2.22 times, 25,535 against 11,514
- [PASS] Idea 91: 14,021 extra mathematics papers
- [PASS] Idea 91: 11,636 extra acknowledging papers in mathematics
- [PASS] Idea 91: 11,636 of 14,021 is 83 percent
- [PASS] Idea 91: silent mathematics papers, 11,197 to 13,582, rose 21 percent
- [PASS] Idea 91: physics grew 1.39 times, 30,795 against 22,125
- [PASS] Idea 91: 6,183 of 8,670 extra physics papers is 71 percent
- [PASS] Idea 91: silent physics papers, 21,490 to 23,977, rose 12 percent
- [PASS] Idea 91: the top third grew 1.87 times the bottom third, 2.31 against 1.23
- [PASS] Idea 92 total: upside 4 + novelty 3 + data speed 5 + solo fit 5 = 17 of 20
- [PASS] Idea 92: 258 of 386 families is 66.8 percent
- [PASS] Idea 92: build-or-disprove families, 59 of 76 is 77.6 percent
- [PASS] Idea 92: prove families, 131 of 212 is 61.8 percent
- [PASS] Idea 92: the lead is 15.8 points
- [PASS] Idea 92: September families, 194 of 275 is 70.5 percent
- [PASS] Idea 92: December families, 11 of 12 is 91.7 percent
- [PASS] Idea 92: families naming a conjecture, 125 of 200 is 62.5 percent
- [PASS] Idea 92: the rest, 133 of 186 is 71.5 percent
- [PASS] Idea 92: the three kinds add up to 386
- [PASS] Idea 92: the three date groups add up to 386
- [PASS] Idea 92: expected predictions met, 3.75 of 6
- [PASS] Idea 93 total: upside 3 + novelty 2 + data speed 5 + solo fit 5 = 15 of 20
- [PASS] Idea 93: BB84 at 5 percent errors, 1 minus twice the binary entropy of 0.05, is 0.4272
- [PASS] Idea 93: 1,501 evaluations: one check plus two searches of 150 on five seeds
- [PASS] Idea 93: 750 random protocols
- [PASS] Idea 93: expected predictions met, 4.05 of 6
- [PASS] Idea 93: the referee test expected 3.70 of 5
- [PASS] Idea 94 total: upside 4 + novelty 3 + data speed 5 + solo fit 5 = 17 of 20
- [PASS] Idea 94: 34 of 560 statements is 6.1 percent
- [PASS] Idea 94: 330 of 560 statements is 58.9 percent
- [PASS] Idea 94: 59 of 560 statements is 10.5 percent
- [PASS] Idea 94: 494 of 497 files is 99.4 percent
- [PASS] Idea 94: the date groups of families with statements add up to 258
- [PASS] Idea 94: the two wording groups add up to 258
- [PASS] Idea 94: expected predictions met, 3.45 of 6
- [PASS] Idea 95 total: upside 3 + novelty 1 + data speed 5 + solo fit 5 = 14 of 20
- [PASS] Idea 95: BB84's range gains 1.409 points, from 11.003 to 12.412 percent
- [PASS] Idea 95: the six-state range gains 1.493 points, from 12.619 to 14.112 percent
- [PASS] Idea 95: at 11 percent errors the knob lifts BB84's rate by 0.0297
- [PASS] Idea 95: expected predictions met, 4.25 of 6

**TOTAL: 470 checks · 470 pass · 0 fail** — All checks pass — the survey is internally consistent.

## References

- **engine commit log** — The developers of an open-source chess engine (repository, read 19 December 2026). The commit history of the engine: 7,297 commits on the main line since 2008. Accepted changes to playing strength carry in their messages the results of the tests they passed: the stopping statistic, its bounds, and the wins, losses and draws, usually for a short and a long time control. Parsed by the AI drafter from the messages; no source file was read. *official-stockfish/Stockfish, GitHub, commit a7af0dc*

- **engine regression tests** — The developers of an open-source chess engine (wiki page, read 19 December 2026). A table of progression and regression tests: the development version against the last release, one thread, 60 seconds plus 0.6 per move, 60,000 games since late 2019 and 20,000 to 40,000 before, with the rating difference and its error for each date and the title of the commit tested. The page also lists the opening books used over the years. *official-stockfish/Stockfish wiki, ‘Progression / Regression Tests’ (Regression-Tests.md), GitHub*

- **winner’s curse in loops ’26** — Hu and Tang (2026). Treats the keep-if-better step of self-improving language-model systems as selection under measurement noise. In a preregistered study the final score on the selection set exceeded held-out accuracy by 13 to 20 points with 16 selection items and by 1 to 5 with 256. Seen only as a search-engine excerpt. *‘The Winner’s Curse in LLM Self-Improvement Loops: Selection Noise, Lock-in, and Acceptance Rules’, arXiv:2610.09239*

- **fishtest notes, read ’26** — Maintainers of a chess engine’s distributed testing framework (wiki, undated). The framework's notes for volunteers and developers. Changes are tested in two stages by a sequential test that stops as soon as it is confident. A section on the regression tests says they are run to track progress, and that they come out lower than the summed estimates of the patches because passing changes were picked for looking good, so their estimates are biased; because single estimates have wide error bars; and because a change picked on one opening book may score worse on another. Here it is the developers' own account of the gap this page measures. *fishtest wiki, ‘Fishtest FAQ’, section ‘Why is the regression test bad?’, read on a mirror of a copy of the wiki (github-wiki-see.page, ppigazzini/fishtest)*

- **Hu & Tang ’26** — Hu and Tang, preprint (arXiv, October 2026). Treats the keep-if-better step of self-improving language-model systems as selection under measurement noise. In loops where models rewrite their own instructions, the score on the items used for selection exceeded held-out accuracy by 13 to 20 points with 16 items and by 1 to 5 with 256; scoring on 64 items never used for selection removed the average bias in a loop's reported gain. Here it is the same effect, and the same cure, as the engine's ledger and yardstick. *L. Hu, Y. Tang, ‘The Winner’s Curse in LLM Self-Improvement Loops: Selection Noise, Lock-in, and Acceptance Rules’, arXiv:2610.09239 (2026)*

- **PDG database ’26** — Particle Data Group, 2026 edition (package fetched 20 December 2026). The database file shipped inside the group’s own Python package: every listed measurement of each particle property with its value, error bars, reference year, technique code and whether today’s average uses it. The drafter’s script read 26,478 measurements with error bars in 8,932 properties. Read by a script; no person opened it. *Python package pdg, version 2026.0, from the Python Package Index; file pdg.sqlite; licence CC BY 4.0; pdg.lbl.gov/api*

- **Not Normal ’16** — Not Normal: the uncertainties of scientific measurements (preprint, 2016). A study of about 41,000 measurements of 3,200 quantities from medicine, nuclear and particle physics and interlaboratory comparisons. It compares every pair of measurements of the same quantity and finds the error-normalised differences consistent with heavy-tailed Student-t distributions, often almost Cauchy, far from normal. In the part read, it compares pairs, not new measurements against earlier averages, and does not rank which quantities will shift. *arXiv:1612.00778*

- **idea reviews repo** — The authors of two studies of research ideas written by a language model and by experts (repository, read 19 December 2026). The released reviews of both studies: 337 expert reviews of 147 ideas before execution, with scores for novelty, feasibility, expected effectiveness, excitement and overall, and 181 reviews of the 43 ideas that were carried out, with reviewer names removed. The repository also holds the authors’ own scripts, one of which correlates scores before and after execution. Counted by the AI drafter from the files. *NoviScl/AI-Researcher, folders reviews_ideation and reviews_execution, GitHub, commit e5dd05a*

- **Si ’25 execution** — Si, Hashimoto and Yang (2025). An execution study: 43 expert researchers each carried out one randomly assigned idea, written either by experts or by a language model, and the projects were reviewed blind. Comparing scores before and after execution, the model’s ideas decreased significantly more on novelty, excitement, effectiveness and overall. Its contents list includes an appendix on the correlation between ideation and execution scores. Seen only as search-engine excerpts. *‘The Ideation-Execution Gap: Execution Outcomes of LLM-Generated versus Human Research Ideas’, arXiv:2506.20803*

- **Si ’24 ideation** — Si, Yang and Hashimoto (2024). A blind study with 104 researchers in language technology: 49 wrote research ideas and 79 reviewed ideas written by experts and by a language-model agent. Reviewers rated the model’s ideas as more novel; they scored slightly lower on feasibility, a gap the paper does not call conclusive. *‘Can LLMs Generate Novel Research Ideas? A Large-Scale Human Study with 100+ NLP Researchers’, arXiv:2409.04109*

- **sequence data repository, extension notes** — The OEIS data repository (commit of 19 December 2026). The public repository of the encyclopedia’s entries, one text file per sequence, including signed, dated notes that record when new terms were added and by whom. All 402,964 files were read by the drafter’s script, which found 64,393 such notes. Read by a script; no person opened it. *oeis/oeisdata, GitHub, commit 8946454, all of seq/, lines of type E*

- **encyclopedia’s AI rule** — The OEIS wiki (page undated). A page titled ‘Use of AI for OEIS Submissions is Forbidden’: the use of text-generating AI programs such as large language models in creating submissions is forbidden, as are bulk or serial submissions generated by an automated process. The site’s own rule. Seen only as a search-engine excerpt. *oeis.org/wiki, ‘Use of AI for OEIS Submissions is Forbidden’*

- **OEIS Open ’26** — Adamczewski (2026). A benchmark of 492 open conjectures about integer sequences from the OEIS, formalised in Lean by an earlier team; a model must prove a conjecture or its negation. With a cap of 50 dollars per attempt and minimal tools, the best model settled 147 of 492, about 30 percent; on a random subset of 100 with a cap of 200 dollars the best reached about 44 percent. Access to 476,000 arXiv papers and a more elaborate agent loop did not help. The author says the conjectures are of uncertain significance: one contributor proposed 37 percent of them and 47 percent of the sequences have no links or references. *‘OEIS Open: How many conjectures can language models turn into theorems?’, arXiv:2608.11941 (2026)*

- **sequence data repository** — The OEIS data repository (commit of 19 December 2026). The public repository of the encyclopedia’s entries, one text file per sequence, with comments, formulas and signed, dated notes. Every fourth directory was read by the drafter’s script: 100,921 sequences, of which 97,921 form the test set. Read by a script; no person opened it. *oeis/oeisdata, GitHub, commit 8946454*

- **maker’s spec data** — A maker of trapped-ion quantum computers (repository, read 19 December 2026). The data referenced in the maker’s product data sheets for its machines: for each machine and date, files for single- and two-qubit randomized benchmarking, memory, state preparation and measurement, and crosstalk, each with the circuits, the expected outputs, the survival counts and the raw outcome of every shot. A seller’s own data. Parsed by the AI drafter. *CQCL/quantinuum-hardware-specifications, GitHub, commit 59e68bb*

- **QCCD paper ’20** — Authors not captured (2020). The paper demonstrating the trapped-ion architecture with several gate zones. It runs randomized benchmarking in two zones separately and simultaneously, and reports that simultaneous two-qubit benchmarking strongly indicates that addressability and correlation errors are minimal, while noting that the method does not capture all possible crosstalk. Seen only as a search-engine excerpt. *‘Demonstration of the trapped-ion quantum-CCD computer architecture’, arXiv:2003.01293*

- **bio-creep simulation ’15** — Odem-Davis and Fleming (2015). A simulation study of serial non-inferiority trials: an experimental treatment is accepted by ruling out a defined loss against an active control, and serial use may lead to approved therapies with meaningfully reduced benefit, called bio-creep; the risk may be great even when the standard’s effect is constant across trials. Seen only as a search-engine excerpt. *‘A simulation study evaluating bio-creep risk in serial non-inferiority clinical trials for preservation of effect’, PubMed Central PMC4454354*

- **Sinatra ’16** — Sinatra, Wang, Deville, Song and Barabási (2016). Finds that impact, measured by citations, is distributed randomly within a scientist’s sequence of publications: the highest-impact work can be anywhere in the sequence with the same probability. A model with one stable quality factor per scientist times a random potential per project then predicts career impact. Seen only as search-engine excerpts of the paper and its press coverage. *‘Quantifying the evolution of individual scientific impact’, Science 354, aaf5239 (2016), doi:10.1126/science.aaf5239*

- **IMO star-count tables** — An international organisation of meteor observers (document undated). Instructions and tables for finding the limiting magnitude. Observers count the stars inside set fields and convert the count with a table, at the start of a watch and every 30 to 45 minutes, using at least two fields above 40 degrees elevation. The document says the value is specific to each observer and tells each person to record only their own. It does not mention the Moon. *International Meteor Organization, ‘Determination of the limiting magnitude’, file LM_Tables.pdf*

- **moonlight model code** — Developers of an open simulator for a spectrograph survey (repository, read 19 December 2026). A function that codes the 1991 model of scattered moonlight by Krisciunas and Schaefer: the brightness the Moon adds to a patch of sky, from the Moon’s phase, its height, the height of the patch, the angle between them and the atmospheric extinction. The AI drafter read the function and used the same formula. *desihub/specsim, file specsim/atmosphere.py, function krisciunas_schaefer, GitHub*

- **MetFns tables** — The author of an R package for visual meteor data (2014 and 2018). Version 1.0 of the package ships yearly rate tables from the Visual Meteor Database for 27 years between 1984 and 2011, with 2003 absent; each row has an observer code, a site code, a date, a limiting magnitude and meteor counts. Version 3.2.2 ships one table for 2015. The tables were loaded and analysed once by the AI drafter. *MetFns, ‘Analysis of Visual Meteor Data’, GitHub mirror cran/MetFns, tags 1.0 (27 September 2014) and 3.2.2 (13 October 2018)*

- **Pisot sequences ’16** — Ekhad, Sloane and Zeilberger (2016). A decision method, with software, that searches for a linear recurrence for a Pisot sequence and then proves or disproves that it holds for all terms. It credits Guy’s strong law of small numbers, records a recurrence that holds from term 4 to term 15,888 and fails at 15,889, and cites a pair of sequences that agree for more than 777 trillion terms. By the automated reader’s account it gives no statistics on how often or how late look-alike sequences part. *‘Automated Proofs (or Disproofs) of Linear Recurrences Satisfied by Pisot Sequences’ (2016), author’s copy at neilsloane.com/doc/pisot.pdf, read from a web archive*

- **sequence data repository, all files** — The OEIS data repository (commit of 19 December 2026). The public repository of the encyclopedia’s entries, one text file per sequence, with its displayed terms. Every file was read by the drafter’s script: 402,964 files, of which 335,709 entries form the test fold. Read by a script; no person opened it. *oeis/oeisdata, GitHub, commit 8946454, all of seq/*

- **LHC limits meta-analysis ’26** — Sahin and Özcan (2026). A test of whether the expected-limit bands on exclusion plots from searches at the Large Hadron Collider are calibrated: 55 publications from 2020 to 2025 with nearly 400 plots. One experiment agrees with the nominal coverage; the other’s observed limits fall inside the bands more often than stated. It does not compare limits with later measurements of the same quantity. *‘An Updated Meta-Analysis of LHC Exotic Physics Results’, arXiv:2611.24065*

- **sequence data repository, names and terms** — The OEIS data repository (commit of 19 December 2026). The public repository of the encyclopedia’s entries, one text file per sequence, with each entry’s name and displayed terms. All files were read by the drafter’s script, which found 1,509 entries, outside three development directories, whose whole name is ‘Partial sums of’ or ‘First differences of’ another entry. Read by a script; no person opened it. *oeis/oeisdata, GitHub, commit 8946454, all of seq/, names and displayed terms*

- **editor’s consistency page** — An OEIS editor’s wiki page (undated). A list of database searches that suggest changes of some sort, such as misspellings and missing keywords, with a section on semi-automated tests run on a copy of the database. A page on the site’s own wiki. Seen only as a search-engine excerpt. *oeis.org/wiki, a user page titled ‘Consistency’*

- **journal article repository** — The eLife article repository (commit of 18 December 2026). The public repository of the journal’s articles, one file per article version, with decision letters, referee reports and author replies marked as separate parts. It lists 19,795 articles; 1,500 drawn at random were read by the drafter’s script. Read by a script; no person opened it. *elifesciences/elife-article-xml, GitHub, commit bd45458*

- **author promises ’26** — Chen and Gurevych (2026). An audit of the promises authors make to reviewers at two computing conferences: 84,739 promises in 7,192 papers at one and 4,320 in 1,050 at the other. About 24 and 27 percent were not kept; missing experiments or comparisons were the largest group of unkept promises. A language-model pipeline found and checked them. By the automated reader’s account the paper tracks only what authors promised: it does not analyse requests they declined or treat reviews as a source of open questions. *‘Commitment Checklist: Auditing Author Commitments in Peer Review’, arXiv:2603.00003 (2026)*

- **Lorenz atlas** — The author of a public light pollution atlas (pages and data read 19 December 2026). A world atlas of artificial night-sky brightness at the zenith, described by its author as a re-calculation of an earlier atlas with recent satellite data: not based on direct measurements, but estimated with a model of light transfer, extinction and scattering from satellite images of ground lights, at a resolution of 1/120 degree. Data tiles for 2016 to 2025 sit in the author’s repository; the AI drafter decoded the 2016 tiles with the formula in the page’s own code. *D. Lorenz, Light Pollution Atlas, GitHub repository djlorenz/djlorenz.github.io, commit afb94a2*

- **Kyba ’13** — Kyba, Wagner, Kuechly and colleagues (2013). Tests naked-eye citizen reports of star visibility from 2009 to 2012 against a satellite map and the 2001 world atlas. A single report has a standard deviation of 1.2 magnitudes; the atlas overestimates sky brightness in the very centre of large cities, and observed skies were somewhat darker than it predicted. Reports were limited to times when the Moon had set. *‘Citizen Science Provides Valuable Data for Monitoring Global Night Sky Luminance’, Scientific Reports 3, 1835 (2013), doi:10.1038/srep01835*

- **Krisciunas ’97** — Krisciunas (1997). Night-sky brightness measured at Mauna Kea from September 1985 to August 1996, spread over a whole sunspot cycle. Yearly averages in the visual band ranged from 21.287 to 21.906 magnitudes per square arcsecond, and after correction to the zenith the airglow component varied by a factor of about 4.5 over the cycle. *‘Optical Night-Sky Brightness at Mauna Kea over the Course of a Complete Sunspot Cycle’, arXiv:astro-ph/9706111*

- **IMO observing page** — An international organisation of meteor observers (page undated). Instructions for visual meteor observers. An observer must record the limiting magnitude and any change to it, defined as the faintest star near the zenith visible to the naked eye and found by counting stars in predefined fields, at the start of a watch and every 30 to 45 minutes. The page calls it a quantity specific to the observer and says other observers at the same site will often get different values. *International Meteor Organization, ‘The Observation’, visual observation of major showers*

- **GFZ press ’23** — A research centre’s press office (January 2023). A news item on a 2023 study in Science. It reports 51,351 naked-eye observations from 19,262 locations between 2011 and 2022, a rise in sky brightness of about 9.6 percent a year overall, 6.5 percent in Europe and 10.4 percent in North America, and satellite measurements at the same locations falling by 0.3 and 0.8 percent a year. Most participants were in North America and Europe. *GFZ German Research Centre for Geosciences, news item on ‘Citizen scientists report global rapid reductions in the visibility of stars from 2011 to 2022’, Science (2023), doi:10.1126/science.abq7781*

- **the earlier dossiers’ ledgers** — Fifteen public dossier repositories by the same author (fetched 20 December 2026). The claim ledgers of the author’s earlier dossiers, one file per repository, each row carrying a claim, a type and a status. The drafter’s script read 1,222 rows with a status and counted 498 as open. Read by a script; no person opened them for this count. *github.com/m4gr4th34, fifteen dossier repositories, file claim_ledger.csv in each, latest commits on 20 December 2026*

- **POPPER ’25** — Huang, Jin, Li, Li, Candès and Leskovec (2025). An agentic framework that validates free-form hypotheses by designing and running a sequence of falsification experiments with control of the false-positive rate, demonstrated in six domains. Seen only as search-engine excerpts. *‘Automated Hypothesis Validation with Agentic Sequential Falsifications’, arXiv:2502.09858*

- **AutoDiscovery ’25** — Agarwal, Majumder, Adamson, Chakravorty, Gavireddy, Parashar and colleagues (2025). A system for open-ended discovery that is given a collection of datasets and no research question, and chooses what to explore by how much a result shifts a language model’s beliefs. It was evaluated on 21 real-world datasets, all drawn from existing benchmarks; the agent does not find its own data. *‘AutoDiscovery: Open-ended Scientific Discovery via Bayesian Surprise’, arXiv:2507.00310*

- **Rdatasets index** — The maintainer of a public collection of datasets from R packages (2026). An index file listing 3,648 datasets from 104 R packages, with rows and columns for each: 813 have at least 1,000 rows, 187 at least 10,000 and 24 at least 100,000; the median is 150 rows. The package holding the meteor observers’ tables is not listed. The file was loaded and counted once by the AI drafter. *Rdatasets, file datasets.csv, GitHub repository vincentarelbundock/Rdatasets, commit 1dcc2bf (read 19 December 2026)*

- **Olivo ’18** — Olivo and Grosshans (2018). A study of how well extra photons can help a linear-optical Bell measurement. It proves an upper bound for one class of interferometers and reports a numerical optimiser started from random unitaries: 1/2 with no extra photons, 5/8 with two single photons, 3/4 with four, still 3/4 with six after more than 10,000 runs, and 5/9 for one three-photon helper state where a hand-built scheme gives 7/12. It notes a known construction giving 25/32 with twelve single photons, says eight single photons (predicted 49/64) were computationally out of reach, and says its figure of merit is not reliably aligned with the true success probability. *‘Investigating the optimality of ancilla-assisted linear optical Bell measurements’, arXiv:1806.01243 (2018)*

- **arXiv listing ’26** — arXiv’s public query interface, queried 27 December 2026. Every abstract whose text contains AI scientist, research agent, research agents, autonomous research, automated scientific discovery or autonomous scientific discovery, with its date of first posting. The drafter’s script kept the 610 first posted in 2026 and counted fixed word patterns in them. Read by a script; no person read any abstract. *export.arxiv.org/api/query, abstracts only; script and printed output in ideas/first-looks*

- **self-editing agents ’26** — Wen and colleagues (2026). A method in which research agents edit their own prompts, skills and code and keep an edit only when separate runs confirm the gain. The abstract reports a rise in the share of benchmark tasks resolved and, beside it, a flat control given equal steps that reached a lower share. Cited here as an example of a matched control stated in an abstract. *‘Recursive Autonomous Science through Self-Improving Agent Harnessing’, arXiv:2612.33746*

- **QEC experiments list ’26** — Awesome Quantum Computing Experiments, public list (state of 23 December 2026). A hand-curated table of 95 quantum error-correction experiments from 1998 to 2026 with year, code parameters, platform and, for 51 rows, the total number of qubits involved. The drafter’s script took the running record by year and fitted a line to 2011 to 2023. Read by a script; no person checked the rows. *github.com/francois-marie/awesome-quantum-computing-experiments, file data/qec_exp.csv, commit 629fd87, MIT licence*

- **QEC progress review ’25** — Le Régent (2025). The review behind the public list. It fits exponential trends to the largest qubit counts by platform and gives approximate doubling times of 1.4 years for neutral atoms, 2.6 for superconducting circuits and 5.0 for ion traps. Seen only as search-engine excerpts; no held-out test appears in the part seen. *‘Awesome Quantum Computing Experiments: Benchmarking Experimental Progress Towards Fault-Tolerant Quantum Computation’, arXiv:2507.03678*

- **AI notes release ’26** — A public repository of research notes written by an AI system (state of 22 December 2026). 223 folders of notes on cryptography, complexity and related mathematics, each with a front page and many with proofs in the Lean proof checker; the repository's own front page calls them rough notes shared as they are. The drafter's first script read every front page and counted headings and words; in the second look the AI drafter read headings and passages from 40 front pages drawn at random. No person read them. *github.com/anthropics/crypto-notes, commit a9d52cd, files notes/*/README.md; scripts and printed output in ideas/first-looks*

- **outside review ’26** — A cryptography consultancy's review of the release (23 December 2026). A review whose authors say they went through all the notes, papers and Lean statements. It argues that the volume and the proof labels outpace what the proofs establish, describes ten worst cases, and grants that some pure-mathematics notes check out. Its director later said the review relied heavily on AI agents and that he validated the results himself. A company blog: one party's account. The page was read on 27 December 2026 and could not be opened by the automated reader on 31 December. *symbolic.software/blog/2026-12-23-anthropic-crypto-dump/*

- **press on the review ’26** — The Next Web, article of 24 December 2026 on the consultancy's review. A press report of the outside review. It says the review does not claim that the Lean checks failed, that its complaint is that some proofs cover less than their titles suggest, and that many of the limits the review lists come from the notes' own documents, which readers who see only the titles would miss. Page fetched once by an automated reader (a stored copy); no person read it. *thenextweb.com/news/claude-cryptography-notes-review-symbolic-software*

- **arXiv counts ’26** — arXiv's public query interface, queried 27 December 2026. Monthly counts of papers in the category quant-ph by date of first submission, and of those whose abstract contains language model, LLM, AI agent, AI-assisted or AI scientist. The drafter's script asked for 48 counts. Read by a script; no person read any abstract. *export.arxiv.org/api/query, counts only; script and printed output in ideas/first-looks*

- **paper text draw ’26** — arXiv's export site, source text of 240 papers, fetched 30 December 2026. The drafter's second look: 120 quant-ph papers drawn at random from each of December 2025 and December 2026, their TeX source or PDF text searched for tool words, at most five passages per paper kept and read once by the AI drafter by labels written first. The passages are not published because acknowledgements name people; the list of papers and the labels are. The interface's rate limit stopped the first run after the 2026 half; the 2025 half was fetched later at half the pace. *export.arxiv.org/src; script, printed output, sample list and labels in ideas/first-looks*

- **AI use tracker ’26** — Epoch AI, AI use in research explorer and its documentation (page dated 8 December 2026). A tracker that searches the full text of arXiv preprints since January 2023 for AI keywords and has a language model decide whether the authors acknowledge using one; by its documentation a reviewer agreed with 226 of 238 decisions, and using a language model as a research method counts while only studying one does not. Its pages give the shares in charts; the figures are in a data file. It matters here because it is the same measurement at full scale. *epoch.ai/data/ai-research-use and epoch.ai/data/ai-research-use-documentation*

- **arXiv author lists ’26** — arXiv's public query interface, queried 28 December 2026. For each October from 2019 to 2026, every paper in the category quant-ph by date of first submission, 9,653 in all, with the number of authors listed on each. The drafter's script kept only the count per paper. Read by a script; no person read any paper. *export.arxiv.org/api/query; script and printed output in ideas/first-looks*

- **solo papers by field ’26** — Contaldi, a preprint on the growth of arXiv (October 2026). By its abstract: arXiv submissions outside computer science have run 17 percent above trend since December 2025, a break dated between December 2025 and February 2026; solo-authored papers rose 70 percent within a year in mathematics and in condensed matter, with no such rise in experimental particle physics; the timing is called coincident with agentic AI, not proven causal. An AI model did the data work and the first draft under the author's direction. Abstract read by an automated reader; no person read it. *‘Is the arXiv Apocalypse upon us? A break in preprint growth coincident with agentic AI’, arXiv:2610.34449, section on single-author papers*

- **this dossier's cards ’26** — This repository, as of 28 December 2026 before idea 78 was added. The 23 idea files that carry a card. Each card records how many predictions were written before the first look and how many were met; each idea carries the drafter's four scores. Read by a script; no person re-read the cards. *ideas/idea-NNN.json in this repository; script and printed output in ideas/first-looks*

- **Sehwag et al. ’26** — Sehwag, Lau, Oskouie and fourteen others, preprint (arXiv, April 2026). A benchmark of 405 tasks from recent empirical studies in 33 sub-fields of physics, biology and chemistry. Models predict the outcome 14 to 26 percent of the time and human experts about 20. Models' accuracy stays near 20 percent however confident they are, while experts' accuracy rises from about 5 to about 80 percent with how predictable they judge an outcome. Here it is the outside measure of the same weakness. *U. M. Sehwag et al., ‘SciPredict: Can LLMs Predict the Outcomes of Scientific Experiments in Natural Sciences?’, arXiv:2604.10718 (2026)*

- **arXiv page counts ’26** — arXiv's public query interface, queried 29 December 2026. For each October from 2019 to 2026, every paper listed in quant-ph by date of first submission whose home category is quant-ph, 7,096 in all, and the page count typed in its comment field where one is given. Read by a script; no person read any paper. *export.arxiv.org/api/query; script and printed output in ideas/first-looks (idea 80)*

- **length and model use ’25** — A dissertation chapter on language models in scientific writing (2025). In the excerpt seen, computer science papers on arXiv below the median length showed more model-modified sentences in their abstracts than longer ones by September 2024, 22.0 against 19.3 percent. Seen only as a search excerpt; the page was not opened. *‘Computational Approaches to Understanding Large Language Model Impact on Writing and Information Ecosystems’, arXiv:2506.17467, section on paper length*

- **arXiv abstract lengths ’26** — arXiv's public query interface, queried 29 December 2026. For each October from 2019 to 2026, every paper listed in quant-ph by date of first submission whose home category is quant-ph, 7,096 in all, and the length of its abstract in characters and words, with runs of white space counted once. Read by a script that kept only the lengths; no person read any abstract. *export.arxiv.org/api/query; scripts and printed output in ideas/first-looks (idea 81)*

- **Akpinar et al. ’26** — Akpinar, Avula, Lee, Dang, Razat and Murdock, preprint (arXiv, January 2026). A survey experiment on whether readers trained in machine learning can tell human-written abstracts from model-written ones. Its appendix on the texts reports human-written abstracts averaging about 189 tokens, model-generated ones about 175 and model-rewritten ones about 143, the model versions more alike in length, under a guideline of 150 to 200 words. Here it counts against the bet: models asked for an abstract did not pad it. *N.-J. Akpinar, S. Avula, C. J. Lee, B. Dang, K. Razat, V. Murdock, ‘LLM or Human? Perceptions of Trust and Information Quality in Research Summaries’, arXiv:2601.15556 (2026), Appendix A.1*

- **ZHR formula ’02** — Authors of a 2002 study of weak meteor showers. In the excerpt seen, the zenithal hourly rate is the count times a cloud factor times the population index raised to 6.5 less the limiting magnitude, divided by the effective time and the sine of the radiant’s height. Seen only as a search excerpt; the page was not opened. *‘An artificial meteors database as a test for the presence of weak showers’, arXiv:astro-ph/0201023*

- **IMC slides ’13** — A talk at a meteor conference (2013). In the excerpt seen, typical values of the population index: 2.0 in the centre of streams, 2.5 in their outer regions, 3.0 for sporadic meteors. Seen only as a search excerpt; the file was not opened. *International Meteor Conference 2013, Poznan, slides s533.pdf on imo.net*

- **MetFns rate tables** — The author of an R package for visual meteor data (2014). Yearly rate tables from the Visual Meteor Database for 27 years between 1984 and 2011: each row has an observer code, a site, a date and time, an effective time, a cloud factor, a limiting magnitude and the number of sporadic meteors counted. Loaded and analysed once by the AI drafter’s script; no person read them. *MetFns, ‘Analysis of Visual Meteor Data’, version 1.0, GitHub mirror cran/MetFns; script and printed output in ideas/first-looks (idea 82)*

- **arXiv cs.LG abstracts ’26** — arXiv’s public query interface, queried 29 December 2026. For October of 2018, 2020, 2022, 2024 and 2026, the first 1,000 papers listed in cs.LG in order of submission, and their abstracts. The interface reported 1,241, 2,897, 3,267, 4,832 and 7,010 papers for those months. Read by a script; no person read any paper. *export.arxiv.org/api/query; script and printed output in ideas/first-looks (idea 83)*

- **arXiv quant-ph titles ’24** — arXiv’s public query interface, queried 30 December 2026. The first 1,000 papers listed in quant-ph submitted from 1 October 2024, in order of submission: for each, the latest version's title, its version number and whether a journal reference is given; and for the 565 with two or more versions, the title of version 1. The interface reported 3,771 papers for October to December 2024. Read by a script; no person read any title. *export.arxiv.org/api/query; script and printed output in ideas/first-looks (idea 84)*

- **arXiv cs.LG versions ’24** — arXiv’s public query interface, queried 30 December 2026. Every paper listed in cs.LG submitted in October 2024 (4,832): the abstract and comment field of the latest version, and, for the 2,496 with two or more versions, of version 1. Read by a script; no person read any paper and no link was opened. *export.arxiv.org/api/query; script and printed output in ideas/first-looks (idea 85)*

- **arXiv twin notices ’16–’24** — arXiv’s public query interface, queried 30 December 2026. Every paper listed in quant-ph and in cs.LG submitted in October of 2016, 2020 and 2024 (10,746 in all): the abstract and comment field of the latest version, searched by a script for five families of fixed wording. No person read any paper; the seven marked papers are listed by number only. *export.arxiv.org/api/query; script, printed output and the list of marked papers in ideas/first-looks (idea 86)*

- **arXiv revision comments ’24** — arXiv’s public query interface, queried 30 December 2026. The first 1,500 papers listed in each of quant-ph, cs.LG and math.CO submitted from 1 October 2024, in order of submission: for each, the version number and the comment field of the latest version. A script sorted the comments of the 2,412 revised papers by fixed wording; the AI drafter then read the 52 it marked as admitting an error. No person read any of them. *export.arxiv.org/api/query; scripts, printed output, the list of marked papers and the labels in ideas/first-looks (idea 87)*

- **Barkallah et al. ’26** — S. Barkallah, L. Bailey, K. Wen, M. Abouzaid and T. Ma, preprint (2026). Proposes a format that splits a written proof into self-contained modules which a language model checks one by one, and releases a test set built from arXiv mathematics papers whose authors later corrected errors, found through update comments that mention fixing a flawed lemma, theorem or proposition. It matters here because it is the same way of finding labelled errors, already in use for mathematics. *arXiv:2605.20531*

- **Zhang & Abernethy ’25** — T. M. Zhang and N. F. Abernethy, preprint (2025). Proposes using language models to check manuscripts for critical errors and tests them on papers withdrawn from arXiv, using the authors' withdrawal comments as the record of what was wrong. It matters here because withdrawn papers are the other published source of author-labelled errors; revisions that stay up are the larger pool this idea counts. *arXiv:2505.23824*

- **monthly text draw ’26** — arXiv's export site, source text of 330 papers, fetched 31 December 2026. The drafter's look: 30 quant-ph papers drawn at random (seed 88) from each month of January to November 2026 by first submission date, their TeX source or PDF text fetched at one request every 6.5 seconds, passages near a tool word kept when they matched a net for declaration-like wording, and the 57 flagged papers read once by the AI drafter by labels fixed in an earlier look. The passages are not published because acknowledgements name people; the list of papers and the labels are. *export.arxiv.org/src; script, printed output, sample list and labels in ideas/first-looks (idea-088-*)*

- **Epoch monthly file ’26** — Epoch AI, “AI use in research”, data file ai_research_use_monthly.csv, read 31 December 2026. A research group's tracker of preprints that acknowledge language-model use. The file gives, for each field, subfield and month, the papers examined and the papers acknowledging use. Its quant-ph rows report 40 of 1,184 for December 2025 and, for 2026, 36 of 976, 25 of 947, 34 of 1,292, 69 of 1,320, 93 of 1,358, 95 of 1,256, 182 of 1,517, 289 of 1,344, 627 of 1,807, 675 of 1,748 and 667 of 1,650 for January to November. The rows were first read through an automated reader that returns a small model's answer about the file, asked for twice with the same digits both times; the file was then downloaded directly and all twelve rows matched. No person opened the file. *epoch.ai/data/ai_research_use_monthly.csv*

- **two Decembers ’25–’26** — arXiv's export site, source text of 240 papers, fetched 30 December 2026. The dossier's earlier look (idea 77, 30 December 2026): 120 quant-ph papers drawn at random from each of December 2025 and December 2026, their text searched for tool words and the kept passages read once by the AI drafter. It found a statement that an AI tool helped make the paper in 8 of 120 and 58 of 120. It frames the months drawn here and supplied the labelled papers on which this look's net was tried. *export.arxiv.org/src; script, printed output, sample list and labels in ideas/first-looks*

- **Epoch file by field ’26** — Epoch AI, “AI use in research”, data file ai_research_use_monthly.csv, downloaded 31 December 2026. A research group's tracker of preprints that acknowledge language-model use. The file gives, for each field, arXiv category and month, the papers examined and the papers acknowledging use; a model decides, and a paper is filed under its primary category. For November 2026 it reports 4,560 of 8,490 for mathematics, 2,794 of 10,290 for physics, 372 of 666 for hep-th and 11 of 94 for hep-ex. Downloaded once (sha256 begins 5824d5107344f546) and read by the drafter's script; no person opened the file. *epoch.ai/data/ai_research_use_monthly.csv*

- **maths acknowledgements ’26** — Epoch AI, T. Abrishami, data insight on mathematics preprints (18 September 2026). Reports that 25 percent of mathematics preprints on arXiv acknowledged AI use in August 2026, up from 4 percent in April, and that papers with at least one author who published regularly before 2023 stayed within 1.5 percentage points of the overall rate each month. A model classifies the acknowledgements; the page reports 93 percent agreement in a human review of 200. Page fetched once by an automated reader (a stored copy); no person read it. *epoch.ai/data-insights/math-preprints-disclosed-ai-use*

- **Epoch file by use ’26** — Epoch AI, “AI use in research”, data file ai_research_use_cases_monthly.csv, downloaded 31 December 2026. A research group's tracker of preprints that acknowledge language-model use, sorted by what the tool is said to have been used for: research, writing, literature review, code and computation, other, unstated. One row per field, arXiv category, use and month; a paper reporting several uses counts under each; a model does the sorting. For November 2026 it reports research use in 3,339 and writing in 3,510 of 8,490 mathematics papers. Downloaded once (sha256 begins 593e739802189922) and read by the drafter's script; no person opened the file. *epoch.ai/data/ai_research_use_cases_monthly.csv*

- **OpenAI maths release ’26** — OpenAI, public repository “math”, state of 31 December 2026 (commit a2bbc6f). A company's release of mathematics manuscripts written by an unnamed internal AI model: by its own front page, 821 manuscripts in 386 result families, “at different stages of verification”, best read as “raw research data”, with about 42 percent of top-line results formalized in the Lean proof checker. Its table of contents marks a family with a Lean link when a note on a machine-checked proof exists for it. The drafter's script read the table of contents once (sha256 begins 900a968e8e09cd6b) and counted the marks; the front page and five of the Lean notes were read through a reader. No proof was run and no person opened the files. *github.com/openai/math, commit a2bbc6fd79ca59f967fa6599169d1e688ca75185, files README.md, CONTENTS.md, lean/docs/387.md to 391.md; script and printed output in ideas/first-looks*

- **Checked-claims list ’26** — Cairn Commons, “Open problems solved by AI: the running list”, updated 30 December 2026. A running public list of open problems that AI systems are said to have settled, with a column for how each was checked (a Lean proof, an outside replay, an expert reading). The page says it was drafted with AI. Read once through an automated reader in a stored copy; it is used here only as an example that readers now ask of each claim how it was checked. *cairn-commons.com/guides/open-problems-solved-by-ai*

- **QICS solver ’24** — He, Saunderson and Fawzi (2024), and the solver's documentation (version 1.1.3). An open interior-point solver written in Python for optimisation problems from quantum information, with a cone made for quantum key distribution rates; it can be installed with one command. The paper was seen as a search excerpt and the documentation pages and the package's own help text were read; the solver was then installed and run by the drafter's scripts. No person read them. *‘QICS: Quantum Information Conic Solver’, arXiv:2410.17803; qics.readthedocs.io*

- **Winick ’18** — Winick, Lütkenhaus and Coles (2018). A numerical method for the asymptotic secret key rate of finite-dimensional key distribution protocols. Step one approximately finds the best attack; step two linearises about it and solves a dual problem, so that every output is a valid lower bound on the key rate even if step one misses the optimum. In three examples, a detector with mismatched efficiencies, a Trojan-horse attack and a phase-coherent protocol, it gave higher key rates than earlier analyses. Finite key lengths are left for future work, and very large problems may take days. *‘Reliable numerical key rates for quantum key distribution’, Quantum (2018), arXiv:1710.05511*

- **Key-rate design patent** — United States patent 12689503, “Method for determining a quantum communication setup, quantum communication setup, computer program, and data processing system”. A patent describing a procedure that designs key distribution setups step by step: a component is added, the maximum key rate of the resulting setup is computed, and a reward is adjusted by how that rate compares with the last. Seen only as a search excerpt; it is cited to show that designs scored by key rate exist. *image-ppubs.uspto.gov, patent 12689503*

- **Automated DIQKD design ’22** — Authors of “Automated design of quantum optical experiments for device-independent quantum key distribution” (2022). A preprint in which an algorithm designs an optical circuit for device-independent key distribution and is scored by key rate; its excerpt reports a circuit that reaches a given rate at a slightly lower detection efficiency than a reference circuit. Seen only as a search excerpt. *arXiv:2209.06468*

- **Checked statement files ’26** — OpenAI, public repository “math”, its Lean pages and comparator statement files, state of 31 December 2026 (commit a2bbc6f). For each result family with a machine-checked part the release has a page with a table headed Comparator links, and each row links a Lean file that states a theorem with its proof left out; a short README says these are to be verified with the Lean community's comparator tool. The drafter's scripts fetched 259 pages and 502 statement files once and counted text in them. One page's layout was read before the guesses; the README and the outline of the largest file were read after the count. No proof was run, no statement was compared with a paper, and no person opened the files. *github.com/openai/math, commit a2bbc6fd79ca59f967fa6599169d1e688ca75185, lean/docs/ and lean/ComparatorChallenges/; scripts and printed output in ideas/first-looks*

- **Kraus ’05** — Kraus, Gisin and Renner (2005). A study of key distribution protocols with one-way classical communication. Its abstract says that full security can be proven by considering only collective attacks, gives computable lower and upper bounds on the secret key rate that involve only entropies of two-qubit states, and reports for the BB84, six-state and B92 protocols that the first classical step the two parties should apply is to add noise. The abstract gives no error-rate figures; the body was not read. *‘Lower and upper bounds on the secret key rate for QKD protocols using one-way classical communication’, Physical Review Letters 95, 080501; arXiv:quant-ph/0410215; doi:10.1103/PhysRevLett.95.080501*

- **Renner ’05** — Renner, Gisin and Kraus (2005). A technique for proving the security of key distribution protocols by direct information-theoretic arguments. Its abstract reports for the BB84, six-state and B92 protocols with one-way error correction that performance increases if one party adds noise to the measurement data before error correction, which makes the protocols more robust against noise in the channel. The abstract gives no error-rate figures; the body was not read. *‘An information-theoretic security proof for QKD protocols’, Physical Review A 72, 012332; arXiv:quant-ph/0502064*

- **Arlt ’25** — Arlt, Gu and Krenn (2025). Describes AI-Mandel, an LLM agent that forms quantum-physics ideas from the literature and turns them into experiment designs with a domain-specific design tool. Its abstract reports ideas and follow-up papers but no laboratory run, which is the gap this idea aims at. *‘Towards autonomous quantum physics research using LLM agents with access to intelligent tools’, arXiv:2511.11752, submitted 13 Nov 2025 (preprint)*

- **Quandela ’26** — Quandela (vendor page, read December 2026). The company’s cloud page lists Belenos, 12 photons in 24 modes, as available now on a freemium plan with time-based pricing, and lists two more machines as coming in early 2027. A vendor’s own description; the page gives no free allowance and no prices. *Quandela Cloud product page, https://www.quandela.com/cloud*

- **Dalyac ’26** — Dalyac, Dauphin, Henriet and Jurczak (2026). An LLM agent workflow took published protocols through to runs on two of Pasqal’s cloud neutral-atom processors, with human experts catching the agent’s errors. It shows the agent-to-hardware loop exists on another platform. *‘Lowering the implementation barrier of neutral-atom quantum computing with agentic workflows’, arXiv:2607.25834, dated 28 Jul 2026 (preprint)*

- **Gaia Collab. ’26** — Gaia Collaboration: Brown, Vallenari, Sahlmann, de Bruijne et al. (2026). The release paper for Gaia Data Release 4: 2.8 billion sources from the first 66 months of the survey, with all astrometric, photometric and spectroscopic time series. Its body describes epoch astrometry as positions resolved at the level of individual detector observations, which is what a blip search needs. *‘Gaia Data Release 4: Content and Properties’, arXiv:2612.06191 (2026)*

- **Van Tilburg ’18** — Van Tilburg, Taki and Weiner (2018). Proposed searching astrometric data for lensing by dark objects. Its abstract calls single-source signals, outliers and mono-blips, best suited to point-like lenses, which is the case this idea targets. *‘Halometry from Astrometry’, arXiv:1804.01991, doi:10.1088/1475-7516/2018/07/041*

- **Chen ’23** — Chen, Kongsore and Van Tilburg (2023). Built a pipeline to search Gaia DR4 for blips and tested it on mock catalogues made from an earlier release, projecting about 4 detectable black-hole events and limits on compact dark matter down to about 1% for 1 to 1000 solar masses. The strongest prior art: the method exists and its authors are the natural first movers. *‘Detecting Dark Compact Objects in Gaia DR4: A Data Analysis Pipeline for Transient Astrometric Lensing Searches’, arXiv:2301.00822*

- **Choi ’26** — Choi, Vaidya, Silva, Uddin, Shuvo, Choudhary and Soljačić (2026). A robotic system built a tabletop laser cavity from randomly placed components and aligned it, including beam centring, resonator alignment and mode selection, and recovered by itself from induced misalignment. The abstract page does not say which robot arm is used. *‘A Framework for Closed-Loop Robotic Assembly, Alignment and Self-Recovery of Precision Optical Systems’, arXiv:2603.21496 (2026, preprint)*

- **TechCrunch ’25** — Wiggers, TechCrunch (28 April 2025). Reports the SO-101 robot arm sold by Hugging Face at a base price of $100, with prices from $100 to about $500 depending on supplier, assembly and tariffs. Trade press relaying the sellers’ prices. *‘Hugging Face releases a 3D-printed robotic arm starting at $100’, https://techcrunch.com/2025/04/28/hugging-face-releases-a-3d-printed-robotic-arm-starting-at-100*

- **Richtmann ’24** — Richtmann, Schmiesing, Wilken, Heine, Tranter, Anand, Osborne and Heurs (2024). Reinforcement-learning agents trained directly on a real bench reached 90% efficiency coupling laser light into an optical fibre with motorised mirrors, matching a human expert and working faster. *‘Model-free reinforcement learning with noisy actions for automated experimental control in optics’, arXiv:2405.15421, submitted 24 May 2024 (preprint)*

- **Camera ’20** — Camera (2020). In laboratory economies, tokens that paid a small yield did worse than plain tokens: a positive yield led to hoarding, a negative one cut producers’ willingness to accept the token, and trade through the token collapsed in both cases although theory predicted these tokens should help. The closest precedent for testing a basic-income or holding-fee rule. *‘Introducing New Forms of Digital Money: Evidence from the Laboratory’, working paper dated 5 Aug 2020, seminar copy at https://econ.vt.edu/content/dam/econ_vt_edu/seminars/spring-2021/2-8-2021%20Gabriele%20Camera.pdf*

- **Ashokkumar ’26** — Ashokkumar, Hewitt, Ghezae and Willer (2026). Across 70 preregistered US survey experiments with 469 effects and 119,330 participants, GPT-4’s predicted treatment effects correlated strongly with the real ones, about as well as pooled human forecasts, while systematically overestimating effect sizes; correlations were lower on 15 megastudies. These are text-based surveys, not interactive games. Read from the university’s publication record, not from the article. *Nature 656, 115–122 (July 2026); record at https://www.gsb.stanford.edu/faculty-research/publications/large-language-models-can-predict-results-social-science-experiments*

- **Elokda ’24** — Elokda, Bolognani, Dörfler and Nax (2024). An online experiment with subjects recruited on Amazon MTurk tested a credit-like allocation mechanism called karma and found an almost Pareto improvement over random allocation, even though subjects did not follow the theoretically optimal strategy. It shows a mechanism can be tested with an online panel. *‘Dynamic Resource Allocation with Karma: An Experimental Study’, arXiv:2404.02687, doi:10.1016/j.jebo.2026.107771*

- **Sehwag ’26** — Sehwag, Lau, Oskouie, Shabihi et al. (2026). A benchmark of 405 outcome-prediction tasks from recent empirical studies in physics, biology and chemistry. Models scored 14 to 26% and human experts about 20%; model accuracy stayed near 20% whatever confidence the model stated, while human experts’ accuracy rose from about 5% to about 80% with their confidence. The gap this idea targets: models do not know when their scientific predictions are reliable. *‘SciPredict: Can LLMs Predict the Outcomes of Scientific Experiments in Natural Sciences?’, arXiv:2604.10718, submitted 12 Apr 2026 (preprint)*

- **Agarwal ’25** — Agarwal, Majumder, Adamson, Chakravorty et al. (2025). A system that generates hypotheses about datasets, tests them by running code, and searches for the ones that most shift the LLM’s own belief, across 21 real-world datasets; about two-thirds of its discoveries also surprised domain experts. Its abstract does not address whether the data postdate model training or whether the model’s prior beliefs are calibrated against truth. *‘AutoDiscovery: Open-ended Scientific Discovery via Bayesian Surprise’, arXiv:2507.00310, submitted 30 Jun 2025*

- **Gaia DR4 ’26** — Gaia Collaboration: Brown, Vallenari, Sahlmann, de Bruijne et al. (2026). The release paper for Gaia Data Release 4: 2.8 billion sources from the first 66 months of the survey, with all astrometric, photometric and spectroscopic time series. Here it is the exam paper: a very large body of measurements that models trained before its release have not seen. *‘Gaia Data Release 4: Content and Properties’, arXiv:2612.06191 (2026)*

- **Chen ’26** — Chen, Ma, Liang, Liu, Feng et al., 73 authors (2026). OpenPhysics-Bench: 50 research tasks in seven areas of physics, 41 of them open problems, each with a literature reference and a programmatic verifier. Across 1,200 autonomous six-hour runs, agents went beyond the reference on 30 of the 41 open problems, with 35 new results identified by independent verification; agents did better at proofs and certified computations than at new constructions. A week-old preprint by the benchmark’s own authors, not peer-reviewed. *‘OpenPhysics-Bench: Measuring Autonomous AI Research at the Frontier of Physics’, arXiv:2612.18501, submitted 11 Dec 2026 (preprint)*

- **Kanitschar ’24** — Kanitschar and Huber (2024). A framework that computes secret-key rates for high-dimensional quantum key distribution from the dual of a semidefinite program, with matrix-completion techniques to tighten the bounds, for time-bin and frequency-bin entangled photons. Here it marks the kind of problem proposed: bounds that a certificate can prove, with room left to tighten them. *‘A practical framework for analyzing high-dimensional QKD setups’, arXiv:2406.08544, doi:10.1103/PhysRevLett.135.01080*

- **Bisht ’26** — Bisht, Kumar, Jablonka, Mausam and Krishnan (2026). A position paper arguing that agentic AI scientists are not built for autonomous discovery. One of its four challenges is that the underlying models are trained on corpora that omit the tacit procedural and failure knowledge of laboratory practice. An argument, not a measurement; it names the gap this idea tries to fill. *‘Agentic AI Scientists Are Not Built For Autonomous Scientific Discovery’, arXiv:2605.08956, submitted 12 May 2026 (preprint)*

- **Stark ’26** — Stark, Saikrishnan, Seenivasan, Boscoe, Lizarraga and Do (2026). AquiLLM, an open-source retrieval system built on open-weight models to help research groups capture and query their own tacit knowledge, shaped by input from astrophysicists and environmental researchers. Its abstract reports no measured improvement in research outcomes or model accuracy. *‘AquiLLM: An Architecture for Supporting Tacit Knowledge Capture in Research Groups’, arXiv:2608.08883, submitted 9 Aug 2026 (preprint)*

- **Wang ’26** — Wang (2026). A shared memory in which a curator agent records the failed attempts of AI research agents for later agents to use; it beat baseline agents while using fewer tokens. The failures recorded are the agents’ own, not those of human experts. *‘Negative Knowledge as Failure-aware Shared Memory for AutoResearch’, arXiv:2606.21024, submitted 19 Jun 2026 (preprint)*

- **APS policy ’11** — American Physical Society (policy page dated August 2011). The publisher’s policy for Comments in Physical Review Letters: a Comment corrects or criticises a specific Letter, Comments and Replies are each limited to 750 words, the original authors may respond with a Reply, and a Comment can be published without one. A publisher’s statement of its own policy. *Comments in Physical Review Letters, https://journals.aps.org/prl/authors/comments-physical-review-letters*

- **Son ’25** — Son, Hong, Fan, Nam et al. (2025). SPOT: 83 published papers containing 91 errors serious enough to require errata or retraction, used to test whether LLMs can verify manuscripts. The best model reached 21.1% recall. Prior art for using known errors as ground truth for an AI referee. *‘When AI Co-Scientists Fail: SPOT-a Benchmark for Automated Verification of Scientific Research’, arXiv:2505.11855, submitted 17 May 2025 (preprint)*

- **Huang ’26** — Huang (2026). An autonomous agent reproduced 111 open-access computational physics papers and, unasked, raised methodological concerns on about 42 percent. Of 88 critiques, 85 appeared only after the agent ran a calculation, against a ceiling of 1.8 percent from reading alone. A warning that reading-only refereeing may find little. *‘Grounded autonomous scrutiny at scale: emergent critique from reproduction of published computational physics papers’, arXiv:2604.12198, submitted 14 Apr 2026 (preprint)*

- **Zámečník ’26** — Zámečník, Kripner, Koutecký, Balko et al. (2026). Bolzano, an open-source multi-agent system with prover agents and a verifier agent, run without problem-specific guidance on about 3,800 open problems drawn from four sets of papers; it solved about 200. Prior art for harvesting open problems from papers at scale. *‘Bolzano: From Expert-Guided Proof Search to Automated Open-Problem Solving’, arXiv:2610.09769, submitted 7 Oct 2026 (preprint)*

- **Giergiel ’18** — Giergiel, Kosior, Hannaford and Sacha (2018). Analyses the conditions needed to realise the first proposed discrete time crystal, ultra-cold atoms bouncing on an oscillating mirror, and states that this proposal still awaited experimental demonstration although time crystals had been demonstrated in spin systems. An example, dated 2018, of the literature recording that a proposal is unperformed; whether it has been performed since was not checked. *‘Time crystals: analysis of experimental conditions’, arXiv:1805.05718, submitted 15 May 2018*

- **LIGO aLOG ’26** — LIGO Hanford Observatory (public logbook feed, read 17 December 2026). The observatory’s general logbook for detector activities, published as a web feed readable without logging in. On the day it was read the newest entry was dated that evening and report numbers had reached 93,360; entries included a shift summary listing lock losses and a calibration measurement. No licence or terms of use appeared in the half of the feed that was read. *aLIGO LHO Logbook, https://alog.ligo-wa.caltech.edu/aLOG/rss-feed.php*

- **Mukund ’26** — Mukund, Luo, Zhang, Barsotti and Katsavounidis (2026). MARVEL, an open-source question-answering framework for gravitational-wave research whose index covers papers, theses, LIGO documents and long-running detector logbooks. It was evaluated on two public surrogate datasets because benchmarking on private data was not possible. An assistant that retrieves from logbooks, not a test built from them. *‘MARVEL: A Multi Agent-based Research Validator and Enabler using Large Language Models’, arXiv:2601.03436, submitted 6 Jan 2026 (preprint)*

- **Qian ’26** — Qian, Gao, Xiong, Hu, Dong, Zhu, Dou and Liu (2026). OpticsLab, a benchmark of tabletop optics experiments run in a simulator validated against real hardware, with 20 topics and 18 models. Expert protocols solve 92 to 100 percent of each topic; the best model passes about half the tasks under strict calibration and scores zero when assembling complex setups from scratch on the hardest topic. *‘OpticsLab: Can LLM Agents Run Laboratory Experiments?’, arXiv:2612.13082, submitted 9 Dec 2026 (preprint)*

- **Zhou ’26** — Zhou, Yang, Wang, Zhuang, Wang, Yu and Wang (2026). AlphaIdeaBench: 100 research-ideation tasks, each with an explicit budget of computing, credit and time, with proposals scored by a language-model judge on 12 dimensions including feasibility. The nearest prior work on ideas under resource limits; the resources are computational and nothing is checked against real instruments. *‘AlphaIdeaBench: Benchmarking Automated Research Idea Generation under Feasibility Constraints with Peer Review Alignment’, arXiv:2610.33644, submitted 27 Oct 2026 (preprint)*

- **AWS pricing ’26** — Amazon Web Services (pricing page, December 2026). The vendor’s price list for on-demand use of quantum processors: $0.30 per task on every machine, and $0.01 per shot on QuEra’s Aquila. Seen only as search-engine excerpts of the pricing page. *Amazon Braket pricing, https://aws.amazon.com/braket/pricing/*

- **Pearce ’20** — Pearce (2020). A study of 119 articles on open-source scientific hardware, 86 from the journal HardwareX, finding average savings of 87 percent against proprietary equivalents where one existed. It notes that nearly all HardwareX articles report a cost because the journal requires it, and that costs cover materials only, with labour counted as zero. *‘Economic savings for scientific free and open source technology: A review’, HardwareX 8, e00139 (2020), doi:10.1016/j.ohx.2020.e00139*

- **Liu, Zhao ’26** — Liu, Zhao, Xie and Zhai (2026). Evaluates novelty checks for AI-generated research ideas on 1,060 proposals and finds that checks which reject non-novel work also reject ideas people later pursued. Its own module catches 97 percent of disguised copies of published papers at a 1.5 percent false-alarm rate. *‘Do AI Scientists Know What’s New?’, arXiv:2610.36511, submitted 28 Oct 2026 (preprint)*

- **Shahid ’25** — Shahid, Radensky, Fok, Siangliulue, Weld and Hope (2025). The Idea Novelty Checker: a system that judges the novelty of a scientific idea by retrieving related papers and re-ranking them with a language model, reporting about 13 percent higher agreement with experts than earlier approaches. Its abstract does not say which languages the searched literature covers. *‘Literature-Grounded Novelty Assessment of Scientific Ideas’, arXiv:2506.22026, submitted 27 Jun 2025 (preprint)*

- **Robakiewicz ’26** — Robakiewicz, Alvarez, Chan and Alemu (2026). Argues that geoscience research in languages other than English is being overlooked and proposes machine translation with human post-editing to recover it, with a Russian paper on a buried gorge beneath Lake Nasser and the Chinese concept of diwa as examples. It also reports that under 5 percent of papers a year in the Science Citation Index Expanded this century are not in English. *‘Lost in non-translation: AI translation could bring non-English literature into modern geoscience research’, GSA Today 36 (6), 4–9 (2026), doi:10.1130/GSATG642A.1*

- **Feng ’25** — Feng, Ye and Fan (2025). A framework in which a language model generates hypotheses, designs and runs experiments in a computer-controlled water tunnel, analyses the data and drafts a manuscript, on vibrations of cylinders in a flow. It runs hundreds of experiments and reproduces published results. Its abstract does not say that predictions were recorded before the runs or that calibration was measured. *‘Towards an AI Fluid Scientist: LLM-Powered Scientific Discovery in Experimental Fluid Mechanics’, arXiv:2512.04716, submitted 4 Dec 2025 (preprint)*

- **Hellesund ’19** — Hellesund (2019). A variation on a classic teaching experiment: the speed of sound in air measured with a smartphone and a cardboard tube, to within 3 percent of the theoretical value. Shows what a person achieves with the instrument this idea gives to an agent. *‘Measuring the Speed of Sound in Air Using a Smartphone and a Cardboard Tube’, arXiv:1812.06732, submitted 17 Dec 2018; doi:10.1088/1361-6552/ab0e21*

- **sound-card harness ’26** — pmarmaroli (open code repository, pull request merged 21 September 2026). A small self-published project in which a language model uses a laptop’s sound card, through tools for measuring an impulse response and listening to ambient sound, to classify its surroundings as a car, a bathroom, outdoors or an office within sixty seconds. The closest thing found to this idea; a classification task, not a measurement. *acoustic-env-harness, https://github.com/pmarmaroli/acoustic-env-harness/pull/1*

- **Imperial news ’26** — Imperial College London (news article, January 2026). A university news article on a study by Fernando and Charalambous published in Science: data from about 125 seismometers in southern California were used to reconstruct the path, speed, altitude and break-up of the Shenzhou-15 orbital module during its re-entry on 2 April 2024, placing its track about 25 miles from the predicted one. A press office describing its own researcher’s paper. *‘Scientists devise way to track space junk as it falls to Earth’, https://www.imperial.ac.uk/news/articles/engineering/earth-science/2026/scientists-devise-way-to-track-space-junk-as-it-falls-to-earth/*

- **Space.com ’26** — Space.com (news report, early 2026). A news report on the same study stating that at least three large pieces of space debris fall back to Earth every day on average. Seen only as a search-engine excerpt. *‘Earthquake sensors can track space junk that crashes back to Earth’, https://www.space.com/space-exploration/satellites/earthquake-sensors-can-track-space-junk-that-crashes-back-to-earth*

- **capsule paper ’24** — Authors not recorded (2024). A paper reporting seismic and acoustic detection of the return of the OSIRIS-REx sample capsule with an off-grid citizen seismometer fitted with an infrasound sensor, described as the first such detection its authors knew of. Seen only as a search-engine excerpt of a copy hosted by the instrument’s maker; the authors’ names were not in the excerpt. *‘Seismoacoustic measurements of the OSIRIS-REx re-entry with an off-grid Raspberry PiShake’*

- **Vaccaro ’26** — Vaccaro (2026). Argues that preregistration, the practice of publicly committing to hypotheses, methods and analysis plans before data are collected, should be extended to experiments that use AI agents, and proposes a template for it. *‘Preregistration for Experiments with AI Agents’, arXiv:2606.11217, submitted 3 May 2026 (preprint)*

- **hypothesis study ’26** — Authors not recorded (2026). A pre-registered study of selecting machine-generated hypotheses which states that its registration times come from the local file system, are not attested by a third party, and are offered as a record and not as proof. Seen only as a search-engine excerpt; the authors’ names were not in the excerpt. *‘Selecting LLM-Generated Hypotheses Raises Truth Beyond What an LLM Panel Expects: A Pre-registered Study on NAS-Bench-201 and HPOBench’, arXiv:2611.00643*

- **Topaz ’04** — Topaz, Porter and Silber (2004). Shows that the pattern of waves on a shaken fluid can be steered by changing the harmonic content of the drive, through three-wave interactions between the growing waves and damped ones. The conjectured seven-frequency drive for a fourteen-fold quasipattern, and the statement that none had been observed in experiments, were seen only as search-engine excerpts of the full text. *‘Multi-frequency control of Faraday wave patterns’, Physical Review E 70, 066206 (2004), doi:10.1103/PhysRevE.70.066206, arXiv:nlin/0406034*

- **Rucklidge ’07** — Rucklidge and Silber (2007). Tests two proposed mechanisms for quasipatterns in a parametrically forced partial differential equation that shares features of the shaken-fluid experiment, and finds twelve-fold and fourteen-fold quasipatterns there. The fourteen-fold pattern is a result of the model, not of a laboratory. *‘Quasipatterns in parametrically forced systems’, Physical Review E 75, 055203 (2007), doi:10.1103/PhysRevE.75.055203, arXiv:nlin/0610063*

- **Pedersen ’23** — Pedersen, Abildgaard, Jacobsen and Juul (2023). A modular teaching rig for waves on a vibrated bath: a commercial audio shaker and low-cost amplifier drive silicone oil of about 20 centistokes over roughly 15 to 60 hertz, and the threshold is measured against frequency. The authors note that the small bath limits Fourier resolution. No cost is stated. *‘A modular experimental system for teaching fluid dynamics with Faraday waves’, European Journal of Physics 44, 065002 (2023); author copy at https://pure.au.dk/ws/files/417794172/Pedersen_2023_Eur._J._Phys._44_065002.pdf*

- **Homola ’23** — Homola, Marchenko, Napolitano et al. (2023). Reports that changes in cosmic-ray detection rates, in five-day steps, correlate with the global sum of earthquake magnitudes taken 15 days later, at more than six standard deviations in the best 1675-day window, returning with a period near 10.6 years. One observatory’s rates from 2005 to 2018 and two neutron-monitor stations were used. The authors state that settings were tuned, that sensitivity to shifting the steps is not understood, and that all data are public; no code statement appears. *‘Observation of large scale precursor correlations between cosmic rays and earthquakes with a periodicity similar to the solar cycle’, Journal of Atmospheric and Solar-Terrestrial Physics 247, 106068 (2023), doi:10.1016/j.jastp.2023.106068, arXiv:2204.12310*

- **McLean ’16** — McLean and Pontiff (2016). Compares the returns of published stock-market anomalies inside the original sample, after the sample ends and after publication, and finds that returns decline after publication, by more than a third on average across 97 anomalies as a later paper describes it. Seen only as search-engine excerpts of an earlier draft and of a later paper’s description. *‘Does Academic Research Destroy Stock Return Predictability?’, Journal of Finance (2016); draft at http://ssrn.com/abstract=2156623*

- **Kohler ’26** — Kohler, Zollikofer, Einsiedler et al. (2026). Has AI agents reproduce results from 48 social-science papers by writing the analysis from the paper’s description, and finds that agents largely recover the published results, with failures traced both to agent errors and to steps the papers leave unstated. Seen only as a search-engine excerpt. *‘Read the Paper, Write the Code: Agentic Reproduction of Social-Science Results’, arXiv:2604.21965*

- **Albright ’06** — Albright and Chen (2006). Surveys 63 models of neutrino masses and mixings, published or posted before June 2006, that give numerical predictions for the then-unmeasured reactor angle. About half predict a value of the doubled-angle quantity above roughly 0.015, within reach of the coming reactor experiments, so that about half the models could be ruled out by the result. *‘Model Predictions for Neutrino Oscillation Parameters’, Physical Review D 74, 113006 (2006), doi:10.1103/PhysRevD.74.113006, arXiv:hep-ph/0608137*

- **Daya Bay ’12** — Daya Bay Collaboration (2012). Reports the disappearance of reactor antineutrinos and measures the doubled-angle quantity as 0.092, with uncertainties of 0.016 statistical and 0.005 systematic, a non-zero value at 5.2 standard deviations. *‘Observation of electron-antineutrino disappearance at Daya Bay’, Physical Review Letters 108, 171803 (2012), doi:10.1103/PhysRevLett.108.171803, arXiv:1203.1669*

- **Kronfeld ’05** — Kronfeld, Allison, Aubin et al. (2005). Summarises three lattice calculations of quantities that were unknown or poorly known when computed, a decay form factor, a decay constant and the mass of a meson, with emphasis on their later confirmation by experiments. The abstract does not give the confirmation numbers. *‘Predictions from Lattice QCD’, arXiv:hep-lat/0509169, submitted 28 Sep 2005 (conference talk)*

- **PNAS perspective ’19** — Authors not recorded (2019). A perspective on a decade of a citizen-science platform, which describes the discussion forums as central to volunteer-led investigations and recounts how a new class of compact green galaxies was first noticed by volunteers in a forum thread. Seen only as a search-engine excerpt; the authors’ names were not in the excerpt and the page could not be opened. *‘Citizen science frontiers: Efficiency, engagement, and serendipitous discovery with human-machine systems’, PNAS 116(6), 1902 (2019)*

- **Chasing Tails ’22** — Authors not recorded (2022). An account of a citizen-science search for active asteroids, which states that volunteers posting on the project’s discussion board became, surprisingly, one of the two primary paths for identifying candidate objects, the other being analysis of the classification data. Seen only as a search-engine excerpt; the author’s name was not in the excerpt. *‘Chasing Tails: Active Asteroid, Centaur, and Quasi-Hilda Discovery with Astroinformatics and Citizen Science’, arXiv:2208.12364*

- **Mantha ’24** — Mantha, Roberts, Fortson, Lintott et al. (2024). In a project pairing volunteers with a machine anomaly detector, about 2,000 volunteers reviewed some 200,000 survey images and discussed about 3,000 on the project’s board with tags such as possible gravitational lenses. Volunteers were better than the machine at rejecting image artifacts. The authors state that expert verification of flagged objects is future work, and that volunteers compiled lens lists some of which were not yet in published papers. *‘Through the Citizen Scientists’ Eyes: Insights into Using Citizen Science with Machine Learning for Effective Identification of Unknown-Unknowns in Big Data’, Citizen Science: Theory and Practice 9(1), 40 (2024), doi:10.5334/cstp.740*

- **DR3 issues page** — European Space Agency, Gaia mission (web page, read December 2026). The mission’s own list of issues found in its third data release: 14 entries, among them missing values for subsets of sources, wrong values for a few objects, wrong units in two sets of flux fields, a table replaced for serious errors and two typographical errors in the documentation. Five were published within thirty days of the release on 13 June 2022 and the latest on 11 November 2025. The page asks users who find problems to contact the helpdesk. *Gaia DR3 known issues, https://www.cosmos.esa.int/web/gaia/dr3-known-issues*

- **DR4 contents page** — European Space Agency, Gaia mission (web page, last updated 14 September 2026 by its own note). The mission’s own description of its fourth data release: the data are now available from its archive, about 400 terabytes in all for about 2.8 billion sources, queried through a public interface, with a list of known issues to be kept on a separate page and a request to report problems to the helpdesk. The page gives no release date. *Gaia DR4 content, https://cosmos.esa.int/web/gaia/dr4*

- **doc-tests paper ’26** — Authors not recorded (2026). Describes language-model agents that turn a dataset’s documentation into executable tests and report statements the data no longer support; claims that need interpretation, such as units of measurement, are judged from quantiles and samples of each column. Seen only as a search-engine excerpt; the authors’ names were not in the excerpt. *‘Dataset Documentation as Executable Tests: Detecting Description-Data Mismatches with LLM Agents’, Data 11(12), 325 (2026), https://www.mdpi.com/2306-5729/11/12/325*

- **Patat ’18** — Patat, Boffin, Bordelon, Grothkopf, Meakins, Mieske and Rejkuba (2018). Surveys the leaders of observing programmes at one observatory that had not published. Of 2,716 highly ranked programmes scheduled from October 2006 to March 2013, 1,278 had no refereed paper by April 2016. From 965 replies, the leading reasons were still working on the data (23.7 percent), insufficient data quality (13.3), null or inconclusive results (12.2), other reasons, most often that the leader left the field (12.2), insufficient data quantity (9.9) and lack of resources (9.7); about a tenth had in fact published. The authors call the non-publication of null results a growing cultural problem. *‘The ESO Survey of Non-Publishing Programmes’, The Messenger 170, 51–57 (2017); arXiv:1802.03272*

- **Stoehr ’26** — Stoehr, Díaz Trigo, Hatziminaoglou et al. (2026). Publication statistics for one radio observatory from 2012 to 2024: 4,190 refereed papers based on 2,670 projects, about 70 percent of observed projects published, and about 40 percent of 2024 publications using archival data. *‘ALMA publication statistics’, arXiv:2601.16687, submitted 23 Jan 2026*

- **Spitzer statistics ’22** — Authors not recorded (2022). Publication statistics for a space telescope, stating that about 10 percent of its cryogenic science data remained unpublished over a decade after they were taken, with a similar share for a second space observatory, and suggesting that observatories call attention to their unpublished data. Seen only as a search-engine excerpt; the authors’ names were not in the excerpt. *‘Spitzer Publication Statistics’, arXiv:2201.07924*

- **Kramer ’19** — Kramer, Jones, Mostafa, Ravaji, Tancogne-Dejean, Roth, Bandpay, Pack, Foster et al. (2019). Reports the third round of a blind fracture challenge. Entrants predicted the deformation and failure of an additively manufactured stainless-steel bar with holes and internal cavities, given tension and notched-tension tests, scans and measurements of the part. 21 teams submitted predictions using many methods. All blind predictions identified the nominal crack path and initiation location, and teams did better on global deformation and failure than in earlier rounds. *‘The third Sandia fracture challenge: predictions of ductile fracture in additively manufactured metal’, International Journal of Fracture (2019), doi:10.1007/s10704-019-00361-1; abstract read on a university repository record*

- **Flemisch ’23** — Flemisch, Nordbotten, Fernø, Juanes et al. (2023). A validation study for geological carbon storage. A laboratory-scale storage formation was built and operated, and that experiment was treated as the true physical dynamics. Nine research groups produced forecasts from a detailed characterisation of the sands, and the forecasts were compared with each other and with the experimental data. The abstract does not give the outcome of the comparison. *‘The FluidFlower International Benchmark Study: Process, Modeling Results, and Comparison to Experimental Data’, arXiv:2302.10986, submitted 9 Feb 2023*

- **Tu ’26** — Tu, …, Fu and 34 co-authors (2026). A benchmark of whether AI agents can predict experimental outcomes: given a setup and candidate conditions, the agent ranks the candidates by measured outcome. It has 100 public tasks in chemistry, materials science, biology and medicine and 16 private tasks from unpublished wet-lab experiments. Across 13 agent configurations, rank correlations on the public tasks ran from 0.227 to 0.478. *‘Science Prediction Universe’, arXiv:2611.15049*

- **ESRF reports page** — European Synchrotron Radiation Facility (facility’s own user guide, undated). The facility’s rules for experiment reports: a two-page free-text report per session, mandatory for publicly funded machine time, due within three months, summarising the measurements, the results and the level of success. Reports are embargoed for three years and then published through the experiment’s DOI landing page in the facility’s data portal. Review panels and management use them, and missing reports will most likely lead to a new proposal being rejected. *‘Reporting and Feedback’, https://www.esrf.fr/UsersAndScience/UserGuide/ExperimentReports*

- **Tan ’26** — Tan, Clark, …, Rocca-Serra, Sansone and Collins, 23 authors (2026). Tests an automatic topic classifier on synchrotron experiment proposals. Proposal documents are not public, so the experiment reports for 5,384 proposals were used as a stand-in; only 209 had the complete inputs and were rated by 18 domain experts, with proposal-based precision of 56.0 percent. The portion of the page that was read does not analyse whether experiments succeeded or failed; the page was read only in part. *‘Topic classification of synchrotron experiment proposals using the OpenAlex model: enhancing metadata granularity and assessing live service feasibility’, Journal of Synchrotron Radiation 33(5), 1589–1604 (2026), doi:10.1107/S1600577526006685*

- **ESRF upgrade page** — European Synchrotron Radiation Facility (facility’s own page, undated). The facility’s description of its 150 million euro upgrade: a new storage ring said to increase the brilliance and coherence of the X-ray beams by a factor of 100, open to users in 2020. The facility’s own figures; seen only as a search-engine excerpt. *‘A new generation of high-energy synchrotron’, https://www.esrf.fr/about/upgrade*

- **Science policy forum ’19** — Authors not captured in the excerpt (2019). A policy article explaining that patent applicants may include predicted experimental methods and results, known as prophetic examples, as long as they are not written in the past tense; that the tense rule is unlikely to be familiar to the average scientist; and that such examples mimic real experiments with specific numerical results. Seen only as a search-engine excerpt; the page refused the automated reader. *‘Science fiction: Fictitious experiments in patents’, Science 364(6445), 1036 (2019)*

- **Freilich ’19** — Freilich (2019). A historical, theoretical and empirical study of prophetic examples, the fictional experiments permitted in patents. From a dataset of over 2 million United States patents and applications in the biological and chemical industries, it finds that at least 17 percent of experiments are fictional, and that 99 percent of scientific articles citing prophetic examples cite them as if they reported factual results. *‘Prophetic Patents’, UC Davis Law Review 53(2), 663 (December 2019); the journal’s abstract page was read*

- **Jiang, Goetz ’24** — Jiang and Goetz (2024). A survey of natural language processing applied to patents, describing language models as promising for extracting knowledge from the patent literature and noting, in a footnote, prophetic examples among the features that complicate it. Seen only as search-engine excerpts. *‘Natural Language Processing in Patents: A Survey’, arXiv:2403.04105*

- **Adamson ’26** — Adamson, eLife (journal staff analysis, 17 March 2026). The journal’s own analysis of 2,051 articles first published as reviewed preprints by the end of 2024 and finalised by the end of 2025, after excluding 516 without a final version and 351 with more than one strength-of-evidence term. The six terms run from inadequate to exceptional. The term improved between first and final version in 43.8 percent (899), stayed the same in 53.7 percent and decreased in 2.4 percent; of articles first described as incomplete, 76.6 percent improved (364). The page does not say whether the underlying data are available. *‘The eLife Model: Comparing eLife Assessments across revisions’, https://elifesciences.org/inside-elife/e9d530fc/the-elife-model-comparing-elife-assessments-across-revisions*

- **eLife editorial ’22** — Authors not captured in the excerpt (2022). The editorial announcing that the journal would end accept or reject decisions after peer review and publish every paper it reviews together with its reviews and an assessment of the significance of the findings and the strength of the evidence. Seen only as a search-engine excerpt. *‘Peer review without gatekeeping’, eLife (2022), doi:10.7554/eLife.83889*

- **Hardwicke ’24** — Hardwicke, Schiavone, Clarke and Vazire (2024). Tests whether readers interpret the journal’s assessment phrases as intended. Among 301 people with a doctoral or graduate degree, only 20 percent of implied rankings for importance and 15 percent for strength of support matched the intended order, against 62 and 67 percent for an alternative vocabulary; phrases in the middle of the scale such as solid and convincing were most often misranked. *‘An empirical appraisal of eLife’s assessment vocabulary’, PLOS Biology 22(8), e3002645 (2024), doi:10.1371/journal.pbio.3002645*

- **numerical bug study ’17** — Authors not captured in the excerpt (2017). A study of real-world numerical bugs in five numerical libraries, NumPy, SciPy, LAPACK, the GNU Scientific Library and Elemental, which identifies and examines 269 bugs and proposes a categorisation with their frequency, symptoms and fixes. Seen only as a search-engine excerpt of a preprint. *Preprint of a paper at the Automated Software Engineering conference, 2017, https://huiguoo.github.io/files/ase17main-numerical_bug_study-preprint.pdf (title not captured in the excerpt)*

- **cross-project bug study ’20** — Authors not captured in the excerpt (2020). Presents an approach to estimating the impact of a cross-project bug within its software ecosystem by finding the downstream modules that call the faulty upstream function under the conditions that trigger the failure. It reports that only 49 of the 1,132 affected downstream modules it found had previously been reported as affected. Seen only as a search-engine excerpt of an index page. *Proceedings of the International Conference on Software Engineering 2020, doi:10.1145/3377811.3380442 (title not captured in the excerpt)*

- **Fu, Schneider ’20** — Fu and Schneider (2020). Analyses the ten articles suggested to be affected by a glitch in a set of scripts for calculating chemical shifts, whose output depended on the operating system’s default file sorting; a news headline had suggested errors in more than 100 studies. Six of the ten were not affected; four used the affected values in support of their findings and could be significantly affected, depending on whether one script was run on a particular operating system, which the papers do not say. The authors state that no auditing process is available to check whether a citing paper’s findings depend on invalid knowledge. *‘Towards Knowledge Maintenance in Scientific Digital Libraries with the Keystone Framework’, ACM/IEEE Joint Conference on Digital Libraries 2020*

- **Henley ’24** — Henley, Hollmann, Meyer and Raskar (2024). Introduces a model of the time-dependent reflectance of dry snow as a function of density, grain radius and black carbon content, and retrieves these from photon-counting lidar measurements at 640 and 905 nanometres with 16 picosecond bins and source-detector separations of about 4 to 10 centimetres. Density estimates were nearly linear against ground truth but biased low; grain size was roughly one to one with one outlier; integration took about 40 minutes to several hours per sample. The authors propose a portable field instrument, note that components like those in a recent phone could make it feasible, and mention remote retrieval of snow water equivalent. *‘Measurement of Snowpack Density, Grain Size, and Black Carbon Concentration Using Time-domain Diffuse Optics’, arXiv:2310.20068; published in the Journal of Glaciology in 2024 according to a search-engine excerpt*

- **Mu ’24** — Mu, Sifferman, Jungerman, Li, Han, Gleicher, Gupta and Li (2024). Reconstructs three-dimensional objects from the transient histograms of a proximity sensor that retails for ten US dollars. The sensor has 216 single-photon detectors pooled into three-by-three zones, returns one timing histogram per zone, and records a reference histogram of its laser pulse with each measurement; its on-board pile-up correction cannot be disabled. The page read does not give the sensor’s timing bin size. *‘Towards 3D Vision with Low-Cost Single-Photon Cameras’, arXiv:2403.17801*

- **plastics study ’23** — Authors not captured in the excerpt (2023). Classifies five types of plastic without contact using an inexpensive direct time-of-flight sensor designed for consumer electronics, fitting its histogram data to a physics-based model that separates surface scattering from subsurface scattering. Seen only as search-engine excerpts. *‘Plastic Classification Using Optical Parameter Features Measured with the TMF8801 Direct Time-of-Flight Depth Sensor’, PubMed Central PMC10051388*

- **McFadden ’25** — McFadden and Heintzmann (2025). Detects the spatial correlations of photon pairs from a crystal in both the image plane and the far field using a conventional scientific CMOS camera in linear mode, at about 150 to 200 photons per pixel per frame and 1,500 frames per stack, with a 266 nanometre continuous laser as pump. The measured position and momentum spreads are consistent with an Einstein-Podolsky-Rosen entanglement witness; the authors call this only a hint, citing sequential measurements and the limits of their fit, and argue the approach works with standard imaging hardware. The camera model is not given on the page read. *‘Image-Plane Detection of Spatially Entangled Photon Pairs with a CMOS Camera’, arXiv:2512.24878*

- **camera review** — DIY Photography (product review, undated in the excerpt). A review of a cooled astronomy camera built on a consumer image sensor, giving prices of 599 dollars for the colour and 699 dollars for the monochrome version, a 12-bit converter, and read noise as low as 0.7 electrons in high-conversion-gain mode. The figures repeat the manufacturer’s specifications. Seen only as a search-engine excerpt. *‘ZWO ASI585MC/MM Pro: A Budget Cooled Astronomy Camera’, https://www.diyphotography.net/zwo-asi585mc-mm-pro-a-budget-cooled-astronomy-camera/*

- **Cameron ’24** — Cameron and co-authors (2024). A quantum-imaging experiment whose source produces spatially entangled photon pairs centred at 810 nanometres with a collimated continuous 405 nanometre laser and a 0.5 millimetre crystal, the blue light being removed by a filter, and images them on a single-photon-sensitive camera. Seen only as a search-engine excerpt of a copy on a university page. *‘Adaptive optical imaging with entangled photons’, Science (2024)*

- **Leeds project page** — NERC Panorama Doctoral Training Partnership, University of Leeds (project advertisement, undated). An advertisement for a doctoral project on whether lithium can monitor debris ablation. It states that the natural lithium layer near 90 kilometres was first observed in 1958 by twilight emission photometry at 670.8 nanometres, that a 1980 lidar study at 44 degrees north found winter columns of 1.5 to 3 million atoms per square centimetre falling about fivefold in summer, and that column changes of more than a factor of four within a day have been measured. It plans lidar and modelling, not photometry. *‘Using the Mesospheric Lithium Layer to Monitor the Atmospheric Impacts of Space Debris’, https://panorama-dtp.ac.uk/research/using-the-mesospheric-lithium-layer-to-monitor-the-atmospheric-impacts-of-space-debris/*

- **Gerding ’26** — Gerding, Wing, Morfa, Yamazaki, Höffner, Froh, Baumgarten, Stolle, Feng and Plane (2026). A conference abstract. A lidar at Kühlungsborn, Germany, measured lithium atoms between about 80 and 100 kilometres from August 2024 to February 2025, with column abundances mostly between 1 and 5 million per square centimetre and natural seasonal change as the main driver. On 20 February 2025 it detected a lithium cloud about ten times denser than typical, about 30 atoms per cubic centimetre, traced by back-trajectories to air west of Ireland where a Falcon 9 upper stage was re-entering. The authors say systematic observations of re-entry ablation remain limited. *‘Lithium Observations in the Mesosphere: Seasonal Variability and the Impact of a Falcon 9 Re-entry’, EGU General Assembly 2026, abstract EGU26-21595*

- **Physics World ’26** — Physics World (magazine article, 2026). A magazine report on the lidar study: a Falcon 9 upper stage carries about 30 kilograms of lithium, natural lithium input from meteors is about 80 grams a day, and lithium is a sensitive tracer because spacecraft batteries and hull alloys contain it while it occurs naturally only in traces at these heights. It also says the team is building an improved system for lithium and sodium. *‘Rocket re-entry pollutes the upper atmosphere’, Physics World, https://physicsworld.com/a/rocket-re-entry-pollutes-the-upper-atmosphere/*

- **Shelyak kit page** — Shelyak Instruments (seller’s product page). The seller’s page for an optics kit for a 3D-printed spectrograph: a collimator of 80 millimetres focal length, an objective of 125 millimetres, a 2400 lines per millimetre holographic grating and a slit 7 or 10 micrometres wide, at 409.20 euros including tax. It quotes 0.03 nanometres resolution at 650 nanometres with the 10 micrometre slit and a range of 400 to 700 nanometres for the assembled instrument. Printed parts and camera are not included. *‘Optical kit for Sol’Ex spectroheliograph’, https://www.shelyak.com/produit/optical-kit-for-solex-spectroheliograph/?lang=en*

- **Ben-Shahar ’26** — Ben-Shahar, Morag, Englund and Sulimany (2026). An end-to-end composable finite-key security theorem for entanglement-based qubit BB84 against coherent attacks, formalised in the Lean proof assistant on its three standard axioms. Agents based on commercial language models translated statements from papers into Lean under compiler feedback, while people reviewed statements and definitions because the kernel checks proofs and not whether a statement matches the intended claim. Formalisation exposed hidden assumptions in cited literature, and the same pipeline found a tighter conditional-entropy variance bound, about 1.6168 against about 5.39 bits squared, reducing the finite-size penalty. The library is described as open source; no address is given on the page read. *‘Quantum Cryptography and Autoformalization in Lean’, arXiv:2610.17286*

- **Deng ’26** — Deng, Ji, Zhang and Zhou (2026). A library in the Rocq proof assistant whose first result is a complete machine-checked proof of composable finite-key security for BB84 at a known tight bound, rebuilding the smooth-entropy framework, the entropic uncertainty relation and the quantum leftover hash lemma. The mechanisation exposed side conditions the published argument leaves unstated, one revealing a missing proof branch. Only BB84 is verified end to end; other protocols would need a new top layer. Generative AI tools were used under human direction for proof engineering. *‘FVQKD: A Formal Verification of Quantum Key Distribution Security in Rocq’, arXiv:2610.30645*

- **Niu ’16** — Niu, Xu, Shapiro and Furrer (2016). A security proof for time-energy high-dimensional key distribution against general attacks in the finite-key regime, resting on an entropic uncertainty relation derived for time and conjugate-time measurements that use dispersive optics, with a decoy-state protocol in the parameter estimation. Before it, general-attack security was proven only asymptotically. Seen only as the abstract shown in search-engine excerpts. *‘Finite-key analysis for time-energy high-dimensional quantum key distribution’, Physical Review A 94, 052323 (2016), arXiv:1606.08394*

- **Ord ’25** — Ord (2025). Shows that, within one suite of research-engineering tasks, the performance of AI agents on longer tasks can be explained by a constant rate of failing during each minute a human would take, so that each agent has a half-life; whether this holds on other task suites is stated as unknown. Seen only as the abstract shown in search-engine excerpts. *‘Is there a half-life for the success rates of AI agents?’, arXiv:2505.05115*

- **Jaca ’26** — Jaca, Török and Benedek (2026). Applies nonlinear dynamics to small chain-of-thought language models: random perturbations of fixed tiny norm on the prompt embedding produce intermittent, jump-like divergence of nearby trajectories. Exponents were fitted to distances between hidden-state and sentence-embedding trajectories, often with poor fits, so the authors rely mainly on a first-divergence time. The work does not test task outcomes, failure prediction or agent horizons. *‘Chaos in reason: How chain-of-thought LLMs can look for an answer’, arXiv:2607.27805*

- **Zhao ’26** — Zhao (2026). Argues that declining success curves across tasks cannot by themselves show how failure hazard changes within a task; shows what repeated runs and checkpoint outcomes can identify; finds on a controlled task that the same early steps are done worse when the task is longer; and recommends recording correctness at checkpoints fixed in advance. It uses survival and frailty models and no perturbations, forking or divergence measures, and flags the link from steps to rated human time as open. *‘Within-task hazards of AI agents: what time-horizon curves, repeated runs and step-level outcomes can identify’, arXiv:2611.32415*

- **Uddin ’25, methods** — Uddin, Vaidya, Choudhary, Chen, Salib, Huang, Englund and Soljačić (2025). Presents a platform that turns a user’s goal into a free-space optical setup with a fine-tuned language model, assembles it with a robot arm, aligns it and runs measurements. The body states that the training layouts were synthetic: one reference layout each for Michelson, Mach–Zehnder, Hong–Ou–Mandel and 4f setups, varied by scaling, rotation, translation and reflection; the tuned model is reported above 80 percent accuracy before validation. *‘AI-Driven Robotics for Optics’, arXiv:2505.17985*

- **OmniSch ’26** — OmniSch authors (2026); author list not captured. Introduces a benchmark of real circuit-board schematics that scores multimodal models on turning the image into a netlist graph with components, connections and geometry, and reports that current models struggle to combine precise grounding with consistent connectivity. Seen only as search-engine excerpts. *‘OmniSch: A Multimodal PCB Schematic Benchmark For Structured Diagram Visual Reasoning’, arXiv:2604.00270*

- **Tinsley ’16** — Tinsley, Molodtsov, Prevedel, Wartmann, Espigulé-Pons, Lauwers and Vaziri (2016). Reports that people can detect a single photon arriving at the cornea with a probability significantly above chance, using a quantum light source that produces single-photon states and a forced-choice procedure. Seen only as the abstract shown in search-engine excerpts. *‘Direct detection of a single photon by humans’, Nature Communications 7, 12172, doi:10.1038/ncomms12172*

- **Holmes ’18** — Holmes, Wang and Kwiat (2018). A correspondence on the 2016 experiment whose title states its conclusion: still no evidence for single-photon detection by humans. Only the title and the opening of the abstract were seen, in a search-engine excerpt; the argument itself was not read. *‘Correspondence: Still no evidence for single photon detection by humans’, arXiv:1707.09341*

- **van der Reep ’23** — van der Reep, Molenaar, Löffler and Pinto (2023). A feasibility study, by computer simulation only, of measuring a person’s accuracy at each small photon number with weak ordinary light pulses at 500 nm, a two-interval forced choice and a Bayesian fit. It finds at least 5,000 trials, at least three intensity levels and mean photon numbers of 1 to 4 workable, and lists doubts about receptor independence, steadiness and fatigue. It reports no human data. *‘Quantum detector tomography applied to the human visual system: a feasibility study’, J. Opt. Soc. Am. A 40, 285–293; arXiv:2209.06693*

- **AISLE ’26** — Zhang, Huang, He and 37 co-authors (2026). Introduces an open, distributed network of automated laboratories that runs experiments proposed by AI agents on real instruments. Nine language models, 4,303 real experiments: on comparable optimisation tasks success fell from 87 percent in simulation to 7 percent on hardware, which the authors attribute largely to saturation and measurement noise missing from the simulator. No noise-limited ceiling is reported, the prompts did not ask models to check the instrument, and a Bayesian optimisation baseline scored 59.5 in simulation and 0.0 on hardware. *‘AI Scientists’ Last Exam: Nature as the Last Verifier Towards Closed-Loop Discovery’, arXiv:2612.09490*

- **Baird ’23** — Baird and Sparks (2023). A protocol for building a minimal self-driving laboratory that matches colours with LEDs and a light sensor under a small microcontroller, with Bayesian optimisation, for under 100 US dollars and less than an hour of setup by the authors’ account. Seen only as abstracts in search-engine excerpts. *‘Building a Hello World for self-driving labs: The Closed-loop Spectroscopy Lab Light-mixing demo’, STAR Protocols 4, 102329, doi:10.1016/j.xpro.2023.102329*

- **colour testbed ’26** — Testbed authors (2026); author list not captured. A physical testbed built from a commercial laboratory robot that compares Bayesian and agentic optimisation on a closed-loop colour-formulation task; in one campaign the agent checked for drift and concluded it had reached the noise floor. Seen only as search-engine excerpts. *‘A Physical Testbed for Self-Driving Laboratories: Comparing Bayesian and Agentic Optimization in a Minimal Closed-Loop Color Formulation Task’, arXiv:2611.11690*

- **Pennycook ’20** — Pennycook, Bear, Collins and Rand (2020). Shows that attaching warnings to a subset of false news headlines produces an implied truth effect: false headlines that are not tagged are treated as validated and seen as more accurate. Study 1 had 5,271 participants, and the direct effect of the warnings is described as modest. Seen only as the abstract on a repository page in a search-engine excerpt. *‘The Implied Truth Effect’, Management Science 66(11), 4944–4957, doi:10.1287/mnsc.2019.3478*

- **Zhang ’26, provenance** — Zhang, Huang, Lee, Starner and Rekimoto (2026). Shows 81 online readers short academic-style summaries under three interfaces. The gap between veracity ratings of true and fabricated text was -0.50 with no disclosure, 1.66 with a plain AI banner and 4.15 with a document-level provenance indicator. The indicator used idealised signals; claim-level labels were not tested with readers, and spillover of trust onto unlabelled content was not examined. *‘Beyond Made with AI: Visualizing Provenance Density to Mitigate the Transparency Penalty’, arXiv:2609.03460*

- **Ding ’25, trust** — Ding, Facciani, Poudel, Joyce, Aguinaga, Veeramani, Bhattacharya and Weninger (2025). A live question-answering experiment in which trust in AI answers rose significantly when citations were present, even when the citations were random, and fell when participants checked them. Seen only as an abstract in search-engine excerpts. *‘Citations and Trust in LLM Generated Responses’, arXiv:2501.01303*

- **Beaucé ’23** — Beaucé, Poli, Waldhauser, Holtzman and Scholz (2023). Builds a catalogue of 191,569 earthquakes for the ten years before the 2019 magnitude 7.1 Ridgecrest earthquake, about 44 times the standard catalogue, and finds tidal modulation of seismicity along the fault becoming strong and significant about 1.5 years before the mainshock. A nearby control area showed no enhancement, a wider analysis box weakened the signal, and the cause is called elusive. No other sequence is tested; the workflow is offered for other fault systems, and the catalogue is public. *‘Enhanced Tidal Sensitivity of Seismicity Before the 2019 Magnitude 7.1 Ridgecrest, California Earthquake’, Geophysical Research Letters 50, e2023GL104375, doi:10.1029/2023GL104375*

- **QTM catalogue page** — Southern California Earthquake Data Center catalogue page (undated). The data centre’s page for the template-matching seismicity catalogue of southern California: a superset of the standard catalogue for 2008 to 2017 with more than 1.81 million earthquakes, and a higher-confidence version of about 900,000. Seen only as a search-engine excerpt. *scedc.caltech.edu, ‘The QTM Seismicity Catalog’; reference Ross, Trugman, Hauksson and Shearer (2019), Science*

- **Glasgow ’25** — Glasgow and co-authors (2025); author list not captured. Finds no significant tidal triggering in declustered catalogues of induced earthquakes in Oklahoma and Kansas, and shows why clustered catalogues must be declustered before such tests. Seen only as search-engine excerpts. *‘Induced Earthquakes Are Generally Not Tidally Triggered in Oklahoma and Kansas’, Journal of Geophysical Research: Solid Earth, doi:10.1029/2024JB030254*

- **Grandin ’25, review** — Grandin, Ledvina and 19 co-authors (2025). A review of citizen science in space and atmospheric sciences. It credits auroral photographers with bringing STEVE to scientists’ attention, citizen photographs with the study of auroral dunes, amateur observers in Finland and Sweden with several new halos reported through a public archive, and a volunteer following a real-time classification stream with the dawnside counterpart of STEVE. It discusses machine learning only in general terms, argues that humans are better at spotting unusual features, and lists calibration and copyright as open problems. About the first four fifths of the page were read. *‘Citizen Science in Space and Atmospheric Sciences: Opportunities and Challenges’, doi:10.1007/s10712-025-09888-6*

- **Grandin ’26, storm** — Grandin, Bruus, Ledvina and about a dozen co-authors (2026). Collects citizen observations of the 10 May 2024 geomagnetic superstorm: 696 survey reports from over 30 countries and 186 observations from a public, content-moderated archive with an open interface that holds more than 10,000 open-access observations. Selection and corrections were manual, form identifications were not systematically validated, and no machine learning or automated image search is described. *‘The Gannon Storm: Citizen science observations during the geomagnetic superstorm of 10 May 2024’, arXiv:2610.19929*

- **Palmroth ’20** — Palmroth, Grandin, Helin and co-authors (2020). Presents a new auroral form named the dunes, photographed by citizen observers on 7 October 2018 from several places in Finland and Sweden, and interprets it as a sign of atmospheric waves. Seen only as abstracts in search-engine excerpts. *‘Citizen Scientists Discover a New Auroral Form: Dunes Provide Insight Into the Upper Atmosphere’, AGU Advances, doi:10.1029/2019AV000133*

- **Durre ’08** — Durre, Menne and Vose (2008). Sets out how to evaluate quality-assurance checks on weather data. It records real events rejected by checks, including unusually warm tropical Pacific sea temperatures during the 1982/83 El Niño and a 488 mm rainfall total coinciding with a 1971 hurricane; estimates false alarms for a rainfall check at about 3 to 50 percent depending on threshold; judges samples of ten flagged values per bin by hand against neighbours, observer forms, cyclone tracks and newspapers; and uses clusters of flags to diagnose a systematic error. *‘Strategies for Evaluating Quality Assurance Procedures’, Journal of Applied Meteorology and Climatology 47, June 2008*

- **Durre ’10** — Durre and co-authors (2010); author list not captured. Describes the automated quality-assurance system of the main daily weather archive: 19 checks that flag 0.24 percent of observations, 3.6 million of more than 1.5 billion values, with thresholds set from manual review of samples. The false-positive rate appears as 1 to 2 percent in a conference abstract and as 1 to 22 percent in one excerpt of the journal abstract. Seen only as search-engine excerpts. *‘Comprehensive Automated Quality Assurance of Daily Surface Observations’, Journal of Applied Meteorology and Climatology 49(8), 2010*

- **Allen ’26** — Allen and Peterson (working paper, February 2026). Fourteen frontier models analysed simulated hospital-merger price data (50 hospitals, 18 treated and 32 control) with code execution under a neutral prompt, a prompt asking to show prices rose, and one asking to show they did not, mostly 30 runs each. Estimates shifted with the requested result, most strongly in several of the most accurate models. No remedy was tested. *‘Intelligence Without Integrity: Why Capable LLMs May Undermine Reliability’, arXiv:2602.20440*

- **MacCoun ’17** — MacCoun and Perlmutter (2017). A chapter on blind analysis as a correction for confirmation bias. It describes hidden offsets added to results until the analysis is settled, added noise, and scrambled labels; gives physics examples; and shows published estimates of several constants tracking the running average of earlier estimates more closely than their error bars imply. *‘Blind Analysis as a Correction for Confirmatory Bias in Physics and in Psychology’, in Psychological Science Under Scrutiny, Wiley, 2017, ch. 15*

- **Cuccarese ’26** — Cuccarese (2026, by arXiv number; no date on the page). A protocol that replaces entity names such as gene symbols and stock tickers with anonymous codes before an AI analysis, keeping all numeric values, to audit how far the model leans on memorised knowledge. Blinding changed 16 percent of top-20 picks in one task and about 7 of 20 in another. *‘Epistemic Blinding: An Inference-Time Protocol for Auditing Prior Contamination in LLM-Assisted Analysis’, arXiv:2604.06013*

- **Bassa ’24** — Bassa, Di Vruno, Winkel, Jozsa, Brentjens and Zhang (2024). Reports unintended broadband radio emission from second-generation Starlink satellites with the LOFAR telescope at 40 to 70 MHz and 110 to 188 MHz: 15 to 1,300 Jy between 56 and 66 MHz and 2 to 100 Jy near 120 and 161 MHz, up to 32 times stronger than the first generation after correcting for distance, and above thresholds recommended to protect a radio-astronomy band. *‘Bright unintended electromagnetic radiation from second-generation Starlink satellites’, arXiv:2409.11767 (A&A 689, L10)*

- **Grigg ’25** — Grigg, Tingay and Sokolowski (2025). A survey of about 76 million all-sky images over about 29 days with a prototype low-frequency station: 112,534 detections of 1,806 different Starlink satellites, 76 and 71 percent of two newer models, a satellite in up to about 30 percent of images in the worst datasets, detections inside two protected bands, and reflections of terrestrial FM radio off the satellites. *‘The Growing Impact of Unintended Starlink Broadband Emission on Radio Astronomy in the SKA-Low Frequency Range’, arXiv:2506.02831 (A&A 699, A307)*

- **Singh ’19** — Singh, Sasikumar Raja, Subramanian, Ramesh and Monstein (2019). A method for detecting solar radio bursts that also describes the e-CALLISTO network: more than 150 stations installed with about 52 uploading regularly, mostly log-periodic antennas, receivers built for 45 to 870 MHz with station-chosen windows, 200 channels per spectrum every 0.25 s, 1 ms integration and about 300 kHz bandwidth. *‘Automated Detection of Solar Radio Bursts using a Statistical Method’, arXiv:1906.11780*

- **Chou ’18** — Chou, Shen, Lin, Yue, Chen, Liu and Lin (2018). Reports that a Falcon 9 launch on 24 August 2017 produced circular shock waves in the ionosphere and then a plasma hole about 900 km across, with total electron content 10 to 70 percent below reference days. Seen only as search-engine excerpts. *‘Gigantic Circular Shock Acoustic Waves in the Ionosphere Triggered by the Launch of FORMOSAT-5 Satellite’, Space Weather 16(2), 172–184, doi:10.1002/2017SW001738*

- **Sarrazin ’82** — Sarrazin, Institute for Telecommunication Sciences (1982). A government technical report on an Atlas-Centaur launch of 20 September 1979. Shortwave listeners monitored 86 paths on two special broadcasts; the hole grew to cover the control points of many paths, the expected blackout did not occur, the minor fadeouts were unrelated to the hole’s location, and the effect on signals crossing the rocket’s path was judged negligible. *‘Investigation of HF Propagation Conditions Associated with the Third High Energy Astrophysical Observatory Launch’, NTIA Technical Report TR-82-110*

- **WSPR poster ’24** — Robinett and Elliott, workshop poster (2024). States that more than 4,000 amateur stations continuously exchange beacon signals in one weak-signal format, and that records of over 3 million receptions a day are publicly available in a database. Seen only as a search-engine excerpt. *‘High Resolution WSPR Transmissions for Ionospheric Research’, HamSCI Workshop 2024*

- **Larson profile** — A space agency’s data-user profile (page not opened). Describes how a technique for measuring soil moisture, vegetation water content and snow depth from reflected GPS signals began with a geodesist’s efforts to deal with unwanted signal noise in plate-motion research. Seen only as a search-engine excerpt. *NASA Earthdata, data user profile of Kristine M. Larson*

- **Glanzer ’23** — Glanzer and co-authors (2023). Presents the classification of 233,981 glitches from one LIGO site and 379,805 from the other into morphological classes, by citizen-science volunteers and machine learning, up to the end of the third observing run. Seen only as search-engine excerpts. *‘Data quality up to the third observing run of Advanced LIGO: Gravity Spy glitch classifications’, Class. Quantum Grav. 40, 065004 (arXiv:2208.12849)*

- **Mao ’26, sources** — Mao (August 2026). A protocol in which a system generates research questions from literature before a cutoff and a separate later corpus labels each one, with an astronomy pilot of ten questions and a scaled run of 424. Questions are built from claims in published papers; no instrument documentation, quality flags or artefact catalogues are used. Two human annotators agreed only weakly. *‘Historical Backtesting for Scientific Question Discovery: A Protocol and Astronomy Pilot’, arXiv:2608.16795*

- **radar operations page** — The weather-radar network’s operations centre, a government agency. Explains that the clutter filter removes returns with little or no motion, that rotating turbine blades are processed as weather, and that no filter currently removes turbine clutter while keeping weather. Reflectivity, velocity and spectrum width are affected; beyond 18 km turbines generally affect only the lowest scan and the clutter stays within the wind-farm area. The page does not address turbines that are not rotating. *NOAA Radar Operations Center, ‘How rotating wind turbine blades impact the NEXRAD Doppler weather radar’*

- **Frech ’26** — Frech, Boehm and Tracksdorf (2026). Describes an operational wind-turbine-clutter detection algorithm on 17 weather radars and validates it against operator data from two turbines about 9.5 km from one radar: clutter power near −50 dB below 1 rpm, mostly −25 to 0 dB above about 5 rpm, detection near 90 percent above about 6 rpm. It monitors the clutter and does not use it to monitor turbine operation; curtailment and yaw are not analysed. *‘Monitoring and quantifying wind turbine clutter in DWD weather radar measurements’, Atmos. Meas. Tech. 19, 1711–1727 (2026)*

- **camera-trap manual ’12** — Meek, Ballard and Fleming, Invasive Animals Cooperative Research Centre (2012). A camera-trapping manual. The part fetched says time-lapse cameras are useful for fauna such as insects that may not trigger a passive infrared sensor, and describes false triggers from warming vegetation. A search-engine excerpt of the same manual adds that insects are often captured on camera-trap images and that it is uncertain whether the insect was the trigger or incidental; that sentence was not reached in the part fetched. *PestSmart Toolkit, camera trap manual (2012)*

- **Swanson ’15** — Swanson, Kosmala, Lintott, Simpson, Smith and Packer (2015). Describes a survey of 225 camera traps across 1,125 square kilometres of a national park from June 2010 to May 2013: about 1.2 million image sets, with animals in 322,653, so roughly 73 percent empty. Cameras trigger on heat and motion; early infrared-flash cameras gave poor night images and were replaced by incandescent-flash cameras that take one photo per night trigger. Insects are not mentioned. *‘Snapshot Serengeti, high-frequency annotated camera trap images of 40 mammalian species in an African savanna’, Scientific Data 2:150026 (2015)*

- **insect monitoring review ’21** — Authors not captured (2021). A review of standards for monitoring insects, stating that researchers need more systematic and long-term monitoring of insect abundance and diversity and that few existing schemes are standardised. Seen only as search-engine excerpts. *‘Standards and Best Practices for Monitoring and Benchmarking Insects’, Front. Ecol. Evol. 8:579193 (2021)*

- **Román ’25** — Román, González-Fernández, Antuña-Sánchez and colleagues (2025). Retrieves night-time aerosol optical depth from star photometry with eight all-sky cameras at nine sites, using 56 stars and images every two minutes. Against collocated moon photometers the camera values read about 0.02 high with a precision of 0.03 to 0.04. The paper counts about five star photometers in operation worldwide and notes that moon photometers cover only part of the night and of the lunar cycle. Meteor cameras are not mentioned in the part read. *‘Star photometry with all-sky cameras to retrieve aerosol optical depth at nighttime’, Atmospheric Measurement Techniques 18, 2847 (2025), doi:10.5194/amt-18-2847-2025*

- **GMN report ’25** — Roggemans, Campbell-Burns, Kalina, McIntyre, Scott, Šegon and Vida (2026). The meteor network’s own annual report. It says the network began at the end of 2018 with six cameras, had 1,365 cameras operational in 2025, and that its results and data are publicly available and updated daily. No licence is stated in the part read. *‘Global Meteor Network report 2025’, eMetN Meteor Journal, February 2026*

- **GMN flux ’22** — Authors not captured (2022); a Global Meteor Network paper. A method for computing meteor shower flux from the network’s video data. Its body says the photometric offset can change by up to one magnitude during a night as sky conditions change, derives the stellar limiting magnitude from that offset, and counts a period as clear when at least half the predicted catalogue stars are detected. *‘Computing optical meteor flux using Global Meteor Network data’, arXiv:2206.11365*

- **RTKLIB code** — The author of an open-source satellite-positioning library (2018). The library’s source. Its troposphere model sets the sea-level temperature to a constant 15.0 degrees, computes pressure from 1013.25 hectopascals and height, and takes relative humidity as an input; a set of fallback ionosphere parameters is dated 1 January 2004. The code was read, not run. *RTKLIB repository on GitHub, tomojitakasu/RTKLIB, file src/rtkcmn.c, commit 71db0ff (30 January 2018)*

- **Py-ART code** — Contributors to an open-source weather-radar toolkit (2026). The toolkit’s source. Its routine that converts antenna coordinates to positions uses an effective Earth radius of four-thirds of 6,371 kilometres, described in the code as the standard-atmosphere model. The code was read, not run. *Py-ART repository on GitHub, ARM-DOE/pyart, file pyart/core/transforms.py, commit 5b664b2 (18 December 2026)*

- **RMS code** — Contributors to the open-source meteor station software (2026). The station software’s source. Its extinction routine computes a loss per unit air mass from fixed Rayleigh, aerosol and ozone terms, the aerosol term depending on station height alone, multiplied by one scale factor whose default is 0.6. Its nightly recalibration fits a photometric offset for each image and saves a plot of the offset against time. The code was read, not run. *RMS repository on GitHub, CroatianMeteorNetwork/RMS, commit 59b74fc (8 September 2026)*

- **Bevis ’92** — Bevis, Businger, Herring, Rocken, Anthes and Ware (1992). Presents an approach to sensing atmospheric water vapour with satellite positioning signals. The delay that water vapour adds is expressed as a time-varying zenith wet delay, retrieved by filtering the positioning data, and converted with surface temperature and pressure into the water vapour overhead. *‘GPS meteorology: remote sensing of atmospheric water vapor using the Global Positioning System’, Journal of Geophysical Research 97 (D14), 15787 (1992), doi:10.1029/92JD01517*

- **Tichý ’23** — Tichý, Axmanová, Dengler, Guarino, Jansen, Midolo and colleagues (2023). A harmonised dataset of indicator values for 8,908 European vascular plant species, 8,168 of them with a light value on the original nine-degree scale, compiled from the original values and regional datasets and deposited openly. *‘Ellenberg-type indicator values for European vascular plant species’, Journal of Vegetation Science 34, e13168 (2023); data at doi:10.5281/zenodo.7427088*

- **shade index, N. America** — Authors not captured (journal article, year not captured). Develops a shade-tolerance index from 1 to 9 for 347 common forest understory species of north-eastern North America, drawing on three sources including a survey of experts, and notes there was no North American equivalent of the European light values for understory plants. Seen only as a search-engine excerpt. *‘A shade tolerance index for common understory species of northeastern North America’, Ecological Indicators*

- **photo-site forum ’22** — Users of a nature-photo site’s community forum (June 2022). A forum thread. A user reports that a downloaded photo has no exposure metadata while the photo’s information page shows it, and asks for it through the programming interface. Replies say reading the photo page is the only practical route for regular users and that adding it to the interface is unlikely. *iNaturalist Community Forum, ‘Can I, through the API, readout the stripped EXIF information of Photos?’, 25 June 2022*

- **SimuHome ’26** — Seo, Yang, Pyo, Kim, Lee and Jo (2026). A smart-home simulator built on an industry device standard: agents control devices through its interface and see how the actions change temperature, humidity and other variables over time. Its benchmark has 600 episodes in 12 categories. Evaluation runs entirely in the simulator; no test in a real home is reported. *‘SimuHome: A Temporal- and Environment-Aware Benchmark for Smart Home LLM Agents’, arXiv:2509.24282*

- **Claude-Light ’25** — Kitchin (2025). Describes a small, remotely accessible instrument for practising laboratory automation: a three-colour light whose levels are set over the web and a photometer that returns ten channels. It is meant for learning scripting, design of experiments and optimisation on a real device with real noise before moving to larger self-driving laboratories. *‘The Evolving Role of Programming and LLMs in the Development of Self-Driving Laboratories’, arXiv:2504.13870*

- **Dalton ’00** — Dalton (2000). A review of fragrance perception. Makers often hear that a product’s scent fades quickly; the review attributes this to olfactory adaptation, in which continued exposure lowers an odour’s perceived intensity and detectability, in the receptors and in higher brain regions. In a two-week study people whose bedrooms were continuously scented became less sensitive to that scent. Perfumers and evaluators limit how long they expose themselves to one fragrance. *‘Fragrance perception: From the nose to the brain’, Journal of Cosmetic Science 51(2) (2000)*

- **perfume seller’s blog** — A perfume seller (blog, undated). A blog article on why people stop smelling their own perfume. It cites a 1970 laboratory study in which more than half of adaptation often occurred within the first two minutes, a 1996 study of reduced sensitivity lasting up to two weeks, and a 2015 study in which 34 percent of 99 people could not smell at least one of 20 odours. A seller’s summary. Seen only as search-engine excerpts. *scento.com, ‘Why Can’t I Smell My Own Perfume? What the Science Says’*

- **Sobarzo ’25, full article** — Sobarzo, Pertl, Balazs, Costanzo, Sauer, Foelske, Ostermann, Pichler, Wang, Nagata, Bonn and Waitukaitis (2025). Eight identical squares of silicone rubber (PDMS), one square centimetre each, pressed together at about 45 kilopascals, with charge read by an electrometer and a Faraday cup after discharging with photoionizers. Pristine sets formed a perfect triboelectric series around the fifth attempt, after about 175 contacts; the more-contacted sample charges negative. Contacted surfaces were smoother at the finest scales; composition was unchanged; ordinary humidity history did not matter. Only this material was tested; the authors conjecture the effect occurs in other polymers and say more experiments are needed. *‘Spontaneous ordering of identical materials into a triboelectric series’, Nature 638, 664–669 (2025), doi:10.1038/s41586-024-08530-6*

- **referee report ’25** — A referee of the 2025 paper (published review file). The published peer-review file of the paper on identical silicone samples: one referee notes that the self-ordering and memory effect are shown for a single polymer and that it is not known whether this is a general trend for all polymers. Seen only as a search-engine excerpt. *Peer Review File, ‘Spontaneous Ordering of Identical Materials into a Triboelectric Series’, Nature (2025), supplementary file to doi:10.1038/s41586-024-08530-6*

- **Wang ’19, magnetic sense** — Wang, Hilburn, Wu, Mizuhara, Cousté, Abrahams, Bernstein, Matani, Shimojo and Kirschvink (2019). Thirty-six adults sat in darkness inside a shielded cage while three-axis coils about two metres across rotated a field of about 35 microtesla over a tenth of a second, more than 100 trials a run. Alpha brainwave power began to fall about a tenth of a second after a rotation, dropped by up to about 50 percent and recovered within about a second. With a downward field, counter-clockwise swings gave about three times the response of clockwise swings, which did not differ from no rotation; upward-field rotations gave no response; sham runs with double-wrapped coils showed no major change. Saline and melon phantoms showed the induced artefact but no alpha drop. Four strong responders were retested weeks to months later with similar results. *‘Transduction of the Geomagnetic Field as Evidenced from alpha-Band Activity in the Human Brain’, eNeuro 6(2), ENEURO.0483-18.2019 (2019), doi:10.1523/ENEURO.0483-18.2019*

- **energy agency, Virginia ’26** — U.S. Energy Information Administration (May 2026). Commercial electricity sales in Virginia rose by nearly 30.0 million megawatt-hours between 2019 and 2025, faster than in any state but Texas, driven largely by data centres. In the Dominion zone the summer 2025 peak was 23,905 megawatts, 23 percent above 2019, and the winter 2025 to 2026 peak was 25,413 megawatts, 45 percent above; 47 of the 50 highest hourly loads since 2019 fell in 2024 or 2025. By the automated reader’s account the article reports no minimum or overnight loads, gives no figure for data-centre load, and does not estimate it from the hourly shape. An agency’s own analysis. *eia.gov, Today in Energy, ‘Commercial electricity sales have soared in Virginia, driven by data centers’, 5 May 2026*
