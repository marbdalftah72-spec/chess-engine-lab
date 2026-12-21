"""JSON persistence for games, positions, analysis and collections."""
import json, os, hashlib, datetime
def _now(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def save_json(path,data):
    os.makedirs(os.path.dirname(os.path.abspath(path)),exist_ok=True)
    with open(path,"w",encoding="utf-8") as f: json.dump(data,f,indent=2,sort_keys=True)
    return path
def load_json(path):
    with open(path,encoding="utf-8") as f: return json.load(f)
def save_game(path,game):
    from .pgn import Game
    data=game.to_dict() if hasattr(game,"to_dict") else dict(game)
    data["saved_at"]=_now(); data["schema"]="chess-engine-lab/game@1"
    return save_json(path,data)
def load_game(path):
    from .pgn import Game
    data=load_json(path)
    return Game.from_dict({k:v for k,v in data.items() if k in Game.__dataclass_fields__})
class PositionStore:
    """Tiny file-backed store of named positions."""
    def __init__(self,path):
        self.path=path; self.data={"schema":"chess-engine-lab/positions@1","positions":{}}
        if os.path.exists(path): self.data=load_json(path)
    def put(self,name,fen,tags=None):
        from .validation import is_valid
        if not is_valid(fen): raise ValueError(f"invalid position {fen}")
        self.data["positions"][name]={"fen":fen,"tags":tags or [],"saved_at":_now()}
        save_json(self.path,self.data); return name
    def get(self,name): return self.data["positions"][name]
    def delete(self,name):
        del self.data["positions"][name]; save_json(self.path,self.data)
    def list(self,tag=None):
        return sorted(n for n,v in self.data["positions"].items() if tag is None or tag in v["tags"])
    def search(self,query):
        q=query.lower(); return [n for n in self.list() if q in n.lower()]
    def __len__(self): return len(self.data["positions"])
def fingerprint(fen):
    return hashlib.sha256(fen.strip().encode()).hexdigest()[:16]
def export_collection(path,games):
    return save_json(path,{"schema":"chess-engine-lab/collection@1","exported_at":_now(),
                           "games":[g.to_dict() if hasattr(g,"to_dict") else g for g in games]})
def import_collection(path):
    from .pgn import Game
    data=load_json(path)
    return [Game.from_dict(g) for g in data["games"]]
