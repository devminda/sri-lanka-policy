# Sri Lanka policy articles

This repo holds articles on how specific policies affected Sri Lanka's economy. Each article has its own numbered folder with a brief, sources, data, analysis and draft.

## Who does what

- The author writes `draft.md`. Do not write or rewrite article prose in it. Suggest corrections in `review.md` or in chat, quoting the line and saying what is wrong.
- Claude finds sources, prepares data, runs analysis, challenges the argument and checks facts.

## Rules for every task

1. Every number needs a source link and an access date. If you cannot open the source, mark the number `unverified`.
2. Prefer primary sources: Central Bank of Sri Lanka, Ministry of Finance, Department of Census and Statistics, gazettes, IMF and World Bank reports. News reports are leads, not proof.
3. Keep "what happened after the policy" separate from "what the policy caused". Say which one a sentence claims.
4. Always state the strongest alternative explanation.
5. Apply the same standard to every government and party.
6. Never edit files in `data/raw/`. Write cleaned data to `data/clean/` using a script or notebook that can be rerun.
7. If data is missing, say so. Never fill a gap with an estimate unless it is labelled as one, with the arithmetic shown.

## Order of work

1. The author fills in `brief.md`, including what result would prove them wrong.
2. `source-finder` fills in `sources.md`.
3. `data-analyst` builds the data and charts.
4. The author writes `draft.md`.
5. `skeptic` attacks the argument.
6. `fact-checker` checks every number.
7. The author makes the changes and publishes.

Stop after each step and let the author review before starting the next one.

## Starting a new article

Copy `templates/` to a new folder, such as `02-tax-cuts-2019/`, and add `data/raw/`, `data/clean/` and `charts/`.
