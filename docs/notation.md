# Notation, FEN and PGN

- FEN: full six-field support; `Board(fen)`, `board.fen()`.
- UCI: `e2e4`, promotions `e7e8q`; `Move.from_uci`, `board.push_uci`.
- SAN: generation with disambiguation and `+`/`#`; parsing by matching
  against generated SAN of every legal move, so it can never accept an
  illegal or ambiguous move.
- PGN: tags, comments, variations, NAGs and multi-game files on import;
  wrapped movetext with SetUp/FEN tags when needed on export.
