"""Negamax alpha-beta search with quiescence, TT, iterative deepening."""
import time, random
from dataclasses import dataclass, field
from .moves import legal_moves, legal_captures, ordered_moves
from .evaluation import evaluate
from .zobrist import hash_board
from .config import EngineConfig

MATE=100000
@dataclass
class SearchResult:
    best_move: object=None
    score: int=0
    depth: int=0
    nodes: int=0
    pv: list=field(default_factory=list)
    time_ms: float=0.0
    mate_in: object=None
    @property
    def best_uci(self): return self.best_move.uci() if self.best_move else None
    def to_dict(self):
        return {"best_move":self.best_uci,"score_cp":self.score,"depth":self.depth,
                "nodes":self.nodes,"pv":[m.uci() for m in self.pv],
                "time_ms":round(self.time_ms,2),"mate_in":self.mate_in,
                "nps":int(self.nodes/(self.time_ms/1000)) if self.time_ms>0 else 0}

class TranspositionTable:
    def __init__(self,max_entries=100000): self.table={}; self.max_entries=max_entries; self.hits=0
    def get(self,key,depth,alpha,beta):
        e=self.table.get(key)
        if e and e[0]>=depth:
            self.hits+=1; return e
        return None
    def put(self,key,depth,score,flag,best):
        if len(self.table)>=self.max_entries: self.table.clear()
        self.table[key]=(depth,score,flag,best)
    def clear(self): self.table.clear(); self.hits=0
    def __len__(self): return len(self.table)

class Searcher:
    def __init__(self,config=None):
        self.config=config or EngineConfig(); self.tt=TranspositionTable()
        self.nodes=0; self.deadline=None; self.stopped=False; self.killers={}
        self.history={}
    def _check_time(self):
        if self.nodes%2048==0 and self.deadline and time.monotonic()>self.deadline:
            self.stopped=True
    def quiescence(self,board,alpha,beta,ply=0):
        self.nodes+=1; self._check_time()
        stand=evaluate(board)
        if stand>=beta: return beta
        if stand>alpha: alpha=stand
        if ply>20: return alpha
        for m in ordered_moves(board,legal_captures(board)):
            board.push(m); score=-self.quiescence(board,-beta,-alpha,ply+1); board.pop()
            if self.stopped: return alpha
            if score>=beta: return beta
            if score>alpha: alpha=score
        return alpha
    def negamax(self,board,depth,alpha,beta,ply=0):
        if depth==0:
            return self.quiescence(board,alpha,beta,ply) if self.config.use_quiescence else evaluate(board)
        self.nodes+=1; self._check_time()
        if self.stopped: return alpha
        if board.is_insufficient_material() or board.halfmove>=100: return -self.config.contempt
        key=hash_board(board) if self.config.use_transposition_table else None
        tt_move=None
        if key is not None:
            e=self.tt.get(key,depth,alpha,beta)
            if e:
                _,score,flag,tt_move=e
                if flag=="exact": return score
                if flag=="lower" and score>alpha: alpha=score
                if flag=="upper" and score<beta: beta=score
                if alpha>=beta: return score
        moves=ordered_moves(board)
        if tt_move:
            moves.sort(key=lambda m: 0 if m.uci()==tt_move else 1)
        # killer/history bonus ordering (stable secondary)
        if not moves:
            return -MATE+ply if board.in_check() else 0
        best=-10**9; best_move=None; flag="upper"; alpha0=alpha
        for m in moves:
            board.push(m)
            score=-self.negamax(board,depth-1,-beta,-alpha,ply+1)
            board.pop()
            if self.stopped: break
            if score>best: best=score; best_move=m
            if score>alpha: alpha=score; flag="exact"
            if alpha>=beta:
                flag="lower"; self.killers.setdefault(ply,[]).append(m.uci())
                self.history[m.uci()]=self.history.get(m.uci(),0)+depth*depth
                break
        if key is not None and not self.stopped:
            self.tt.put(key,depth,best,flag,best_move.uci() if best_move else None)
        return best
    def search(self,board,depth=None,time_limit_ms=None):
        depth=depth or self.config.depth
        limit=time_limit_ms or self.config.time_limit_ms
        start=time.monotonic(); self.deadline=start+limit/1000.0
        self.nodes=0; self.stopped=False
        moves=legal_moves(board)
        if not moves:
            score=-MATE if board.in_check() else 0
            return SearchResult(None,score,0,1,[],0.0,0 if board.in_check() else None)
        best_result=None
        # iterative deepening
        for d in range(1,depth+1):
            alpha,beta=-10**9,10**9; best=-10**9; best_move=moves[0]; scored=[]
            for m in ordered_moves(board):
                board.push(m); score=-self.negamax(board,d-1,-beta,-alpha,1); board.pop()
                scored.append((score,m))
                if score>best: best=score; best_move=m
                if score>alpha: alpha=score
                if self.stopped: break
            if self.config.randomness and d==depth and scored:
                rng=random.Random(hash_board(board))
                noisy=[(s+rng.randint(0,self.config.randomness),m) for s,m in scored]
                best,best_move=max(noisy,key=lambda x:x[0])[0],max(noisy,key=lambda x:x[0])[1]
                best=dict((m.uci(),s) for s,m in scored)[best_move.uci()]
            pv=self._extract_pv(board,best_move,d)
            mate=None
            if abs(best)>MATE-1000: mate=(MATE-abs(best)+1)//2 * (1 if best>0 else -1)
            best_result=SearchResult(best_move,best,d,self.nodes,pv,(time.monotonic()-start)*1000,mate)
            if self.stopped or abs(best)>MATE-1000: break
        best_result.time_ms=(time.monotonic()-start)*1000
        best_result.nodes=self.nodes
        return best_result
    def _extract_pv(self,board,first,depth):
        pv=[first]; b=board.copy(); b.push(first)
        for _ in range(depth-1):
            e=self.tt.table.get(hash_board(b))
            if not e or not e[3]: break
            from .moves import find_move
            m=find_move(b,e[3])
            if not m: break
            pv.append(m); b.push(m)
        return pv
    def analyse_moves(self,board,depth=None):
        """Score every legal move (for analysis / MultiPV)."""
        depth=depth or self.config.depth; out=[]
        self.deadline=time.monotonic()+self.config.time_limit_ms/1000; self.nodes=0; self.stopped=False
        for m in legal_moves(board):
            board.push(m)
            score=-self.negamax(board,max(0,depth-1),-10**9,10**9,1) if depth>1 else -evaluate(board)
            board.pop(); out.append((m,score))
        return sorted(out,key=lambda x:x[1],reverse=True)

def find_best_move(board,depth=3,config=None):
    cfg=config or EngineConfig(depth=depth)
    return Searcher(cfg).search(board,depth=depth)
def mate_search(board,max_depth=5):
    """Return (mate_in_moves, result) if forced mate found within depth plies*2-1."""
    for d in range(1,max_depth*2,2):
        r=Searcher(EngineConfig(depth=d,time_limit_ms=10000)).search(board,depth=d)
        if r.mate_in and r.mate_in>0: return r.mate_in,r
    return None,None
