# API reference

`ChessLabAPI(preset="club")` — presets: beginner, club, expert, analysis.

| Method | Returns |
|---|---|
| `legal_moves(fen)` | list of `{uci, san}` |
| `apply_move(fen, move)` / `apply_line(fen, moves)` | new FEN, result, opening |
| `evaluate(fen)` | evaluation breakdown dict |
| `validate(fen)` | `{valid, errors, warnings}` |
| `perft(fen, depth)` | node count |
| `best_move(fen, depth, history_uci)` | move, SAN, score, PV, source |
| `analyse_position(fen, depth, multipv)` | ranked lines |
| `analyse_game(moves_uci, depth)` | per-move rows + summary |
| `report(fen)` / `report_markdown(fen)` | position report |
| `find_mate(fen, max_moves)` | mate distance + move |
| `openings(query)` / `identify_opening(history)` | book data |
| `puzzles(theme)` / `check_puzzle(id, moves)` | puzzle data / verdict |
| `parse_pgn(text)` / `export_pgn(moves)` | game dict / PGN text |
| `self_play(...)` / `tournament(players)` | game / standings dicts |
