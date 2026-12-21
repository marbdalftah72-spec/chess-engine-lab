"""Built-in opening book: named lines keyed by UCI move sequence."""
import random
# name, ECO, UCI line, description
OPENINGS=[
 ("Italian Game","C50","e2e4 e7e5 g1f3 b8c6 f1c4 f8c5 c2c3 g8f6 d2d3","Classical Italian, quiet centre."),
 ("Ruy Lopez","C60","e2e4 e7e5 g1f3 b8c6 f1b5 a7a6 b5a4 g8f6 e1g1 f8e7","Spanish game, pressure on e5."),
 ("Sicilian Defence","B20","e2e4 c7c5 g1f3 d7d6 d2d4 c5d4 f3d4 g8f6 b1c3 a7a6","Open Sicilian, Najdorf structure."),
 ("French Defence","C00","e2e4 e7e6 d2d4 d7d5 b1c3 g8f6 e4e5 f6d7","French, pawn chain battle."),
 ("Caro-Kann","B10","e2e4 c7c6 d2d4 d7d5 b1c3 d5e4 c3e4 c8f5","Caro-Kann classical."),
 ("Queen's Gambit Declined","D30","d2d4 d7d5 c2c4 e7e6 b1c3 g8f6 c1g5 f8e7","QGD orthodox."),
 ("King's Indian Defence","E60","d2d4 g8f6 c2c4 g7g6 b1c3 f8g7 e2e4 d7d6 g1f3 e8g8","KID, kingside counterplay."),
 ("London System","D02","d2d4 d7d5 c1f4 g8f6 e2e3 e7e6 g1f3 c7c5 c2c3","London setup."),
 ("English Opening","A10","c2c4 e7e5 b1c3 g8f6 g1f3 b8c6 g2g3 d7d5","English, reversed Sicilian."),
 ("Scandinavian Defence","B01","e2e4 d7d5 e4d5 d8d5 b1c3 d5a5 d2d4 g8f6","Scandinavian main line."),
 ("Pirc Defence","B07","e2e4 d7d6 d2d4 g8f6 b1c3 g7g6 f2f4 f8g7","Pirc Austrian attack."),
 ("Dutch Defence","A80","d2d4 f7f5 g2g3 g8f6 f1g2 e7e6 c2c4 d7d5","Dutch Stonewall structure."),
 ("Petrov Defence","C42","e2e4 e7e5 g1f3 g8f6 f3e5 d7d6 e5f3 f6e4","Petrov symmetrical."),
 ("Scotch Game","C45","e2e4 e7e5 g1f3 b8c6 d2d4 e5d4 f3d4 f8c5","Scotch open centre."),
 ("Vienna Game","C25","e2e4 e7e5 b1c3 g8f6 f2f4 d7d5 f4e5 f6e4","Vienna gambit ideas."),
]
class OpeningBook:
    def __init__(self,openings=None):
        self.openings=openings or OPENINGS
        self._by_prefix={}
        for name,eco,line,desc in self.openings:
            moves=line.split()
            for i in range(len(moves)):
                self._by_prefix.setdefault(tuple(moves[:i]),[]).append(moves[i])
    def lookup(self,history_uci):
        return list(dict.fromkeys(self._by_prefix.get(tuple(history_uci),[])))
    def choose(self,history_uci,seed=None):
        options=self.lookup(history_uci)
        if not options: return None
        return random.Random(seed).choice(options) if seed is not None else options[0]
    def identify(self,history_uci):
        best=None
        for name,eco,line,desc in self.openings:
            moves=line.split()
            common=0
            for a,b in zip(moves,history_uci):
                if a==b: common+=1
                else: break
            if common and (best is None or common>best[2]):
                best=(name,eco,common,desc)
        if not best: return None
        return {"name":best[0],"eco":best[1],"matched_plies":best[2],"description":best[3]}
    def list_openings(self):
        return [{"name":n,"eco":e,"moves":l.split(),"description":d} for n,e,l,d in self.openings]
    def search(self,query):
        q=query.lower()
        return [o for o in self.list_openings() if q in o["name"].lower() or q in o["eco"].lower()]
DEFAULT_BOOK=OpeningBook()
def book_move(history_uci,seed=None): return DEFAULT_BOOK.choose(history_uci,seed)
def identify_opening(history_uci): return DEFAULT_BOOK.identify(history_uci)
