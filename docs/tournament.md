# Tournaments, ratings and puzzles

`play_game(white, black)` plays book moves for 12 plies, then search at each
player's depth; unfinished games are adjudicated by material evaluation.
`round_robin(players)` alternates colours, tracks W/D/L and points, and feeds
every result into an Elo `RatingPool` (K=32 by default). Puzzles are FEN +
solution lines; checking accepts the stored line or any alternative move that
delivers checkmate on the final ply.
