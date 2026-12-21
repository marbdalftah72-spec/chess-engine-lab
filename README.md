# Chess Engine Lab

A runnable chess engine and analysis platform written in pure
Python (standard library only, Python 3.9+). It combines a correct legal-move core (verified with perft), alpha-beta search
with quiescence and a transposition table, an opening book, PGN import/export,
a UCI protocol handler, game analysis with blunder classification, puzzles,
engine-vs-engine tournaments with Elo ratings, position validation, endgame
classification, JSON persistence, and Markdown/HTML reporting — behind both a
command-line interface and an API-like facade that returns plain dictionaries.

## Features

- **Board core** — FEN parse/generate, make/unmake, castling, en passant,
  promotion, check/checkmate/stalemate, insufficient material, fifty-move
  rule, attack maps, Unicode board rendering, Zobrist hashing.
- **Move generation** — fully legal moves, captures-only generation,
  MVV-LVA ordering, `perft` and `divide` (start position: 20 / 400 / 8,902;
  Kiwipete: 48 / 2,039).
- **Search** — negamax alpha-beta, iterative deepening, quiescence search,
  transposition table, killer/history heuristics, mate scoring, node/time
  limits, principal variation extraction, MultiPV-style move scoring.
- **Evaluation** — material, piece-square tables (with a separate king
  endgame table), mobility, doubled/isolated/passed pawns, bishop pair,
  tempo, game phase, and a logistic win-probability model. Every term is
  exposed in an evaluation breakdown.
- **Opening book** — 15 named openings (Italian, Ruy Lopez, Sicilian, French,
  Caro-Kann, QGD, King's Indian, London, English, Scandinavian, Pirc, Dutch,
  Petrov, Scotch, Vienna) with ECO codes, book-move lookup and opening
  identification from a move history.
- **Notation** — SAN generation with disambiguation and check/mate suffixes,
  SAN parsing, UCI conversion, numbered move lists.
- **PGN** — tag parsing, comments, variations and NAGs stripped on import,
  multi-game collections, standards-shaped export with line wrapping.
- **Analysis** — per-move best-vs-played comparison, centipawn loss,
  best/excellent/good/inaccuracy/mistake/blunder classification, ACPL and
  accuracy per side.
- **Puzzles** — built-in catalogue (back-rank, smothered mate, knight fork,
  Scholar's mate, …), solution checking that also accepts alternative mates,
  hints, puzzle validation, and a forced-mate finder.
- **Tournaments & ratings** — self-play games with book play and material
  adjudication, round-robin events, Elo updates, performance rating, and a
  persistent rating pool.
- **Endgames** — material signatures, KPK / basic-mate / queen / rook / pawn
  endgame classification, pawn-race distances, mop-up scoring.
- **Validation** — structured position checks (kings, adjacency, back-rank
  pawns, opponent-in-check, castling consistency, en passant sanity, …)
  with error/warning severities.
- **Persistence** — JSON save/load for games and collections, a file-backed
  named-position store with tags and search, position fingerprints.
- **Reporting** — position, analysis and tournament reports in Markdown,
  JSON-ready dictionaries, and a standalone HTML position page.
- **UCI** — `uci`, `isready`, `position`, `go depth/movetime/wtime…`,
  `setoption`, `ucinewgame`, `d`, `eval`, `quit`, so GUI front-ends can drive
  the engine.
- **Configuration** — validated engine config with JSON round-trip and
  beginner/club/expert/analysis presets.

## Quick start

No dependencies. From the project root:

```bash
python3 -m chess_engine_lab perft --depth 3
python3 -m chess_engine_lab bestmove --depth 3
python3 -m chess_engine_lab eval
python3 -m chess_engine_lab board
python3 -m chess_engine_lab report
python3 -m chess_engine_lab mate --fen "6k1/5ppp/8/8/8/8/5PPP/4R1K1 w - - 0 1"
python3 -m chess_engine_lab book --history e2e4,e7e5,g1f3
python3 -m chess_engine_lab openings --query sicilian
python3 -m chess_engine_lab puzzles
python3 -m chess_engine_lab puzzle mate-back-rank --solution e1e8
python3 -m chess_engine_lab selfplay --depth 2 --max-plies 60
python3 -m chess_engine_lab tournament --depth 1
python3 -m chess_engine_lab pgn --moves e2e4,e7e5,g1f3,b8c6,f1b5
printf "uci\nisready\nposition startpos moves e2e4 e7e5\ngo depth 2\nquit\n" | python3 -m chess_engine_lab uci
```

## Python API

```python
from chess_engine_lab import ChessLabAPI, Board

api = ChessLabAPI(preset="club")
print(api.best_move(depth=3))
# {'best_move': ..., 'san': ..., 'score_cp': ..., 'pv': [...], 'source': 'search'}

print(api.legal_moves()[:3])
print(api.evaluate()["total_white"])
print(api.analyse_position(depth=2, multipv=3)["lines"])
print(api.identify_opening(["e2e4", "c7c5", "g1f3"]))
print(api.check_puzzle("mate-back-rank", ["e1e8"]))
print(api.export_pgn(["e2e4", "e7e5", "g1f3", "b8c6"]))
game = api.self_play(white_depth=2, black_depth=1, max_plies=60)
print(game["result"], game["moves_san"][:6])

board = Board()
board.push_uci("e2e4"); board.push_uci("e7e5")
print(board.fen())
print(board.unicode())
```

## Project layout

```
chess_engine_lab/
  board.py          board, FEN, make/unmake, attacks, game state
  moves.py          legal move generation, perft/divide, ordering
  move.py           Move value object (UCI)
  pieces.py         colours, piece values, symbols
  utils.py          squares, coordinates, score formatting
  notation.py       SAN/UCI conversion
  evaluation.py     material, PSTs, mobility, pawn structure
  search.py         alpha-beta, quiescence, TT, iterative deepening
  zobrist.py        deterministic position hashing
  opening_book.py   named openings, book lookup/identification
  endgame.py        endgame classification and heuristics
  pgn.py            PGN import/export, Game record
  analysis.py       game/position analysis, classification, accuracy
  puzzles.py        puzzle catalogue, checking, mate finder
  tournament.py     self-play and round-robin tournaments
  rating.py         Elo, performance rating, rating pool
  validation.py     structured position/FEN validation
  persistence.py    JSON games/collections, position store
  reporting.py      Markdown/HTML/JSON reports
  uci.py            UCI protocol handler
  config.py         validated config + presets
  time_manager.py   search time allocation
  api.py            ChessLabAPI facade (plain-dict results)
  cli.py            argparse CLI (14 subcommands)
docs/               architecture, usage, API, search, notation, tournament
examples/           runnable example scripts
tests/              unittest suite (50+ tests)
```

## Tests

```bash
python3 -m unittest discover -s tests -v
```

The suite covers perft node counts, castling/en-passant/promotion legality,
SAN disambiguation, evaluation symmetry, mate finding, opening identification,
PGN round-trips, analysis classification, puzzle checking, Elo maths,
tournament standings, persistence round-trips, reporting output, the UCI
handler, the API facade and the CLI.

## Design notes

- Correctness first: move generation is verified against known perft values,
  and every subsystem (book, puzzles, analysis, tournament) plays through the
  same legal-move core, so there is exactly one source of chess truth.
- Search is deliberately readable rather than maximally fast: negamax with
  alpha-beta pruning, quiescence over captures, a hash-keyed transposition
  table, and MVV-LVA ordering. Depth 3 from the start position runs in a few
  seconds in CPython.
- All public API results are JSON-serialisable dictionaries, which makes the
  facade trivial to wrap in a web service later without changing the engine.

## License

MIT — see [LICENSE](LICENSE).


---

## 🖼️ Project Snapshot

![Chess Engine Lab cover](https://capsule-render.vercel.app/api?type=waving&color=0:0f2027,50:203a43,100:2c5364&height=160&section=header&text=Chess%20Engine%20Lab&fontSize=38&fontColor=ffffff&animation=fadeIn)

![Chess Engine Lab repository card](https://github-readme-stats.vercel.app/api/pin/?username=marbdalftah72-spec&repo=chess-engine-lab&theme=tokyonight&hide_border=true)

[🌐 Portfolio](https://marbdalftah72-spec.github.io/portfolio/) · [💼 LinkedIn](https://www.linkedin.com/in/ammar-abdelfttah-4279b0325/) · [🐙 GitHub Profile](https://github.com/marbdalftah72-spec)
