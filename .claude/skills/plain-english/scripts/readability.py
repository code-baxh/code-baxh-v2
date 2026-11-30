#!/usr/bin/env python3
"""Readability and AI-pattern report for Markdown/MDX posts. Standard library only.

Usage:
  python3 .claude/skills/plain-english/scripts/readability.py content/blog/some-post.mdx [more files]
  python3 .claude/skills/plain-english/scripts/readability.py --summary content/blog/*.mdx

Prose only: frontmatter, code, tables, JSX/MDX components, comments, link URLs and
headings are left out of the sentence statistics. Scores are estimates (syllables are
counted by a heuristic), good for comparing a draft before and after an edit.
"""

import re
import sys
from pathlib import Path

# From the humanizer skill (Wikipedia: Signs of AI writing) plus common marketing filler.
AI_WORDS = [
    "additionally", "moreover", "furthermore", "delve", "delves", "crucial", "pivotal", "testament",
    "tapestry", "vibrant", "intricate", "intricacies", "interplay", "garner", "foster", "fostering",
    "showcase", "showcasing", "underscore", "underscores", "enduring", "landscape", "realm",
    "seamless", "seamlessly", "robust", "leverage", "leveraging", "cutting-edge", "game-changer",
    "unlock", "unleash", "elevate", "empower", "streamline", "holistic", "synergy", "paramount",
    "meticulous", "meticulously", "embark", "navigate the", "ever-evolving", "in today's",
]
AI_PHRASES = [
    r"\bserves as\b", r"\bstands as\b", r"\bit'?s not just\b", r"\bnot only\b.*\bbut\b",
    r"\bin order to\b", r"\bdue to the fact\b", r"\bit is important to note\b", r"\bat this point in time\b",
    r"\bplays? a (key|vital|crucial|pivotal|significant) role\b", r"\bin the heart of\b",
    r"\bwhether you'?re\b", r"\bthe future looks bright\b",
]
PASSIVE = re.compile(r"\b(is|are|was|were|be|been|being)\s+(\w+ed|built|done|made|given|shown|known|seen|taken|written)\b", re.I)


def prose_lines(text: str):
    """Yield (line_no, line) for lines that are running prose."""
    lines = text.split("\n")
    i = 0
    if lines and lines[0].strip() == "---":  # frontmatter
        i = 1
        while i < len(lines) and lines[i].strip() != "---":
            i += 1
        i += 1
    in_fence = False
    in_comment = False
    for n in range(i, len(lines)):
        line = lines[n]
        s = line.strip()
        if s.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        if "{/*" in s:
            in_comment = "*/}" not in s
            continue
        if in_comment:
            in_comment = "*/}" not in s
            continue
        if not s or s.startswith("|") or s.startswith("#") or re.match(r"^<[A-Za-z/]", s) or s.startswith("import "):
            continue
        yield n + 1, line


def clean(line: str) -> str:
    line = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", line)          # images
    line = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", line)      # links -> text
    line = re.sub(r"`[^`]*`", "code", line)                    # inline code -> one word
    line = re.sub(r"<[^>]+>", "", line)                        # inline html/jsx
    line = re.sub(r"^\s*([-*+]|\d+\.)\s+", "", line)           # list markers
    line = line.replace("**", "").replace("__", "")
    return line.strip()


def syllables(word: str) -> int:
    w = word.lower().strip("'")
    if not w:
        return 0
    if len(w) <= 3:
        return 1
    w = re.sub(r"(?:[^laeiouy]es|ed|[^laeiouy]e)$", "", w)
    w = re.sub(r"^y", "", w)
    return max(1, len(re.findall(r"[aeiouy]{1,2}", w)))


def split_sentences(paragraph: str):
    parts = re.split(r"(?<=[.!?])[\"')\]]*\s+(?=[A-Z0-9\"'(])", paragraph)
    return [p.strip() for p in parts if re.search(r"[A-Za-z]", p)]


def analyse(path: Path):
    raw = path.read_text(encoding="utf-8")
    sentences = []  # (line_no, text)
    for n, line in prose_lines(raw):
        for s in split_sentences(clean(line)):
            sentences.append((n, s))
    words = [w for _, s in sentences for w in re.findall(r"[A-Za-z0-9][A-Za-z0-9'’-]*", s)]
    if not sentences or not words:
        return None
    syl = sum(syllables(w) for w in words)
    wps = len(words) / len(sentences)
    spw = syl / len(words)
    lengths = [(len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'’-]*", s)), n, s) for n, s in sentences]
    prose = " ".join(s for _, s in sentences)
    low = prose.lower()
    ai_hits = {}
    for w in AI_WORDS:
        c = len(re.findall(r"\b" + re.escape(w) + r"\b", low))
        if c:
            ai_hits[w] = c
    for p in AI_PHRASES:
        c = len(re.findall(p, low))
        if c:
            ai_hits[p.replace("\\b", "").replace("'?", "'")] = c
    return {
        "file": str(path),
        "sentences": len(sentences),
        "words": len(words),
        "avg_sentence": wps,
        "flesch": 206.835 - 1.015 * wps - 84.6 * spw,
        "grade": 0.39 * wps + 11.8 * spw - 15.59,
        "long": sorted((l for l in lengths if l[0] > 30), reverse=True),
        "passive": len(PASSIVE.findall(prose)),
        "em_dash": raw.count("—"),
        "curly_quotes": sum(raw.count(c) for c in "“”"),
        "ai_hits": ai_hits,
    }


def verdict(flesch: float) -> str:
    if flesch >= 60:
        return "plain English"
    if flesch >= 50:
        return "fairly difficult (ok for technical posts)"
    if flesch >= 30:
        return "difficult: simplify"
    return "very difficult: rewrite"


def main(argv):
    summary = "--summary" in argv
    files = [Path(a) for a in argv if a != "--summary"]
    if not files:
        print(__doc__)
        return 2
    rows = [r for r in (analyse(f) for f in files) if r]
    if summary:
        print(f"{'file':48} {'words':>6} {'avg':>5} {'flesch':>7} {'grade':>6} {'>30w':>5} {'AI':>4}")
        for r in sorted(rows, key=lambda r: r["flesch"]):
            print(f"{Path(r['file']).name[:48]:48} {r['words']:6d} {r['avg_sentence']:5.1f} {r['flesch']:7.1f} "
                  f"{r['grade']:6.1f} {len(r['long']):5d} {sum(r['ai_hits'].values()):4d}")
        return 0
    for r in rows:
        print(f"== {r['file']}")
        print(f"   {r['words']} words in {r['sentences']} sentences, {r['avg_sentence']:.1f} words per sentence (aim for 20 or fewer)")
        print(f"   Flesch reading ease {r['flesch']:.0f} ({verdict(r['flesch'])}); grade level {r['grade']:.1f} (aim for 9 or lower)")
        print(f"   possible passive voice: {r['passive']}   em dashes: {r['em_dash']}   curly quotes: {r['curly_quotes']}")
        if r["ai_hits"]:
            print("   AI-pattern words: " + ", ".join(f"{k} x{v}" for k, v in sorted(r["ai_hits"].items(), key=lambda kv: -kv[1])))
        if r["long"]:
            print(f"   {len(r['long'])} sentences over 30 words. Longest:")
            for count, line_no, s in r["long"][:5]:
                print(f"     line {line_no}, {count} words: {s[:110]}{'…' if len(s) > 110 else ''}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
