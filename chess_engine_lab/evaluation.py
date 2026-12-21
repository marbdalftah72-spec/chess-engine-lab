"""Static evaluation: material, piece-square tables, mobility, structure."""
from .pieces import Colour, PIECE_VALUES, colour_of
from .utils import file_of, rank_of, sq, mirror_square
from .moves import pseudo_legal_moves

# PSTs from White's perspective, a1..h8 order via rank lists (rank8 first as commonly printed)
def _table(rows):
    # rows printed rank8..rank1; convert to index by square (a1=0)
    t=[0]*64
    for i,row in enumerate(rows):
        rank=7-i
        for file,v in enumerate(row): t[sq(file,rank)]=v
    return t
PST={
"P":_table([[0]*8,[50,50,50,50,50,50,50,50],[10,10,20,30,30,20,10,10],
 [5,5,10,25,25,10,5,5],[0,0,0,20,20,0,0,0],[5,-5,-10,0,0,-10,-5,5],
 [5,10,10,-20,-20,10,10,5],[0]*8]),
"N":_table([[-50,-40,-30,-30,-30,-30,-40,-50],[-40,-20,0,0,0,0,-20,-40],
 [-30,0,10,15,15,10,0,-30],[-30,5,15,20,20,15,5,-30],
 [-30,0,15,20,20,15,0,-30],[-30,5,10,15,15,10,5,-30],
 [-40,-20,0,5,5,0,-20,-40],[-50,-40,-30,-30,-30,-30,-40,-50]]),
"B":_table([[-20,-10,-10,-10,-10,-10,-10,-20],[-10,0,0,0,0,0,0,-10],
 [-10,0,5,10,10,5,0,-10],[-10,5,5,10,10,5,5,-10],
 [-10,0,10,10,10,10,0,-10],[-10,10,10,10,10,10,10,-10],
 [-10,5,0,0,0,0,5,-10],[-20,-10,-10,-10,-10,-10,-10,-20]]),
"R":_table([[0,0,0,0,0,0,0,0],[5,10,10,10,10,10,10,5],[-5,0,0,0,0,0,0,-5],
 [-5,0,0,0,0,0,0,-5],[-5,0,0,0,0,0,0,-5],[-5,0,0,0,0,0,0,-5],
 [-5,0,0,0,0,0,0,-5],[0,0,0,5,5,0,0,0]]),
"Q":_table([[-20,-10,-10,-5,-5,-10,-10,-20],[-10,0,0,0,0,0,0,-10],
 [-10,0,5,5,5,5,0,-10],[-5,0,5,5,5,5,0,-5],[0,0,5,5,5,5,0,-5],
 [-10,5,5,5,5,5,0,-10],[-10,0,5,0,0,0,0,-10],[-20,-10,-10,-5,-5,-10,-10,-20]]),
"K":_table([[-30,-40,-40,-50,-50,-40,-40,-30],[-30,-40,-40,-50,-50,-40,-40,-30],
 [-30,-40,-40,-50,-50,-40,-40,-30],[-30,-40,-40,-50,-50,-40,-40,-30],
 [-20,-30,-30,-40,-40,-30,-30,-20],[-10,-20,-20,-20,-20,-20,-20,-10],
 [20,20,0,0,0,0,20,20],[20,30,10,0,0,10,30,20]]),
}
KING_ENDGAME=_table([[-50,-40,-30,-20,-20,-30,-40,-50],[-30,-20,-10,0,0,-10,-20,-30],
 [-30,-10,20,30,30,20,-10,-30],[-30,-10,30,40,40,30,-10,-30],
 [-30,-10,30,40,40,30,-10,-30],[-30,-10,20,30,30,20,-10,-30],
 [-30,-30,0,0,0,0,-30,-30],[-50,-30,-30,-30,-30,-30,-30,-50]])

def pst_value(piece,square,phase=24):
    t=piece.upper()
    s=square if piece.isupper() else mirror_square(square)
    if t=="K" and phase<=6: return KING_ENDGAME[s]
    return PST[t][s]

def pawn_structure(board,colour):
    """Return (doubled, isolated, passed) counts for colour."""
    pawn="P" if colour is Colour.WHITE else "p"
    files={}
    for s,p in enumerate(board.squares):
        if p==pawn: files.setdefault(file_of(s),[]).append(rank_of(s))
    doubled=sum(len(v)-1 for v in files.values() if len(v)>1)
    isolated=sum(len(v) for f,v in files.items() if (f-1) not in files and (f+1) not in files)
    enemy="p" if colour is Colour.WHITE else "P"
    enemy_pawns=[(file_of(s),rank_of(s)) for s,p in enumerate(board.squares) if p==enemy]
    passed=0
    for f,ranks in files.items():
        for r in ranks:
            blockers=[er for ef,er in enemy_pawns if abs(ef-f)<=1 and ((er>r) if colour is Colour.WHITE else (er<r))]
            if not blockers: passed+=1
    return doubled,isolated,passed

def bishop_pair(board,colour):
    b="B" if colour is Colour.WHITE else "b"; return board.count(b)>=2

def mobility(board,colour):
    """Pseudo-legal move count (castling excluded), counted without Move objects."""
    from .board import KNIGHT_DELTAS, KING_DELTAS, BISHOP_DIRS, ROOK_DIRS
    from .utils import on_board as _on
    n=0; squares=board.squares
    for s,p in enumerate(squares):
        if p=="." or colour_of(p) is not colour: continue
        f,r=file_of(s),rank_of(s); t=p.upper()
        if t=="P":
            d=1 if colour is Colour.WHITE else -1
            start=1 if colour is Colour.WHITE else 6
            promo=7 if colour is Colour.WHITE else 0
            for df in (-1,1):
                if _on(f+df,r+d):
                    target=squares[sq(f+df,r+d)]
                    if (target!="." and colour_of(target) is colour.opposite) or sq(f+df,r+d)==board.en_passant:
                        n+=4 if r+d==promo else 1
            if _on(f,r+d) and squares[sq(f,r+d)]==".":
                n+=4 if r+d==promo else 1
                if r==start and squares[sq(f,r+2*d)]==".": n+=1
        elif t in ("N","K"):
            for df,dr in (KNIGHT_DELTAS if t=="N" else KING_DELTAS):
                if _on(f+df,r+dr):
                    target=squares[sq(f+df,r+dr)]
                    if target=="." or colour_of(target) is colour.opposite: n+=1
        else:
            dirs=[]
            if t in ("B","Q"): dirs+=BISHOP_DIRS
            if t in ("R","Q"): dirs+=ROOK_DIRS
            for df,dr in dirs:
                nf,nr=f+df,r+dr
                while _on(nf,nr):
                    target=squares[sq(nf,nr)]
                    if target==".": n+=1
                    else:
                        if colour_of(target) is colour.opposite: n+=1
                        break
                    nf+=df; nr+=dr
    return n

def evaluate_breakdown(board):
    phase=board.phase()
    parts={"material":0,"pst":0,"mobility":0,"pawn_structure":0,"bishop_pair":0,"tempo":0}
    for s,p in board.pieces():
        sign=1 if p.isupper() else -1
        if p.upper()!="K": parts["material"]+=sign*PIECE_VALUES[p.upper()]
        parts["pst"]+=sign*pst_value(p,s,phase)
    parts["mobility"]=2*(mobility(board,Colour.WHITE)-mobility(board,Colour.BLACK))
    for colour,sign in ((Colour.WHITE,1),(Colour.BLACK,-1)):
        d,i,passed=pawn_structure(board,colour)
        parts["pawn_structure"]+=sign*(-12*d-10*i+25*passed)
        if bishop_pair(board,colour): parts["bishop_pair"]+=sign*30
    parts["tempo"]=10 if board.turn is Colour.WHITE else -10
    parts["total_white"]=sum(v for k,v in parts.items())
    parts["total_side_to_move"]=parts["total_white"] if board.turn is Colour.WHITE else -parts["total_white"]
    parts["phase"]=phase
    return parts

def evaluate(board):
    """Centipawns from side-to-move perspective."""
    if board.is_insufficient_material(): return 0
    return evaluate_breakdown(board)["total_side_to_move"]

def evaluate_white(board): return evaluate_breakdown(board)["total_white"]

def win_probability(cp):
    """Logistic model, cp from White perspective -> White win expectancy 0..1."""
    import math
    return 1.0/(1.0+math.exp(-cp/400.0))
