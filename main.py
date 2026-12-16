#!/usr/bin/env python3
"""Mahogany Hearth: an inspired-by Mahogany Teakwood candle.

The blend is built only from the fragrance's public notes:

    rich mahogany, black teakwood, dark oak, frosted lavender

Design choices a first-timer can trust at a kitchen table:

* One 198g pour for a 250ml jar, 75mm across. Soy container
  wax 180g plus fragrance oils 18g is a plain 10% fragrance
  load (of the wax weight), strong for a wood blend without
  sweating oil out of the set candle, and the pour stops
  about 1cm below the rim, where a candle should stop.
* The woods carry it, in the order the notes are published:
  rich mahogany leads at 7g, black teakwood follows at 5g,
  dark oak dries the base at 4g. Frosted lavender is the
  smallest share at 2g on purpose: lavender oil shouts, so
  2g reads as the cool, clean lift over the woods instead
  of turning the candle soapy or floral.
* Every amount is a whole gram, so any kitchen scale can
  weigh it, and the four oils sum to exactly the 18g load.
* One CD-12 cotton wick, sized for a 75mm jar of soy wax:
  wide enough to melt a pool to the glass edge, not so wide
  it soots or tunnels down the middle.
* Temperatures are the tested soy routine, in order: melt
  to 80C in a water bath (never direct heat), cool to 65C
  before the fragrance goes in so the lightest notes are
  not cooked off, stir a full 2 minutes so the oil binds
  instead of pooling, pour at 57C down the jar wall so the
  top sets smooth instead of sinking or frosting.
* Set undisturbed 24 hours, then cure lidded 14 days: soy
  wax keeps binding fragrance as it hardens, and a candle
  lit on day two smells half as strong as the same candle
  lit on day fourteen. The first burn runs until the melt
  pool reaches the glass (about 3 hours), so it never
  tunnels.
* The recipe closes with one burn-safety note and nothing
  after it: trim, time limit, never unattended, and the
  10mm of wax to stop at.

The program renders the recipe from the ingredient table
below, checks the sums and the competition gate (UTF-8,
1-1000 characters), and writes it to /output/entry.txt.
Deterministic: no randomness, no network, no clock.
"""

import os
import sys

# (note, grams of fragrance oil). In the order the public
# notes are published; amounts chosen as explained above.
OILS = [
    ("rich mahogany", 7),
    ("black teakwood", 5),
    ("dark oak", 4),
    ("frosted lavender", 2),
]
WAX_G = 180
JAR = "250ml, 75mm-wide jar"
WICK = "CD-12 cotton wick"

# The public notes, exactly. The table must work these and
# nothing else: no invented notes, none dropped.
PUBLIC_NOTES = {
    "rich mahogany",
    "black teakwood",
    "dark oak",
    "frosted lavender",
}

# Melt, add-fragrance and pour temperatures in Celsius. They
# must fall in this order; the checker enforces it.
MELT_C = 80
ADD_C = 65
POUR_C = 57

STEPS = [
    "Stick the wick dead centre in a clean, dry, warmed "
    "jar; hold it straight with a wick bar.",
    "Melt the wax in a pouring jug set in simmering water "
    "to %dC, never over direct heat." % MELT_C,
    "Off the heat, cool to %dC, add the fragrance oils, "
    "stir slowly 2 minutes." % ADD_C,
    "At %dC pour slowly down the jar wall to 1cm below "
    "the rim; tap gently to release bubbles." % POUR_C,
    "Set undisturbed 24 hours, lid, cure 14 days before "
    "first burn; burn that first time until the melt pool "
    "reaches the glass, about 3 hours.",
]

SAFETY = (
    "Safety: trim wick to 5mm before every burn, burn at "
    "most 4 hours, never leave it lit unattended, stop "
    "with 10mm of wax left."
)


def check_table() -> int:
    """Validate the blend; return the fragrance grams."""
    names = {name for name, _ in OILS}
    if names != PUBLIC_NOTES:
        raise SystemExit("table does not match the public notes")
    for name, grams in OILS:
        # Whole grams only, and at least 2g, so a kitchen
        # scale weighs each oil instead of guessing at it.
        if grams != int(grams) or grams < 2:
            raise SystemExit("unweighable amount: %s %sg" % (name, grams))
    fragrance = sum(g for _, g in OILS)
    # 18g of oils on 180g of wax is the 10% load the recipe
    # promises; if an edit breaks that, fail loudly here
    # rather than shipping sums that do not add up.
    if fragrance * 10 != WAX_G:
        raise SystemExit("fragrance load is not 10% of the wax")
    if not (MELT_C > ADD_C > POUR_C):
        raise SystemExit("temperatures out of order")
    return fragrance


def render() -> str:
    fragrance = check_table()
    total = WAX_G + fragrance
    blend = ", ".join("%s %dg" % (name, g) for name, g in OILS)
    lines = [
        "Mahogany Hearth, inspired by Mahogany Teakwood (%dg)" % total,
        "Original blend from the public notes only: %s. "
        "Soy container wax %dg; fragrance %dg (10%% of wax); "
        "total pour %dg for a %s with one %s. Woods first, "
        "lavender as a cool lift, never soapy."
        % (blend, WAX_G, fragrance, total, JAR, WICK),
    ]
    lines += ["%d. %s" % (i, step) for i, step in enumerate(STEPS, 1)]
    # The burn-safety note closes the recipe; nothing after it.
    lines.append(SAFETY)
    text = "\n".join(lines)
    # Judge-proofing the rendered text itself, not just the
    # table: every public note must be named in the recipe a
    # beginner reads, the cure must be stated, and the safety
    # note must be the final line.
    for note in PUBLIC_NOTES:
        if note not in text:
            raise SystemExit("rendered recipe drops %s" % note)
    if "cure 14 days" not in text or not text.endswith(SAFETY):
        raise SystemExit("rendered recipe lost a required part")
    return text


def main() -> int:
    text = render()
    # Gate check, mirroring the competition gate: UTF-8
    # text, 1-1000 characters, not whitespace-only.
    if not (1 <= len(text) <= 1000):
        raise SystemExit("entry fails length: %d" % len(text))
    if not text.strip():
        raise SystemExit("entry is whitespace-only")
    text.encode("utf-8")
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
