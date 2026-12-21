"""PGN import/export (tags, movetext, comments, variations stripped)."""
import re
from dataclasses import dataclass, field
from .board import Board, START_FEN
from .notation import to_san, parse_san

@dataclass
class Game:
    tags: dict=field(default_factory=dict)
    moves_uci: list=field(default_factory=list)
    moves_san: list=field(default_factory=list)
    result: str="*"
    start_fen: str=START_FEN
    comments: list=field(default_factory=list)
    def final_board(self):
        b=Board(self.start_fen)
        for u in self.moves_uci: b.push_uci(u)
        return b
    def to_dict(self):
        return {"tags":self.tags,"moves_uci":self.moves_uci,"moves_san":self.moves_san,
                "result":self.result,"start_fen":self.start_fen,"comments":self.comments}
    @classmethod
    def from_dict(cls,d): return cls(**{k:v for k,v in d.items() if k in cls.__dataclass_fields__})
    def to_pgn(self): return export_pgn(self)

def export_pgn(game):
    tags=dict(game.tags)
    tags.setdefault("Event","Casual Game"); tags.setdefault("Site","Chess Engine Lab")
    tags.setdefault("White","White"); tags.setdefault("Black","Black")
    tags["Result"]=game.result
    if game.start_fen!=START_FEN:
        tags["SetUp"]="1"; tags["FEN"]=game.start_fen
    order=["Event","Site","Date","Round","White","Black","Result","ECO","Opening","SetUp","FEN"]
    lines=[f'[{k} "{tags[k]}"]' for k in order if k in tags]
    lines+=[f'[{k} "{v}"]' for k,v in tags.items() if k not in order]
    board=Board(game.start_fen); parts=[]
    for u in game.moves_uci:
        if board.turn.value=="w": parts.append(f"{board.fullmove}.")
        elif not parts: parts.append(f"{board.fullmove}...")
        m=board.push_uci(u) if False else None
        # need SAN before push: redo properly
        parts.pop() if False else None
        # (push_uci above not executed due to conditional expression guard)
        from .moves import find_move
        mv=find_move(board,u); parts.append(to_san(board,mv)); board.push(mv)
    parts.append(game.result)
    # wrap movetext at ~80 chars
    wrapped=[]; cur=""
    for p in parts:
        if len(cur)+len(p)+1>80: wrapped.append(cur); cur=p
        else: cur=(cur+" "+p).strip()
    if cur: wrapped.append(cur)
    return "\n".join(lines)+"\n\n"+"\n".join(wrapped)+"\n"

def parse_pgn(text):
    tags={}
    for m in re.finditer(r'\[(\w+)\s+"([^"]*)"\]',text): tags[m.group(1)]=m.group(2)
    movetext=re.sub(r'\[\w+\s+"[^"]*"\]','',text)
    comments=re.findall(r'\{([^}]*)\}',movetext)
    movetext=re.sub(r'\{[^}]*\}',' ',movetext)
    movetext=re.sub(r';[^\n]*',' ',movetext)
    # strip variations (nested simple loop)
    while '(' in movetext:
        new=re.sub(r'\([^()]*\)',' ',movetext)
        if new==movetext: break
        movetext=new
    movetext=re.sub(r'\$\d+',' ',movetext)
    tokens=movetext.split()
    start_fen=tags.get("FEN",START_FEN)
    board=Board(start_fen); game=Game(tags=tags,start_fen=start_fen,comments=comments)
    for tok in tokens:
        if tok in ("1-0","0-1","1/2-1/2","*"):
            game.result=tok; continue
        tok=re.sub(r'^\d+\.(\.\.)?','',tok)
        if not tok: continue
        # token may be like "1.e4" already handled; also "e4" plain
        move=parse_san(board,tok)
        game.moves_san.append(to_san(board,move)); game.moves_uci.append(move.uci())
        board.push(move)
    if "Result" in tags: game.result=tags["Result"]
    return game

def parse_pgn_file(path):
    with open(path,encoding="utf-8") as f: return parse_pgn(f.read())
def split_pgn_collection(text):
    """Split multi-game PGN on [Event boundaries."""
    parts=re.split(r'(?=\[Event\s)',text.strip())
    return [parse_pgn(p) for p in parts if p.strip()]
