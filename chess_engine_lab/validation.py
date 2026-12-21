"""Position / FEN / game validation with structured issues."""
from dataclasses import dataclass
from .board import Board
from .pieces import Colour
from .utils import rank_of, file_of, chebyshev
@dataclass
class Issue:
    severity: str; code: str; message: str
    def to_dict(self): return {"severity":self.severity,"code":self.code,"message":self.message}
def validate_fen(fen):
    issues=[]
    try: board=Board(fen)
    except Exception as e:
        return [Issue("error","fen_parse",str(e))]
    return validate_board(board)
def validate_board(board):
    issues=[]
    for colour,king in ((Colour.WHITE,"K"),(Colour.BLACK,"k")):
        n=board.count(king)
        if n==0: issues.append(Issue("error","missing_king",f"{colour.name_full} has no king"))
        if n>1: issues.append(Issue("error","multiple_kings",f"{colour.name_full} has {n} kings"))
    wk,bk=board.king_square(Colour.WHITE),board.king_square(Colour.BLACK)
    if wk is not None and bk is not None and chebyshev(wk,bk)<=1:
        issues.append(Issue("error","adjacent_kings","Kings are adjacent"))
    for s,p in board.pieces():
        if p.upper()=="P" and rank_of(s) in (0,7):
            issues.append(Issue("error","pawn_on_back_rank",f"Pawn on rank {rank_of(s)+1}"))
    for colour in (Colour.WHITE,Colour.BLACK):
        pawns=board.count("P" if colour is Colour.WHITE else "p")
        if pawns>8: issues.append(Issue("error","too_many_pawns",f"{colour.name_full} has {pawns} pawns"))
        total=len(board.pieces(colour))
        if total>16: issues.append(Issue("error","too_many_pieces",f"{colour.name_full} has {total} pieces"))
    # side not to move must not be in check (previous move would be illegal)
    if board.in_check(board.turn.opposite):
        issues.append(Issue("error","opponent_in_check","Side not to move is in check"))
    if board.en_passant is not None:
        r=rank_of(board.en_passant)
        expected=5 if board.turn is Colour.WHITE else 2
        if r!=expected: issues.append(Issue("warning","en_passant_rank","En passant square on unexpected rank"))
        if board.squares[board.en_passant]!=".": issues.append(Issue("error","en_passant_occupied","En passant square occupied"))
    # castling consistency
    homes={"K":("K",4,0,"R",7,0),"Q":("K",4,0,"R",0,0),"k":("k",4,7,"r",7,7),"q":("k",4,7,"r",0,7)}
    from .utils import sq
    for right,(king,kf,kr,rook,rf,rr) in homes.items():
        if right in board.castling:
            if board.squares[sq(kf,kr)]!=king or board.squares[sq(rf,rr)]!=rook:
                issues.append(Issue("warning","castling_mismatch",f"Castling right {right} but king/rook not home"))
    if board.halfmove<0: issues.append(Issue("error","halfmove","Negative halfmove clock"))
    if board.fullmove<1: issues.append(Issue("error","fullmove","Fullmove number below 1"))
    return issues
def is_valid(board_or_fen):
    issues=validate_fen(board_or_fen) if isinstance(board_or_fen,str) else validate_board(board_or_fen)
    return not any(i.severity=="error" for i in issues)
def validation_report(board_or_fen):
    issues=validate_fen(board_or_fen) if isinstance(board_or_fen,str) else validate_board(board_or_fen)
    return {"valid":not any(i.severity=="error" for i in issues),
            "errors":[i.to_dict() for i in issues if i.severity=="error"],
            "warnings":[i.to_dict() for i in issues if i.severity=="warning"]}
