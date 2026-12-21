"""Elo and simplified Glicko-style rating maths."""
import math
def expected_score(rating_a,rating_b):
    return 1.0/(1.0+10**((rating_b-rating_a)/400.0))
def elo_update(rating,opponent,score,k=32):
    if score not in (0,0.5,1): raise ValueError("score must be 0, 0.5 or 1")
    return rating+k*(score-expected_score(rating,opponent))
def elo_pair(rating_a,rating_b,score_a,k=32):
    return (elo_update(rating_a,rating_b,score_a,k),
            elo_update(rating_b,rating_a,1-score_a,k))
def performance_rating(opponents,score):
    """Approximate performance rating via binary search."""
    if not opponents: raise ValueError("no opponents")
    lo,hi=0,4000
    for _ in range(60):
        mid=(lo+hi)/2
        exp=sum(expected_score(mid,o) for o in opponents)
        if exp<score: lo=mid
        else: hi=mid
    return round((lo+hi)/2,1)
class RatingPool:
    def __init__(self,initial=1500,k=32):
        self.initial=initial; self.k=k; self.ratings={}; self.games={}
    def add(self,name,rating=None):
        self.ratings.setdefault(name,self.initial if rating is None else rating)
        self.games.setdefault(name,0)
    def record(self,white,black,result):
        """result: '1-0','0-1','1/2-1/2'"""
        self.add(white); self.add(black)
        score={"1-0":1,"0-1":0,"1/2-1/2":0.5}.get(result)
        if score is None: raise ValueError(result)
        a,b=elo_pair(self.ratings[white],self.ratings[black],score,self.k)
        self.ratings[white],self.ratings[black]=a,b
        self.games[white]+=1; self.games[black]+=1
        return a,b
    def standings(self):
        return sorted(({"name":n,"rating":round(r,1),"games":self.games[n]}
                       for n,r in self.ratings.items()),key=lambda x:-x["rating"])
    def to_dict(self): return {"ratings":self.ratings,"games":self.games,"k":self.k}
    @classmethod
    def from_dict(cls,d):
        pool=cls(k=d.get("k",32)); pool.ratings=dict(d["ratings"]); pool.games=dict(d["games"]); return pool
