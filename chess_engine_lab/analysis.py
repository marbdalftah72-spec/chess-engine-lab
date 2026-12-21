"""Game analysis: per-move evaluation, classification, accuracy."""
from .board import Board
from .search import Searcher
from .config import EngineConfig
from .notation import to_san
from .evaluation import win_probability
from .pieces import Colour

def classify_loss(cp_loss):
    if cp_loss<=10: return "best"
    if cp_loss<=30: return "excellent"
    if cp_loss<=70: return "good"
    if cp_loss<=150: return "inaccuracy"
    if cp_loss<=300: return "mistake"
    return "blunder"

def analyse_game(moves_uci, depth=2, start_fen=None):
    from .board import START_FEN
    board=Board(start_fen or START_FEN)
    searcher=Searcher(EngineConfig(depth=depth,time_limit_ms=5000))
    rows=[]
    for i,uci in enumerate(moves_uci):
        colour=board.turn
        result=searcher.search(board,depth=depth)
        best_score=result.score; best_uci=result.best_uci
        from .moves import find_move
        move=find_move(board,uci)
        if move is None: raise ValueError(f"illegal move {uci} at ply {i}")
        san=to_san(board,move)
        # score of played move: search child
        board.push(move)
        if board.is_checkmate():
            played_score=100000
        elif board.is_draw():
            played_score=0
        else:
            child=searcher.search(board,depth=max(1,depth-1)) if depth>1 else None
            from .evaluation import evaluate
            played_score=-(child.score if child else evaluate(board))
        cp_loss=max(0,best_score-played_score)
        if abs(best_score)>90000 or abs(played_score)>90000:
            cp_loss=0 if (best_score>90000 and played_score>90000) else min(cp_loss,1000)
        rows.append({"ply":i+1,"move_number":(i//2)+1,"colour":colour.name_full,
                     "uci":uci,"san":san,"best_uci":best_uci,"best_score_cp":best_score,
                     "played_score_cp":played_score,"cp_loss":cp_loss,
                     "classification":classify_loss(cp_loss),
                     "is_best":uci==best_uci,"fen_after":board.fen()})
    summary={}
    for colour in ("White","Black"):
        mine=[r for r in rows if r["colour"]==colour]
        if mine:
            acpl=sum(r["cp_loss"] for r in mine)/len(mine)
            summary[colour]={"moves":len(mine),"acpl":round(acpl,1),
                "accuracy":round(max(0,100-acpl/3),1),
                "blunders":sum(1 for r in mine if r["classification"]=="blunder"),
                "mistakes":sum(1 for r in mine if r["classification"]=="mistake"),
                "inaccuracies":sum(1 for r in mine if r["classification"]=="inaccuracy"),
                "best_moves":sum(1 for r in mine if r["is_best"])}
    return {"moves":rows,"summary":summary,"result":board.result(),"final_fen":board.fen()}

def analyse_position(board,depth=3,multipv=3):
    searcher=Searcher(EngineConfig(depth=depth))
    scored=searcher.analyse_moves(board,depth=depth)
    lines=[]
    for m,score in scored[:multipv]:
        lines.append({"uci":m.uci(),"san":to_san(board,m),"score_cp":score,
                      "win_probability":round(win_probability(score if board.turn is Colour.WHITE else -score),4)})
    return {"fen":board.fen(),"depth":depth,"lines":lines,
            "legal_moves":len(scored),"in_check":board.in_check()}
