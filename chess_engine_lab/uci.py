"""UCI protocol handler (text in / text out, testable without sockets)."""
from .board import Board, START_FEN
from .search import Searcher
from .config import EngineConfig
from .time_manager import TimeManager
class UCIHandler:
    def __init__(self,config=None):
        self.board=Board(); self.config=config or EngineConfig(); self.history=[]
    def handle(self,line):
        parts=line.strip().split()
        if not parts: return []
        cmd=parts[0].lower()
        if cmd=="uci":
            return ["id name Chess Engine Lab","id author Ammar",
                    "option name Depth type spin default 3 min 1 max 10","uciok"]
        if cmd=="isready": return ["readyok"]
        if cmd=="ucinewgame":
            self.board=Board(); self.history=[]; return []
        if cmd=="setoption":
            # setoption name Depth value 4
            if "Depth" in parts and "value" in parts:
                self.config.depth=int(parts[parts.index("value")+1])
            return []
        if cmd=="position":
            return self._position(parts)
        if cmd=="go":
            return self._go(parts)
        if cmd=="stop": return []
        if cmd=="quit": return ["quit"]
        if cmd=="d": return [str(self.board),self.board.fen()]
        if cmd=="eval":
            from .evaluation import evaluate
            return [f"info string eval {evaluate(self.board)}"]
        return [f"info string unknown command {cmd}"]
    def _position(self,parts):
        self.history=[]
        if len(parts)>1 and parts[1]=="startpos":
            self.board=Board(START_FEN); rest=parts[2:]
        elif len(parts)>7 and parts[1]=="fen":
            self.board=Board(" ".join(parts[2:8])); rest=parts[8:]
        else: return ["info string invalid position command"]
        if rest and rest[0]=="moves":
            for u in rest[1:]:
                self.board.push_uci(u); self.history.append(u)
        return []
    def _go(self,parts):
        depth=self.config.depth; movetime=None; wtime=btime=inc=0
        it=iter(range(len(parts)))
        for i in it:
            if parts[i]=="depth" and i+1<len(parts): depth=int(parts[i+1])
            if parts[i]=="movetime" and i+1<len(parts): movetime=int(parts[i+1])
            if parts[i]=="wtime" and i+1<len(parts): wtime=int(parts[i+1])
            if parts[i]=="btime" and i+1<len(parts): btime=int(parts[i+1])
            if parts[i] in ("winc","binc") and i+1<len(parts): inc=int(parts[i+1])
        if movetime is None and (wtime or btime):
            remaining=wtime if self.board.turn.value=="w" else btime
            movetime=TimeManager.allocate(remaining,inc)
        result=Searcher(self.config).search(self.board,depth=depth,
                                            time_limit_ms=movetime or self.config.time_limit_ms)
        score=(f"mate {result.mate_in}" if result.mate_in else f"cp {result.score}")
        pv=" ".join(m.uci() for m in result.pv)
        return [f"info depth {result.depth} score {score} nodes {result.nodes} pv {pv}",
                f"bestmove {result.best_uci or '0000'}"]
    def run(self,input_stream,output_stream):
        for line in input_stream:
            for out in self.handle(line):
                if out=="quit": return
                output_stream.write(out+"\n"); output_stream.flush()
