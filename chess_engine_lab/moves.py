"""Legal move generation and perft."""
from .pieces import Colour, colour_of
from .utils import sq, file_of, rank_of, on_board
from .move import Move
from .board import KNIGHT_DELTAS, KING_DELTAS, BISHOP_DIRS, ROOK_DIRS

def pseudo_legal_moves(board, captures_only=False):
    moves=[]; turn=board.turn
    for s,p in board.pieces(turn):
        f,r=file_of(s),rank_of(s); t=p.upper()
        if t=="P":
            direction=1 if turn is Colour.WHITE else -1
            start_rank=1 if turn is Colour.WHITE else 6
            promo_rank=7 if turn is Colour.WHITE else 0
            # captures
            for df in (-1,1):
                nf,nr=f+df,r+direction
                if not on_board(nf,nr): continue
                dest=sq(nf,nr); target=board.squares[dest]
                if target!="." and colour_of(target) is turn.opposite:
                    if nr==promo_rank:
                        for promo in "QRBN": moves.append(Move(s,dest,promo))
                    else: moves.append(Move(s,dest))
                elif board.en_passant is not None and dest==board.en_passant:
                    moves.append(Move(s,dest,is_en_passant=True))
            if captures_only:
                # still include promotions (tactical)
                nr=r+direction
                if on_board(f,nr) and nr==promo_rank and board.squares[sq(f,nr)]==".":
                    for promo in "QRBN": moves.append(Move(s,sq(f,nr),promo))
                continue
            nr=r+direction
            if on_board(f,nr) and board.squares[sq(f,nr)]==".":
                if nr==promo_rank:
                    for promo in "QRBN": moves.append(Move(s,sq(f,nr),promo))
                else:
                    moves.append(Move(s,sq(f,nr)))
                    nr2=r+2*direction
                    if r==start_rank and board.squares[sq(f,nr2)]==".":
                        moves.append(Move(s,sq(f,nr2)))
        elif t in ("N","K"):
            deltas=KNIGHT_DELTAS if t=="N" else KING_DELTAS
            for df,dr in deltas:
                nf,nr=f+df,r+dr
                if not on_board(nf,nr): continue
                dest=sq(nf,nr); target=board.squares[dest]
                if target==".":
                    if not captures_only: moves.append(Move(s,dest))
                elif colour_of(target) is turn.opposite: moves.append(Move(s,dest))
            if t=="K" and not captures_only:
                moves.extend(_castling_moves(board,s))
        else:
            dirs=[]
            if t in ("B","Q"): dirs+=BISHOP_DIRS
            if t in ("R","Q"): dirs+=ROOK_DIRS
            for df,dr in dirs:
                nf,nr=f+df,r+dr
                while on_board(nf,nr):
                    dest=sq(nf,nr); target=board.squares[dest]
                    if target==".":
                        if not captures_only: moves.append(Move(s,dest))
                    else:
                        if colour_of(target) is turn.opposite: moves.append(Move(s,dest))
                        break
                    nf+=df; nr+=dr
    return moves

def _castling_moves(board,king_sq):
    moves=[]; turn=board.turn; rank=0 if turn is Colour.WHITE else 7
    if king_sq!=sq(4,rank) or board.in_check(turn): return moves
    enemy=turn.opposite
    specs=[("K" if turn is Colour.WHITE else "k",sq(7,rank),[5,6],[5,6],sq(6,rank),True),
           ("Q" if turn is Colour.WHITE else "q",sq(0,rank),[3,2,1],[3,2],sq(2,rank),False)]
    rook="R" if turn is Colour.WHITE else "r"
    for right,rook_sq,empty_files,safe_files,dest,kingside in specs:
        if right not in board.castling: continue
        if board.squares[rook_sq]!=rook: continue
        if any(board.squares[sq(f,rank)]!="." for f in empty_files): continue
        if any(board.is_square_attacked(sq(f,rank),enemy) for f in safe_files): continue
        moves.append(Move(king_sq,dest,is_castle_kingside=kingside,is_castle_queenside=not kingside))
    return moves

def legal_moves(board):
    result=[]; turn=board.turn
    for m in pseudo_legal_moves(board):
        board.push(m)
        ok=not board.in_check(turn)
        board.pop()
        if ok: result.append(m)
    return result

def legal_captures(board):
    result=[]; turn=board.turn
    for m in pseudo_legal_moves(board,captures_only=True):
        board.push(m); ok=not board.in_check(turn); board.pop()
        if ok: result.append(m)
    return result

def is_legal(board,move):
    return any(m.from_sq==move.from_sq and m.to_sq==move.to_sq and m.promotion==move.promotion
               for m in legal_moves(board))

def find_move(board,uci):
    from .move import Move as M
    want=M.from_uci(uci)
    for m in legal_moves(board):
        if (m.from_sq,m.to_sq,m.promotion)==(want.from_sq,want.to_sq,want.promotion): return m
    return None

def moves_from(board,square):
    from .utils import parse_square
    if isinstance(square,str): square=parse_square(square)
    return [m for m in legal_moves(board) if m.from_sq==square]

def perft(board,depth):
    if depth==0: return 1
    moves=legal_moves(board)
    if depth==1: return len(moves)
    total=0
    for m in moves:
        board.push(m); total+=perft(board,depth-1); board.pop()
    return total

def divide(board,depth):
    out={}
    for m in legal_moves(board):
        board.push(m); out[m.uci()]=perft(board,depth-1); board.pop()
    return out

def move_order_score(board,move):
    """MVV-LVA-ish ordering score."""
    from .pieces import PIECE_VALUES
    score=0; target=board.squares[move.to_sq]
    if move.is_en_passant: score+=100*10
    elif target!=".": score+=10*PIECE_VALUES[target.upper()]-PIECE_VALUES[board.squares[move.from_sq].upper()]//10
    if move.promotion: score+=PIECE_VALUES[move.promotion]
    return score

def ordered_moves(board,moves=None):
    moves=moves if moves is not None else legal_moves(board)
    return sorted(moves,key=lambda m: move_order_score(board,m),reverse=True)
