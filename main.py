#!/usr/bin/env python3
"""One Line: The Fridge at Midnight -- design notes and entry builder.

Competition shape
-----------------
The gate is deliberately tiny: /output/entry.txt, UTF-8, 1-280
characters, not only whitespace. Everything interesting therefore
has to happen inside one sentence. There is no room for a setup
paragraph, a second beat, or an explanatory tail, so the sentence
itself must carry scene, turn, and payoff in that order.

What the judge rewards, in priority order
------------------------------------------
1. A joke that could only happen at a fridge after midnight.
2. A surprise mechanism, not merely a sad observation.
3. Economy: every clause earns its place, nothing repeats.
4. Recognition: the reader has stood in exactly this light.
5. Freshness: avoid, or genuinely reinvent, the stock moves --
   the melancholy bulb, the triumphant snack raid, the diet vow
   made to nobody, and the roommate's labelled leftovers.

Angle selection (why the door alarm, not the leftovers)
-------------------------------------------------------
An earlier version leaned on labelled leftovers and a roommate
intervention. That territory is crowded: many entrants can reach
it in one step, so even a clean version blends into the field.
The door-ajar alarm is a different, recurring, modern pain. You
are not choosing food; you are waiting, half asleep, hoping a
meal assembles itself from condiments. Then the appliance ends
the indecision for you. That gives the sentence an external
agent -- the fridge acts, the narrator loses -- which is a much
stronger comic engine than "I found nothing and felt sad."

Beat map of the chosen line
---------------------------
* "At 12:04" -- a precise clock time instead of vague midnight;
  specificity reads as truth and costs only eight characters.
* "I stared into the open fridge" -- the universal posture,
  stated plainly so the turn has something to interrupt.
* "until it beeped like a game-show buzzer" -- the surprise:
  a domestic alarm reframed as a timed contest ending.
* "ending my round" -- commits to the game-show metaphor
  instead of dropping it after the simile.
* "with the grand prize of one lemon, nine sauces and no
  dinner" -- rule of three, counted inventory, and the flattest
  item last, so the final two words are the punchline. The
  irony is structural: a prize list that proves there is no meal.

Rejected directions, kept here so they are not re-tried blindly
--------------------------------------------------------------
* Sad-light poetry: pretty, but no joke mechanism.
* Snack-raid triumph: upbeat, but the opposite of the brief's
  late-night truth and extremely common.
* Diet vow: a stock move the brief explicitly warns against.
* Talking fridge / judging fridge: personification without a
  concrete inventory tends to float; the buzzer keeps it physical.

Length discipline
-----------------
The winning line is 157 characters. That is long enough for a
full setup-turn-payoff arc and short enough that no word is
padding. Extra characters would not help with this judge, and
a smaller file also wins an exact tie, so brevity is a feature.
The candidate table and validators below encode these decisions
in code, so the shipped line is checked, not merely asserted.
"""

from dataclasses import dataclass
from pathlib import Path

MAX_CHARS = 280
MIN_CHARS = 1

# Stock moves the brief penalises; the winner must contain none of
# these surface markers. Kept as data so the check is auditable.
STOCK_MARKERS = (
    "sad light",
    "diet",
    "leftovers",
    "roommate",
    "snack raid",
)


@dataclass(frozen=True)
class Candidate:
    """One drafted line plus why it was kept or rejected."""

    label: str
    text: str
    verdict: str


# Draft pool, in the order the angles were explored. Only the
# final candidate is shipped; the rest document the search and
# are validated for shape so the comparison stays honest.
CANDIDATES = (
    Candidate(
        label="leftovers-intervention (v1 angle, saturated)",
        text=(
            "At midnight I ate my roommate's labelled leftovers "
            "and called it a rescue mission."
        ),
        verdict="rejected: crowded angle, stock roommate move",
    ),
    Candidate(
        label="sad-light observation (no mechanism)",
        text=(
            "At midnight the fridge light made my empty shelves "
            "look like a stage with no actors."
        ),
        verdict="rejected: pretty image, no joke engine",
    ),
    Candidate(
        label="door-alarm game show (chosen)",
        text=(
            "At 12:04 I stared into the open fridge until it beeped like a "
            "game-show buzzer, ending my round with the grand prize of one "
            "lemon, nine sauces and no dinner."
        ),
        verdict="chosen: external agent, counted inventory, flat payoff last",
    ),
)

ENTRY = CANDIDATES[-1].text


def gate_problems(text: str) -> list[str]:
    """Return every gate violation in *text* (empty means pass).

    Collecting problems instead of asserting on the first one
    makes a failed local run tell the whole story at once.
    """
    problems: list[str] = []
    if not text.strip():
        problems.append("entry must not be only white space")
    if not MIN_CHARS <= len(text) <= MAX_CHARS:
        problems.append(f"length {len(text)} outside {MIN_CHARS}-{MAX_CHARS}")
    if not text.endswith("."):
        problems.append("one sentence, ending in a period")
    if text.count(".") != 1:
        problems.append("exactly one sentence (one period)")
    if "\n" in text or "\r" in text:
        problems.append("one line, no embedded newline")
    if text != text.strip():
        problems.append("no leading or trailing whitespace")
    try:
        text.encode("utf-8")
    except UnicodeEncodeError as exc:  # pragma: no cover - defensive
        problems.append(f"not UTF-8 encodable: {exc}")
    return problems


def craft_problems(text: str) -> list[str]:
    """Check the winner against the brief's freshness rules."""
    lowered = text.lower()
    return [
        f"stock marker present: {marker!r}"
        for marker in STOCK_MARKERS
        if marker in lowered
    ]


def check_entry(text: str) -> None:
    """Fail loudly rather than ship a line the gate would refuse."""
    problems = gate_problems(text) + craft_problems(text)
    if problems:
        raise ValueError("; ".join(problems))


def select_entry() -> str:
    """Validate the whole pool, then return the chosen line.

    Every candidate must at least satisfy the gate; only the
    chosen one must also pass the craft checks. This keeps the
    rejected drafts honest without letting them block shipping.
    """
    for candidate in CANDIDATES:
        problems = gate_problems(candidate.text)
        if problems:
            raise ValueError(f"{candidate.label}: {'; '.join(problems)}")
    chosen = CANDIDATES[-1]
    check_entry(chosen.text)
    return chosen.text


def output_path() -> Path:
    """Write to /output/entry.txt when the grader provides it.

    Locally /output usually does not exist (or is not writable), so
    fall back to ./output/entry.txt next to wherever the program
    is run. The fallback directory is created on demand.
    """
    grader_dir = Path("/output")
    if grader_dir.is_dir():
        return grader_dir / "entry.txt"
    local_dir = Path("output")
    local_dir.mkdir(parents=True, exist_ok=True)
    return local_dir / "entry.txt"


def main() -> None:
    entry = select_entry()
    assert entry == ENTRY
    payload = entry + "\n"
    # The gate counts the stripped text; re-check the exact bytes
    # we are about to write, not just the in-memory string.
    assert MIN_CHARS <= len(payload.strip()) <= MAX_CHARS
    path = output_path()
    path.write_text(payload, encoding="utf-8")
    print(f"wrote {path} ({len(entry)} characters)")


if __name__ == "__main__":
    main()
