---
name: plain-english
description: |
  Use whenever writing or editing CodeBaxh website copy or blog posts (content/blog/*.mdx,
  page copy in src/content/*.ts) so it reads as plain English for an international audience,
  sounds like a person rather than a template, and never invents facts or experience.
  Use together with the humanizer skill; where the two differ, this skill wins.
  Includes a readability checker: scripts/readability.py.
allowed-tools:
  - Read
  - Edit
  - Grep
  - Glob
  - Bash
---

# Plain English for CodeBaxh content

## Who reads it

Buyers in the US, the UK, Europe (Germany, the Nordics, France and others), Canada and the UAE.
Many read English as a second language, and many are founders or managers rather than engineers.
Write so a smart reader whose first language is not English understands every sentence on the
first read.

## How to work

1. **Measure.** Run the checker on the file and note the score and the longest sentences:
   `python3 .claude/skills/plain-english/scripts/readability.py content/blog/<post>.mdx`
2. **Edit.** Apply the humanizer skill's patterns (`.claude/skills/humanizer/SKILL.md`) and the
   rules below. The guardrails here override the humanizer's "Personality and soul" section.
3. **Measure again** and report the before and after numbers.
4. **Show the diff for review.** Do not commit, merge or publish without the user's approval.

## Plain-English rules

- **Answer first.** The first one or two sentences under a heading answer the heading's question.
- **One idea per sentence.** Aim for 20 words or fewer on average. Split any sentence over 30
  words. Tables and code are exempt. A list of several steps can become a numbered list.
- **Common words.** use, not utilize; help, not facilitate; start, not commence; need, not require
  (where it reads naturally); about, not approximately; buy, not procure; show, not demonstrate.
- **Explain technical terms once, in plain words, the first time they appear.** Keep the term
  itself, because people search for it: "row-level security (rules inside the database that
  decide which rows each customer can see)".
- **Active voice.** Say who does what: "we test every release", not "every release is tested".
- **Concrete over abstract.** Numbers, time frames, examples and named tools beat adjectives.
- **No idioms or culture-bound phrases**, which confuse readers whose first language is not English:
  ballpark, low-hanging fruit, move the needle, boil the ocean, a slam dunk, out of the box (as a
  figure of speech), sports metaphors.
- **Short paragraphs:** one to four sentences.
- **Lists only for real lists** (steps, options, criteria), not to chop up an argument.
- **Keep the post's spelling convention.** Do not switch between British and American spelling.

## Guardrails: never invent anything

Posts are bylined to Bilal Khursheed and the case studies are real, so invented detail is
fabrication, not style. These rules override anything in the humanizer skill:

- **Never invent** experiences, client stories, numbers, dates, quotes, sources, feelings or
  opinions. The humanizer's examples replace vague claims with specific facts ("according to a
  2019 survey..."). Only do that with a fact you have verified. Otherwise cut the vague claim or
  ask for the fact.
- **First person "I"** only for words Bilal actually supplied. **"We"** means CodeBaxh, and only for
  things the site already says the team does.
- **When a post needs a real story,** leave a placeholder and list every placeholder in your
  summary: `{/* BILAL: one sentence on a project where this went wrong, and what it cost */}`
- **Opinions:** keep and sharpen verdicts that are already in the text ("start with PostgreSQL").
  Do not add new ones without approval.
- **Keep every fact, figure, link and source.** When you shorten a passage, keep its source link.
- **Tone:** a senior engineer explaining something to a client: direct, warm and professional.
  Not the casual "has a pulse" style in the humanizer's example. No slang, no jokes at anyone's
  expense, no hype.

## Site rules

- **No em dashes (—).** Use a comma, colon, full stop or brackets. En dashes in ranges such as
  "1–2 weeks" are fine.
- **Straight quotes** in MDX.
- **Do not rename a heading without checking links to it.** Anchors are generated from heading
  text (rehype-slug), and other pages and components link to them. For example, the AI readiness
  tool in `src/content/ai-readiness.ts` links to sections of its post. Search for `#<slug>` in
  `content/` and `src/`, then update the links or keep the heading.
- **Keep the structure:** frontmatter keys, MDX components such as `<AiReadinessAssessment />`,
  code blocks, tables, and the FAQ format (`## Frequently asked questions` followed by
  `### question` headings), which feeds the FAQPage schema.
- **When you change a post's substance,** set `updated:` in the frontmatter to today's date.
- **Meta title** 60 characters or fewer; **description** 140 to 160 characters, plain text.

## What editing cannot do

Editing removes the patterns readers notice and makes the text clearer. It does not make
AI-written text read as human to detectors such as GPTZero; only Bilal's own words do that. When a
post needs that, collect his answers (for example a voice-note transcript), keep his sentences
almost word for word, and fix only transcription mistakes and grammar that blocks understanding.

## The checker

```bash
# Detailed report for one or more files
python3 .claude/skills/plain-english/scripts/readability.py content/blog/<post>.mdx

# One line per post, hardest to read first
python3 .claude/skills/plain-english/scripts/readability.py --summary content/blog/*.mdx
```

Targets: Flesch reading ease 60 or more (plain English), 50 or more for deeply technical posts;
grade level 9 or lower; 20 words or fewer per sentence on average; no em dashes; few AI-pattern
words. The scores are estimates. Use them to compare before and after an edit, never at the
expense of accuracy.
