"""Piece definitions, colours and values."""
from enum import Enum

class Colour(Enum):
    WHITE = "w"
    BLACK = "b"
    @property
    def opposite(self):
        return Colour.BLACK if self is Colour.WHITE else Colour.WHITE
    @property
    def name_full(self):
        return "White" if self is Colour.WHITE else "Black"

WHITE, BLACK = Colour.WHITE, Colour.BLACK
PIECE_TYPES = "PNBRQK"
PIECE_NAMES = {"P":"Pawn","N":"Knight","B":"Bishop","R":"Rook","Q":"Queen","K":"King"}
PIECE_VALUES = {"P":100,"N":320,"B":330,"R":500,"Q":900,"K":20000}
PIECE_SYMBOLS = {"P":"♙","N":"♘","B":"♗","R":"♖","Q":"♕","K":"♔",
                 "p":"♟","n":"♞","b":"♝","r":"♜","q":"♛","k":"♚"}
def colour_of(piece):
    if piece == "." or piece is None: return None
    return Colour.WHITE if piece.isupper() else Colour.BLACK
def piece_type(piece):
    return piece.upper() if piece and piece != "." else None
def make_piece(ptype, colour):
    return ptype.upper() if colour is Colour.WHITE else ptype.lower()
def is_white(piece): return bool(piece) and piece.isupper()
def is_black(piece): return bool(piece) and piece.islower()
def value_of(piece):
    if not piece or piece == ".": return 0
    return PIECE_VALUES[piece.upper()]
def opponent(colour): return colour.opposite
