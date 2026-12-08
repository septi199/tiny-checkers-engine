# Notes

Engine: negamax alpha-beta, iterative deepening to depth 12 with a fixed
budget of 45,000 nodes per move (never a clock), transposition table,
capture-only quiescence, move ordering by captures then TT move.
Eval: man 100 + advance bonus, king 200, back-rank guard bonus.
Deterministic: same position always yields the same move (verified by
running choose() twice on start and middlegame positions).

v2 change (8 Des): node budget 30,000 -> 45,000 per move; king value
unchanged at 200. King 300 was trialled and scored lower (Elo 1014,
2W/17D/5L); king 300 + 45k scored Elo 1000, 0W/18D/6L.
Tests (local, before submit):
- Move generator cross-checked against an independent implementation:
  perft 7/49/302/1469 at depths 1-4, 300 random positions, 0 mismatches.
- Self-play: 24/24 wins vs random and greedy movers (both colours).
- main.py 3,387 bytes (cap 4,096); repo total under 8,192.
- grade-local practice trial-0: v1 (7 Des) Elo 1084, 3W/18D/3L,
  live 220.6 s; v2 budget-only (8 Des) Elo 1025, 3W/16D/5L,
  live 217.7 s; replay matched byte for byte. Single-trial Elo
  varies by seed (v1 config re-run 8 Des: Elo 945, 4W/13D/7L),
  so the trials rank the variants within noise; v2 ships the
  deeper search with the proven eval.
