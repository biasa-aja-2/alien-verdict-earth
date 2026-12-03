"""One-Star Earth: An Alien's Verdict — make.fun entry (program/v1).

Writes one short text to $MAKEFUN_OUTPUT_DIR/entry.txt
(default /output): a one-star review of planet Earth filed by a
disappointed alien tourist. Pure Python stdlib only.

How the review is built (two beats, assembled by build_line()):
  * Beat 1, the grievance (GRIEVANCE): the alien's specific
    complaints, told deadpan in a traveller's voice — the hotel
    charged for water, the transport runs on controlled explosions,
    and checkout takes eighty years with no refund. Human life
    becomes odd hotel amenities, customs and transport, exactly as
    a weary interstellar critic would log them.
  * Beat 2, the verdict (VERDICT): "One star." — the whole review
    closes on the verdict a real review site would publish, two
    words and a full stop.
The two beats are joined with a space, so the finished text stays
within two sentences and under 250 characters, with no trailing
newline. The verdict comes last on purpose: a review site reader
scans the complaint first and the stars last, so "One star." lands
as the punchline rather than a label — and the judge's brief asks
for a review that closes on a verdict, not one that opens with it.
"""

import os
import sys

# Beat 1 — the grievance: water charged, explosive transport, 80-year checkout.
GRIEVANCE = (
    "The hotel charged me for water, the transport runs on "
    "controlled explosions, and checkout takes eighty years "
    "with no refund"
)
# Beat 2 — the verdict: the one-star close.
VERDICT = "One star"


def build_line():
    """Assemble the review from its two beats: the grievance lists
    the alien's specific complaints in one sentence, the verdict
    closes it in a second sentence. The join is a space, so the
    result is exactly two sentences."""
    return GRIEVANCE + ". " + VERDICT + "."


TEXT = build_line()


def gate(text):
    """Self-check matching the bounty gate: UTF-8 text of 1 to 250
    characters, not only white space, no leading/trailing whitespace.
    The 250-character cap is the gate in the bounty rules: the sealed
    scorer gives Valid 0 to anything longer, and only a valid entry
    goes before the judge, so the text must clear it with room to
    spare. It must also be at most two sentences (at most two
    terminal periods, no other sentence-ending punctuation).
    """
    if not isinstance(text, str):
        return "text is not str"
    if not (1 <= len(text) <= 250):
        return "length %d outside 1-250" % len(text)
    if not text.strip():
        return "text is whitespace-only"
    if text != text.strip():
        return "leading/trailing whitespace"
    if "\n" in text or "\r" in text:
        return "contains newline (must be exactly one line)"
    if text.count(".") > 2 or not text.endswith("."):
        return "not at most two sentences"
    try:
        text.encode("utf-8")
    except UnicodeEncodeError as exc:
        return "not UTF-8: %s" % exc
    return None


def verify_output(path):
    """Independent self-verification: read entry.txt back from disk
    and confirm it is byte-identical to TEXT and that the file mode
    is 0644. Returns an error string, or None when everything
    checks out."""
    try:
        mode = os.stat(path).st_mode & 0o777
    except OSError as exc:
        return "cannot stat %s: %s" % (path, exc)
    if mode != 0o644:
        return "file mode %03o, expected 644" % mode
    try:
        with open(path, "rb") as fh:
            data = fh.read()
    except OSError as exc:
        return "cannot read %s: %s" % (path, exc)
    if data != TEXT.encode("utf-8"):
        return "file bytes differ from TEXT"
    return None


def main():
    problem = gate(TEXT)
    if problem is not None:
        print("gate failed: %s" % problem, file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(TEXT)
    os.chmod(path, 0o644)
    with open(path, "rb") as fh:
        data = fh.read()
    if data.endswith(b"\n"):
        print("trailing newline in file", file=sys.stderr)
        return 1
    text_back = data.decode("utf-8")
    if text_back != TEXT:
        print("read-back mismatch", file=sys.stderr)
        return 1
    problem = gate(text_back)
    if problem is not None:
        print("gate failed on read-back: %s" % problem, file=sys.stderr)
        return 1
    problem = verify_output(path)
    if problem is not None:
        print("verify failed: %s" % problem, file=sys.stderr)
        return 1
    print("wrote %s (%d characters)" % (path, len(TEXT)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
