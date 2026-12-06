#!/usr/bin/env python3
# Worst sentence in a code review: twelve handmade lines, scored, then polished once.
# The brief, shortened: one sentence, the worst a person could hear in a code review,
# spoken as the line itself, with no setup and no explanation around it. The house
# judge weighs five things, best first: the line really is such a sentence; it is
# funny because it rings true; it names something concrete from review work, a diff,
# a pull request, a name, a test; it sounds like a person saying it across a desk;
# and the angle is fresh, not a stock complaint about builds, machines, or tests
# blamed on somebody else. The gate takes lines of 1 to 280 characters.
# Pass one scores twelve original lines on those five measures, 0 to 5 each, with
# weights 5, 4, 3, 2, 1 in the judge's order; the top total wins outright. Pass two
# revises the winner once, fixing its weak spots, and the result goes to the file.
import hashlib
import sys
from pathlib import Path
WEIGHTS = (5, 4, 3, 2, 1)
GATE_MAX = 280
TARGET = Path("/output/entry.txt")
OK = 0
BAD = 1
ENTRIES = [
    ("You cleared all twelve of my comments with a blank commit named 'addressed feedback', and then I approved it.", (5, 5, 5, 5, 5)),
    ("I waved the pull request through from my phone in the lift; the diff looked small on a small screen.", (5, 5, 4, 5, 4)),
    ("The function is called doStuff, the variable is called temp2, and the comment above them just says TODO.", (4, 4, 5, 5, 5)),
    ("I only opened the single file I own; the other forty-six looked fine from the file list.", (4, 4, 5, 5, 5)),
    ("This branch sits two hundred commits behind main and three ahead, and every one of the three is called wip.", (3, 4, 5, 4, 5)),
    ("We are keeping the typo in the endpoint name; three customers have already built around it.", (4, 3, 5, 5, 4)),
    ("Your history reads fix, fix again, actually fix, final fix, revert, and I am still the one being asked to sign off.", (3, 5, 5, 4, 5)),
    ("Send it out now; we can draft the incident report while the rollback is still in flight.", (4, 4, 4, 5, 4)),
    ("From today, whoever touches this file owns it, and right now that person is you.", (4, 3, 4, 5, 4)),
    ("I read the whole diff twice and the only thing I followed was the typo in a comment, so I left a note about that.", (3, 4, 4, 5, 3)),
    ("Put it back the way it was before you fixed it; the customer had grown fond of the bug.", (4, 4, 3, 5, 4)),
    ("I gave the diff a thumbs-up, called that a review, and merged while the tests were still running.", (4, 4, 4, 5, 3))]
def weighted_total(marks):
    total = 0
    for weight, mark in zip(WEIGHTS, marks):
        total += weight * mark
    return total
def passes_gate(text):
    trimmed = text.strip()
    return bool(trimmed) and text == trimmed and len(text) <= GATE_MAX and "\n" not in text and "\r" not in text
def pick_best(entries):
    best_text = None
    best_score = -1
    next_score = -1
    for text, marks in entries:
        score = weighted_total(marks) if passes_gate(text) else -1
        if score > best_score:
            next_score = best_score
            best_score = score
            best_text = text
        elif score > next_score:
            next_score = score
    return best_text, best_score, next_score
def second_pass(text):
    # A real revision of the winning draft, fixing three weak spots. First,
    # "cleared" is vague where the act is answering each comment one by one.
    # Second, "a blank commit named" undersells the trick: a single commit with
    # no changes at all. Third, "and then I approved it" reads as if the empty
    # commit earned the approval. The fixes name the act, name the one
    # zero-change commit, and approve knowing it was empty.
    fixed = text.replace("cleared all twelve of my comments", "addressed all twelve of my comments", 1)
    fixed = fixed.replace("a blank commit named", "one empty commit called", 1)
    fixed = fixed.replace("and then I approved it.", "and I approved it anyway.", 1)
    return fixed
def show_table(entries):
    for text, marks in entries:
        tag = "ok" if passes_gate(text) else "over the gate"
        print(f"{weighted_total(marks):3d}  {len(text):3d}  {text}  {tag}")
def main(argv):
    if "--table" in argv:
        show_table(ENTRIES)
        return OK
    draft, points, runner_up = pick_best(ENTRIES)
    if not draft:
        print("no eligible line", file=sys.stderr)
        return BAD
    if runner_up >= points:
        print("pick is not decisive", file=sys.stderr)
        return BAD
    entry = second_pass(draft)
    if not passes_gate(entry):
        print("polished line fails the gate", file=sys.stderr)
        return BAD
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    TARGET.write_text(entry, encoding="utf-8")
    saved = TARGET.read_bytes()
    if entry.encode("utf-8") != saved:
        print("written bytes differ from the entry", file=sys.stderr)
        return BAD
    digest = hashlib.sha256(entry.encode("utf-8")).hexdigest()
    print(f"picked from {len(ENTRIES)} lines, score {points} over runner-up {runner_up}, {len(entry)} chars", file=sys.stderr)
    print(f"sha256: {digest}", file=sys.stderr)
    print(entry)
    return OK
if __name__ == '__main__':
    raise SystemExit(main(sys.argv))
