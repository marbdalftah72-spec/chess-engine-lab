# Search and evaluation

Negamax with alpha-beta pruning and iterative deepening. Leaf nodes run a
quiescence search over captures (and promotions) to avoid horizon effects.
A transposition table keyed by Zobrist hash stores depth, score, bound flag
and best move; MVV-LVA orders captures first, killer/history heuristics break
ties. Mate scores are distance-adjusted so faster mates are preferred.

Evaluation (centipawns, side-to-move perspective): material, piece-square
tables (separate king endgame table), mobility, doubled/isolated/passed
pawns, bishop pair, tempo. `evaluate_breakdown` exposes every term.
