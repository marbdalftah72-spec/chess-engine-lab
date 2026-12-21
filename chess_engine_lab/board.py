"""Board representation, FEN, move application, attack detection, game state."""
from .pieces import Colour, colour_of, PIECE_SYMBOLS
from .utils import sq, file_of, rank_of, on_board, square_name, parse_square
from .move import Move

START_FEN = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
KNIGHT_DELTAS=[(1,2),(2,1),(-1,2),(-2,1),(1,-2),(2,-1),(-1,-2),(-2,-1)]
KING_DELTAS=[(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)]
BISHOP_DIRS=[(1,1),(1,-1),(-1,1),(-1,-1)]
ROOK_DIRS=[(1,0),(-1,0),(0,1),(0,-1)]

class Board:
    def __init__(self, fen=START_FEN):
        self.squares=["."]*64; self.turn=Colour.WHITE; self.castling=set()
        self.en_passant=None; self.halfmove=0; self.fullmove=1; self.history=[]
        if fen: self.set_fen(fen)
    # --- FEN ---
    def set_fen(self, fen):
        parts=fen.strip().split()
        if len(parts)<2: raise ValueError("FEN needs at least placement and side")
        rows=parts[0].split("/")
        if len(rows)!=8: raise ValueError("FEN placement must have 8 ranks")
        squares=["."]*64
        for i,row in enumerate(rows):
            rank=7-i; file=0
            for ch in row:
                if ch.isdigit(): file+=int(ch)
                elif ch in "PNBRQKpnbrqk":
                    if file>7: raise ValueError("rank overflow in FEN")
                    squares[sq(file,rank)]=ch; file+=1
                else: raise ValueError(f"invalid FEN character {ch!r}")
            if file!=8: raise ValueError(f"FEN rank {8-i} does not sum to 8")
        if parts[1] not in ("w","b"): raise ValueError("side to move must be w or b")
        self.squares=squares
        self.turn=Colour.WHITE if parts[1]=="w" else Colour.BLACK
        cast=parts[2] if len(parts)>2 else "-"
        self.castling=set() if cast=="-" else set(cast)
        if not self.castling <= set("KQkq"): raise ValueError("invalid castling field")
        ep=parts[3] if len(parts)>3 else "-"
        self.en_passant=None if ep=="-" else parse_square(ep)
        self.halfmove=int(parts[4]) if len(parts)>4 else 0
        self.fullmove=int(parts[5]) if len(parts)>5 else 1
        self.history=[]
        return self
    @classmethod
    def from_fen(cls,fen): return cls(fen)
    @classmethod
    def startpos(cls): return cls(START_FEN)
    def fen(self):
        rows=[]
        for rank in range(7,-1,-1):
            row=""; empty=0
            for file in range(8):
                p=self.squares[sq(file,rank)]
                if p==".": empty+=1
                else:
                    if empty: row+=str(empty); empty=0
                    row+=p
            if empty: row+=str(empty)
            rows.append(row)
        cast="".join(c for c in "KQkq" if c in self.castling) or "-"
        ep=square_name(self.en_passant) if self.en_passant is not None else "-"
        return f"{'/'.join(rows)} {self.turn.value} {cast} {ep} {self.halfmove} {self.fullmove}"
    def copy(self):
        b=Board.__new__(Board); b.squares=list(self.squares); b.turn=self.turn
        b.castling=set(self.castling); b.en_passant=self.en_passant
        b.halfmove=self.halfmove; b.fullmove=self.fullmove; b.history=list(self.history)
        return b
    def piece_at(self,s):
        if isinstance(s,str): s=parse_square(s)
        return self.squares[s]
    def king_square(self,colour):
        target="K" if colour is Colour.WHITE else "k"
        return self.squares.index(target) if target in self.squares else None
    def pieces(self,colour=None):
        return [(s,p) for s,p in enumerate(self.squares) if p!="." and (colour is None or colour_of(p) is colour)]
    def count(self,piece): return self.squares.count(piece)
    def material(self,colour):
        from .pieces import PIECE_VALUES
        return sum(PIECE_VALUES[p.upper()] for _,p in self.pieces(colour) if p.upper()!="K")
    # --- attacks ---
    def is_square_attacked(self,s,by):
        f,r=file_of(s),rank_of(s)
        # pawns: a white pawn attacks from rank-1, black from rank+1
        pr = r-1 if by is Colour.WHITE else r+1
        pawn="P" if by is Colour.WHITE else "p"
        for df in (-1,1):
            if on_board(f+df,pr) and self.squares[sq(f+df,pr)]==pawn: return True
        knight="N" if by is Colour.WHITE else "n"
        for df,dr in KNIGHT_DELTAS:
            if on_board(f+df,r+dr) and self.squares[sq(f+df,r+dr)]==knight: return True
        king="K" if by is Colour.WHITE else "k"
        for df,dr in KING_DELTAS:
            if on_board(f+df,r+dr) and self.squares[sq(f+df,r+dr)]==king: return True
        for dirs,types in ((BISHOP_DIRS,"BQ"),(ROOK_DIRS,"RQ")):
            for df,dr in dirs:
                nf,nr=f+df,r+dr
                while on_board(nf,nr):
                    p=self.squares[sq(nf,nr)]
                    if p!=".":
                        if colour_of(p) is by and p.upper() in types: return True
                        break
                    nf+=df; nr+=dr
        return False
    def in_check(self,colour=None):
        colour=colour or self.turn
        ks=self.king_square(colour)
        return ks is not None and self.is_square_attacked(ks,colour.opposite)
    def attackers(self,s,by):
        result=[]
        for src,p in self.pieces(by):
            # cheap: temporarily test via pseudo attacks
            if self._piece_attacks(src,p,s): result.append(src)
        return result
    def _piece_attacks(self,src,p,dst):
        f,r,tf,tr=file_of(src),rank_of(src),file_of(dst),rank_of(dst)
        df,dr=tf-f,tr-r; t=p.upper()
        if t=="P":
            direction=1 if p.isupper() else -1
            return dr==direction and abs(df)==1
        if t=="N": return (abs(df),abs(dr)) in ((1,2),(2,1))
        if t=="K": return max(abs(df),abs(dr))==1
        if t in ("B","R","Q"):
            diag=abs(df)==abs(dr) and df!=0; straight=(df==0)!=(dr==0)
            if t=="B" and not diag: return False
            if t=="R" and not straight: return False
            if t=="Q" and not (diag or straight): return False
            stepf=(df>0)-(df<0); stepr=(dr>0)-(dr<0); nf,nr=f+stepf,r+stepr
            while (nf,nr)!=(tf,tr):
                if self.squares[sq(nf,nr)]!=".": return False
                nf+=stepf; nr+=stepr
            return True
        return False
    # --- make / unmake via copy semantics in search; push mutates ---
    def push(self,move):
        piece=self.squares[move.from_sq]
        if piece==".": raise ValueError(f"no piece on {square_name(move.from_sq)}")
        captured=self.squares[move.to_sq]
        undo=(move,piece,captured,set(self.castling),self.en_passant,self.halfmove,self.fullmove)
        # en passant capture
        if move.is_en_passant:
            cap_sq=sq(file_of(move.to_sq),rank_of(move.from_sq))
            undo=(move,piece,self.squares[cap_sq],set(self.castling),self.en_passant,self.halfmove,self.fullmove)
            self.squares[cap_sq]="."
            captured="p" if piece.isupper() else "P"
        self.squares[move.from_sq]="."
        placed=piece
        if move.promotion:
            placed=move.promotion if piece.isupper() else move.promotion.lower()
        self.squares[move.to_sq]=placed
        if move.is_castle_kingside:
            rank=rank_of(move.from_sq); self.squares[sq(5,rank)]=self.squares[sq(7,rank)]; self.squares[sq(7,rank)]="."
        if move.is_castle_queenside:
            rank=rank_of(move.from_sq); self.squares[sq(3,rank)]=self.squares[sq(0,rank)]; self.squares[sq(0,rank)]="."
        # castling rights updates
        if piece=="K": self.castling-={"K","Q"}
        if piece=="k": self.castling-={"k","q"}
        for home,right in ((sq(7,0),"K"),(sq(0,0),"Q"),(sq(7,7),"k"),(sq(0,7),"q")):
            if move.from_sq==home or move.to_sq==home: self.castling.discard(right)
        self.en_passant=None
        if piece.upper()=="P" and abs(rank_of(move.to_sq)-rank_of(move.from_sq))==2:
            self.en_passant=sq(file_of(move.from_sq),(rank_of(move.from_sq)+rank_of(move.to_sq))//2)
        self.halfmove=0 if piece.upper()=="P" or captured!="." else self.halfmove+1
        if self.turn is Colour.BLACK: self.fullmove+=1
        self.turn=self.turn.opposite
        self.history.append(undo)
        return undo
    def pop(self):
        if not self.history: raise IndexError("no move to undo")
        move,piece,captured,castling,ep,half,full=self.history.pop()
        self.turn=self.turn.opposite
        self.castling=castling; self.en_passant=ep; self.halfmove=half; self.fullmove=full
        self.squares[move.from_sq]=piece; self.squares[move.to_sq]="."
        if move.is_en_passant:
            cap_sq=sq(file_of(move.to_sq),rank_of(move.from_sq)); self.squares[cap_sq]=captured
        elif captured!=".": self.squares[move.to_sq]=captured
        if move.is_castle_kingside:
            rank=rank_of(move.from_sq); self.squares[sq(7,rank)]=self.squares[sq(5,rank)]; self.squares[sq(5,rank)]="."
        if move.is_castle_queenside:
            rank=rank_of(move.from_sq); self.squares[sq(0,rank)]=self.squares[sq(3,rank)]; self.squares[sq(3,rank)]="."
        return move
    def push_uci(self,uci):
        from .moves import legal_moves
        m=Move.from_uci(uci)
        for lm in legal_moves(self):
            if lm.from_sq==m.from_sq and lm.to_sq==m.to_sq and lm.promotion==m.promotion:
                self.push(lm); return lm
        raise ValueError(f"illegal move {uci} in {self.fen()}")
    # --- status ---
    def is_checkmate(self):
        from .moves import legal_moves
        return self.in_check() and not legal_moves(self)
    def is_stalemate(self):
        from .moves import legal_moves
        return not self.in_check() and not legal_moves(self)
    def is_insufficient_material(self):
        rest=[p.upper() for _,p in self.pieces() if p.upper()!="K"]
        if not rest: return True
        if len(rest)==1 and rest[0] in "BN": return True
        if set(rest)=={"B"}:
            colours={ (file_of(s)+rank_of(s))%2 for s,p in self.pieces() if p.upper()=="B"}
            return len(colours)==1
        return False
    def is_fifty_move_draw(self): return self.halfmove>=100
    def is_draw(self): return self.is_stalemate() or self.is_insufficient_material() or self.is_fifty_move_draw()
    def result(self):
        if self.is_checkmate(): return "0-1" if self.turn is Colour.WHITE else "1-0"
        if self.is_draw(): return "1/2-1/2"
        return "*"
    def phase(self):
        """0=endgame .. 24=opening (non-pawn material)."""
        weights={"N":1,"B":1,"R":2,"Q":4}
        return sum(weights.get(p.upper(),0) for _,p in self.pieces())
    def __str__(self):
        lines=[]
        for rank in range(7,-1,-1):
            row=" ".join(self.squares[sq(f,rank)] for f in range(8))
            lines.append(f"{rank+1} {row}")
        lines.append("  a b c d e f g h")
        lines.append(f"{self.turn.name_full} to move")
        return "\n".join(lines)
    def unicode(self):
        lines=[]
        for rank in range(7,-1,-1):
            cells=[PIECE_SYMBOLS.get(self.squares[sq(f,rank)],"·") for f in range(8)]
            lines.append(f"{rank+1} "+" ".join(cells))
        lines.append("  a b c d e f g h"); return "\n".join(lines)
    def __eq__(self,other): return isinstance(other,Board) and self.fen()==other.fen()
    def __hash__(self):
        from .zobrist import hash_board; return hash_board(self)
