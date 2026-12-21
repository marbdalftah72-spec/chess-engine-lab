"""Command-line interface: python -m chess_engine_lab <command> ..."""
import argparse, json, sys
from . import __version__
from .board import Board, START_FEN
from .api import ChessLabAPI
from .uci import UCIHandler

def build_parser():
    p=argparse.ArgumentParser(prog="chess-engine-lab",description="Chess Engine Lab")
    p.add_argument("--version",action="version",version=f"chess-engine-lab {__version__}")
    sub=p.add_subparsers(dest="command",required=True)
    def fen_arg(sp): sp.add_argument("--fen",default=START_FEN)
    sp=sub.add_parser("perft"); fen_arg(sp); sp.add_argument("--depth",type=int,default=2)
    sp=sub.add_parser("bestmove"); fen_arg(sp); sp.add_argument("--depth",type=int,default=3)
    sp.add_argument("--history",default="",help="comma-separated UCI history for book")
    sp=sub.add_parser("eval"); fen_arg(sp)
    sp=sub.add_parser("legal"); fen_arg(sp)
    sp=sub.add_parser("validate"); fen_arg(sp)
    sp=sub.add_parser("report"); fen_arg(sp); sp.add_argument("--format",choices=["md","json","html"],default="md")
    sp=sub.add_parser("analyse"); fen_arg(sp); sp.add_argument("--depth",type=int,default=3)
    sp.add_argument("--multipv",type=int,default=3)
    sp=sub.add_parser("mate"); fen_arg(sp); sp.add_argument("--moves",type=int,default=3)
    sp=sub.add_parser("book"); sp.add_argument("--history",default="")
    sp=sub.add_parser("openings"); sp.add_argument("--query",default=None)
    sp=sub.add_parser("puzzles"); sp.add_argument("--theme",default=None)
    sp=sub.add_parser("puzzle"); sp.add_argument("id"); sp.add_argument("--solution",default="")
    sp=sub.add_parser("selfplay"); sp.add_argument("--depth",type=int,default=2)
    sp.add_argument("--max-plies",type=int,default=80); sp.add_argument("--seed",type=int,default=0)
    sp=sub.add_parser("tournament"); sp.add_argument("--depth",type=int,default=1)
    sp.add_argument("--max-plies",type=int,default=60)
    sp=sub.add_parser("pgn"); sp.add_argument("--moves",required=True,help="comma-separated UCI")
    sp=sub.add_parser("uci")
    sp=sub.add_parser("board"); fen_arg(sp)
    return p

def main(argv=None):
    args=build_parser().parse_args(argv); api=ChessLabAPI()
    cmd=args.command
    if cmd=="uci":
        UCIHandler().run(sys.stdin,sys.stdout); return 0
    if cmd=="board":
        print(Board(args.fen).unicode()); return 0
    if cmd=="report":
        if args.format=="md": print(api.report_markdown(args.fen),end="")
        elif args.format=="html":
            from .reporting import position_html; print(position_html(Board(args.fen)),end="")
        else: print(json.dumps(api.report(args.fen),indent=2,default=str))
        return 0
    if cmd=="pgn":
        print(api.export_pgn([m.strip() for m in args.moves.split(",") if m.strip()]),end=""); return 0
    if cmd=="perft": out=api.perft(args.fen,args.depth)
    elif cmd=="bestmove":
        hist=[m for m in args.history.split(",") if m] or None
        out=api.best_move(args.fen,depth=args.depth,history_uci=hist)
    elif cmd=="eval": out=api.evaluate(args.fen)
    elif cmd=="legal": out=api.legal_moves(args.fen)
    elif cmd=="validate": out=api.validate(args.fen)
    elif cmd=="analyse": out=api.analyse_position(args.fen,args.depth,args.multipv)
    elif cmd=="mate": out=api.find_mate(args.fen,args.moves)
    elif cmd=="book":
        hist=[m for m in args.history.split(",") if m]
        out={"history":hist,"opening":api.identify_opening(hist),
             "book_moves":api.best_move.__self__.config and __import__("chess_engine_lab.opening_book",fromlist=["DEFAULT_BOOK"]).DEFAULT_BOOK.lookup(hist)}
    elif cmd=="openings": out=api.openings(args.query)
    elif cmd=="puzzles": out=api.puzzles(args.theme)
    elif cmd=="puzzle":
        out=api.puzzle(args.id)
        if args.solution:
            out["check"]=api.check_puzzle(args.id,[m.strip() for m in args.solution.split(",")])
    elif cmd=="selfplay": out=api.self_play(args.depth,args.depth,args.max_plies,args.seed)
    elif cmd=="tournament":
        out=api.tournament([{"name":"Alpha","depth":args.depth},
                            {"name":"Beta","depth":args.depth,"randomness":40}],
                           max_plies=args.max_plies)
        from .reporting import tournament_markdown
        print(tournament_markdown(out),end=""); return 0
    else: raise AssertionError(cmd)
    print(json.dumps(out,indent=2,default=str)); return 0
if __name__=="__main__":
    raise SystemExit(main())
