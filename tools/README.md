# tools/ — how an idea becomes a chapter (DOSSIER-LOCAL, Ideas-001)

One file per idea: `ideas/idea-NNN.json`. Everything a reader sees is generated from those files.

## Add an idea

1. Copy the newest `ideas/idea-NNN.json` to the next number and rewrite every field.
   - `scores`: integers 1-5 for `upside`, `novelty`, `data`, `solo`.
   - Prose fields are HTML fragments. Allowed inline: `<b>`, `<em>`, `<span class="mono">`. Cite with `[[key]]`.
   - `cites`: every key needs `chip` (unique label), `who`, `what`, `src`, `kind` (paper, vendor, press, repo, agency)
     and `read` (abstract / abstract and part of the body / page / excerpt). No double quotes or angle brackets.
   - Every key in `card_cites` must be cited in `summary`.
   - `ledger`: rows `[id, claim, type, verifier, status]`. Ids are `I<n>-C`, `I<n>-N`, `I<n>-E`, `I<n>-S1`...
   - Optional: `reported` (text of a REPORTED box), `rejected` (paragraphs), `numeric` (extra `{label, expr, lo, hi}` checks).
   - Optional: `tried` (one sentence saying exactly what first look was run, by whom and that it is unchecked). When present,
     the idea page, the list, the lineage and the audit trail stop saying that nothing has been tried. Put the script and its
     printed output under `ideas/first-looks/`.
2. Labels must be true. The idea, its feasibility and its scores are OPEN-UNVERIFIED and written as conjecture
   ("is expected to", "we conjecture"). Seller, press, agency and self-published pages are REPORTED. A source seen only
   as a search-engine excerpt has `read: excerpt` and its ledger row is OPEN-UNVERIFIED. State what was not verified.
3. Build and gate, from the repo root:

```
python3 tools/build_ideas.py
npm ci            # first time only
node render_math.js editions/index.source.html
node render_figures.js editions/index.source.html
node render_edition.js
node render_markdown.js
python3 verification/verify_numbers.py
node verify_edition.js
node verify_markdown.js
node verify_projection.js
node verify_backcatalog.js
python3 verification/check_placeholders.py
node run_tests.js
```

4. Stage files by name (the idea JSON, its `editions/idea-NNN.source.html` and `idea-NNN.html`, and every regenerated
   file `git status` lists). Commit with `-F`. Push to `main`. No tags, no releases.
