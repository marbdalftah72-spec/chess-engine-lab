"""Square/coordinate utilities."""
FILES = "abcdefgh"
def sq(file, rank): return rank*8+file
def file_of(s): return s % 8
def rank_of(s): return s // 8
def on_board(file, rank): return 0 <= file < 8 and 0 <= rank < 8
def square_name(s):
    if s is None: return "-"
    return FILES[file_of(s)] + str(rank_of(s)+1)
def parse_square(name):
    name = name.strip().lower()
    if len(name) != 2 or name[0] not in FILES or name[1] not in "12345678":
        raise ValueError(f"invalid square: {name!r}")
    return sq(FILES.index(name[0]), int(name[1])-1)
def mirror_square(s): return sq(file_of(s), 7-rank_of(s))
def square_colour(s): return "light" if (file_of(s)+rank_of(s)) % 2 == 1 else "dark"
def chebyshev(a,b): return max(abs(file_of(a)-file_of(b)), abs(rank_of(a)-rank_of(b)))
def manhattan(a,b): return abs(file_of(a)-file_of(b))+abs(rank_of(a)-rank_of(b))
def clamp(v, lo, hi): return max(lo, min(hi, v))
def centipawns_to_pawns(cp): return cp/100.0
def format_score(cp):
    if abs(cp) > 90000:
        mate = (100000-abs(cp)+1)//2
        return f"#{mate}" if cp>0 else f"#-{mate}"
    return f"{cp/100:+.2f}"
