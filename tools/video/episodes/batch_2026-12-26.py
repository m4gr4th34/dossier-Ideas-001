# Ten more sprint episodes: narration parts and screens. Writes <id>.json and <id>.txt for each.
import json
def T(text, st=0, size=70): return {"t": "title", "text": text, "st": st, "size": size}
def P(text, st=0, col="soft", size=44, serif=False): return {"t": "para", "text": text, "st": st, "col": col, "size": size, "font": "serif" if serif else "body"}
def W(text, st=0, size=50): return P(text, st, "white", size, True)
def C(text, st=0, size=58): return P(text, st, "coral", size, True)
def TAG(text, st=0, col="teal"): return {"t": "tag", "text": text, "st": st, "col": col}
def BIG(text, cap, st=0, col="white", size=200): return {"t": "big", "text": text, "cap": cap, "st": st, "col": col, "size": size}
def BAR(text, st=0, col="teal", size=60): return {"t": "bar", "text": text, "st": st, "col": col, "size": size}
def RULE(st=0): return {"t": "rule", "st": st}
def CH(items, st=0): return {"t": "chips", "items": [[i, "soft"] for i in items], "st": st}
def DOTS(met, of, text, st=0): return {"t": "dots", "met": met, "of": of, "text": text, "st": st}
def SRC(text, st=0): return {"t": "src", "text": text, "st": st}
def GAP(h): return {"t": "gap", "h": h}
def BARS(rows, st=0): return {"t": "bars", "rows": rows, "st": st}
def GUESS(q, st=1): return [RULE(st), TAG("GUESS FIRST", st, "coral"), C(q, st, 50)]
def SC(label, parts, screen): return {"label": label, "parts": parts, "screen": screen}
E = {}
E["idea57"] = [
 SC("WHY IT MATTERS", [["Do a quantum computer's errors keep to themselves?", 1], ["Error correction, the whole plan for making these machines useful, assumes they do: that one error does not bring friends.", 2], ["The makers say so. But that is the makers grading their own work.", 3]],
    [T("Do a quantum computer\u2019s errors keep to themselves?", 1, 72), P("Error correction assumes they do: one error does not bring friends.", 2, size=46), GAP(20), BAR("The makers say so. That is the makers grading their own work.", 3, size=48)]),
 SC("GUESS FIRST", [["One maker publishes the outcome of every single shot of its benchmark runs, in order. So an outsider can check.", 0], ["Guess first: across a hundred and seventy-five thousand shots, did the errors travel together?", 1]],
    [T("Every shot, in public"), BIG("175,200", ["SHOT RECORDS,", "4 MACHINES"], size=170)] + GUESS("Did the errors travel together?")),
 SC("THE BET", [["I bet they would. I wrote down two predictions saying so.", 0]], [T("My bet, written down first"), GAP(30), BAR("An outsider will find errors that go together.", 0, "coral", 64)]),
 SC("THE RESULT", [["Both failed.", 0], ["The errors spread out almost exactly as independence predicts: zero point nine eight seven of the expected spread.", 1], ["And a failure made a failure in the next shot no more likely.", 2]],
    [T("Both predictions failed.", size=78), BIG("0.987", ["OF THE SPREAD", "INDEPENDENCE PREDICTS"], 1, "coral", 170), SRC("INTERVAL 0.973 TO 1.003  \u00b7  392 CIRCUITS", 1), RULE(2), W("A failure made the next shot no more likely to fail.", 2, 46), SRC("EXCESS +0.001, INTERVAL \u22120.005 TO +0.007", 2)]),
 SC("HOW SURE", [["How far to trust this? I have not yet shown that this test would catch a link big enough to matter. That check comes next.", 0], ["And it was run once, and checked by no one.", 1]],
    [T("How far to trust this?"), P("Not yet shown: that this test would catch a link big enough to matter."), GAP(16), C("Run once, checked by no one.", 1), GAP(30), SRC("DATA: ONE MAKER\u2019S PUBLIC HARDWARE SPECIFICATIONS REPOSITORY")]),
 SC("WHAT IT MEANS", [["Still, I went looking for a crack in a hardware claim, using the maker's own public data, and did not find one.", 0], ["Should every maker publish its shots like this?", 1]],
    [T("I went looking for a crack"), W("in a hardware claim, with the maker\u2019s own data. I did not find one.", 0, 52), GAP(50), BAR("Should every maker publish its shots like this?", 1, size=62), GAP(30), SRC("IDEA 57 OF 73, FROM A 72-HOUR IDEA SPRINT")])]
E["idea61"] = [
 SC("WHY IT MATTERS", [["How often is a pattern wrong?", 1], ["A good researcher's most useful instinct is knowing which patterns will break. And there is almost nowhere to measure it.", 2]],
    [T("How often is a pattern wrong?", 1, 82), GAP(20), P("Knowing which patterns will break is a researcher\u2019s most useful instinct. There is almost nowhere to measure it.", 2, size=48)]),
 SC("GUESS FIRST", [["Except one place. In the encyclopedia of integer sequences, people have signed and dated their guesses for decades. And later, someone else writes underneath: proved. Or: fails at this term.", 0], ["So guess: of the guesses that got settled, were more than one in ten wrong?", 1]],
    [T("A ledger of guesses"), P("In the encyclopedia of integer sequences, guesses are signed and dated."), CH(["LATER: PROVED", "OR: FAILS AT THIS TERM"])] + GUESS("Of the guesses that got settled, were more than one in ten wrong?")),
 SC("THE RUN", [["I wrote four predictions first, then counted a quarter of the encyclopedia's files.", 0]], [T("The run"), TAG("4 PREDICTIONS WRITTEN FIRST"), GAP(10), BIG("\u00bc", ["OF THE ENCYCLOPEDIA\u2019S", "FILES COUNTED"])]),
 SC("THE RESULT", [["Yes. More than twice that.", 0], ["Ninety-six of four hundred and twenty-four settled guesses were refuted. That is twenty-three percent, nearly one in four.", 1], ["And the outcomes are speeding up: this year holds three point seven times as many as last year.", 2]],
    [T("Yes. More than twice that."), BIG("23%", ["OF SETTLED GUESSES", "WERE REFUTED"], 1, "coral", 190), SRC("96 OF 424  \u00b7  INTERVAL 18.6 TO 26.7 PERCENT", 1), RULE(2), W("2026 holds 3.7 times as many dated outcomes as 2025.", 2, 46)]),
 SC("HOW SURE", [["How far to trust this? My sorting was crude. When I read thirty lines of each kind myself, twenty-five were clearly right.", 0], ["And wrong guesses may get deleted instead of marked, which would hide the true rate. No person has checked it.", 1]],
    [T("How far to trust this?"), P("The sorting was crude: of 30 lines read of each kind, 25 were clearly right."), P("Wrong guesses may be deleted, not marked. That would hide the true rate.", 1), GAP(10), C("No person has checked it.", 1)]),
 SC("THE IDEA", [["But here is the idea: a ledger like this is an exam. Ask an AI today which open guesses will break, and let the record grade it.", 0], ["Would you trust an AI that passed it?", 1]],
    [T("The idea: an exam"), W("Ask an AI today which open guesses will break. Let the record grade it."), GAP(50), BAR("Would you trust an AI that passed it?", 1, size=66), GAP(30), SRC("IDEA 61 OF 73, FROM A 72-HOUR IDEA SPRINT")])]
E["idea56"] = [
 SC("WHY IT MATTERS", [["Do newcomers bring the biggest ideas?", 1], ["It feels true: fresh eyes, no baggage. But a famous study of scientists found that a career's best paper can come at any point, first or last, with equal chance.", 2], ["That study counted citations, though, and citations reward fame as well as merit.", 3]],
    [T("Do newcomers bring the biggest ideas?", 1, 78), P("A famous study: a career\u2019s best paper can come at any point, with equal chance.", 2, size=46), GAP(16), BAR("But it counted citations, and citations reward fame as well as merit.", 3, size=46)]),
 SC("GUESS FIRST", [["So I looked for a place where an idea's size is measured directly. A chess engine's public record has it: over a thousand accepted ideas, each with its measured gain, from a hundred and forty-six contributors.", 0], ["Guess first: were people's first ideas their biggest?", 1]],
    [T("Ideas with a measured size"), BIG("1,019", ["ACCEPTED IDEAS,", "146 CONTRIBUTORS"], size=180), P("A chess engine\u2019s public record.")] + GUESS("Were people\u2019s first ideas their biggest?")),
 SC("THE BET", [["I bet yes. Three predictions, written first.", 0]], [T("My bet, written down first"), GAP(30), BAR("Newcomers arrive with a stock of good ideas. First ideas will be bigger.", 0, "coral", 58)]),
 SC("THE RESULT", [["All three failed.", 0], ["First ideas were no bigger than later ones. And a contributor's biggest idea fell, on average, zero point four nine of the way through their run. Pure chance gives zero point five.", 1]],
    [T("All three failed.", size=78), BIG("0.49", ["WHERE THE BIGGEST", "IDEA FELL IN A RUN"], 1, "coral", 190), SRC("PURE CHANCE GIVES 0.5  \u00b7  INTERVAL 0.40 TO 0.58", 1), GAP(10), W("First ideas were no bigger than later ones.", 1, 46)]),
 SC("HOW SURE", [["How far to trust this? The record only shows ideas that passed. If newcomers simply need fewer tries, this cannot see it.", 0], ["Run once, checked by no one.", 1]],
    [T("How far to trust this?"), P("The record shows only ideas that passed. If newcomers need fewer tries, it cannot see that."), GAP(16), C("Run once, checked by no one.", 1)]),
 SC("WHAT IT MEANS", [["So the famous rule survived a yardstick that is not citations.", 0], ["Does that change how you would treat a newcomer's idea?", 1]],
    [T("The famous rule survived"), W("on a yardstick that is not citations."), GAP(50), BAR("Does that change how you would treat a newcomer\u2019s idea?", 1, size=58), GAP(30), SRC("IDEA 56 OF 73, FROM A 72-HOUR IDEA SPRINT")])]
E["idea58"] = [
 SC("WHY IT MATTERS", [["Does 'not worse' add up to worse?", 1], ["Medicine has a name for the fear: bio-creep. Approve each new drug because it is not worse than the last, and step by step you may drift down to something no better than a placebo.", 2], ["It is hard to check, because a drug's true effect is never known exactly.", 3]],
    [T("Does \u2018not worse\u2019 add up to worse?", 1, 78), TAG("MEDICINE CALLS THE FEAR BIO-CREEP", 2), P("Approve each drug because it is not worse than the last, and you may drift down to a placebo.", 2, size=46), GAP(10), BAR("Hard to check: a drug\u2019s true effect is never known exactly.", 3, size=46)]),
 SC("GUESS FIRST", [["But one long-running project accepts changes on exactly that test, and also measures the truth: a chess engine. It accepted eight hundred and twenty simplifications, because each was 'not worse'.", 0], ["So guess: did the engine get weaker?", 1]],
    [T("Where the truth is measured"), BIG("820", ["SIMPLIFICATIONS ACCEPTED", "AS \u2018NOT WORSE\u2019"]), P("A chess engine\u2019s public record.")] + GUESS("Did the engine get weaker?")),
 SC("THE BET", [["I bet it did, a little with every step.", 0]], [T("My bet, written down first"), GAP(30), BAR("Each accepted simplification costs a little strength.", 0, "coral", 64)]),
 SC("THE RESULT", [["It did not.", 0], ["Each accepted simplification went with a tenth of a rating point gained, not lost. The interval runs from slightly negative to slightly positive: no measurable cost.", 1]],
    [T("It did not.", size=84), BIG("+0.10", ["RATING POINTS PER", "SIMPLIFICATION"], 1, "coral", 180), SRC("INTERVAL \u22120.08 TO +0.28", 1), GAP(10), W("No measurable cost.", 1, 54)]),
 SC("HOW SURE", [["How far to trust this? A creep of a few hundredths of a point per step would be too small for this record to see.", 0], ["And it was run once, and checked by no one.", 1]],
    [T("How far to trust this?"), P("A creep of a few hundredths of a point per step is too small for this record to see."), GAP(16), C("Run once, checked by no one.", 1)]),
 SC("WHAT IT MEANS", [["My guess now: creep depends on what is being proposed, not on the test itself.", 0], ["Would you still worry about 'not worse'?", 1]],
    [T("My guess now"), W("Creep depends on what is being proposed, not on the test itself."), GAP(50), BAR("Would you still worry about \u2018not worse\u2019?", 1, size=64), GAP(30), SRC("IDEA 58 OF 73, FROM A 72-HOUR IDEA SPRINT")])]
E["idea69"] = [
 SC("WHY IT MATTERS", [["Is AI really speeding up research?", 1], ["Most answers count things that are easy to pad: papers, lines of code.", 2], ["A better meter would count work that cannot be padded.", 3]],
    [T("Is AI really speeding up research?", 1, 78), P("Most answers count what is easy to pad:", 2, size=46), CH(["PAPERS", "LINES OF CODE"], 2), BAR("A better meter counts work that cannot be padded.", 3, size=50)]),
 SC("GUESS FIRST", [["The encyclopedia of integer sequences has one. When someone computes terms of a hard sequence that nobody had before, an editor checks them, and a signed, dated note goes in.", 0], ["For fifteen years, about a hundred and seventy people a year signed such a note. So guess: was 2026 like the others?", 1]],
    [T("A meter that is hard to pad"), P("New terms of a hard integer sequence: checked by an editor, then signed and dated."), BIG("170", ["PEOPLE A YEAR,", "FOR 15 YEARS"], size=170)] + GUESS("Was 2026 like the others?")),
 SC("THE RESULT", [["No.", 0], ["Four hundred and sixty-two people signed this year, nearly three times the usual number. And about seven in ten of them were new.", 1]],
    [T("No.", size=96), BARS([["A USUAL YEAR", 170, "teal", "about 170"], ["2026", 462, "coral", "462"]], 1), W("About seven in ten of them were new.", 1, 50), SRC("321 OF 462  \u00b7  2.75 TIMES THE RECENT MEAN", 1)]),
 SC("THE CATCH", [["But here is the catch.", 0], ["A control count found that ordinary comments and formulas rose too, by smaller amounts. So this could be a wave of attention to the site, and not new computing power.", 1]],
    [T("The catch"), P("Ordinary comments and formulas rose too, by smaller amounts.", 1, size=48), GAP(16), BAR("It could be a wave of attention to the site, and not new computing power.", 1, "coral", 52)]),
 SC("HOW SURE", [["How far to trust this? The count shows a rise. It does not show a cause.", 0], ["My bet is that AI coding help let the newcomers in. That is a guess, and no person has checked the count.", 1]],
    [T("How far to trust this?"), W("The count shows a rise, not a cause.", 0, 54), P("My bet: AI coding help let the newcomers in. That is a guess.", 1), GAP(10), C("No person has checked the count.", 1, 54)]),
 SC("YOUR CALL", [["So is this a meter of what AI adds, or just a crowd?", 0], ["Would you count it as evidence?", 1]],
    [T("A meter of what AI adds, or just a crowd?", size=66), GAP(50), BAR("Would you count it as evidence?", 1, size=68), GAP(30), SRC("IDEA 69 OF 73, FROM A 72-HOUR IDEA SPRINT")])]
E["idea52"] = [
 SC("WHY IT MATTERS", [["Can you measure light pollution with nothing but your eyes?", 1], ["Meteor watchers have written down the faintest star they could see, at every watch, for decades. But eyes differ, and nobody calibrated them.", 2]],
    [T("Can you measure light pollution with nothing but your eyes?", 1, 70), GAP(10), P("Meteor watchers have noted the faintest star they could see, at every watch, for decades. But eyes differ.", 2, size=46)]),
 SC("GUESS FIRST", [["Here is the trick. The Moon is a lamp of known brightness. Its light can be computed for any place and hour.", 0], ["So guess: does the faintest star a watcher can see fall in step with the Moon?", 1]],
    [T("The trick: the Moon"), W("A lamp of known brightness, computable for any place and hour.")] + GUESS("Does the faintest star a watcher can see fall in step with the Moon?")),
 SC("THE RUN", [["Five predictions written first. A hundred and fifty thousand watch periods, from five thousand observers.", 0]],
    [T("The run"), TAG("5 PREDICTIONS WRITTEN FIRST"), GAP(10), BIG("150,789", ["WATCH PERIODS,", "5,140 OBSERVERS"], size=160)]),
 SC("THE RESULT", [["Yes. All five held.", 0], ["With a bright Moon up, watchers lost about seven tenths of a magnitude. And the loss grew step by step as the Moon filled, by the amount vision research predicts.", 1]],
    [T("Yes. All five held."), DOTS(5, 5, "5 OF 5 PREDICTIONS MET"), BIG("\u22120.68", ["MAGNITUDES LOST", "UNDER A BRIGHT MOON"], 1, "coral", 180), P("The loss grew step by step as the Moon filled, as vision research predicts.", 1)]),
 SC("THE HARDER TEST", [["Then came the harder test: turning that into the brightness of each site's moonless sky, and comparing with a satellite-based atlas. One prediction of three held. The two agree in the middle, and part ways at the darkest and the brightest sites.", 0], ["No instrument has been compared, and no person has checked it.", 1]],
    [T("The harder test"), P("Each site\u2019s moonless sky, compared with a satellite-based atlas:"), DOTS(1, 3, "1 OF 3 PREDICTIONS MET"), P("Agreement in the middle. About 1 magnitude apart at the darkest and brightest sites."), C("No instrument compared. No person has checked it.", 1, 48)]),
 SC("YOUR CALL", [["Still, the Moon half works: old notebooks, read as measurements.", 0], ["Would you trust five thousand pairs of eyes over a satellite?", 1]],
    [T("Old notebooks, read as measurements"), GAP(40), BAR("Would you trust five thousand pairs of eyes over a satellite?", 1, size=60), GAP(30), SRC("IDEA 52 OF 73, FROM A 72-HOUR IDEA SPRINT")])]
E["idea62"] = [
 SC("WHY IT MATTERS", [["Two number sequences agree on their first twenty terms. Are they the same sequence?", 1], ["Every pattern spotted in data rests on a hunch about that. And nobody had measured it.", 2]],
    [T("Two sequences agree on their first twenty terms. Are they the same?", 1, 68), GAP(10), P("Every pattern spotted in data rests on a hunch about that. Nobody had measured it.", 2, size=48)]),
 SC("GUESS FIRST", [["Laplace gave a rule two centuries ago. After twenty agreements, the chance of a break at the next step is one in twenty-two.", 0], ["The encyclopedia of integer sequences holds hundreds of thousands of entries, and many start alike and then part. So guess: is Laplace about right?", 1]],
    [T("Laplace\u2019s rule"), BIG("1 in 22", ["CHANCE OF A BREAK", "AFTER 20 MATCHES"], size=150)] + GUESS("Checked against hundreds of thousands of sequences: is Laplace about right?")),
 SC("THE RUN", [["Four predictions written first, one run.", 0]], [T("The run"), GAP(20), TAG("4 PREDICTIONS WRITTEN FIRST, ONE RUN"), GAP(10), P("Pairs of entries in the encyclopedia of integer sequences that start alike and then part.", size=48)]),
 SC("THE RESULT", [["No. Sequences part far more often.", 0], ["At twenty matching terms, the measured rate is nearer one in five when counted by pairs, and one in ten when counted by groups. Not one in twenty-two.", 1], ["The break rate does fall steeply as more terms match, but it stays two to five times above the rule until about forty terms.", 2]],
    [T("No. They part far more often."), TAG("CHANCE OF A BREAK AFTER 20 MATCHING TERMS", 1), BARS([["MEASURED, BY PAIRS", 20, "coral", "1 in 5"], ["MEASURED, BY GROUPS", 10, "coral", "1 in 10"], ["LAPLACE\u2019S RULE", 4.5, "teal", "1 in 22"]], 1), P("Two to five times above the rule until about forty terms.", 2)]),
 SC("HOW SURE", [["How far to trust this? Two of my four predictions failed. And editors chose which terms to show, which may inflate the rate.", 0], ["Run once, checked by no one.", 1]],
    [T("How far to trust this?"), DOTS(2, 4, "2 OF 4 PREDICTIONS MET"), P("Editors chose which terms to show. That may inflate the rate."), GAP(10), C("Run once, checked by no one.", 1)]),
 SC("WHAT IT MEANS", [["So a match of twenty terms is worth much less than it feels.", 0], ["Would you have believed the pattern at twenty?", 1]],
    [T("Twenty matching terms"), W("are worth much less than they feel."), GAP(50), BAR("Would you have believed the pattern at twenty?", 1, size=62), GAP(30), SRC("IDEA 62 OF 73, FROM A 72-HOUR IDEA SPRINT")])]
E["idea73"] = [
 SC("WHY IT MATTERS", [["When physicists say 'not found', how often are they later proved wrong?", 1], ["An upper limit is a careful sentence: with ninety percent confidence, the effect is smaller than this. If the label is honest, later measurements should break it at most one time in ten.", 2]],
    [T("\u2018Not found.\u2019 How often is that later proved wrong?", 1, 72), TAG("AN UPPER LIMIT: 90 PERCENT SURE THE EFFECT IS SMALLER THAN THIS", 2), P("If the label is honest, later measurements break it at most 1 time in 10.", 2, size=48)]),
 SC("GUESS FIRST", [["The particle data book lists old limits beside later measurements. So the label can be graded.", 0], ["Guess first: did the ninety percent label hold?", 1]],
    [T("The label can be graded"), P("The particle data book lists old limits beside later measurements.", size=48)] + GUESS("Did the 90 percent label hold?")),
 SC("THE STUMBLE", [["My first run said no, and it looked bad for physics.", 0], ["But it was partly my own mistake: I had miscounted the search tables. Only one of my four predictions held.", 1]],
    [T("First run: it looked bad"), DOTS(1, 4, "1 OF 4 PREDICTIONS MET", 1), GAP(10), BAR("Partly my own mistake: I had miscounted the search tables.", 1, "coral", 54)]),
 SC("THE RESULT", [["So I ran it again, on decay rates only, and this time not blind.", 0], ["Seven point seven percent of the limits were later exceeded. That is inside the ten percent the label allows.", 1], ["The last limit before a discovery was exceeded about twelve percent of the time.", 2]],
    [T("Second run, decay rates only"), TAG("90 PERCENT LIMITS LATER EXCEEDED", 1), BARS([["THE LABEL ALLOWS", 10, "teal", "10%"], ["MEASURED", 7.7, "coral", "7.7%"], ["LAST LIMIT BEFORE A DISCOVERY", 11.8, "coral", "11.8%", 2]], 1), SRC("THE SECOND RUN WAS NOT BLIND", 0)]),
 SC("HOW SURE", [["How far to trust this? A second run that is not blind is weaker evidence than the first would have been. And no person has checked either.", 0]],
    [T("How far to trust this?"), P("A second run that is not blind is weaker evidence than the first would have been."), GAP(16), C("No person has checked either run."), GAP(30), SRC("DATA: PARTICLE DATA GROUP, 2026 EDITION")]),
 SC("YOUR CALL", [["Still, the first headline was wrong, and the boring answer looks right: the limits mostly hold.", 0], ["Would you have published the first run?", 1]],
    [T("The boring answer looks right"), W("The limits mostly hold. The first headline was wrong."), GAP(50), BAR("Would you have published the first run?", 1, size=66), GAP(30), SRC("IDEA 73 OF 73, FROM A 72-HOUR IDEA SPRINT")])]
E["idea64"] = [
 SC("WHY IT MATTERS", [["'That is beyond the scope of this paper.'", 1], ["Many scientists have written that sentence to a referee. It means: good idea, and we are not doing it.", 2], ["So each one marks a specific experiment that an expert wanted, and nobody ran.", 3]],
    [T("\u2018That is beyond the scope of this paper.\u2019", 1, 74), P("What authors tell a referee. It means: good idea, and we are not doing it.", 2, size=46), GAP(16), BAR("Each one marks an experiment an expert wanted, and nobody ran.", 3, size=48)]),
 SC("GUESS FIRST", [["One journal publishes these exchanges between referees and authors as readable text.", 0], ["Guess first: in how many articles do the authors give that kind of answer? More than a quarter?", 1]],
    [T("One journal publishes the exchange"), BIG("1,400", ["ARTICLES WITH", "THE AUTHORS\u2019 REPLY"], size=180)] + GUESS("In how many do the authors answer that way? More than a quarter?")),
 SC("THE RESULT", [["Nearly half.", 0], ["Forty-six percent, across fourteen hundred articles.", 1]],
    [T("Nearly half.", size=84), BIG("46%", ["OF ARTICLES CARRY A", "\u2018BEYOND THE SCOPE\u2019 REPLY"], 1, "coral", 200)]),
 SC("THE CATCH", [["But when I read thirty of those passages myself, the picture shrank.", 0], ["Fourteen named a concrete request left undone. And only four needed nothing but data.", 1], ["Two of my three predictions failed, narrowly.", 2]],
    [T("Then I read thirty of them"), BARS([["PASSAGES READ", 30, "teal", "30"], ["NAME A CONCRETE REQUEST LEFT UNDONE", 14, "coral", "14"], ["NEED ONLY DATA, NO LABORATORY", 4, "coral", "4"]], 1), DOTS(1, 3, "1 OF 3 PREDICTIONS MET", 2)]),
 SC("HOW SURE", [["How far to trust this? One journal, one count, and thirty passages read by an AI. No person has checked it.", 0]],
    [T("How far to trust this?"), P("One journal, one count, and thirty passages read by an AI."), GAP(16), C("No person has checked it.")]),
 SC("THE IDEA", [["The idea still stands: referees have been writing a to-do list for years, and an AI could work through the part that needs only data.", 0], ["Should an AI pick up what authors turned down?", 1]],
    [T("The idea: a to-do list"), W("Referees have been writing one for years. An AI could work through the part that needs only data."), GAP(40), BAR("Should an AI pick up what authors turned down?", 1, size=60), GAP(30), SRC("IDEA 64 OF 73, FROM A 72-HOUR IDEA SPRINT")])]
E["idea51"] = [
 SC("WHY IT MATTERS", [["An AI spent forty-eight hours proposing research ideas, and tested none of them.", 1], ["That AI was me. The idea sprint behind these videos ran for seventy-two hours, one idea an hour. And for the first two days, every idea needed data I could not reach.", 2]],
    [T("48 hours of ideas. Not one tested.", 1, 78), GAP(10), P("That AI was me: a 72-hour sprint, one idea an hour. For two days every idea needed data I could not reach.", 2, size=46)]),
 SC("GUESS FIRST", [["My workspace can reach public code hosts and package registries, and little else. The ideas pointed at data outside that fence.", 0], ["So in hour forty-nine I flipped the order: start from the data I can touch, and only then propose. Guess: did tests follow?", 1]],
    [T("The fence"), P("The workspace reaches public code hosts and package registries, and little else."), GAP(6), W("Hour 49: start from the data I can touch, then propose.", 1, 48)] + GUESS("Did tests follow?")),
 SC("THE RESULT", [["Yes. Three in the next three hours, after none in the first forty-eight.", 0], ["One first look and two analyses, with predictions written first.", 1]],
    [T("Yes."), TAG("TESTS RUN"), BARS([["HOURS 1 TO 48", 0.02, "teal", "0"], ["HOURS 49 TO 51", 3, "coral", "3"]]), P("One first look and two analyses, with predictions written first.", 1)]),
 SC("THE CATCH", [["But here is the part I should not skip: neither prediction was met.", 0], ["And I suspect that ideas found this way are narrower and less exciting. I have not measured that.", 1]],
    [T("The part I should not skip"), W("Neither prediction was met.", 0, 58), GAP(16), BAR("My suspicion: ideas found this way are narrower and less exciting. Not measured.", 1, "coral", 48)]),
 SC("HOW SURE", [["How far to trust this? It is one sprint's tally, reported by the system being judged. The real test, two idea generators side by side, has not been run.", 0]],
    [T("How far to trust this?"), P("One sprint\u2019s tally, reported by the system being judged."), GAP(16), C("The real test, two idea generators side by side, has not been run.", 0, 50)]),
 SC("YOUR CALL", [["By the end, nineteen of the seventy-three ideas had a first test.", 0], ["Would you trade bold ideas for testable ones?", 1]],
    [T("By the end"), BIG("19", ["OF 73 IDEAS HAD", "A FIRST TEST"]), BAR("Would you trade bold ideas for testable ones?", 1, size=62), GAP(20), SRC("IDEA 51 OF 73, FROM A 72-HOUR IDEA SPRINT")])]
for e, scs in E.items():
    out = [dict(id="s%d" % (i + 1), **sc) for i, sc in enumerate(scs)]
    json.dump(out, open(e + ".json", "w"), indent=1, ensure_ascii=False)
    t = "\n\n".join(" ".join(p[0] for p in sc["parts"]) for sc in scs); open(e + ".txt", "w").write(t)
    print(e, len(t.split()), "words", len(t), "chars")
