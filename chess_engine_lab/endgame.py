"""Endgame heuristics: KPK, basic mates, fortress/draw detection."""
from .pieces import Colour
from .utils import file_of, rank_of, chebyshev, square_name
def material_signature(board):
    from collections import Counter
    c=Counter(p for _,p in board.pieces() if p.upper()!="K")
    return dict(sorted(c.items()))
def is_kpk(board):
    sig=material_signature(board)
    return sum(sig.values())==1 and ("P" in sig or "p" in sig)
def is_basic_mate_material(board):
    sig=material_signature(board)
    return sig in ({"Q":1},{"q":1},{"R":1},{"r":1},{"R":2},{"r":2},{"Q":1,"R":1})
def king_distance(board):
    wk=board.king_square(Colour.WHITE); bk=board.king_square(Colour.BLACK)
    return chebyshev(wk,bk) if wk is not None and bk is not None else None
def mop_up_score(board,winning):
    """Encourage driving losing king to edge/corner and approaching with own king."""
    wk=board.king_square(Colour.WHITE); bk=board.king_square(Colour.BLACK)
    if wk is None or bk is None: return 0
    loser=bk if winning is Colour.WHITE else wk
    winner=wk if winning is Colour.WHITE else bk
    edge=min(file_of(loser),7-file_of(loser),rank_of(loser),7-rank_of(loser))
    centre_distance=abs(3.5-file_of(loser))+abs(3.5-rank_of(loser))
    return int(centre_distance*10 + (7-chebyshev(winner,loser))*5 - edge*5)
def pawn_race(board):
    """Distance for each side's most advanced pawn to promote (ignoring captures)."""
    white=[7-rank_of(s) for s,p in board.pieces(Colour.WHITE) if p=="P"]
    black=[rank_of(s) for s,p in board.pieces(Colour.BLACK) if p=="p"]
    return {"white_best":min(white) if white else None,"black_best":min(black) if black else None}
def classify_endgame(board):
    sig=material_signature(board)
    if board.is_insufficient_material(): return "insufficient material (draw)"
    if is_kpk(board): return "king and pawn vs king"
    if is_basic_mate_material(board): return "basic checkmate material"
    queens=sig.get("Q",0)+sig.get("q",0); rooks=sig.get("R",0)+sig.get("r",0)
    pawns=sig.get("P",0)+sig.get("p",0)
    if queens and not rooks: return "queen endgame"
    if rooks and not queens: return "rook endgame"
    if pawns and sum(sig.values())==pawns: return "pawn endgame"
    if board.phase()<=8: return "minor-piece / mixed endgame"
    return "not an endgame"
def endgame_report(board):
    return {"classification":classify_endgame(board),"signature":material_signature(board),
            "king_distance":king_distance(board),"pawn_race":pawn_race(board),
            "insufficient_material":board.is_insufficient_material(),
            "white_king":square_name(board.king_square(Colour.WHITE)),
            "black_king":square_name(board.king_square(Colour.BLACK))}
