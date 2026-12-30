#!/usr/bin/env python3
"""Measure the statistical texture of an article.

AI detectors largely key on two things. Perplexity: how predictable each word
is given the ones before it. Burstiness: how much sentence length and structure
vary. Machine prose is smooth and even on both counts, which is exactly what a
careful editor also produces, which is why these tools flag good human writing
too. This script cannot tell you what a detector will say. It can tell you
whether a piece has the evenness that makes a detector confident.

    python3 tools/texture.py content/tech/*.md
"""

import re
import statistics
import sys
from pathlib import Path

CONTRACTIONS = re.compile(r"\b\w+['’](?:s|t|re|ve|ll|d|m)\b", re.I)
TRICOLON = re.compile(r"\w+, \w+(?: \w+)?,? and \w+")


def sentences(text: str) -> list[str]:
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    text = re.sub(r"^#.*$", "", text, flags=re.M)
    text = re.sub(r"[*_`>]", "", text)
    parts = re.split(r"(?<=[.!?])\s+", text)
    return [p.strip() for p in parts if len(p.split()) > 1]


def report(path: Path) -> None:
    raw = path.read_text(encoding="utf-8")
    if not raw.startswith("---"):
        return
    body = raw.split("---", 2)[2]

    sents = sentences(body)
    lengths = [len(s.split()) for s in sents]
    if len(lengths) < 5:
        return

    mean = statistics.mean(lengths)
    sd = statistics.pstdev(lengths)
    burst = sd / mean if mean else 0

    # Share of sentences sitting in the comfortable mid-band. Human writing
    # scatters; generated writing clusters here.
    mid = sum(1 for n in lengths if 12 <= n <= 25) / len(lengths)
    short = sum(1 for n in lengths if n <= 6) / len(lengths)
    long_ = sum(1 for n in lengths if n >= 35) / len(lengths)

    paras = [p for p in body.split("\n\n") if p.strip() and not p.lstrip().startswith(("#", "```", "|"))]
    plens = [len(p.split()) for p in paras] or [0]

    bolded_bullets = len(re.findall(r"^\*\*[^*]+\.\*\*", body, flags=re.M))
    headings = len(re.findall(r"^## ", body, flags=re.M))
    contractions = len(CONTRACTIONS.findall(body))
    tricolons = len(TRICOLON.findall(body))

    flags = []
    if burst < 0.45: flags.append("LOW BURST")
    if mid > 0.55: flags.append("MID-BAND HEAVY")
    if short < 0.08: flags.append("NO SHORT SENTS")
    if long_ < 0.05: flags.append("NO LONG SENTS")
    if bolded_bullets >= 3: flags.append(f"{bolded_bullets} BOLD-LEAD BULLETS")
    if tricolons >= 3: flags.append(f"{tricolons} TRICOLONS")

    print(f"\n{path.name}")
    print(f"  sentences {len(lengths):3}  mean {mean:5.1f}  sd {sd:5.1f}  burstiness {burst:.2f}")
    print(f"  short(<=6) {short:.0%}   mid(12-25) {mid:.0%}   long(>=35) {long_:.0%}")
    print(f"  paras {len(plens):3}  para sd {statistics.pstdev(plens):5.1f}  headings {headings}")
    print(f"  contractions {contractions}  tricolons {tricolons}  bold-lead bullets {bolded_bullets}")
    if flags:
        print(f"  >> {' | '.join(flags)}")


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        report(Path(arg))
