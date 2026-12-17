# Scaffold Book — Guided Book Creation Workflow

Creates a new book in the CCAgentOrg/books pipeline. Runs a structured questionnaire with human-in-the-loop review gates, then scaffolds the book's file structure. Designed to be run by an agent interacting with a human.

## Usage

> An agent reads this file and follows the workflow below. The agent runs the questionnaire interactively, presents review summaries, and calls the scaffold script when approved.

---

## Phase 1: Questionnaire

Ask the human each question below. Collect answers and compile into a proposal summary at the end.

### Section A — Book Identity

| # | Question | Purpose |
|---|----------|---------|
| A1 | **Working title** – What should this book be called? | `title` in metadata.yaml |
| A2 | **Subtitle** – One-line subtitle that clarifies scope or angle | `subtitle` in metadata.yaml |
| A3 | **One-paragraph description** – What will the reader learn? Who is it for? | `description` and `audience` in metadata.yaml |
| A4 | **Consumer angle** – What power asymmetry, consumer harm, or systemic problem does this book investigate? What makes this a CashlessConsumer book vs. a neutral reference? | Core editorial lens (see repo AGENTS.md §1) |
| A5 | **Slug** – URL-friendly identifier (e.g. `upi-101`, `account-aggregator`). Lowercase, hyphens only. | Directory name |

### Section B — Scope & Boundaries

| # | Question | Purpose |
|---|----------|---------|
| B1 | **Time period** – What years does the book cover? (e.g. 2014–2026) | Informs timeline appendix |
| B2 | **Geographic scope** – India-only? Comparative (e.g. vs. Brazil, EU)? Global? | Subject field |
| B3 | **What's explicitly in scope** – List the topics the book WILL cover | Prevents scope creep |
| B4 | **What's explicitly out of scope** – List the topics the book will NOT cover | Manages expectations |
| B5 | **Key acronyms / concepts** – What must the reader understand by the end? Names a few (e.g. Aadhaar, UPI, ONDC, eSign, SSO, DLC, PKI) | Helps plan glossary |

### Section C — Structure

| # | Question | Purpose |
|---|----------|---------|
| C1 | **How many parts (sections)?** – e.g. 4 parts: Foundations, The System, The Market, The Future | Part structure |
| C2 | **Per part, chapters** – For each part: how many chapters? Provide a working title and one-sentence summary for each chapter | Per-chapter scaffolding |
| C3 | **Special appendices needed?** – Timeline? Glossary? Directory of entities? Data tables? Statistical annex? | `app-appendices.md` structure |
| C4 | **Existing manuscript?** – Do you have an existing research doc or draft to convert? If yes, where? | Source material reference |

### Section D — Sources & Research

| # | Question | Purpose |
|---|----------|---------|
| D1 | **Primary sources** – Key statutes, regulations, government orders, court cases | Citation list |
| D2 | **Datasets** – Public datasets to reference or analyze | Data sources |
| D3 | **Key secondary sources** – Reports, papers, journalism (1–5) | Further reading |
| D4 | **People / organizations to cite** – Regulators, companies, experts | Names to include |

### Section E — Editorial Direction

| # | Question | Purpose |
|---|----------|---------|
| E1 | **Power asymmetries to highlight** – What specific design choices benefit platforms/incumbents at users' expense? | Core of CashlessConsumer lens |
| E2 | **Consumer harms to investigate** – Exclusion, fraud, privacy, lock-in, hidden costs | Key investigation threads |
| E3 | **Regulatory capture angles** – Which regulators? What delays? What missing enforcement? | Analytical through-line |
| E4 | **What should change?** – What policy, design, or market reforms should the book argue for? | Prescriptive arc |

### Section F — Format & Publishing

| # | Question | Purpose |
|---|----------|---------|
| F1 | **Edition** – Usually `1.0` for first edition | `version` field |
| F2 | **Target status** – `draft` or `published` | Status in metadata |
| F3 | **Formats** – Usually all (PDF, EPUB, MOBI, HTML, MD) | Build config |
| F4 | **Deadline / target date** – Any timing constraints? | Planning |

---

## Phase 2: Proposal Review (Gate 1)

After the questionnaire, compile a **Book Proposal Summary** with these sections:

```
┌─────────────────────────────────────────────────┐
│            BOOK PROPOSAL — REVIEW               │
├─────────────────────────────────────────────────┤
│ Title:       {A1}                                │
│ Subtitle:    {A2}                                │
│ Slug:        {A5}                                │
│ Scope:       {B1} {B2}                           │
│                                               │
│ DESCRIPTION:                                     │
│ {A3}                                             │
│                                               │
│ CONSUMER LENS:                                   │
│ {A4}                                             │
│                                               │
│ CHAPTER OUTLINE:                                 │
│ Part I — {C2 part 1 title}                       │
│   Ch 1: {title} — {summary}                     │
│   Ch 2: {title} — {summary}                     │
│   ...                                           │
│ Part II — ...                                   │
│                                               │
│ APPENDICES: {C3}                                 │
│ KEY SOURCES: {D1} {D3}                          │
│ EDITORIAL DRIVERS: {E1} {E2}                    │
│ TARGET STATUS: {F2}                             │
│                                               │
│ ╔══════════════════════════════════════════════╗ │
│ ║  APPROVED? Respond with "APPROVED" to       ║ │
│ ║  proceed to scaffolding, or provide         ║ │
│ ║  revision instructions.                     ║ │
│ ╚══════════════════════════════════════════════╝ │
└─────────────────────────────────────────────────┘
```

**Stop and wait for human approval.** Do not proceed until the human says "APPROVED" or provides revision instructions.

If revisions are requested, update the proposal and re-present. Repeat until approved.

---

## Phase 3: Generate Book Scaffolding

Once the proposal is approved, run the scaffold script to create the book's file structure:

```bash
python3 skills/scaffold-book/scripts/scaffold.py \
  --slug "{A5}" \
  --title "{A1}" \
  --subtitle "{A2}" \
  --description "{A3}" \
  --audience "{comma-separated list from A3}" \
  --lens "{A4}" \
  --time-period "{B1}" \
  --in-scope "{B3}" \
  --out-scope "{B4}" \
  --key-terms "{B5}" \
  --parts-count {C1} \
  --chapters-per-part "{C2 JSON}" \
  --appendices "{C3}" \
  --primary-sources "{D1}" \
  --datasets "{D2}" \
  --secondary-sources "{D3}" \
  --key-people "{D4}" \
  --power-asymmetries "{E1}" \
  --consumer-harms "{E2}" \
  --regulatory-capture "{E3}" \
  --prescription "{E4}" \
  --edition "{F1}" \
  --status "{F2}"
```

The script creates:

```
books/<slug>/
├── metadata.yaml                  # All book metadata from questionnaire
├── chapter-index.yml              # Part/chapter structure
├── AGENTS.md                      # Book-specific agent instructions
├── README.md                      # Contributor guide stub
├── manuscript/
│   ├── 00-frontmatter.md          # Title page stub
│   ├── ch01.md                    # Chapter 1 stub with template
│   ├── ch02.md                    # Chapter 2 stub
│   ├── ...
│   ├── app-appendices.md          # Appendices stub
│   ├── back-references.md         # Reference list stub
│   ├── 90-about-this-book.md      # "About this book" stub
│   └── 91-about-the-author.md     # "About the author" stub
```

Each chapter stub includes the mandatory template:
- `**In plain language:**` summary placeholder
- Section headings based on the chapter summary
- `### 🧒 ELI6 — Explain Like I'm 6` section with ✅/❌ placeholders

---

## Phase 4: Scaffolding Review (Gate 2)

Present the generated file tree and metadata to the human:

```
┌─────────────────────────────────────────────────┐
│         SCAFFOLDING REVIEW — Gate 2              │
├─────────────────────────────────────────────────┤
│ Book:  {A1}                                      │
│ Path:  books/{A5}/                                │
│                                                 │
│ Generated files:                                 │
│   books/{A5}/metadata.yaml         ✓              │
│   books/{A5}/chapter-index.yml     ✓              │
│   books/{A5}/AGENTS.md             ✓              │
│   books/{A5}/README.md             ✓              │
│   books/{A5}/manuscript/           ✓              │
│     ├── 00-frontmatter.md          ✓              │
│     ├── ch01.md → ch{N}.md         ✓              │
│     ├── app-appendices.md          ✓              │
│     ├── back-references.md         ✓              │
│     ├── 90-about-this-book.md      ✓              │
│     └── 91-about-the-author.md     ✓              │
│                                                 │
│ ╔══════════════════════════════════════════════╗ │
│ ║  APPROVED? Respond with "APPROVED" to       ║ │
│ ║  begin writing, or "REVISE" with changes.   ║ │
│ ╚══════════════════════════════════════════════╝ │
└─────────────────────────────────────────────────┘
```

If revisions requested, re-run scaffold.py with corrected params. Stop and wait for approval.

---

## Phase 5: Writing

After scaffolding is approved, begin writing chapter content. Work in a branch:

```bash
cd repo
git checkout -b book/{A5}
```

Write chapters sequentially. For each chapter:
1. Expand the `**In plain language:**` summary
2. Fill in the main body with research
3. Write the ELI6 analysis with concrete ✅/❌ points
4. Add `[^n]` citations as you go (store definitions in `back-references.md`)
5. After each chapter, run a local build to verify:
   ```bash
   bash scripts/build-book.sh books/{slug}
   ```

When all chapters are drafted and compile cleanly, proceed to the editorial gate.

---

## Phase 6: Editorial Review (Gate 3)

After writing, every book must pass four editorial stages **in order**. Each stage has its own checklist and advances the book's `editorial_status` in `metadata.yaml`.

### Editorial Status Values

| Value | Meaning |
|-------|---------|
| `pre-editorial` | Writing complete, no editorial work begun |
| `fact-check` | Fact check in progress / complete |
| `reader-review` | Reader focus review in progress / complete |
| `copy-edit` | Copy editing in progress / complete |
| `blind-review` | Blind review in progress / complete |
| `editorial-complete` | All editorial stages passed, ready for final QA |
| `published` | Published |

---

### Stage 1: Fact Check

Verify every factual claim in the manuscript against primary sources. The goal is **zero uncited claims and zero claims sourced from secondary or PR material.**

#### Checklist

- [ ] Every `[^n]` in the manuscript has a corresponding definition in `back-references.md`
- [ ] Every `[^n]` definition is a **primary source** — the statute text itself, not a news article about it; the RBI circular PDF, not a blog post summarising it; the SEC filing, not a headline
- [ ] No factual claim lacks a citation. If a claim cannot be sourced, either find a source or label it as opinion: `**Opinion:** ...`
- [ ] Data points (₹ amounts, percentages, dates, counts) cross-checked against the original source — not a secondary citation
- [ ] No uncritical reproduction of vendor PR or marketing language. Any source that is a corporate blog, press release, or sponsored content is flagged in the citation.
- [ ] All date references correspond to actual events on that date
- [ ] Quotes are verbatim from the source, not paraphrased from a secondhand account
- [ ] Scanned: no claims attributed to "experts say" or "it is believed" without a named source

#### Action

Run the fact check on the full compiled manuscript (not per-chapter). Document each issue found and its resolution. When all checks pass, update `metadata.yaml`:

```yaml
editorial_status: fact-check
editorial_log:
  - stage: fact-check
    date: YYYY-MM-DD
    passed: true
    notes: "All claims verified against primary sources. 3 vendor citations flagged and replaced."
```

---

### Stage 2: Reader Focus Review

Evaluate the book from the reader's perspective. The manuscript may be technically correct but still fail the reader.

#### Checklist

- [ ] Every chapter's `**In plain language:**` summary is genuinely 3–5 sentences with **zero jargon**. Read it aloud: does it sound like how you'd explain this to a smart non-specialist?
- [ ] The ELI6 section at every chapter end is genuinely explain-like-I'm-6 level. Would a 12-year-old understand it?
- [ ] Every acronym is defined on first use in **every chapter** (not just once in the book). A reader who jumps to Chapter 7 should not encounter an undefined acronym.
- [ ] Chapter titles serve the reader's navigation, not the author's convenience. A title like "Architecture and Integration" is good; "Technical Details" is not.
- [ ] Multiple reading paths identified: what does the skimmer see (headings, summaries, tables)? What does the studier see (full text, citations, cross-references)?
- [ ] Each chapter answers the question the plain-language summary sets up. No bait-and-switch.
- [ ] The About This Book chapter accurately tells the reader what they'll get (and what they won't).

#### Action

Read through the compiled book as if you're the target audience. For each issue, flag the chapter, the specific problem, and a proposed fix. When complete, update:

```yaml
editorial_status: reader-review
editorial_log:
  - stage: reader-review
    date: YYYY-MM-DD
    passed: true
    notes: "Reader focus review complete. 4 chapters had jargon in plain-language summaries. 2 undefined acronyms found. All fixed."
```

---

### Stage 3: Copy Editing

Line-by-line editing for style consistency, grammar, and mechanical correctness.

#### Checklist

- [ ] **Style guide compliance** (per repo AGENTS.md §9):
  - Named actors — "The RBI chose to delay" not "regulatory approval was delayed"
  - Named beneficiaries — "This benefits CAs by ..." not "this enables efficiency"
  - Named costs — "The user bears the risk of ..." not "the system accounts for ..."
  - No "revolutionary", "game-changing", "seamlessly", "leverage", "ecosystem", "digital empowerment" without specific actor/beneficiary
  - Indian numbering with USD equivalents: "₹713 crore ($85 million)"
- [ ] No passive voice where active is possible and more direct
- [ ] Consistent heading hierarchy throughout the book (H2 for chapter titles, H3 for sections, H4 for sub-sections)
- [ ] Consistent terminology across chapters — "Digital Signature Certificate (DSC)" everywhere, not "digital signature" in one chapter and "DSC" in another
- [ ] Punctuation: consistent serial comma (Oxford comma) or no serial comma — chosen and applied everywhere
- [ ] No spelling inconsistencies (e.g. "Aadhaar" not "Aadhar"; "eSign" not "E-sign")
- [ ] `back-references.md` deduplicated — no duplicate `[^n]` numbers, no unused references
- [ ] Table formatting consistent (alignment, headers, column widths)
- [ ] Code blocks have consistent syntax highlighting markers

#### Action

Edit every chapter file. This is the last stage that allows substantive changes to individual files. When complete:

```yaml
editorial_status: copy-edit
editorial_log:
  - stage: copy-edit
    date: YYYY-MM-DD
    passed: true
    notes: "Full copy edit completed. 12 terminology inconsistencies fixed. 4 passive-voice constructions rewritten. back-references.md deduplicated (removed 3 orphaned refs)."
```

---

### Stage 4: Blind Review

Someone unfamiliar with the topic reads the full book and provides written feedback. The author must address every point.

#### Process

1. **Select reviewer**: Someone who has not been involved in the book's creation. Could be another editor, a practitioner in an adjacent field, or a trusted reader from CashlessConsumer's network.
2. **Provide materials**: Share the compiled PDF and EPUB (not individual markdown files — the reviewer should read it as a book).
3. **Reviewer reads independently** and notes:
   - Sections that were confusing or unclear
   - Questions that remained unanswered
   - Claims that seemed unsupported or exaggerated
   - Terms that were used but not defined (or defined too late)
   - Structural issues — chapters that felt out of order, redundant, or missing
4. **Written feedback** delivered as a structured document (not inline comments on the manuscript — the reviewer should not be editing; they should be evaluating).
5. **Author addresses** every point in writing:
   - If the point is valid, fix the manuscript and note the fix
   - If the point reflects a misunderstanding, clarify the text to prevent future readers from having the same misunderstanding
   - If the point is disputed, explain why and document the disagreement

#### Checklist

- [ ] Blind reviewer identified and has read the full book
- [ ] Reviewer provided written feedback with specific examples
- [ ] Every point of feedback has a corresponding resolution (fix applied or explanation documented)
- [ ] After fixes, updated PDF/EPUB shared with reviewer for final check

#### Completion

```yaml
editorial_status: blind-review
editorial_log:
  - stage: blind-review
    date: YYYY-MM-DD
    passed: true
    reviewer: "[name or role — e.g. 'DPI researcher', 'consumer rights lawyer']"
    notes: "Blind review complete. 7 clarity issues, 2 structural suggestions, 3 unaddressed questions. All resolved."
```

---

### Gate 3: Editorial Sign-Off

When all four stages pass, present the editorial log and request final approval:

```
┌─────────────────────────────────────────────────┐
│           EDITORIAL SIGN-OFF — Gate 3            │
├─────────────────────────────────────────────────┤
│ Book: {title}                                    │
│                                                   │
│ Editorial Pipeline Status:                        │
│                                                   │
│  Stage 1: Fact Check        ✓  [date]            │
│  Stage 2: Reader Review     ✓  [date]            │
│  Stage 3: Copy Edit         ✓  [date]            │
│  Stage 4: Blind Review      ✓  [date]            │
│                                                   │
│ Log:                                               │
│ {brief summary of key issues and fixes}           │
│                                                   │
│ ╔══════════════════════════════════════════════╗ │
│ ║  APPROVED to proceed to final QA?           ║ │
│ ║  Or request revisions for specific stage.   ║ │
│ ╚══════════════════════════════════════════════╝ │
└─────────────────────────────────────────────────┘
```

After approval, update `editorial_status: editorial-complete` in `metadata.yaml` and proceed to Phase 7.

---

## Phase 7: Pre-Merge Quality Check (Gate 4)

Before opening a PR, verify every item on the technical checklist. The editorial gate cleared content quality; this gate clears technical readiness.

```
┌─────────────────────────────────────────────────┐
│           QUALITY CHECKLIST — Gate 4             │
├─────────────────────────────────────────────────┤
│                                                   │
│  [ ] Editorial_status is editorial-complete       │
│  [ ] Plain-language summary in every chapter      │
│  [ ] ELI6 with ✅ (≥3) and ❌ (≥3) in every ch.   │
│  [ ] All acronyms defined on first use            │
│  [ ] Every factual claim has a [^n] citation      │
│  [ ] No duplicate [^n] references                 │
│  [ ] back-references.md complete                   │
│  [ ] Glossary compiled (in app-appendices.md)      │
│  [ ] Timeline compiled (if applicable)             │
│  [ ] PDF builds without errors                     │
│  [ ] EPUB builds without errors                    │
│  [ ] HTML renders correctly                        │
│  [ ] SEO meta tags in docs/                        │
│  [ ] status in metadata.yaml reflects draft state  │
│  [ ] editorial_log complete in metadata.yaml       │
│  [ ] Committed on book/{slug} branch               │
│                                                   │
│ ╔══════════════════════════════════════════════╗ │
│ ║  All checks passed? Open PR to main.         ║ │
│ ║  Otherwise fix flagged items first.           ║ │
│ ╚══════════════════════════════════════════════╝ │
└─────────────────────────────────────────────────┘
```

---

## Phase 8: Pull Request & CI

Open a pull request from `book/{slug}` to `main`. CI will build all books and deploy to GitHub Pages. Tag the PR for review.

After merge, update `status: published` and `editorial_status: published` in `metadata.yaml` on the main branch.

---

## Appendix: Editorial Status Quick Reference

| Status | Meaning | Can merge? |
|--------|---------|------------|
| `pre-editorial` | Draft complete, not reviewed | No |
| `fact-check` | Fact check in progress/complete | No |
| `reader-review` | Reader focus review in progress/complete | No |
| `copy-edit` | Copy editing in progress/complete | No |
| `blind-review` | Blind review in progress/complete | No |
| `editorial-complete` | All editorial stages passed | Yes — to draft branch |
| `published` | Released | Yes — to main |

## Appendix: Scaffold Script Reference

The `scaffold.py` script generates the book directory structure. Run with `--help`:

```bash
python3 skills/scaffold-book/scripts/scaffold.py --help
```

All string parameters support markdown. Use `''` single quotes in shell to avoid escaping issues.
