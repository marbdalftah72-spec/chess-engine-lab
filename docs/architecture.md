# Architecture

Layers, bottom-up; each layer only depends on layers below it.

1. **Core** (`pieces`, `utils`, `move`, `board`, `moves`, `zobrist`) —
   board state, FEN, legal move generation, perft. No I/O.
2. **Knowledge** (`evaluation`, `opening_book`, `endgame`, `validation`) —
   static judgement of a position.
3. **Search** (`search`, `time_manager`, `config`) — negamax alpha-beta,
   quiescence, transposition table keyed by Zobrist hash.
4. **Services** (`notation`, `pgn`, `analysis`, `puzzles`, `tournament`,
   `rating`, `persistence`, `reporting`) — built on core + search.
5. **Interfaces** (`api`, `cli`, `uci`) — plain-dict facade, argparse CLI,
   UCI text protocol. Interfaces never reimplement chess rules.

Invariants: one legal-move generator is the single source of truth; make/unmake
(`push`/`pop`) restores castling rights, en passant square and clocks exactly;
all API results are JSON-serialisable.
