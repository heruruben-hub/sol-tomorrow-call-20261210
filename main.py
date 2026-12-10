#!/usr/bin/env python3
"""Write one exact SOL/USD call for tomorrow to /output/entry.txt."""

import os
import re

MAX_CHARS = 160

# Candidate calls, strongest mechanism first. Each names an exact level,
# the day (tomorrow), who acts, why, and how it reaches the price.
CANDIDATES = [
    "SOL closes tomorrow at $138.40 as market makers short upside calls "
    "buy spot to delta-hedge, turning thin offers into a squeeze higher.",
    "SOL closes tomorrow at $138.40 as crowded perp shorts cover into thin "
    "spot offers, forcing market makers to lift asks and chase spot higher.",
]


def is_complete_call(text: str) -> bool:
    """A complete call needs an exact price, the day, and one sentence."""
    has_exact_price = re.search(r"\$\d+\.\d{2}\b", text) is not None
    names_day = "tomorrow" in text.lower()
    one_sentence = text.strip().endswith(".") and text.count(".") >= 1
    # Decimal point in the price is not a sentence break; count only
    # sentence-ending periods followed by space or end of text.
    endings = len(re.findall(r"\.(?:\s|$)", text.strip()))
    return has_exact_price and names_day and one_sentence and endings == 1


HEDGES = ("maybe", "might", "could go either", "on the other hand", "possibly")


def has_conviction(text: str) -> bool:
    """Reject two-way hedging; the call must commit to one direction."""
    lowered = text.lower()
    return not any(hedge in lowered for hedge in HEDGES)


def pick_entry(candidates: list[str]) -> str:
    for text in candidates:
        cleaned = " ".join(text.split())
        if (
            1 <= len(cleaned) <= MAX_CHARS
            and cleaned.strip()
            and is_complete_call(cleaned)
            and has_conviction(cleaned)
        ):
            return cleaned
    raise ValueError("no candidate fits the gate")


def main() -> None:
    entry = pick_entry(CANDIDATES)
    try:
        os.makedirs("/output", exist_ok=True)
        with open("/output/entry.txt", "w", encoding="utf-8") as fh:
            fh.write(entry)
    except OSError:
        print(entry)


if __name__ == "__main__":
    main()
