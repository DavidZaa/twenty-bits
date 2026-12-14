"""Small shared types for the pure core."""

from typing import Literal

# The engine's label for one (question group, candidate): Yes, No, or Kind of.
Label = Literal["Y", "N", "U"]

# Share-grid square for a move (docs/02-scoring.md §6). Matches `Quality` in docs/06-api.md.
Quality = Literal["green", "yellow", "red", "white", "black", "target"]

MoveKind = Literal["question", "guess"]

GameStatus = Literal["playing", "solved", "failed"]
