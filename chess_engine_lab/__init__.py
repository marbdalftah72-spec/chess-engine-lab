"""Chess Engine Lab — a complete stdlib-only chess engine and analysis platform."""
__version__="1.0.0"
from .board import Board, START_FEN
from .move import Move
from .pieces import Colour
from .api import ChessLabAPI
from .config import EngineConfig, get_preset
from .search import Searcher, find_best_move
from .moves import legal_moves, perft
from .evaluation import evaluate
__all__=["Board","START_FEN","Move","Colour","ChessLabAPI","EngineConfig","get_preset",
         "Searcher","find_best_move","legal_moves","perft","evaluate","__version__"]
