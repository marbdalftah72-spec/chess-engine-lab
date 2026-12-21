"""Runnable demo: book, search, analysis, puzzle, report."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from chess_engine_lab import ChessLabAPI

api = ChessLabAPI(preset="club")
line = api.apply_line("rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
                      ["e2e4", "c7c5", "g1f3", "d7d6"])
print("Opening:", line["opening"])
print("Best move:", api.best_move(line["fen"], depth=2))
print("Puzzle:", api.check_puzzle("mate-back-rank", ["e1e8"]))
print(api.report_markdown(line["fen"]))
