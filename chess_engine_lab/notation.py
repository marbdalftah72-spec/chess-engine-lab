"""SAN / UCI / descriptive notation conversion."""
import re
from .utils import square_name, file_of, rank_of, FILES
from .moves import legal_moves

def to_san(board, move):
    legal=legal_moves(board)
    match=[m for m in legal if (m.from_sq,m.to_sq,m.promotion)==(move.from_sq,move.to_sq,move.promotion)]
    if not match: raise ValueError(f"illegal move {move.uci()}")
    move=match[0]
    if move.is_castle_kingside: san="O-O"
    elif move.is_castle_queenside: san="O-O-O"
    else:
        piece=board.squares[move.from_sq]; t=piece.upper()
        is_capture=board.squares[move.to_sq]!="." or move.is_en_passant
        if t=="P":
            san=(FILES[file_of(move.from_sq)]+"x" if is_capture else "")+square_name(move.to_sq)
            if move.promotion: san+="="+move.promotion
        else:
            # disambiguation
            others=[m for m in legal if m.to_sq==move.to_sq and m.from_sq!=move.from_sq
                    and board.squares[m.from_sq].upper()==t]
            dis=""
            if others:
                if all(file_of(m.from_sq)!=file_of(move.from_sq) for m in others):
                    dis=FILES[file_of(move.from_sq)]
                elif all(rank_of(m.from_sq)!=rank_of(move.from_sq) for m in others):
                    dis=str(rank_of(move.from_sq)+1)
                else: dis=square_name(move.from_sq)
            san=t+dis+("x" if is_capture else "")+square_name(move.to_sq)
    board.push(move)
    if board.is_checkmate(): san+="#"
    elif board.in_check(): san+="+"
    board.pop()
    return san

def parse_san(board, san):
    text=san.strip().rstrip("+#!?").replace("0-0-0","O-O-O").replace("0-0","O-O")
    for m in legal_moves(board):
        candidate=to_san(board,m).rstrip("+#")
        if candidate==text: return m
    raise ValueError(f"cannot parse SAN {san!r} in {board.fen()}")

def san_line(board, moves):
    b=board.copy(); out=[]
    for m in moves:
        if isinstance(m,str):
            from .moves import find_move
            m=find_move(b,m) or parse_san(b,m)
        out.append(to_san(b,m)); b.push(m)
    return out

def numbered_san(board, moves):
    b=board.copy(); parts=[]
    for m in moves:
        if isinstance(m,str):
            from .moves import find_move
            mm=find_move(b,m)
            m=mm if mm else parse_san(b,m)
        if b.turn.value=="w": parts.append(f"{b.fullmove}.")
        elif not parts: parts.append(f"{b.fullmove}...")
        parts.append(to_san(b,m)); b.push(m)
    return " ".join(parts)

def uci_to_san(board,uci):
    from .moves import find_move
    m=find_move(board,uci)
    if not m: raise ValueError(f"illegal UCI {uci}")
    return to_san(board,m)
def san_to_uci(board,san): return parse_san(board,san).uci()
