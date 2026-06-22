# Thesis Writing Style Guide

**Purpose:** The concrete standard for writing this thesis, distilled from drafting Chapter 1. `overleaf_thesis/01_introduction.tex` is the locked example of this voice and flow. Read it, then write to match it.

The aim is accurate, formal, and defensible academic writing that reads as the author's own, with genuine flow. The author must be able to defend every sentence in the oral exam.

---

## 1. Voice and register

- Third person ("the thesis predicts", "this study"). A light "I" only for a genuine authorial choice.
- Formal academic prose. State things plainly; do not narrate or perform them.
- No em dashes, ever. No AI-jargon. It must not read as AI-written.
- Short, clear sentences. Avoid long multi-clause sentences and pile-ups of "and" inside one sentence.

Rejected lines (the tone to avoid):

- "Real pass-through need not behave this way." (conversational pivot)
- "Whether this flexibility improves prediction ... is, however, an open question." (LinkedIn-style)
- "A more flexible approach, built for prediction, may capture what a fixed straight-line model misses." (dramatic setup-and-payoff)
- "The sample is deliberately broad ..." (odd, self-narrating)

---

## 2. Flow (the most frequent problem)

- Every sentence must connect to the previous one and build a single thread. Never a checklist of disconnected facts.
- Paragraphs must hand off to each other. Open each paragraph with a transition from the last.
- Before showing anything, re-read it as a whole and fix the flow first. Deliver the best version; do not leave the seams to be found.

Working paragraph openers that connect:

- "For prediction, machine learning offers a more flexible alternative." (picks up "predict" from the previous paragraph)
- "To answer these questions, the thesis predicts ..." (picks up the research question)
- "On this dataset, models ranging from ..." (picks up the data just described)

---

## 3. Clarity and jargon

- Audience: the Data Science and Business Analytics cohort plus an economics-literate but non-specialist reader. Do not over-simplify into vague metaphor, and do not use unexplained jargon.
- Avoid or define on first use: "deposit facility rate", "money-market rates", "reference rates".
- "panel" is correct and fine; only avoid the bare phrase "monthly panel". Use "a monthly country-level panel" or "a panel of 19 countries observed monthly".
- Use "policy-rate variables", not "policy variables" (there is one policy rate, not many policies).
- Introduce a concept before referring to it. The two targets must be introduced (lending to non-financial corporations as the primary target, households for house purchase as a secondary comparison) before the subquestions and approach refer to them.
- Do not force a technical term where a plain phrase is clearer.

Do-not / preferred pairs:

| Avoid | Prefer |
| --- | --- |
| "models of differing complexity are compared on equal terms" | "models ranging from simple benchmarks to nonlinear methods are evaluated in the same way" |
| "since that is when pass-through actually occurs" | "since that is when lending rates adjust to policy" |
| "the macroeconomic and banking-sector variables linked earlier to pass-through" | "the policy rate alongside macroeconomic and banking-sector variables" |
| "Funding costs matter too: a bank's lending rate ..." | "A bank's lending rate also depends on the cost of obtaining its own funds, not the policy rate alone" |

---

## 4. Citations (non-negotiable)

- Verify every citation against its real source (title, authors, year, venue, pages) before it enters prose. Never invent or approximate.
- Citations go at the END of the sentence with `\citep`. Do not use `\citet` author-as-subject mid-sentence.
- APA style. Move the bibliography from `apalike` to true APA.

---

## 5. Substance and honesty

- Headline finding, framed honestly: added flexibility and nonlinearity do NOT beat the linear and econometric models. Present this confidently as the result, not as a weakness.
- The contrast axis is flexible/nonlinear versus linear, never "machine learning versus non-machine-learning". ElasticNet is a linear machine-learning model and sits among the benchmarks.
- State the predictive-not-causal boundary cleanly ONCE per chapter, not repeatedly. Example: "These interpretations describe how the models behave, not what causes lending rates to move."
- Research questions must be formal, with a precise criterion and target. Use "To what extent do ... improve ... relative to ...". Never casual verbs like "rely on".
- No redundant paragraphs. A separate "contribution" paragraph that merely restates the approach was cut.
- Use worked examples where they make a mechanism concrete (the supervisor endorsed this), for example the Netherlands NFC target calculation and the policy-lag walkthrough.
- Figures serve the story. Generate new ones where they explain better than the existing artifacts.
- Think independently; do not just re-voice. The skeleton and the existing drafts are a starting point to pressure-test, not gospel to reword. For each chapter, actively search for and verify sources (recent and canonical), check for gaps a reviewer would notice, and ask whether the structure is the strongest argument or merely the inherited one. The literature review in particular is built on sources, so source research and verification are part of the work, not optional.

RQ pair:

- Casual: "... and which observable features do the trained models rely on?"
- Formal: "To what extent do nonlinear machine learning models improve out-of-sample predictive accuracy for monthly euro-area bank lending-rate changes, relative to linear and econometric benchmarks, and which observable features are most important for their predictions?"

---

## 6. Workflow (per subsection)

1. Approve the full chapter skeleton first: plain-language ordered points, no styling.
2. Draft one subsection at a time, not paragraph by paragraph. Re-read and polish the whole subsection for internal flow and hand-off, present it, and lock it before moving on.
3. Keep a claim ledger per subsection, mapping each claim to a verified source, a dataset fact, or an `outputs/` number.
4. Annotation convention: [square brackets] for line and word edits, {curly braces} for whole-paragraph or section thoughts. Apply every mark and say how each was addressed.
5. Be precise. Do not miscount what is locked or misstate progress.

---

## 7. Source of truth

- `overleaf_thesis/main.tex` for the title, front matter, and student number (14167336).
- `overleaf_thesis/01_introduction.tex` for the locked Chapter 1 and the reference voice.
