#!/usr/bin/env python3
"""Friday 5 PM Hotfix: the sharpest one-line commit message.

The program picks, from a shortlist of original candidate lines, the one
that best matches the judge's brief (sharpness first):

  1. It must read as a genuine one-line git commit subject for a Friday
     5 PM production hotfix, not a slogan or a headline.
  2. Sharpness: fewest hard words; a tired engineer glancing at the log
     at 5 PM on a Friday knows what broke and that it is fixed.
  3. Plausibility: it could sit in a real shared history without
     embarrassment and follows commit-subject conventions.
  4. Wit drawn from the situation itself (the late hour, the broken
     deploy), never a pun bolted on.
  5. Restraint: no filler, no ticket noise, no explaining, no
     exclamation marks doing the work of precision.

The winner is written to /output/entry.txt (the harness path), exactly one
line, 1-100 characters.
"""

import os

# Candidates, each written for this entry. The broken thing is the Friday
# deploy; the fix is a revert; the victim is checkout, the part of prod
# every engineer checks first when a deploy goes wrong.
CANDIDATES = [
    # Names the fix (revert), the breakage (deploy broke checkout), and the
    # hour (Friday). No filler, no ticket, no exclamation.
    "hotfix: revert the Friday deploy that broke checkout",
    # Shorter, but drops the hour and reads like any other day's revert.
    "hotfix: revert the deploy that broke checkout",
    # States the outcome instead of the breakage; a log reader still has to
    # guess what broke.
    "hotfix: revert Friday's deploy, checkout is back",
    # The wit is there (the weekend), but what broke is left unsaid.
    "hotfix: revert Friday's deploy before the weekend notices",
    # Vivid, but "took down" spends words the shorter lines do not need.
    "hotfix: revert the deploy that took checkout down",
]

# Words that carry the meaning of the line: the fix, the breakage, the hour.
FIX_WORDS = {"revert", "rollback", "roll", "back"}
BROKE_WORDS = {"broke", "broken", "down", "outage"}
HOUR_WORDS = {"friday", "5pm", "weekend"}


def score(line: str) -> float:
    """Higher is sharper. Brevity is the base; meaning is the bonus."""
    raw = line.lower().replace(":", " ").replace(",", " ").split()
    # Normalise possessives ("Friday's" is still Friday) so the hour bonus
    # is not lost to an apostrophe.
    words = [w[:-2] if w.endswith("'s") else w for w in raw]
    # Brevity: every hard word costs, so short lines start ahead.
    points = 100.0 - 3.0 * len(words)
    # A conventional hotfix scope reads as a real commit subject.
    if line.startswith("hotfix:"):
        points += 12.0
    # Names the fix, names what broke, names the hour.
    if FIX_WORDS & set(words):
        points += 10.0
    if BROKE_WORDS & set(words):
        points += 10.0
    if HOUR_WORDS & set(words):
        points += 6.0
    # Restraint: exclamation marks, ticket refs and filler lose points.
    if "!" in line:
        points -= 15.0
    if any(w.startswith("#") and w[1:].isdigit() for w in words):
        points -= 8.0
    return points


def main() -> None:
    ranked = sorted(CANDIDATES, key=score, reverse=True)
    line = ranked[0]
    assert 1 <= len(line) <= 100, f"line is {len(line)} chars"
    assert line.strip() == line and "\n" not in line
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.txt", "w", encoding="utf-8") as f:
        f.write(line + "\n")
    print(f"winner ({len(line)} chars): {line}")
    for cand in ranked:
        print(f"  {score(cand):6.1f}  {cand}")


if __name__ == "__main__":
    main()
