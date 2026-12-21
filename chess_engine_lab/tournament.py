"""Engine-vs-engine self-play and round-robin tournaments."""
import random
from dataclasses import dataclass, field
from .board import Board, START_FEN
from .search import Searcher
from .config import EngineConfig
from .opening_book import DEFAULT_BOOK
from .notation import to_san
from .rating import RatingPool
from .moves import legal_moves

@dataclass
class Player:
    name: str; depth: int=2; randomness: int=0; use_book: bool=True
    def config(self):
        return EngineConfig(depth=self.depth,randomness=self.randomness,
                            use_opening_book=self.use_book,time_limit_ms=3000)

def play_game(white,black,start_fen=START_FEN,max_plies=120,seed=0):
    board=Board(start_fen); history=[]; sans=[]
    searchers={white.name:Searcher(white.config()),black.name:Searcher(black.config())}
    rng=random.Random(seed)
    for ply in range(max_plies):
        if board.is_checkmate() or board.is_draw(): break
        player=white if board.turn.value=="w" else black
        uci=None
        if player.use_book:
            uci=DEFAULT_BOOK.choose(history,seed=rng.randint(0,10**9)) if history or True else None
            # only follow book for first 12 plies
            if ply>=12: uci=None
        if uci:
            from .moves import find_move
            move=find_move(board,uci)
            if move is None: uci=None
        if not uci:
            result=searchers[player.name].search(board,depth=player.depth)
            move=result.best_move
            if move is None: break
        sans.append(to_san(board,move)); history.append(move.uci()); board.push(move)
    result=board.result()
    if result=="*":
        # adjudicate by material
        from .evaluation import evaluate_white
        score=evaluate_white(board)
        result="1-0" if score>300 else "0-1" if score<-300 else "1/2-1/2"
    return {"white":white.name,"black":black.name,"result":result,
            "moves_uci":history,"moves_san":sans,"plies":len(history),
            "final_fen":board.fen(),"start_fen":start_fen}

def round_robin(players,games_per_pair=1,max_plies=80,seed=0):
    if len(players)<2: raise ValueError("need at least two players")
    pool=RatingPool(); table={p.name:{"name":p.name,"wins":0,"draws":0,"losses":0,"points":0.0} for p in players}
    games=[]
    for i,a in enumerate(players):
        for b in players[i+1:]:
            for g in range(games_per_pair):
                white,black=(a,b) if g%2==0 else (b,a)
                game=play_game(white,black,max_plies=max_plies,seed=seed+len(games))
                games.append(game); pool.record(white.name,black.name,game["result"])
                if game["result"]=="1-0":
                    table[white.name]["wins"]+=1; table[white.name]["points"]+=1; table[black.name]["losses"]+=1
                elif game["result"]=="0-1":
                    table[black.name]["wins"]+=1; table[black.name]["points"]+=1; table[white.name]["losses"]+=1
                else:
                    for p in (white,black): table[p.name]["draws"]+=1; table[p.name]["points"]+=0.5
    standings=sorted(table.values(),key=lambda x:(-x["points"],x["name"]))
    ratings={r["name"]:r["rating"] for r in pool.standings()}
    for row in standings: row["rating"]=ratings.get(row["name"])
    return {"games":games,"standings":standings,"ratings":pool.standings()}
