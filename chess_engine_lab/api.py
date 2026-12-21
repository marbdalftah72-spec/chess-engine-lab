"""API-like facade: one object exposing every subsystem with plain dicts."""
from .board import Board, START_FEN
from .config import EngineConfig, get_preset
from .search import Searcher
from .moves import legal_moves, perft
from .notation import to_san, parse_san
from .evaluation import evaluate_breakdown
from .validation import validation_report
from .opening_book import DEFAULT_BOOK
from .analysis import analyse_game, analyse_position
from .puzzles import list_puzzles, get_puzzle, check_solution, find_mate
from .tournament import Player, play_game, round_robin
from .reporting import position_report, position_markdown
from .pgn import parse_pgn, export_pgn, Game
from .endgame import endgame_report

class ChessLabAPI:
    def __init__(self,config=None,preset=None):
        self.config=get_preset(preset) if preset else (config or EngineConfig())
    # positions
    def legal_moves(self,fen=START_FEN):
        b=Board(fen)
        return [{"uci":m.uci(),"san":to_san(b,m)} for m in legal_moves(b)]
    def apply_move(self,fen,move):
        b=Board(fen)
        try: m=b.push_uci(move)
        except ValueError: m=parse_san(b,move); b.push(m)
        return {"fen":b.fen(),"uci":m.uci(),"result":b.result(),"in_check":b.in_check()}
    def apply_line(self,fen,moves):
        cur=fen; history=[]
        for mv in moves:
            r=self.apply_move(cur,mv); cur=r["fen"]; history.append(r["uci"])
        return {"fen":cur,"history_uci":history,"opening":DEFAULT_BOOK.identify(history)}
    def evaluate(self,fen=START_FEN): return evaluate_breakdown(Board(fen))
    def validate(self,fen): return validation_report(fen)
    def perft(self,fen=START_FEN,depth=2): return {"fen":fen,"depth":depth,"nodes":perft(Board(fen),depth)}
    def best_move(self,fen=START_FEN,depth=None,use_book=True,history_uci=None):
        b=Board(fen)
        if use_book and history_uci is not None:
            book=DEFAULT_BOOK.choose(history_uci)
            if book:
                from .moves import find_move
                m=find_move(b,book)
                if m: return {"best_move":book,"san":to_san(b,m),"source":"opening_book","score_cp":None}
        result=Searcher(self.config).search(b,depth=depth or self.config.depth)
        d=result.to_dict(); d["source"]="search"
        d["san"]=to_san(b,result.best_move) if result.best_move else None
        return d
    def analyse_position(self,fen=START_FEN,depth=3,multipv=3):
        return analyse_position(Board(fen),depth,multipv)
    def analyse_game(self,moves_uci,depth=2,start_fen=None):
        return analyse_game(moves_uci,depth,start_fen)
    def report(self,fen=START_FEN,history_uci=None):
        return position_report(Board(fen),history_uci)
    def report_markdown(self,fen=START_FEN,history_uci=None):
        return position_markdown(Board(fen),history_uci)
    def endgame(self,fen): return endgame_report(Board(fen))
    def find_mate(self,fen,max_moves=3): return find_mate(Board(fen),max_moves)
    # openings / puzzles
    def openings(self,query=None):
        return DEFAULT_BOOK.search(query) if query else DEFAULT_BOOK.list_openings()
    def identify_opening(self,history_uci): return DEFAULT_BOOK.identify(history_uci)
    def puzzles(self,theme=None): return [p.to_dict() for p in list_puzzles(theme)]
    def puzzle(self,pid): return get_puzzle(pid).to_dict()
    def check_puzzle(self,pid,moves_uci): return check_solution(get_puzzle(pid),moves_uci)
    # pgn / games
    def parse_pgn(self,text): return parse_pgn(text).to_dict()
    def export_pgn(self,moves_uci,white="White",black="Black",result="*",start_fen=START_FEN):
        board=Board(start_fen); sans=[]
        for u in moves_uci:
            from .moves import find_move
            m=find_move(board,u); sans.append(to_san(board,m)); board.push(m)
        return export_pgn(Game(tags={"White":white,"Black":black},moves_uci=list(moves_uci),
                               moves_san=sans,result=result,start_fen=start_fen))
    def self_play(self,white_depth=2,black_depth=2,max_plies=80,seed=0):
        return play_game(Player("WhiteEngine",white_depth),Player("BlackEngine",black_depth),
                         max_plies=max_plies,seed=seed)
    def tournament(self,players,games_per_pair=1,max_plies=60,seed=0):
        """players: list of dicts {name, depth, randomness?}"""
        objs=[Player(p["name"],p.get("depth",2),p.get("randomness",0)) for p in players]
        return round_robin(objs,games_per_pair=games_per_pair,max_plies=max_plies,seed=seed)
