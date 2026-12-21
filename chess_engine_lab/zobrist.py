"""Deterministic Zobrist hashing (seeded, stdlib only)."""
import random
_rng = random.Random(0xC4E55)
PIECE_KEYS = {(p,s): _rng.getrandbits(64) for p in "PNBRQKpnbrqk" for s in range(64)}
SIDE_KEY = _rng.getrandbits(64)
CASTLE_KEYS = {c:_rng.getrandbits(64) for c in "KQkq"}
EP_KEYS = {f:_rng.getrandbits(64) for f in range(8)}
def hash_board(board):
    h=0
    for s,p in enumerate(board.squares):
        if p!=".": h ^= PIECE_KEYS[(p,s)]
    if board.turn.value=="b": h ^= SIDE_KEY
    for c in board.castling: h ^= CASTLE_KEYS[c]
    if board.en_passant is not None: h ^= EP_KEYS[board.en_passant%8]
    return h
