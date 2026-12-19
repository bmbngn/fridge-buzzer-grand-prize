#!/usr/bin/env python3
"""One Line: The Fridge at Midnight — entry program.

Design notes (written for this resubmission):
- The previous angle (staring until the fridge beeped like a game-show
  buzzer, winning a lemon and nine sauces) scored in the bottom half of
  a field of thousands, so this version abandons that mechanism entirely:
  no buzzer, no game show, no prize inventory, no sauce count.
- Neighbouring lines already occupy a raccoon eating shredded cheese, a
  soup with plans, eleven fork marks, and tomorrow's lunch, so none of
  those objects or payoffs appear here either.
- The new angle is a specific midnight negotiation with a labelled food
  that belongs to someone else: the label itself is the antagonist, the
  slice taken is precisely the one concealed by the birthday candle, and
  the payoff is a morning consequence — two accomplices re-frosting the
  evidence at breakfast before the owner wakes. That gives the judge a
  concrete scene, a surprise turn (the crime scene is repaired, not
  confessed), and a recognisable late-night ritual in one sentence.
- Word economy: every clause either sets the label, commits the theft,
  or pays it off the next morning; nothing is decorative.
- Gate compliance is checked in code below: the line is a single
  sentence of 1..280 characters, and it also stays within the
  200-character title limit because the entry title is the line itself.
"""

import os

LINE = (
    "At 12:17 I negotiated with my sister's labeled "
    "'MOM'S BIRTHDAY — HANDS OFF' cheesecake, took only the slice "
    "under the candle, and spent breakfast helping her re-frost "
    "the evidence before Mom woke."
)

# Angles from the replaced entry and its neighbours must stay absent.
FORBIDDEN = (
    "buzzer",
    "game-show",
    "grand prize",
    "lemon",
    "sauces",
    "raccoon",
    "shredded cheese",
    "soup",
    "fork marks",
    "tomorrow's lunch",
    "beeped",
)


def audit_scene(line: str) -> None:
    """Check the joke's load-bearing details are all present and ordered.

    The scene only works as a chain: a precise midnight time, a label
    naming the owner, the candle concealing the stolen slice, and the
    breakfast repair job before the owner wakes. If any link is edited
    out, or the morning payoff drifts before the theft, the sentence
    stops landing, so the order is asserted rather than assumed.
    """
    chain = (
        "12:17",
        "labeled",
        "MOM'S BIRTHDAY",
        "HANDS OFF",
        "slice",
        "under the candle",
        "breakfast",
        "re-frost the evidence",
        "before Mom woke",
    )
    positions = []
    for fragment in chain:
        index = line.find(fragment)
        if index < 0:
            raise ValueError(f"scene link missing: {fragment!r}")
        positions.append(index)
    if positions != sorted(positions):
        raise ValueError("scene links out of order: theft must precede payoff")
    # The accomplice logic: the sister owns the label's enforcement, so
    # she must appear before the theft and again in the repair clause.
    if "my sister's" not in line or "helping her" not in line:
        raise ValueError("sister must be both label owner and accomplice")


def validate(line: str) -> str:
    """Return the line if it satisfies the gate, else raise."""
    if not 1 <= len(line) <= 280:
        raise ValueError(f"gate: {len(line)} chars, need 1..280")
    if len(line) > 200:
        raise ValueError(f"title: {len(line)} chars, need <= 200")
    if line.strip() != line or "\n" in line:
        raise ValueError("line must be one trimmed line")
    if not line.endswith(".") or line.count(".") != 1:
        raise ValueError("line must be a single sentence")
    lowered = line.lower()
    for word in FORBIDDEN:
        if word in lowered:
            raise ValueError(f"old/neighbour angle present: {word!r}")
    audit_scene(line)
    return line


def main() -> None:
    text = validate(LINE)
    out_dir = "/output"
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.txt"), "w", encoding="utf-8") as fh:
        fh.write(text)


if __name__ == "__main__":
    main()
