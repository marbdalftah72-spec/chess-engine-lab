import unittest, json, io, contextlib
from chess_engine_lab import ChessLabAPI, Board
from chess_engine_lab.cli import main

def run_cli(argv):
    buf=io.StringIO()
    with contextlib.redirect_stdout(buf): code=main(argv)
    return code,buf.getvalue()

class TestAPI(unittest.TestCase):
    def setUp(self): self.api=ChessLabAPI()
    def test_legal_moves(self):
        moves=self.api.legal_moves(); self.assertEqual(len(moves),20)
        self.assertIn({"uci":"e2e4","san":"e4"},moves)
    def test_apply_move_and_line(self):
        r=self.api.apply_move(Board().fen(),"e4"); self.assertEqual(r["uci"],"e2e4")
        line=self.api.apply_line(Board().fen(),["e2e4","c7c5","g1f3"])
        self.assertEqual(line["opening"]["name"],"Sicilian Defence")
    def test_evaluate_validate_perft(self):
        self.assertIn("total_white",self.api.evaluate())
        self.assertTrue(self.api.validate(Board().fen())["valid"])
        self.assertEqual(self.api.perft(depth=2)["nodes"],400)
    def test_best_move_search(self):
        out=self.api.best_move(depth=1); self.assertEqual(out["source"],"search"); self.assertTrue(out["san"])
    def test_analyse_position(self):
        out=self.api.analyse_position(depth=1,multipv=3)
        self.assertEqual(len(out["lines"]),3); self.assertEqual(out["legal_moves"],20)
    def test_report_and_endgame(self):
        self.assertIn("evaluation",self.api.report())
        self.assertIn("Position report",self.api.report_markdown())
        self.assertEqual(self.api.endgame("4k3/8/8/3P4/8/8/8/4K3 w - - 0 1")["classification"],
                         "king and pawn vs king")
    def test_pgn_via_api(self):
        text=self.api.export_pgn(["e2e4","e7e5","g1f3"])
        self.assertIn("1. e4 e5 2. Nf3",text)
        parsed=self.api.parse_pgn(text); self.assertEqual(parsed["moves_uci"],["e2e4","e7e5","g1f3"])
    def test_puzzles_via_api(self):
        self.assertTrue(self.api.puzzles("mate"))
        self.assertTrue(self.api.check_puzzle("mate-queen-corner",["f7g7"])["correct"])
    def test_self_play_and_tournament(self):
        game=self.api.self_play(1,1,max_plies=24,seed=3)
        self.assertIn(game["result"],["1-0","0-1","1/2-1/2"])
        tourney=self.api.tournament([{"name":"A","depth":1},{"name":"B","depth":1}],max_plies=16)
        self.assertEqual(len(tourney["standings"]),2)
    def test_results_json_serialisable(self):
        json.dumps(self.api.report()); json.dumps(self.api.best_move(depth=1))

class TestCLI(unittest.TestCase):
    def test_perft_cli(self):
        code,out=run_cli(["perft","--depth","2"]); self.assertEqual(code,0)
        self.assertEqual(json.loads(out)["nodes"],400)
    def test_bestmove_cli(self):
        code,out=run_cli(["bestmove","--depth","1"]); self.assertIn("best_move",json.loads(out))
    def test_eval_and_legal_cli(self):
        self.assertIn("total_white",json.loads(run_cli(["eval"])[1]))
        self.assertEqual(len(json.loads(run_cli(["legal"])[1])),20)
    def test_report_cli(self):
        self.assertIn("Position report",run_cli(["report"])[1])
        self.assertIn("<html",run_cli(["report","--format","html"])[1])
    def test_book_and_openings_cli(self):
        out=json.loads(run_cli(["book","--history","e2e4,c7c5"])[1])
        self.assertEqual(out["opening"]["name"],"Sicilian Defence")
        self.assertTrue(json.loads(run_cli(["openings","--query","london"])[1]))
    def test_puzzle_cli(self):
        out=json.loads(run_cli(["puzzle","mate-back-rank","--solution","e1e8"])[1])
        self.assertTrue(out["check"]["correct"])
    def test_pgn_cli(self):
        self.assertIn("1. e4 e5",run_cli(["pgn","--moves","e2e4,e7e5"])[1])
    def test_board_cli(self):
        self.assertIn("♔",run_cli(["board"])[1])
    def test_mate_cli(self):
        out=json.loads(run_cli(["mate","--fen","6k1/5ppp/8/8/8/8/5PPP/4R1K1 w - - 0 1"])[1])
        self.assertEqual(out["mate_in"],1)
    def test_validate_cli(self):
        self.assertTrue(json.loads(run_cli(["validate"])[1])["valid"])
if __name__=="__main__": unittest.main()
