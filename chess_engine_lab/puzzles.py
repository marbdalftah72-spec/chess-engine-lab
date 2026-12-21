"""Puzzle catalogue, mate-finding and solution checking."""
from dataclasses import dataclass, field
from .board import Board
from .search import mate_search, Searcher
from .config import EngineConfig
from .notation import to_san

@dataclass
class Puzzle:
    id: str; fen: str; solution_uci: list; theme: str; rating: int=1200; title: str=""
    def to_dict(self): return {"id":self.id,"fen":self.fen,"solution_uci":self.solution_uci,
                               "theme":self.theme,"rating":self.rating,"title":self.title}
    @classmethod
    def from_dict(cls,d): return cls(**d)

CATALOGUE=[
 Puzzle("mate-back-rank","6k1/5ppp/8/8/8/8/5PPP/4R1K1 w - - 0 1",["e1e8"],"back-rank mate",900,"Back rank"),
 Puzzle("mate-queen-corner","7k/5Q2/6K1/8/8/8/8/8 w - - 0 1",["f7g7"],"queen mate",800,"Corner mate"),
 Puzzle("mate-scholar","r1bqkb1r/pppp1ppp/2n2n2/4p2Q/2B1P3/8/PPPP1PPP/RNB1K1NR w KQkq - 4 4",["h5f7"],"mate in 1",1000,"Scholar's mate"),
 Puzzle("mate-smothered","5r1k/6pp/8/6N1/8/1Q6/8/6K1 w - - 0 1",["b3g8","f8g8","g5f7"],"smothered mate",1300,"Smothered mate"),
 Puzzle("knight-fork","r3k3/8/8/1N6/8/8/8/4K3 w - - 0 1",["b5c7"],"fork",1100,"Knight fork"),
 Puzzle("mate-rook-ladder","7k/8/6K1/8/8/8/8/R7 w - - 0 1",["a1a8"],"rook mate",850,"Rook ladder"),
]
def list_puzzles(theme=None):
    return [p for p in CATALOGUE if theme is None or theme.lower() in p.theme.lower()]
def get_puzzle(pid):
    for p in CATALOGUE:
        if p.id==pid: return p
    raise KeyError(pid)
def check_solution(puzzle,moves_uci):
    board=Board(puzzle.fen); played=[]
    for u in moves_uci:
        try: m=board.push_uci(u)
        except ValueError: return {"correct":False,"reason":f"illegal move {u}","played":played}
        played.append(u)
    expected=puzzle.solution_uci
    correct=played[:len(expected)]==expected
    # also accept any move that delivers checkmate when theme is mate
    if not correct and board.is_checkmate() and len(played)==len(expected):
        correct=True
    return {"correct":correct,"expected":expected,"played":played,
            "checkmate":board.is_checkmate(),"final_fen":board.fen()}
def find_mate(board,max_moves=3):
    mate,result=mate_search(board,max_moves)
    if not result: return {"mate_in":None,"best_move":None}
    return {"mate_in":mate,"best_move":result.best_uci,
            "best_san":to_san(board,result.best_move),"pv":[m.uci() for m in result.pv]}
def hint(puzzle):
    board=Board(puzzle.fen)
    return {"first_move":puzzle.solution_uci[0] if puzzle.solution_uci else None,
            "theme":puzzle.theme,"side_to_move":board.turn.name_full}
def validate_puzzle(puzzle):
    board=Board(puzzle.fen); errors=[]
    for u in puzzle.solution_uci:
        try: board.push_uci(u)
        except ValueError as e: errors.append(str(e)); break
    return {"valid":not errors,"errors":errors,"final_fen":board.fen(),
            "ends_in_mate":board.is_checkmate()}
