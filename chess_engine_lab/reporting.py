"""Markdown / text / HTML reports for positions, games, tournaments."""
import html
from .evaluation import evaluate_breakdown, win_probability
from .endgame import endgame_report
from .validation import validation_report
from .opening_book import identify_opening

def position_report(board,history_uci=None):
    ev=evaluate_breakdown(board)
    return {"fen":board.fen(),"turn":board.turn.name_full,"in_check":board.in_check(),
            "result":board.result(),"evaluation":ev,
            "white_win_probability":round(win_probability(ev["total_white"]),4),
            "endgame":endgame_report(board),"validation":validation_report(board),
            "opening":identify_opening(history_uci or []),
            "board":str(board)}
def position_markdown(board,history_uci=None):
    r=position_report(board,history_uci); ev=r["evaluation"]
    lines=["# Position report","",f"- FEN: `{r['fen']}`",f"- To move: {r['turn']}",
           f"- In check: {r['in_check']}",f"- Result: {r['result']}",
           f"- Evaluation (White): {ev['total_white']/100:+.2f}",
           f"- White win probability: {r['white_win_probability']:.1%}",
           f"- Phase: {ev['phase']} / 24",f"- Endgame: {r['endgame']['classification']}","",
           "## Evaluation breakdown","","| Term | Centipawns |","|---|---:|"]
    for k in ("material","pst","mobility","pawn_structure","bishop_pair","tempo"):
        lines.append(f"| {k} | {ev[k]:+d} |")
    lines+=["","```",r["board"],"```"]
    if r["opening"]: lines+=["",f"Opening: {r['opening']['name']} ({r['opening']['eco']})"]
    return "\n".join(lines)+"\n"
def analysis_markdown(analysis):
    lines=["# Game analysis","","| Ply | Colour | Move | Best | CP loss | Class |",
           "|---:|---|---|---|---:|---|"]
    for r in analysis["moves"]:
        lines.append(f"| {r['ply']} | {r['colour']} | {r['san']} | {r['best_uci']} | {r['cp_loss']} | {r['classification']} |")
    lines+=["","## Summary",""]
    for colour,s in analysis["summary"].items():
        lines.append(f"- {colour}: ACPL {s['acpl']}, accuracy {s['accuracy']}%, "
                     f"blunders {s['blunders']}, mistakes {s['mistakes']}")
    return "\n".join(lines)+"\n"
def tournament_markdown(tourney):
    lines=["# Tournament","","| Player | W | D | L | Points | Rating |","|---|---:|---:|---:|---:|---:|"]
    for r in tourney["standings"]:
        lines.append(f"| {r['name']} | {r['wins']} | {r['draws']} | {r['losses']} | {r['points']} | {r['rating']} |")
    lines+=["","## Games",""]
    for g in tourney["games"]:
        lines.append(f"- {g['white']} vs {g['black']}: {g['result']} ({g['plies']} plies)")
    return "\n".join(lines)+"\n"
def position_html(board):
    r=position_report(board)
    return ("<!DOCTYPE html><html><head><meta charset='utf-8'>"
            "<title>Chess Engine Lab — position</title></head><body>"
            "<h1>Position report</h1>"
            f"<p>FEN: <code>{html.escape(r['fen'])}</code></p>"
            f"<pre>{html.escape(board.unicode())}</pre>"
            f"<p>Evaluation (White): {r['evaluation']['total_white']/100:+.2f}</p>"
            "</body></html>\n")
