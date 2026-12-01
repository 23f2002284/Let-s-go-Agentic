# Challenge 5.5: Pairwise Judge & Position-Bias Detector

> Saved for later — complete after finishing the core modules!

## Why This Matters

Absolute 1–5 scoring can drift across prompt versions, while **pairwise judging** ("Which answer is better: A or B?") often suffers from **position bias** (always favoring whichever answer appears first!).

## Your Mission

1. Add a `compare_answers(question, context, answer_a, answer_b)` function using a `PairwiseVerdict(reasoning: str, winner: Literal["A", "B", "TIE"])` schema.
2. Run each pair **twice** with swapped positions: `(A, B)` and `(B, A)`.
3. Flag any pair where the winner flips solely because of order (position bias), and return `"TIE"` whenever the swapped runs disagree!
