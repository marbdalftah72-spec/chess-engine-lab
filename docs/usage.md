# Usage

Run `python3 -m chess_engine_lab --help` for all subcommands:
`perft`, `bestmove`, `eval`, `legal`, `validate`, `report`, `analyse`,
`mate`, `book`, `openings`, `puzzles`, `puzzle`, `selfplay`, `tournament`,
`pgn`, `board`, `uci`. Most accept `--fen`; move lists are comma-separated UCI.

Examples:

```bash
python3 -m chess_engine_lab bestmove --depth 3 --history e2e4,e7e5
python3 -m chess_engine_lab report --format html > position.html
python3 -m chess_engine_lab analyse --depth 2 --multipv 5
```
