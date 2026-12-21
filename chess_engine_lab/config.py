"""Engine configuration with validation and JSON round-trip."""
from dataclasses import dataclass, asdict
import json
@dataclass
class EngineConfig:
    depth: int = 3
    use_quiescence: bool = True
    use_transposition_table: bool = True
    use_opening_book: bool = True
    contempt: int = 0
    randomness: int = 0
    max_nodes: int = 200000
    time_limit_ms: int = 5000
    def validate(self):
        errors=[]
        if not 1<=self.depth<=10: errors.append("depth must be 1..10")
        if not -200<=self.contempt<=200: errors.append("contempt must be -200..200")
        if not 0<=self.randomness<=200: errors.append("randomness must be 0..200")
        if self.max_nodes<100: errors.append("max_nodes too small")
        if self.time_limit_ms<10: errors.append("time_limit_ms too small")
        return errors
    def is_valid(self): return not self.validate()
    def to_dict(self): return asdict(self)
    @classmethod
    def from_dict(cls,d):
        known={k:v for k,v in d.items() if k in cls.__dataclass_fields__}
        cfg=cls(**known); errs=cfg.validate()
        if errs: raise ValueError("; ".join(errs))
        return cfg
    def to_json(self): return json.dumps(self.to_dict(),indent=2,sort_keys=True)
    @classmethod
    def from_json(cls,text): return cls.from_dict(json.loads(text))
PRESETS={
 "beginner": EngineConfig(depth=1,randomness=80,use_opening_book=False),
 "club": EngineConfig(depth=3),
 "expert": EngineConfig(depth=4),
 "analysis": EngineConfig(depth=5,time_limit_ms=30000),
}
def get_preset(name):
    if name not in PRESETS: raise KeyError(f"unknown preset {name}; choose {sorted(PRESETS)}")
    return EngineConfig.from_dict(PRESETS[name].to_dict())
