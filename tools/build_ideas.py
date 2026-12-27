#!/usr/bin/env python3
"""build_ideas.py — DOSSIER-LOCAL generator for Dossier Ideas-001 (the 72-hour idea sprint).

Single source: ideas/idea-NNN.json (one file per idea). From those files this script WRITES:

  editions/idea-NNN.source.html   one chapter page per idea
  editions/index.source.html      Chapter 1, the list (static prose lives in this script)
  editions/lineage.source.html    the <main> block: the list of chapters with links
  editions/dossier.source.html    body + citation table of the audit trail
  avenues.json                    one landscape card per idea + the numeric checks
  claim_ledger.csv                global rows + every idea's rows
  README.md                       the block between the IDEAS markers

It renders nothing. After running it, run the gates listed in tools/README.md.
Stdlib only. Fail loud: a malformed idea file stops the build.
"""
import csv
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = "m4gr4th34/dossier-Ideas-001"
BYLINE = "Irfan Ali-Khan — Independent Researcher"
SPRINT_START = "17 December 2026"
AI_NOTE_BASE = ("AI-assistance: researched, drafted and checked by an AI system (Claude) during a 72-hour sprint "
                "that began on 17 December 2026 and, from idea 74, the daily engine that continues it; not yet reviewed by the author. ")


def tried_list(ideas):
    return [d for d in ideas if d.get("tried")]


def tried_names(ideas):
    t = ["%d" % d["n"] for d in tried_list(ideas)]
    return t[0] if len(t) == 1 else ", ".join(t[:-1]) + " and " + t[-1]


def tried_sentence(ideas):
    """One true sentence on what has been tried, for pages that speak about the whole list."""
    t = tried_list(ideas)
    if not t:
        return "No idea here has been tried."
    return ("%s %s had a first look, run once by the AI drafter and checked by nobody; no other idea has been tried."
            % ("Idea" if len(t) == 1 else "Ideas", tried_names(ideas) + (" has" if len(t) == 1 else " have")))


def ai_note(ideas):
    return AI_NOTE_BASE + tried_sentence(ideas)


def die(msg):
    sys.stderr.write("build_ideas: " + msg + "\n")
    sys.exit(1)


def rd(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


def wr(rel, text):
    with open(os.path.join(ROOT, rel), "w", encoding="utf-8") as f:
        f.write(text)
    print("build_ideas: wrote " + rel)


# ---------------------------------------------------------------- load + validate
REQUIRED = ["n", "name", "field", "slot", "scores", "thesis", "summary", "pitch", "pitch_punch",
            "why_now", "why_punch", "experiment", "exp_punch", "breakthrough", "risks", "open",
            "risk_punch", "score_note", "cost", "card_cites", "cites", "ledger"]
SCORE_KEYS = ["upside", "novelty", "data", "solo"]
KINDS = {"paper", "vendor", "press", "repo", "agency"}
READS = {"abstract", "abstract and part of the body", "page", "excerpt"}


def load():
    ideas = []
    for p in sorted(glob.glob(os.path.join(ROOT, "ideas", "idea-*.json"))):
        d = json.load(open(p, encoding="utf-8"))
        for k in REQUIRED:
            if k not in d:
                die(os.path.basename(p) + ": missing field " + k)
        if os.path.basename(p) != "idea-%03d.json" % d["n"]:
            die(os.path.basename(p) + ": file name does not match n")
        for k in SCORE_KEYS:
            if not (isinstance(d["scores"].get(k), int) and 1 <= d["scores"][k] <= 5):
                die(os.path.basename(p) + ": score %s must be an integer 1-5" % k)
        d["total"] = sum(d["scores"][k] for k in SCORE_KEYS)
        for key, c in d["cites"].items():
            for f in ["chip", "who", "what", "src", "kind", "read"]:
                if f not in c:
                    die("%s: cite %s missing %s" % (os.path.basename(p), key, f))
            if c["kind"] not in KINDS or c["read"] not in READS:
                die("%s: cite %s has unknown kind/read" % (os.path.basename(p), key))
            for f in ["who", "what", "src"]:
                if '"' in c[f] or "<" in c[f] or ">" in c[f]:
                    die("%s: cite %s field %s holds a double quote or angle bracket" % (os.path.basename(p), key, f))
        for k in d["card_cites"]:
            if k not in d["cites"]:
                die("%s: card cite %s not in cites" % (os.path.basename(p), k))
            if "[[%s]]" % k not in d["summary"]:
                die("%s: card cite %s is not cited in the summary (its card would be missing from the markdown edition)" % (os.path.basename(p), k))
        if d.get("tried"):
            k = d.get("card")
            if not isinstance(k, dict):
                die(os.path.basename(p) + ": a tested idea needs a card block (see tools/README.md)")
            for f in ["order", "topic", "ask", "answer", "big", "says", "met", "of"]:
                if f not in k:
                    die("%s: card missing %s" % (os.path.basename(p), f))
            if k["answer"] not in ("Yes", "No"):
                die(os.path.basename(p) + ": card answer must be Yes or No")
            if not (isinstance(k["met"], int) and isinstance(k["of"], int) and 0 <= k["met"] <= k["of"]):
                die(os.path.basename(p) + ": card met and of must be integers with met <= of")
            for f in ["topic", "ask", "big", "says"]:
                if '"' in k[f] or "<" in k[f] or ">" in k[f] or "[[" in k[f]:
                    die("%s: card field %s must be plain text" % (os.path.basename(p), f))
        elif "card" in d:
            die(os.path.basename(p) + ": card given but the idea has no tried field")
        used = set(re.findall(r"\[\[([a-z0-9_]+)\]\]", json.dumps(d, ensure_ascii=False)))
        for k in used:
            if k not in d["cites"]:
                die("%s: [[%s]] used but not defined" % (os.path.basename(p), k))
        for k in d["cites"]:
            if k not in used:
                die("%s: cite %s defined but never used" % (os.path.basename(p), k))
        ideas.append(d)
    if not ideas:
        die("no ideas found")
    orders = [d["card"]["order"] for d in ideas if d.get("tried")]
    if len(set(orders)) != len(orders):
        die("two cards share an order number")
    ns = [d["n"] for d in ideas]
    if ns != list(range(1, len(ideas) + 1)):
        die("idea numbers must run 1..N without gaps: " + repr(ns))
    seen = {}
    for d in ideas:
        for k, c in d["cites"].items():
            if k in seen and seen[k] != c:
                die("cite key %s is defined differently in two ideas" % k)
            seen[k] = c
    chips_seen = {}
    for k, c in seen.items():
        if c["chip"] in chips_seen:
            die("chip label %r used by both %s and %s" % (c["chip"], chips_seen[c["chip"]], k))
        chips_seen[c["chip"]] = k
    return ideas


def chips(text, cites):
    def sub(m):
        k = m.group(1)
        return '<button class="cite" data-c="%s">%s</button>' % (k, cites[k]["chip"])
    return re.sub(r"\[\[([a-z0-9_]+)\]\]", sub, text)


def page(d):
    return "idea-%03d.html" % d["n"]


def score_line(d):
    s = d["scores"]
    return ("upside %d, novelty %d, data speed %d, solo fit %d; total %d of 20"
            % (s["upside"], s["novelty"], s["data"], s["solo"], d["total"]))


def cites_json(cites):
    out = {k: {"who": c["who"], "what": c["what"], "src": c["src"]} for k, c in cites.items()}
    return json.dumps(out, indent=1, ensure_ascii=False)


# ---------------------------------------------------------------- the look (dossier-local)
# One stylesheet for every page of this dossier, injected through each edition's head_extra slot
# (the skin puts that slot inside its <style>, after its own rules, so these win). It changes the
# look only: one sans family, a dark hero, soft rounded cards. No content and no label depends on it.
MODERN_CSS = """
  /* MODERN-LOOK:START (written by tools/build_ideas.py; edit MODERN_CSS there) */
  :root{--paper:#f6f7f9;--ink:#0d1117;--ink2:#5b6472;--card:#ffffff;--line:rgba(13,17,23,.09);
        --accent:#4f46e5;--accent-soft:#eef0ff;--teal:#4f46e5;--teal-soft:#eef0ff;--teal-glow:rgba(79,70,229,.28);
        --display:-apple-system,BlinkMacSystemFont,'SF Pro Display','Inter','Segoe UI',Roboto,Helvetica,Arial,sans-serif;
        --serif:var(--display)}
  body::after{display:none}
  body{background:var(--paper);color:var(--ink);font-family:var(--display);font-size:17px;line-height:1.6;-webkit-font-smoothing:antialiased}
  a{color:var(--accent)}
  header{background-color:#0d1117;color:#fff;border-bottom:none;padding:26px 0 46px;
         background-image:radial-gradient(900px 380px at 88% -12%,rgba(99,102,241,.50),transparent 60%),radial-gradient(700px 340px at -5% 115%,rgba(20,184,166,.26),transparent 60%)}
  .eyebrow{color:rgba(255,255,255,.60);letter-spacing:.12em;font-size:11.5px}
  .eyebrow b{color:#a5b4fc}
  h1{font-family:var(--display);font-weight:800;letter-spacing:-.032em;line-height:1.04;font-size:clamp(30px,5.6vw,54px);margin:.75em 0 .38em;color:#fff;text-wrap:balance}
  .byline{font-family:var(--display);font-style:normal;color:rgba(255,255,255,.74);font-size:15px}
  .byline-updated,.byline-status{color:rgba(255,255,255,.50)}
  header .btn{background:rgba(255,255,255,.07);color:#fff;border:1px solid rgba(255,255,255,.18);border-radius:999px;font-family:var(--display);font-weight:600;font-size:13.5px;padding:8px 15px;box-shadow:none}
  header .btn.primary,header .btn.primary:hover{background:#fff;color:#0d1117;border-color:#fff;box-shadow:none}
  .provenance{background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.14);border-radius:14px}
  .provenance .pv-item{color:#fff;border-right-color:rgba(255,255,255,.12)}
  .provenance .pv-k{color:rgba(255,255,255,.52)}
  .provenance a.pv-item .pv-v{color:#a5b4fc}
  .provenance a.pv-item:hover{background:rgba(255,255,255,.07)}
  .lineage-strip{background:rgba(255,255,255,.05);border-color:rgba(255,255,255,.14);color:rgba(255,255,255,.7)}
  .lineage-strip b{color:#fff}.lineage-strip a{color:#a5b4fc}
  h2{font-family:var(--display);font-weight:750;font-size:29px;letter-spacing:-.022em;line-height:1.15;margin:58px 0 8px}
  h2 .num{font-family:var(--mono);font-size:12px;font-weight:600;color:var(--accent);background:var(--accent-soft);border-radius:999px;padding:3px 9px;margin-right:12px;vertical-align:6px}
  h3{font-family:var(--display);font-weight:700;font-size:21px;letter-spacing:-.015em;line-height:1.25;margin:36px 0 4px}
  .abstract{font-family:var(--display);font-size:17px;background:var(--card);border:1px solid var(--line);border-radius:18px;padding:20px 22px;box-shadow:0 10px 34px rgba(13,17,23,.06);max-width:none}
  .abstract b{color:var(--ink)}
  .abstract b:first-child{display:block;font-family:var(--mono);font-size:12px;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:var(--accent);margin-bottom:8px}
  .kicker{letter-spacing:.1em}
  .kicker.teal{color:var(--accent)}
  .punch{font-family:var(--display);font-style:normal;font-weight:700;font-size:21px;line-height:1.3;letter-spacing:-.015em;border-left:3px solid var(--accent);padding:2px 0 2px 16px;margin:18px 0 22px;max-width:46ch}
  .openclaim,.forecast,.reported{border-radius:14px;border-width:1px;border-left-width:4px}
  .cite{border-radius:999px;border-color:transparent;background:var(--accent-soft);color:var(--accent)}
  .popcard{border-radius:12px;border-left-width:3px;box-shadow:0 6px 22px rgba(13,17,23,.06)}
  .popcard.citecard{border-left-color:var(--accent)}
  .howto{border:1px solid var(--line);border-radius:14px}
  .av-card{border-radius:16px;border:1px solid var(--line);border-top:1px solid var(--line);box-shadow:0 6px 24px rgba(13,17,23,.05)}
  .av-card.t-open,.av-card.t-est,.av-card.t-forecast,.av-card.t-reported{border-top-color:var(--line)}
  .av-card .av-name{font-family:var(--display);font-weight:700;letter-spacing:-.012em}
  .s-chip{border-radius:999px}
  .console{border:1px solid var(--line);border-radius:16px;overflow:hidden}
  button#run{border-radius:999px;background:var(--accent)}
  .tally{border-top:1px solid var(--line)}
  .publish-cta{border:1px solid var(--line);background:var(--card);border-radius:18px}
  .publish-cta .pc-h{font-family:var(--display);letter-spacing:-.012em}
  footer{border-top:1px solid var(--line);color:var(--ink2);font-size:13.5px}
  details.deeper{border:1px solid var(--line);border-radius:14px;background:transparent;margin:10px 0 14px}
  details.deeper summary{font-family:var(--display);font-size:14px;font-weight:650;color:var(--accent);padding:11px 16px}
  details.deeper summary::before{color:var(--accent)}
  details.deeper[open]{background:var(--card)}
  details.deeper .body{font-size:15.5px;line-height:1.6;color:var(--ink2);padding:0 16px 16px}
  .av-card{transition:transform .15s ease,box-shadow .15s ease}
  .av-card.go:hover{transform:translateY(-3px);box-shadow:0 14px 34px rgba(13,17,23,.10);cursor:pointer}
  .av-card .av-name{font-size:19px;line-height:1.2}
  .av-card .av-name a,h3 a{color:inherit;text-decoration:none}
  .av-card .av-name a:hover,h3 a:hover{color:var(--accent)}
  .av-card .av-thesis{font-size:15.5px;line-height:1.4;color:var(--ink)}
  .hook{font-weight:700;font-size:19px;line-height:1.3;letter-spacing:-.012em;margin:4px 0 8px;max-width:none}
  .meta{margin:0 0 6px;max-width:none}
  .meta .mono{font-size:12px;color:var(--ink2)}
  h3.entry{font-family:var(--mono);font-size:12px;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:var(--accent);margin:34px 0 0;padding-top:22px;border-top:1px solid var(--line)}
  .av-card .srcs{display:none}
  .av-card .av-score{display:flex;align-items:baseline;gap:7px}
  .av-card .av-score b{font-size:34px;font-weight:800;letter-spacing:-.03em;color:var(--accent);line-height:1}
  .av-card .av-score span{font-family:var(--mono);font-size:10.5px;letter-spacing:.08em;text-transform:uppercase;color:var(--ink2)}
  .av-card.go .av-top .s-chip{display:none}
  .av-card .av-thesis{font-weight:600}
  /* MODERN-LOOK:END */
"""


def with_modern(text):
    """Put MODERN_CSS at the end of the head_extra slot of a hand-kept edition source (idempotent)."""
    text = re.sub(r"\n  /\* MODERN-LOOK:START.*?MODERN-LOOK:END \*/\n", "\n", text, flags=re.S)
    if "<!--/slot:head_extra-->" not in text:
        die("with_modern: no head_extra slot")
    return text.replace("<!--/slot:head_extra-->", MODERN_CSS.strip("\n") + "\n<!--/slot:head_extra-->", 1)


# ---------------------------------------------------------------- idea chapter pages
def bar_word(d):
    """How the idea stands against the sprint's bar (16 of 20 with an upside of at least 4)."""
    if d["total"] >= 16 and d["scores"]["upside"] >= 4:
        return "cleared the bar"
    if d["total"] >= 16:
        return "below the bar on upside"
    return "below the bar"


# Per-page CSS for idea chapters (the skin injects this slot inside its <style>): the hook under the
# kicker is set large, and a section's one-line punch sits directly under its heading.
IDEA_CSS = MODERN_CSS + """
  .kicker:first-child{margin-top:34px}
  .kicker + .punch{font-size:clamp(28px,4.8vw,42px);font-weight:800;letter-spacing:-.032em;line-height:1.08;border-left:none;padding:0;margin:10px 0 18px;max-width:20ch;text-wrap:balance}
  .scores{display:flex;flex-wrap:wrap;align-items:baseline;gap:6px 14px;margin:0 0 26px;max-width:none}
  .scores .mono{white-space:nowrap;font-size:11px;text-transform:uppercase;letter-spacing:.06em;color:var(--ink2)}
  .scores b{font-family:var(--display);font-weight:800;font-size:30px;letter-spacing:-.03em;color:var(--ink);margin-right:5px}
  .scores .mono:first-child b{font-size:44px;color:var(--accent)}
  .scores .pill{align-self:center;padding:5px 11px;border-radius:999px;font-weight:600;background:#eceef1;color:var(--ink2)}
  .scores .pill.ok{background:#e3f8ee;color:#047857}
  .glance-row{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin:0 0 6px}
  .glance{margin:0;padding:16px 16px 18px;background:var(--card);border:1px solid var(--line);border-radius:16px;box-shadow:0 8px 26px rgba(13,17,23,.05);font-weight:650;font-size:16.5px;line-height:1.32;letter-spacing:-.01em;max-width:none}
  .glance b{display:block;font-family:var(--mono);font-size:11px;font-weight:600;letter-spacing:.1em;text-transform:uppercase;margin-bottom:10px}
  .g-why{border-top:4px solid #4f46e5}.g-why b{color:#4f46e5}
  .g-test{border-top:4px solid #0d9488}.g-test b{color:#0d9488}
  .g-kill{border-top:4px solid #e2553a}.g-kill b{color:#e2553a}
  .abstract{font-size:19px;line-height:1.5;margin-top:14px}
  .note{font-family:var(--mono);font-size:12.5px;color:var(--ink2);margin:6px 0 18px}
  .fact,.win,.kill,.lost,.step{font-size:15.5px;line-height:1.55;color:var(--ink2);max-width:none;margin:0}
  .fact b,.win b,.kill b,.lost b{display:block;color:var(--ink);font-weight:700;font-size:18px;line-height:1.3;letter-spacing:-.012em;margin-bottom:5px}
  .fact{padding:16px 0 16px 20px;border-left:3px solid #4f46e5;margin:0 0 4px}
  .fact + .fact{border-top:0}
  .step{position:relative;padding:0 0 22px 30px;border-left:2px solid #99e0d7;margin-left:7px}
  .step::before{content:"";position:absolute;left:-8px;top:3px;width:14px;height:14px;border-radius:50%;background:#0d9488;box-shadow:0 0 0 4px var(--paper)}
  .step b{display:block;font-family:var(--mono);font-size:12px;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:#0d9488;margin-bottom:4px}
  .step:last-of-type{padding-bottom:4px}
  .win{background:linear-gradient(180deg,#ecfdf5,#f6fffb);border:1px solid #c7efdd;border-radius:16px;padding:18px 20px;margin:0 0 12px}
  .win b{color:#065f46}
  .kill{position:relative;padding:14px 0 14px 38px;border-bottom:1px solid var(--line)}
  .kill::before{content:"×";position:absolute;left:0;top:11px;width:26px;height:26px;border-radius:50%;background:#fde8e3;color:#e2553a;font-weight:800;font-size:17px;line-height:26px;text-align:center}
  .kill + .openclaim{margin-top:22px}
  .lost{padding:12px 0;border-bottom:1px dashed var(--line);font-size:14.5px}
  .lost b{font-size:16px;font-weight:650;color:var(--ink)}
  .nolead{color:var(--ink);font-size:16.5px}
  .openclaim,.reported{font-size:14.5px}
  h2:nth-of-type(1) .num{color:#4f46e5;background:#eef0ff}
  h2:nth-of-type(2) .num{color:#0d9488;background:#e0f5f2}
  h2:nth-of-type(3) .num{color:#047857;background:#e3f8ee}
  h2:nth-of-type(4) .num{color:#e2553a;background:#fde8e3}
  h2:nth-of-type(5) .num{color:var(--ink2);background:#eceef1}
  details.deeper{border:1px solid var(--line);border-radius:14px;background:transparent;margin:14px 0}
  details.deeper summary{font-family:var(--display);font-size:14.5px;font-weight:650;color:var(--accent);padding:13px 16px}
  details.deeper summary::before{color:var(--accent)}
  details.deeper[open]{background:var(--card)}
  details.deeper .body{font-size:15.5px;line-height:1.6;color:var(--ink2);padding:0 16px 16px}
  @media(max-width:700px){.glance-row{grid-template-columns:1fr}.abstract{font-size:17.5px}}
  details.deeper .body p{margin:0 0 12px;max-width:none}
  h2 + .punch{margin-top:12px}
  @media(max-width:560px){.scores{gap:4px 16px}.scores b{font-size:24px}.scores .mono:first-child b{font-size:38px}}
"""


def lead(t, c):
    """Bold the opening of a paragraph (first short sentence, else a short clause before a colon) so the
    eye gets the point first. Returns (html, found)."""
    m = re.match(r"(.{12,150}?[.?!])\s+(?=[A-Z‘“(])(.+)$", t, re.S)
    if m and "[[" not in m.group(1) and "<" not in m.group(1):
        return "<b>%s</b> %s" % (m.group(1), chips(m.group(2), c)), True
    m = re.match(r"([^:.\[<]{12,90}):\s+(.+)$", t, re.S)
    if m:
        rest = m.group(2)
        return "<b>%s.</b> %s" % (m.group(1), chips(rest[0].upper() + rest[1:], c)), True
    return chips(t, c), False


def cap(t):
    return t[:1].upper() + t[1:]


def drawer(summary, paras):
    return ('<details class="deeper"><summary>%s</summary><div class="body">%s</div></details>'
            % (summary, "".join("<p>%s</p>" % t for t in paras)))


def idea_source(d, ideas):
    c = d["cites"]
    P = lambda t: "<p>" + chips(t, c) + "</p>"
    def L(cls, t):
        html, found = lead(t, c)
        return '<p class="%s%s">%s</p>' % (cls, "" if found else " nolead", html)
    punch = lambda t: '<p class="punch">' + t + "</p>"
    b = []
    b.append('<div class="kicker teal">IDEA %d · %s</div>' % (d["n"], d["field"].upper()))
    b.append(punch(d["pitch_punch"]))
    sc = d["scores"]
    b.append('<p class="scores"><span class="mono"><b>%d</b> of 20</span> <span class="mono"><b>%d</b> upside</span> '
             '<span class="mono"><b>%d</b> novelty</span> <span class="mono"><b>%d</b> data speed</span> '
             '<span class="mono"><b>%d</b> solo fit</span> <span class="mono pill %s">%s</span></p>'
             % (d["total"], sc["upside"], sc["novelty"], sc["data"], sc["solo"],
                "ok" if bar_word(d) == "cleared the bar" else "no", bar_word(d)))
    kill = d["risk_punch"]
    if kill.startswith("The cheapest way this dies: "):
        kill = kill[len("The cheapest way this dies: "):]
        kill = kill[0].upper() + kill[1:]
    # Idea pages are not projected to markdown, so a plain grid wrapper is safe here.
    b.append('<div class="glance-row"><p class="glance g-why"><b>Why now</b> %s</p>'
             '<p class="glance g-test"><b>First test</b> %s</p>'
             '<p class="glance g-kill"><b>How it dies</b> %s</p></div>' % (d["why_punch"], d["exp_punch"], kill))
    th = d["thesis"].replace(" Scored %d of 20 by the AI drafter." % d["total"], "")
    for pre in ("The bet, untested: ", "The bet, partly tested: ", "The bet, tested once: "):
        th = th.replace(pre, "", 1)
    if d.get("tried"):
        b.append('<p class="abstract"><b>The bet · first look run, unchecked.</b> %s <b>%s</b> '
                 'Drafted by an AI system and not yet reviewed by the author.</p>' % (cap(th), d["tried"]))
    else:
        b.append('<p class="abstract"><b>The bet · untested.</b> %s <b>Nothing on this page has been tried.</b> '
                 'Drafted by an AI system and not yet reviewed by the author.</p>' % cap(th))
    b.append(drawer("The full pitch", [chips(t, c) for t in d["pitch"]]))
    b.append('<h2><span class="num">01</span>Why now</h2>')
    b += [L("fact", t) for t in d["why_now"]]
    if d.get("reported"):
        b.append('<div class="reported">\n<span class="tag">REPORTED</span><b>Non-independent source:</b> '
                 + chips(d["reported"], c) + "\n</div>")
    b.append('<h2><span class="num">02</span>The first two weeks</h2>')
    if d.get("tried"):
        b.append('<p class="note">Mostly a plan: only the first look described on this page has been run, once, by the AI '
                 'drafter. The rest has not been done, and each duration is an expectation.</p>')
    else:
        b.append('<p class="note">A plan, not a record: none of this has been done, and each duration is an expectation.</p>')
    for t in d["experiment"]:
        m = re.match(r"^([^:<\[]{3,45}):\s+(.+)$", t, re.S)
        b.append('<p class="step"><b>%s</b> %s</p>' % (m.group(1), chips(m.group(2)[0].upper() + m.group(2)[1:], c))
                 if m else L("step", t))
    b.append('<h2><span class="num">03</span>If it works</h2>')
    b += [L("win", t) for t in d["breakthrough"]]
    b.append('<h2><span class="num">04</span>How it dies</h2>')
    b += [L("kill", t) for t in d["risks"]]
    b.append('<div class="openclaim">\n<span class="tag">OPEN-UNVERIFIED</span><b>Honest label:</b> ' + d["open"] + "\n</div>")
    if d.get("rejected"):
        b.append('<h2><span class="num">05</span>What lost this hour</h2>')
        b.append('<p class="note">%s</p>' % chips(d["rejected"][0], c))
        b += [L("lost", t) for t in d["rejected"][1:]]
    b.append(drawer("The fine print: labels, scores and cost", [
        (("Idea %d of the 72-hour idea sprint, in %s, proposed %s. This page is a working draft produced by an AI "
         "system inside one hour. %s " if d["n"] <= 73 else
         "Idea %d, from the daily idea engine that continues the 72-hour idea sprint, in %s, proposed %s. This page is a "
         "working draft produced by an AI system in one run of that engine. %s ") +
        "What other people have published is cited; what only a seller or a press office says is marked REPORTED. "
        "No hostile review has been run on this page.") % (d["n"], d["field"].lower(), d["slot"],
           ("The idea is a proposal with one first look, run once by the AI drafter and checked by nobody; it is labelled OPEN-UNVERIFIED."
            if d.get("tried") else
            "The idea itself is a proposal that nobody has tried, and it is labelled OPEN-UNVERIFIED.")),
        "The drafter scored this idea <b>%s</b>. These are judgments by the AI system that wrote the page, claim "
        '<span class="mono">I%d-E</span> in the ledger, and the author has not signed them. %s'
        % (score_line(d), d["n"], d["score_note"]),
        chips(d["cost"], c)]))
    b.append(punch("High or low, the score is an opinion until the first experiment is run."))
    prev_l = ('<a href="%s">← Idea %d</a> &nbsp;·&nbsp; ' % (page(ideas[d["n"] - 2]), d["n"] - 1)) if d["n"] > 1 else ""
    next_l = (' &nbsp;·&nbsp; <a href="%s">Idea %d →</a>' % (page(ideas[d["n"]]), d["n"] + 1)) if d["n"] < len(ideas) else ""
    foot = ('<footer>\n  <b>About this chapter:</b> Idea %d of Dossier Ideas-001, on its own page. It is a living page: it stays '
            'open, can be amended, and carries no DOI. The list of every idea, with the console that recomputes each score total, '
            'is <a href="index.html">the front page</a>, which is Chapter 1. How each source was read, and what has not been '
            'reviewed, is on the <a href="dossier.html">audit trail</a>. All chapters are listed <a href="lineage.html">here</a>.'
            '\n  <br><br>%s<a href="lineage.html">All ideas</a>%s'
            '\n  <br><br><span class="mono">An Open Dossier · CC BY 4.0 · %s</span>\n</footer>\n'
            % (d["n"], prev_l, next_l, ai_note(ideas)))
    return ("<!--edition\neyebrow: An Open Dossier · <b>Ideas-001</b> · Idea %d\ntitle: %s\nbyline: %s\nactive: lineage.html\n-->\n"
            "<!--slot:body-->\n%s\n<!--/slot:body-->\n<!--slot:head_extra-->\n%s<!--/slot:head_extra-->\n<!--slot:cites-->\n"
            "<!-- GENERATED by tools/build_ideas.py from ideas/idea-%03d.json. Edit the JSON, not this file. -->\n"
            '<script type="application/json" id="cites-data">\n%s\n</script>\n<!--/slot:cites-->\n<!--slot:foot-->\n\n%s\n<!--/slot:foot-->\n'
            % (d["n"], d["name"], BYLINE, "\n\n".join(b), IDEA_CSS, d["n"], cites_json(c), foot))


# ---------------------------------------------------------------- Chapter 1: the list
# The front page leads with the ideas that met real data, one card each: a yes/no question, then the
# answer behind a tap. Without script the cards read as a plain run of headings and paragraphs; the
# script in the foot slot groups each one into a card, adds the two guess buttons and keeps the score.
INDEX_CSS = MODERN_CSS + """
  h3.tq{font-family:var(--mono);font-size:12px;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:var(--accent);margin:30px 0 0;padding-top:20px;border-top:1px solid var(--line)}
  h3.tq a{color:inherit;text-decoration:none}
  p.ask{font-weight:750;font-size:23px;line-height:1.22;letter-spacing:-.018em;margin:8px 0 12px;max-width:none;text-wrap:pretty}
  details.reveal{margin:8px 0}
  details.reveal .body{font-size:16.5px;line-height:1.5;color:var(--ink)}
  details.reveal .body b:nth-of-type(1){display:inline-block;font-family:var(--mono);font-size:12px;letter-spacing:.08em;text-transform:uppercase;padding:4px 11px;border-radius:999px;background:var(--ink);color:#fff}
  details.reveal .body b:nth-of-type(2){display:block;font-size:clamp(40px,13vw,58px);font-weight:800;letter-spacing:-.035em;line-height:1.02;color:var(--accent);margin:12px 0 6px}
  details.reveal .body .mono{display:block;margin-top:12px;font-size:12.5px;color:var(--ink)}
  details.reveal .body em{display:block;margin-top:6px;font-style:normal;font-size:13px;color:var(--ink2)}
  details.case{margin:6px 0}
  .calls{font-family:var(--mono);font-size:12.5px;color:var(--ink2);margin:18px 0 0;min-height:22px;max-width:none;display:flex;gap:14px;align-items:center;flex-wrap:wrap}
  .calls button{font:inherit;color:var(--accent);background:none;border:0;padding:0;text-decoration:underline;cursor:pointer}
  .deck{display:flex;gap:14px;align-items:flex-start;overflow-x:auto;scroll-snap-type:x mandatory;-webkit-overflow-scrolling:touch;scrollbar-width:none;margin:10px -20px 6px;padding:6px 20px 22px;scroll-padding:0 20px}
  .deck::-webkit-scrollbar{display:none}
  .tcard{flex:0 0 88%;box-sizing:border-box;scroll-snap-align:center;background:var(--card);border:1px solid var(--line);border-radius:22px;box-shadow:0 12px 34px rgba(13,17,23,.08);padding:18px 20px 14px;min-height:460px;min-height:min(64svh,520px);display:flex;flex-direction:column}
  .tcard h3.tq{margin:0;padding:0;border:0;display:flex;justify-content:space-between;gap:10px}
  .tcard h3.tq .count{color:var(--ink2);font-weight:500;white-space:nowrap}
  .tcard p.ask{font-size:clamp(22px,6.2vw,26px);margin:12px 0 16px}
  .guess{display:flex;gap:10px;margin-top:auto}
  .guess[hidden]{display:none}
  .guess button{flex:1;min-height:56px;border-radius:16px;border:1.5px solid var(--ink);background:var(--card);color:var(--ink);font-family:var(--display);font-size:18px;font-weight:700;cursor:pointer}
  .guess button:active{background:var(--ink);color:#fff}
  .called{font-weight:700;font-size:15px;margin:0 0 6px;max-width:none}
  .called.ok{color:#047857}
  .called.miss{color:#b45309}
  .tcard details.reveal{border:0;background:transparent;margin:6px 0 0}
  .tcard details.reveal summary{padding:10px 0 2px;font-family:var(--display);font-size:13.5px;font-weight:500;color:var(--ink2)}
  .tcard details.reveal[open] summary{display:none}
  .tcard details.reveal .body{padding:0}
  .tcard details.case{border:0;border-top:1px solid var(--line);border-radius:0;margin:14px 0 0;background:transparent}
  .tcard details.case summary{padding:12px 0 6px}
  .tcard details.case .body{padding:0 0 8px}
  .tcard p.meta{margin:6px 0 0;line-height:1.45}
  .tcard p.meta .mono{font-size:11px}
  .tcard details.deeper{box-shadow:none}
  .tcard h3.tq a{flex:1}
  @media(min-width:760px){.deck{display:grid;grid-template-columns:1fr 1fr;overflow:visible;margin:10px 0 6px;padding:6px 0 10px}.tcard{min-height:340px}}
"""


def dots(k):
    """The prediction scoreboard of a card: one filled dot per prediction met, one hollow per miss."""
    if not k["of"]:
        return "No prediction was written before this look"
    if k["of"] == 1:
        return "%s The one prediction written first was %s" % ("●" if k["met"] else "○", "met" if k["met"] else "not met")
    return "%s%s %d of %d predictions written first were met" % ("●" * k["met"], "○" * (k["of"] - k["met"]), k["met"], k["of"])


def card_blocks(d, allc):
    k = d["card"]
    return ['<h3 class="tq">Idea %d · %s</h3>' % (d["n"], k["topic"]),
            '<p class="ask">%s</p>' % k["ask"],
            '<details class="deeper reveal"><summary>See what happened</summary><div class="body"><b>%s.</b> <b>%s</b> %s '
            '<span class="mono">%s</span> <em>First look, run once by the AI drafter. Nobody has checked it.</em></div></details>'
            % (k["answer"], k["big"], k["says"], dots(k)),
            '<details class="deeper case"><summary>The idea behind it, with sources</summary><div class="body">'
            + chips(d["summary"], allc) + "</div></details>",
            '<p class="meta"><span class="mono">%d of 20 · %s · one unchecked first look · claims I%d-C, I%d-N, I%d-E · chapter %s</span></p>'
            % (d["total"], bar_word(d), d["n"], d["n"], d["n"], page(d))]


def index_source(ideas):
    allc = {}
    for d in ideas:
        for k in d["card_cites"]:
            allc[k] = d["cites"][k]
    n = len(ideas)
    tested = sorted(tried_list(ideas), key=lambda d: d["card"]["order"])
    rest = [d for d in ideas if not d.get("tried")]
    b = []
    abstract = (('<p class="abstract"><b>One idea an hour, for 72 hours. %s</b> For 72 hours from %s an AI system '
             'proposed one research idea an hour, from any discipline; that sprint ended at idea 73. By the author’s direction of '
             '26 December 2026 a daily engine continues from idea 74, a few tested ideas a day. Each has to name a first experiment that is expected to '
             'return real data within about two weeks on what one person can afford. Every idea is a conjecture, '
             'labelled OPEN-UNVERIFIED. %s The scores are the AI drafter’s judgments, and the author has not reviewed the '
             'list. A script recomputes the arithmetic on this page; it checks the sums, not the inputs. '
             '<b>Don\'t trust this paper — run it.</b></p>')
             % ("All of them untested." if not tested else "Almost all of them untested.", SPRINT_START,
                tried_sentence(ideas)))
    b.append('<div class="kicker teal">CHAPTER 1 · THE LIST</div>')
    if tested:
        b.append('<h2><span class="num">01</span>Guess first, then look</h2>')
        b.append("<p>%d of the %d ideas had a first test on public data. Each card asks what its test asked: make your call, "
                 "then look. Every result was computed once by an AI system, and nobody has checked it.</p>" % (len(tested), n))
        for d in tested:
            b += card_blocks(d, allc)
        b.append('<div class="openclaim">\n<span class="tag">OPEN-UNVERIFIED</span><b>Honest label:</b> every result in these '
                 'cards was computed once by the AI system that proposed the idea, usually within the hour and usually with predictions '
                 'written down before the numbers came in, and nobody has checked it. A card reports a '
                 'first look, not a finding. Its headline is one number from that look; the idea’s own page gives the rest, '
                 'including what failed. The scripts and their printed outputs are in the repository, in '
                 '<span class="mono">ideas/first-looks</span>. That these looks were run once and are unchecked is claim '
                 '<span class="mono">G3</span> in the public ledger.\n</div>')
        b.append('<p class="punch">Each card is one run by one machine. Rerun one, and the next version names you.</p>')
    b.append(abstract)
    b.append('<h2><span class="num">02</span>The other %d: proposed, not tested</h2>' % len(rest))
    b.append("<p>These %d ideas were written up and nothing in them has been tried. They are in the order they were proposed. "
             "Each has its own chapter page with the full argument and its sources.</p>" % len(rest))
    b.append('<div class="openclaim">\n<span class="tag">OPEN-UNVERIFIED</span><b>Honest label:</b> every idea on this page is a '
             'proposal. ' + tried_sentence(ideas) + ' For each one, feasibility, novelty and scores are separate claims in the public '
             'ledger, named on the idea’s own line: <span class="mono">C</span> for feasibility, <span class="mono">N</span> '
             'for novelty, <span class="mono">E</span> for the scores. <b>The first person to confirm or refute one of them '
             'gets named credit in the next version.</b>\n</div>')
    for d in rest:
        b.append('<h3 class="entry">Idea %d — %s</h3>' % (d["n"], d["name"]))
        b.append('<p class="hook">' + d["pitch_punch"] + "</p>")
        b.append('<p class="meta"><span class="mono">%d of 20 · %s · untested: claims I%d-C, I%d-N, I%d-E · chapter %s</span></p>'
                 % (d["total"], bar_word(d), d["n"], d["n"], d["n"], page(d)))
        b.append('<details class="deeper"><summary>The case in one paragraph, with sources</summary><div class="body">'
                 + chips(d["summary"], allc) + "</div></details>")
    b.append('<p class="punch">Every entry above is a bet. The first experiment is how each one gets settled.</p>')
    b.append('<h2><span class="num">03</span>Why a sprint</h2>')
    b.append("<p>The earlier dossiers in this series were desk research: surveys, error budgets and attempted blueprints, all "
             "assembled from what is public. They kept arriving at the same wall. Without measurements coming back, each further "
             "round was argument about argument. The author’s verdict was that research without a steady stream of experimental "
             "feedback is close to philosophy.</p>")
    b.append("<p>So this sprint has one rule. An idea counts only if it names a first experiment that is expected to return real "
             "data within about two weeks, on what one person can afford. The data can come from a machine rented by the second, "
             "from a public archive, or from a bench at home. It cannot come from more reading.</p>")
    b.append("<p>The second rule is speed. One idea is proposed each hour and published as it is made, the weak ones included. "
             "%s Most of it will not survive contact with a first experiment. The point of the "
             "list is to find the few ideas that deserve one.</p>" % (tried_sentence(ideas).replace("No idea here has been tried.", "Nothing here has been tried.")))
    b.append('<p class="punch">An idea without a first measurement does not make the list.</p>')
    b.append('<h2><span class="num">04</span>How an idea is built and scored</h2>')
    b.append("<p>Each hour the AI system searches the web, settles on one idea, checks whether someone has already done it, and "
             "writes it up in a fixed shape: the idea, why it may be timely, the first experiment, what would make it matter, and "
             "what would kill it. When the check finds the ground already taken, the idea is dropped or narrowed, and the "
             "chapter says so.</p>")
    b.append("<p>Each idea then gets four scores from 1 to 5. <b>Upside</b> is how large the result would be if it worked. "
             "<b>Novelty</b> is how unoccupied the ground looked after the check. <b>Data speed</b> is how soon real measurements "
             "are expected. <b>Solo fit</b> is how feasible it is for one physicist with an AI system, a laptop and a small "
             "budget. The four are added to a total out of 20, and the console at the foot of this page recomputes every total.</p>")
    b.append('<div class="openclaim">\n<span class="tag">OPEN-UNVERIFIED</span><b>Honest label:</b> every score on this page is '
             'a judgment made by the AI system that drafted it, in minutes, from a web search. None is a measurement and the '
             'author has not signed any of them. This is claim <span class="mono">G2</span> in the public ledger. The console '
             'checks only that each total is the sum of its four parts.\n</div>')
    b.append('<p class="punch">The scores are opinions. The labels are promises.</p>')
    b.append('<h2><span class="num">05</span>How far to trust this</h2>')
    b.append("<p>Not far yet. Every idea was researched and written by an AI system inside one hour. Its sources were fetched "
             "by an automated reader, most of them once and many only as an abstract page; a few were seen only as search-engine "
             "excerpts, and the audit trail says which. No person has opened any of them.</p>")
    b.append("<p>No hostile referee has read any idea. The plan is one such pass a day on the highest-scoring ideas, with every "
             "finding published. The novelty checks are short web searches, so an idea called new here is new only to our "
             "knowledge. The author has not reviewed the list.</p>")
    b.append('<p class="punch">Read this as a notebook kept in public, not as a set of results.</p>')
    b.append('<h2><span class="num">06</span>Every idea, ranked, and the checks</h2>')
    b.append("<p>The cards below show all %d ideas ranked by the AI drafter’s total score. Under them, the console recomputes "
             "each total from its four parts.</p>" % n)
    b.append("<!--mount:landscape-->\n\n<!--mount:console-->\n\n<!--mount:howto-->")
    links = " &nbsp;·&nbsp; ".join('<a href="%s">Idea %d</a>' % (page(d), d["n"]) for d in ideas)
    foot = ('<div class="publish-cta">\n  <div class="pc-text">\n    <p class="pc-h">Want to publish like this?</p>\n'
            '    <p class="pc-sub">You just read a survey that explains itself. You can publish one too — Open Dossier is a free '
            'template, and an AI agent does the drafting, typesetting, citations, and verification. Idea to live publication in an '
            'afternoon.</p>\n  </div>\n'
            '  <a class="pc-btn" href="https://github.com/m4gr4th34/open-dossier-template/blob/main/GETTING-STARTED.md">Publish your own →</a>\n</div>\n\n'
            '<footer>\n  <b>About this edition:</b> this page is Chapter 1 of the dossier, the list, in self-explaining form — the '
            'tested ideas first, then the rest of the list and the narrative, and at the foot the ranked '
            '<a href="#landscape">landscape</a> and the consistency console. Each idea is a chapter on its '
            'own page: %s. All chapters are listed <a href="lineage.html">here</a>. The <a href="dossier.html">audit trail</a> says '
            'how each source was read and what has not been reviewed. The pages are living: none is sealed and none carries a DOI.'
            '\n  <br><br><span class="mono">An Open Dossier · CC BY 4.0 · %s · every verification label is true</span>\n</footer>\n'
            % (links, ai_note(ideas)))
    foot += r"""<script>
// Enhancement only. Without it every card is still readable in order and the footer links reach every chapter.
(function(){function u(n){return 'idea-'+('00'+n).slice(-3)+'.html';}
// 1. The tested ideas: group each run of blocks into a card, add the two guess buttons, keep the score.
var hs=[].slice.call(document.querySelectorAll('h3.tq'));
if(hs.length){
  var KEY='ideas001-calls',store={};
  try{store=JSON.parse(localStorage.getItem(KEY)||'{}')||{};}catch(e){store={};}
  function save(){try{localStorage.setItem(KEY,JSON.stringify(store));}catch(e){}}
  var deck=document.createElement('div');deck.className='deck';
  var bar=document.createElement('p');bar.className='calls';
  hs[0].parentNode.insertBefore(bar,hs[0]);hs[0].parentNode.insertBefore(deck,hs[0]);
  function tally(){var n=0,r=0,k;for(k in store){n++;if(store[k].ok)r++;}
    bar.textContent=n?('Your calls: '+r+' right of '+n):(hs.length+' cards · make your call, then look');
    if(n){var x=document.createElement('button');x.type='button';x.textContent='start over';
      x.addEventListener('click',function(){store={};save();location.reload();});bar.appendChild(x);}}
  hs.forEach(function(h,i){
    var card=document.createElement('section');card.className='tcard';var el=h,nx;
    while(el){nx=el.nextElementSibling;card.appendChild(el);if(el.classList.contains('meta'))break;el=nx;}
    deck.appendChild(card);
    var m=h.textContent.match(/^Idea (\d+)/),id=m?m[1]:String(i);
    var rev=card.querySelector('details.reveal'),first=rev&&rev.querySelector('.body b');
    if(m){h.innerHTML='<a href="'+u(id)+'">'+h.innerHTML+' →</a><span class="count">'+(i+1)+' / '+hs.length+'</span>';}
    if(!rev||!first)return;
    var truth=first.textContent.replace('.','').trim();
    var row=document.createElement('div');row.className='guess';
    var note=document.createElement('p');note.className='called';
    function show(v){row.hidden=true;note.textContent=(v===truth?'You called it.':'Not what you guessed.');
      note.classList.add(v===truth?'ok':'miss');rev.parentNode.insertBefore(note,rev);rev.open=true;}
    ['Yes','No'].forEach(function(v){var bt=document.createElement('button');bt.type='button';bt.textContent=v;
      bt.addEventListener('click',function(){store[id]={g:v,ok:v===truth};save();show(v);tally();});row.appendChild(bt);});
    card.insertBefore(row,rev);
    rev.addEventListener('toggle',function(){if(rev.open)row.hidden=true;});
    if(store[id])show(store[id].g);
  });
  tally();
}
// 2. The ranked cards and the list headings open their chapters.
document.querySelectorAll('.av-card').forEach(function(c){var n=c.querySelector('.av-name');
var m=n&&n.textContent.match(/^Idea (\d+)/);if(!m)return;c.classList.add('go');
n.innerHTML='<a href="'+u(m[1])+'">'+n.innerHTML+'</a>';
var t=c.querySelector('.av-thesis'),k=t&&t.textContent.match(/^(.*) (Untested conjecture|Conjecture with one unchecked first look), scored (\d+) of 20\.$/);
if(k){t.textContent=k[1];var g=document.createElement('div');g.className='av-score';
g.innerHTML='<b>'+k[3]+'</b><span>of 20 · '+(k[2]==='Untested conjecture'?'untested':'one unchecked first look')+'</span>';c.insertBefore(g,c.firstChild);}
c.addEventListener('click',function(e){if(e.target.closest('a,button'))return;location.href=u(m[1]);});});
document.querySelectorAll('h3.entry').forEach(function(h){var m=h.textContent.match(/^Idea (\d+)/);if(!m)return;
h.innerHTML='<a href="'+u(m[1])+'">'+h.innerHTML+' →</a>';});})();
</script>
"""
    lede = (("%d ideas so far, ranked by total score. Every card is this dossier’s own conjecture and wears the same label, "
             "OPEN-UNVERIFIED. " % n) + tried_sentence(ideas) + " The score in each card is the AI drafter’s judgment. "
            '<span class="mono">The console below recomputes each total from its four parts.</span>')
    return ("<!--edition\neyebrow: An Open Dossier · <b>Ideas-001</b>\ntitle: The 72-Hour Idea Sprint\nbyline: %s\nactive: index.html\n-->\n"
            "<!--slot:landscape_kicker-->\nTHE LIST · EVERY IDEA SO FAR, EACH A CONJECTURE\n<!--/slot:landscape_kicker-->\n"
            "<!--slot:landscape_lede-->\n%s\n<!--/slot:landscape_lede-->\n"
            "<!--slot:body-->\n%s\n<!--/slot:body-->\n<!--slot:head_extra-->\n%s<!--/slot:head_extra-->\n<!--slot:cites-->\n"
            "<!-- GENERATED by tools/build_ideas.py from ideas/*.json. Edit the JSON or the script, not this file. -->\n"
            '<script type="application/json" id="cites-data">\n%s\n</script>\n<!--/slot:cites-->\n<!--slot:foot-->\n\n%s\n<!--/slot:foot-->\n'
            % (BYLINE, lede, "\n\n".join(b), INDEX_CSS, cites_json(allc), foot))


# ---------------------------------------------------------------- avenues.json + ledger
def short_name(d):
    """The part of an idea's name before its colon, when that is a short title; else the whole name."""
    head = d["name"].split(":", 1)[0]
    return head if ":" in d["name"] and len(head) <= 40 else d["name"]


def avenues(ideas):
    ranked = sorted(ideas, key=lambda d: (-d["total"], d["n"]))
    av = [{"name": "Idea %d · %s" % (d["n"], short_name(d)),
           "thesis": "%s %s, scored %d of 20." % (d["pitch_punch"], "Conjecture with one unchecked first look" if d.get("tried")
                                                          else "Untested conjecture", d["total"]), "status": "OPEN-UNVERIFIED",
           "forecast": None, "signpost": None, "cites": d["card_cites"]} for d in ranked]
    numeric = []
    for d in ideas:
        s = d["scores"]
        numeric.append({"label": "Idea %d total: upside %d + novelty %d + data speed %d + solo fit %d = %d of 20"
                        % (d["n"], s["upside"], s["novelty"], s["data"], s["solo"], d["total"]),
                        "expr": "%d + %d + %d + %d" % (s["upside"], s["novelty"], s["data"], s["solo"]),
                        "lo": d["total"], "hi": d["total"]})
        numeric += d.get("numeric", [])
    return {"avenues": av, "checks": {
        "_comment": "GENERATED by tools/build_ideas.py from ideas/*.json. Single source of truth for the consistency-check RULES and the NUMERIC CLAIMS. Both index.html's console and verification/verify_numbers.py evaluate the same {label, expr, lo, hi} entries with the same closed vocabulary. Fail = fix the idea file, never the interval.",
        "min_avenues": 1, "forecast_signpost_required": True, "forecast_pct_min": 0, "forecast_pct_max": 100,
        "numeric": numeric}}


def ledger(ideas):
    rows = [["id", "claim", "type", "verifier", "status"],
            ["G1", "Every idea's total score equals the sum of its four component scores", "NUM",
             "verify_numbers.py (declared in avenues.json)", "VERIFIED"],
            ["G2", "All scores (upside, novelty, data speed, solo fit) are judgments by the AI drafter, made within the hour from a web search; none is a measurement",
             "EST", "none; author sign-off pending", "OPEN-UNVERIFIED"],
            ["G3", (tried_sentence(ideas).rstrip(".").replace("No idea here has been tried", "No idea in this dossier has been tried")
                    + ", and no hostile-referee pass has been run on any idea"), "EST",
             "the drafting record; see the audit trail", "OPEN-UNVERIFIED"]]
    ids = set(r[0] for r in rows)
    for d in ideas:
        for r in d["ledger"]:
            if len(r) != 5:
                die("idea %d: ledger row needs 5 fields: %r" % (d["n"], r))
            if r[0] in ids:
                die("duplicate ledger id " + r[0])
            ids.add(r[0])
            rows.append(r)
    return rows


# ---------------------------------------------------------------- lineage + audit trail + README
def lineage_main(ideas):
    li = ['    <li>\n      <div class="ch-title">The list<span class="ch-draft-badge">living page · no DOI</span></div>\n'
          '      <p class="ch-summary">Chapter 1. Why the sprint exists, how an idea is built and scored, and every idea so far in a '
          'paragraph each. Carries the idea landscape and the console that recomputes each score total.</p>\n'
          '      <div class="ch-meta"><a class="ch-read" href="index.html">Read Chapter 1 →</a></div>\n    </li>']
    for d in ideas:
        li.append('    <li>\n      <div class="ch-title">Idea %d — %s<span class="ch-draft-badge">living page · no DOI · %d of 20</span></div>\n'
                  '      <p class="ch-summary">%s Proposed %s. %s; not reviewed.</p>\n'
                  '      <div class="ch-meta"><a class="ch-read" href="%s">Read Idea %d →</a></div>\n    </li>'
                  % (d["n"], d["name"], d["total"], d["pitch"][0], d["slot"],
                     ("A conjecture with one unchecked first look" if d.get("tried") else "A conjecture nobody has tried"),
                     page(d), d["n"]))
    return ('<main>\n  <p class="intro">This dossier is written one chapter at a time, and each chapter is its own page. Chapter 1 is '
            'the list; every later chapter is one idea: ideas 1 to 73 from a 72-hour sprint that began on %s, one idea an hour, and ideas from 74 on '
            'from the daily engine that continues it by the author’s direction of 26 December 2026. By the author’s '
            'direction the chapters are living pages: none is sealed and none carries a DOI. All of them are working drafts '
            'produced by an AI system and not yet reviewed by the author. Every change is in the repository’s history.</p>\n'
            '  <ol class="lineage" id="living">\n%s\n  </ol>\n  <ol class="lineage" id="lineage"></ol>\n</main>'
            % (SPRINT_START, "\n".join(li)))


READ_TEXT = {"abstract": "abstract page fetched once by an automated reader",
             "abstract and part of the body": "abstract and part of the body fetched once by an automated reader",
             "page": "page fetched once by an automated reader",
             "excerpt": "seen only as a search-engine excerpt; the page was not opened"}


def cite_status(c):
    if c["read"] == "excerpt":
        return "F"
    if c["kind"] in ("vendor", "press", "repo", "agency"):
        return "R"
    return "V"


def dossier_source(ideas):
    old = rd("editions/dossier.source.html")
    m = re.search(r"<!--slot:head_extra-->.*?<!--/slot:head_extra-->\n", old, re.S)
    head_extra = m.group(0) if m else die("dossier.source.html: no head_extra slot")
    head_extra = with_modern(head_extra)
    m = re.search(r"<!--slot:foot-->.*?<!--/slot:foot-->\n", old, re.S)
    foot = m.group(0) if m else die("dossier.source.html: no foot slot")
    m = re.search(r"const lab = \{.*?</script>", old, re.S)
    lab_js = m.group(0) if m else die("dossier.source.html: no citation-table script")
    rows, counts = [], {"V": 0, "R": 0, "F": 0}
    for d in ideas:
        for k, c in d["cites"].items():
            st = cite_status(c)
            counts[st] += 1
            rows.append([k, "Idea %d · %s — %s. Read: %s." % (d["n"], c["who"], c["src"], READ_TEXT[c["read"]]), st])
    n = len(ideas)
    body = []
    body.append('<div class="statusbar">\n'
                '    <span class="chip"><span class="dot t"></span>ideas&nbsp;<b>%d published</b></span>\n'
                '    <span class="chip"><span class="dot v"></span>first look run&nbsp;<b>%d of %d</b></span>\n'
                '    <span class="chip"><span class="dot g"></span>sources&nbsp;<b>%d machine-read · %d reported · %d flagged</b></span>\n'
                '    <span class="chip"><span class="dot o"></span>red team&nbsp;<b>no referee pass yet · 2 resolved · 4 open</b></span>\n'
                '  </div>' % (n, len(tried_list(ideas)), n, counts["V"], counts["R"], counts["F"]))
    body.append('<section>\n  <div class="kicker violet">SOURCES — WHAT “VERIFIED” MEANS HERE</div>\n  <h2>Citation audit</h2>\n'
                '  <p class="lede">Every source behind every idea, with how it was read. “Verified” in this table means one thing only: '
                'an automated reader fetched the source page once, often a stored copy and often only the abstract, and the sentence '
                'this dossier attaches to it matches what the reader returned. No person opened any source. Preprints are not '
                'peer-reviewed. Seller, press-office and agency pages are marked REPORTED however plainly they read. A source seen '
                'only as a search-engine excerpt is FLAGGED.</p>\n  <table>\n    <thead><tr><th>#</th><th>Reference</th><th>Status</th></tr></thead>\n'
                '    <tbody id="cites"></tbody>\n  </table>\n</section>')
    body.append('<section>\n  <div class="kicker coral">ADVERSARIAL REVIEW</div>\n  <h2>Red-team findings</h2>\n'
                '  <p class="lede">No hostile-referee pass has been run on any idea yet. The plan is one pass a day on the '
                'highest-scoring ideas, published here in full. The findings below are the drafter’s own catches, made while writing.</p>\n\n'
                '  <details class="finding">\n    <summary><span class="tag open">OPEN</span>No idea has been read by a hostile referee</summary>\n'
                '    <div class="body">Each idea was researched and written by one AI session inside an hour and published at once. '
                'Until a fresh session attacks it, treat every novelty claim and every feasibility claim as the drafter’s unchallenged '
                'opinion. Closes when a referee pass is run and its findings are published here.</div>\n  </details>\n\n'
                '  <details class="finding">\n    <summary><span class="tag open">OPEN</span>The scores have no calibration</summary>\n'
                '    <div class="body">The four scores per idea are one system’s quick judgments on a five-point scale, with no second '
                'scorer and no rubric beyond a sentence each. Differences of one or two points between ideas mean little. There is published reason for doubt: in one '
                'study, LLM-judged novelty was negatively correlated (rho = -0.29) with whether an idea matched later published work '
                '(Jiang, HindSight, arXiv:2603.15164; abstract read once by an automated reader). Ledger claim '
                'G2. Closes if the author signs or replaces the scores, or if a second independent scoring is published beside them.</div>\n  </details>\n\n'
                '  <details class="finding">\n    <summary><span class="tag open">OPEN</span>Some facts rest on excerpts or on sellers’ pages</summary>\n'
                '    <div class="body">Sources marked FLAGGED in the table above were seen only as search-engine excerpts, and the '
                'claims that rest on them are OPEN-UNVERIFIED in the ledger. Sources marked REPORTED are sellers’, press offices’ or '
                'agencies’ own statements. Closes source by source as each page is opened and read.</div>\n  </details>\n\n'
                '  <details class="finding">\n    <summary><span class="tag open">OPEN</span>A benchmark published a week before the sprint bears on Ideas 1 and 3</summary>\n'
                '    <div class="body">Found at 19:00 PT on 17 December, six hours after those chapters were written: OpticsLab tests 18 language '
                'models on running tabletop optics experiments in a simulator checked against real hardware. By its abstract, the best model passes '
                'about half the tasks under strict calibration and scores zero when assembling complex setups from scratch on the hardest topic '
                '(Qian et al., OpticsLab, arXiv:2612.13082, submitted 9 December 2026; abstract read once by an automated reader). It is simulated, '
                'so it does not take the place of Idea 1 (real photons) or Idea 3 (a real robot bench), but it is the closest prior work to both, '
                'neither chapter cites it, and its results suggest both first experiments are harder than their chapters say. Closes when both '
                'chapters cite it and their risks and scores are revisited.</div>\n  </details>\n\n'
                '  <details class="finding resolved">\n    <summary><span class="tag res">RESOLVED</span>An obvious idea was dropped after the novelty check</summary>\n'
                '    <div class="body">For Idea 2 the first candidate was a test of gravity with wide binary stars in the new Gaia release. '
                'The novelty check found a blinded, pre-registered analysis with results already public within days, so the idea was '
                'dropped and a less occupied use of the same data was proposed instead. The rejected idea is recorded in that chapter.</div>\n  </details>\n\n'
                '  <details class="finding resolved">\n    <summary><span class="tag res">RESOLVED</span>An unsupported cost ratio was removed</summary>\n'
                '    <div class="body">The first draft of Idea 3 said the low-cost robot bench would cost roughly a hundredth of the MIT '
                'one. No price for the MIT hardware was found, so the ratio had no basis. The published chapter makes no cost '
                'comparison and says that the price was not found.</div>\n  </details>\n</section>')
    body.append('<section>\n  <div class="kicker teal">THE METHOD</div>\n  <h2>How these chapters are made</h2>\n'
                '  <p class="lede">What actually happened, not what a finished dossier would do.</p>\n  <ol class="phases">\n'
                '    <li><b>One idea an hour</b><span>On the hour an AI system (Claude) runs a handful of web searches, picks one idea in a field '
                'different from the previous two, and checks whether it has been done.</span></li>\n'
                '    <li><b>Sources</b><span>Key sources are fetched by an automated reader, usually once and often from a stored copy. The table '
                'above records how each was read.</span></li>\n'
                '    <li><b>One data file per idea</b><span>The idea is written as a structured file in <code>ideas/</code>. A script generates the '
                'chapter page, the front-page entry, the landscape card, the ledger rows and this page from those files.</span></li>\n'
                '    <li><b>Mechanical checks</b><span>The build gates run before every push: the score totals and any other arithmetic are '
                'recomputed, and the pages are checked against their sources. The checks cover sums and consistency, not whether an idea is good.</span></li>\n'
                '    <li><b>Adversarial review</b><span>Not yet done. Planned once a day on the highest-scoring ideas.</span></li>\n'
                '    <li><b>Human review</b><span>Not yet done. The author has not reviewed any chapter.</span></li>\n'
                '    <li><b>Publication</b><span>Pushed to the repository and served as living pages. No release, no DOI, no timestamp.</span></li>\n'
                '  </ol>\n</section>')
    cites_js = ("<script>\n// GENERATED by tools/build_ideas.py from ideas/*.json. Edit the JSON, not this file.\n"
                "// Format: [KEY, reference + how it was read, STATUS]. V = machine-read primary, R = REPORTED, F = FLAGGED (excerpt only).\n"
                "const cites = " + json.dumps(rows, indent=1, ensure_ascii=False) + ";\n" + lab_js)
    cites_js = cites_js.replace('V: ["VERIFIED — primary source", "v"]', 'V: ["MACHINE-READ ONCE — primary page", "v"]') \
                       .replace('F: ["FLAGGED — check before submission", "fl"]', 'F: ["FLAGGED — search excerpt only", "fl"]')
    if "MACHINE-READ ONCE" not in cites_js or "search excerpt only" not in cites_js:
        die("dossier.source.html: status labels not found; template changed?")
    return ("<!--edition\neyebrow: An Open Dossier · <b>Ideas-001</b>\ntitle: Audit Trail — The 72-Hour Idea Sprint\n"
            "byline: Irfan Ali-Khan · companion verification record\nactive: dossier.html\n-->\n"
            "<!--slot:body-->\n%s\n\n<!--/slot:body-->\n%s<!--slot:cites-->\n%s\n<!--/slot:cites-->\n%s"
            % ("\n\n".join(body), head_extra, cites_js, foot))


def readme_block(ideas):
    ranked = sorted(ideas, key=lambda d: (-d["total"], d["n"]))
    lines = ["<!-- IDEAS:START (generated by tools/build_ideas.py) -->",
             "| Rank | Idea | Field | Total | Chapter |", "| --- | --- | --- | --- | --- |"]
    for i, d in enumerate(ranked, 1):
        lines.append("| %d | Idea %d — %s | %s | %d / 20 | [read](https://m4gr4th34.github.io/dossier-Ideas-001/%s) |"
                     % (i, d["n"], d["name"], d["field"], d["total"], page(d)))
    lines.append("<!-- IDEAS:END -->")
    return "\n".join(lines)


def main():
    ideas = load()
    for d in ideas:
        wr("editions/idea-%03d.source.html" % d["n"], idea_source(d, ideas))
    wr("editions/index.source.html", index_source(ideas))
    wr("avenues.json", json.dumps(avenues(ideas), indent=1, ensure_ascii=False) + "\n")
    with open(os.path.join(ROOT, "claim_ledger.csv"), "w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(ledger(ideas))
    print("build_ideas: wrote claim_ledger.csv")
    lin = rd("editions/lineage.source.html")
    new = re.sub(r"<main>.*?</main>", lambda m: lineage_main(ideas), lin, count=1, flags=re.S)
    if new == lin and "id=\"living\"" not in lin:
        die("lineage.source.html: <main> block not found")
    wr("editions/lineage.source.html", with_modern(new))
    wr("editions/dossier.source.html", dossier_source(ideas))
    readme = rd("README.md")
    if "<!-- IDEAS:START" not in readme:
        die("README.md: IDEAS markers missing")
    wr("README.md", re.sub(r"<!-- IDEAS:START.*?<!-- IDEAS:END -->", lambda m: readme_block(ideas), readme, count=1, flags=re.S))
    print("build_ideas: %d ideas" % len(ideas))


if __name__ == "__main__":
    main()
