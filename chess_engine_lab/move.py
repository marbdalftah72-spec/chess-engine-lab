"""Move representation."""
from dataclasses import dataclass
from .utils import square_name, parse_square

@dataclass(frozen=True)
class Move:
    from_sq: int
    to_sq: int
    promotion: str = None  # 'Q','R','B','N' upper
    is_en_passant: bool = False
    is_castle_kingside: bool = False
    is_castle_queenside: bool = False
    def uci(self):
        s = square_name(self.from_sq)+square_name(self.to_sq)
        if self.promotion: s += self.promotion.lower()
        return s
    __str__ = uci
    def __repr__(self): return f"Move({self.uci()})"
    @classmethod
    def from_uci(cls, text):
        text=text.strip().lower()
        if len(text) not in (4,5): raise ValueError(f"invalid UCI move {text!r}")
        promo = text[4].upper() if len(text)==5 else None
        if promo and promo not in "QRBN": raise ValueError("invalid promotion")
        return cls(parse_square(text[:2]), parse_square(text[2:4]), promo)
    @property
    def is_promotion(self): return self.promotion is not None
    @property
    def is_castle(self): return self.is_castle_kingside or self.is_castle_queenside
