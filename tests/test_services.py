import unittest, tempfile, os, json
from chess_engine_lab import Board, ChessLabAPI
from chess_engine_lab.pgn import parse_pgn, export_pgn, Game, split_pgn_collection
from chess_engine_lab.analysis import analyse_game, classify_loss
from chess_engine_lab.puzzles import list_puzzles, get_puzzle, check_solution, validate_puzzle, find_mate, hint
from chess_engine_lab.rating import expected_score, elo_update, elo_pair, performance_rating, RatingPool
from chess_engine_lab.tournament import Player, play_game, round_robin
from chess_engine_lab.validation import validate_fen, is_valid, validation_report
from chess_engine_lab.endgame import classify_endgame, endgame_report
from chess_engine_lab.persistence import save_game, load_game, PositionStore, fingerprint, export_collection, import_collection
from chess_engine_lab.reporting import position_markdown, position_html, analysis_markdown, tournament_markdown
from chess_engine_lab.uci import UCIHandler

PGN='''[Event "Test"]
[White "Alpha"]
[Black "Beta"]
[Result "1-0"]

1. e4 e5 2. Nf3 Nc6 3. Bb5 a6 {Spanish} 4. Ba4 Nf6 1-0
'''
class TestPGN(unittest.TestCase):
    def test_parse(self):
        g=parse_pgn(PGN); self.assertEqual(g.tags["White"],"Alpha")
        self.assertEqual(g.moves_uci[:4],["e2e4","e7e5","g1f3","b8c6"])
        self.assertEqual(g.result,"1-0"); self.assertEqual(len(g.moves_uci),8)
    def test_export_roundtrip(self):
        g=parse_pgn(PGN); g2=parse_pgn(export_pgn(g))
        self.assertEqual(g.moves_uci,g2.moves_uci)
    def test_collection_split(self):
        games=split_pgn_collection(PGN+"\n"+PGN); self.assertEqual(len(games),2)
    def test_final_board(self):
        g=parse_pgn(PGN); self.assertEqual(g.final_board().piece_at("a4"),"B")
    def test_variations_stripped(self):
        g=parse_pgn('[Event "x"]\n\n1. e4 (1. d4 d5) e5 *')
        self.assertEqual(g.moves_uci,["e2e4","e7e5"])

class TestAnalysisPuzzles(unittest.TestCase):
    def test_classify(self):
        self.assertEqual(classify_loss(0),"best"); self.assertEqual(classify_loss(100),"inaccuracy")
        self.assertEqual(classify_loss(500),"blunder")
    def test_analyse_game(self):
        out=analyse_game(["e2e4","e7e5","g1f3","b8c6"],depth=1)
        self.assertEqual(len(out["moves"]),4); self.assertIn("White",out["summary"])
        self.assertIn("acpl",out["summary"]["White"])
    def test_puzzles_catalogue_valid(self):
        self.assertGreaterEqual(len(list_puzzles()),6)
        for p in list_puzzles():
            self.assertTrue(validate_puzzle(p)["valid"],p.id)
    def test_check_solution(self):
        p=get_puzzle("mate-back-rank")
        self.assertTrue(check_solution(p,["e1e8"])["correct"])
        self.assertFalse(check_solution(p,["e1e2"])["correct"])
        self.assertFalse(check_solution(p,["e1e9"])["correct"])
    def test_smothered_solution_mates(self):
        p=get_puzzle("mate-smothered")
        out=check_solution(p,p.solution_uci); self.assertTrue(out["correct"]); self.assertTrue(out["checkmate"])
    def test_find_mate_and_hint(self):
        out=find_mate(Board("6k1/5ppp/8/8/8/8/5PPP/4R1K1 w - - 0 1"))
        self.assertEqual(out["mate_in"],1); self.assertEqual(hint(get_puzzle("knight-fork"))["first_move"],"b5c7")

class TestRatingTournament(unittest.TestCase):
    def test_expected_score(self):
        self.assertAlmostEqual(expected_score(1500,1500),0.5)
        self.assertGreater(expected_score(1700,1500),0.7)
    def test_elo_update(self):
        self.assertEqual(elo_update(1500,1500,1),1516)
        a,b=elo_pair(1500,1500,0.5); self.assertEqual((a,b),(1500,1500))
    def test_performance_rating(self):
        self.assertAlmostEqual(performance_rating([1500,1500],1.0),1500,delta=1)
        self.assertGreater(performance_rating([1500,1500],2.0),1700)
    def test_rating_pool(self):
        pool=RatingPool(); pool.record("A","B","1-0")
        self.assertEqual(pool.standings()[0]["name"],"A")
    def test_play_game(self):
        g=play_game(Player("A",1),Player("B",1),max_plies=30,seed=1)
        self.assertIn(g["result"],["1-0","0-1","1/2-1/2"]); self.assertLessEqual(g["plies"],30)
        self.assertEqual(len(g["moves_san"]),g["plies"])
    def test_round_robin(self):
        out=round_robin([Player("A",1),Player("B",1)],max_plies=24,seed=2)
        self.assertEqual(len(out["games"]),1); self.assertEqual(len(out["standings"]),2)
        self.assertAlmostEqual(sum(r["points"] for r in out["standings"]),1.0)

class TestValidationEndgame(unittest.TestCase):
    def test_valid_start(self): self.assertTrue(is_valid(Board())); self.assertEqual(validate_fen(Board().fen()),[])
    def test_missing_king(self):
        self.assertFalse(is_valid("8/8/8/8/8/8/8/4K3 w - - 0 1"))
    def test_adjacent_kings(self):
        codes=[i.code for i in validate_fen("8/8/8/8/8/8/4k3/4K3 w - - 0 1")]
        self.assertIn("adjacent_kings",codes)
    def test_pawn_back_rank(self):
        codes=[i.code for i in validate_fen("P3k3/8/8/8/8/8/8/4K3 w - - 0 1")]
        self.assertIn("pawn_on_back_rank",codes)
    def test_report_shape(self):
        r=validation_report("garbage"); self.assertFalse(r["valid"]); self.assertTrue(r["errors"])
    def test_endgame_classification(self):
        self.assertEqual(classify_endgame(Board("4k3/8/8/3P4/8/8/8/4K3 w - - 0 1")),"king and pawn vs king")
        self.assertEqual(classify_endgame(Board("4k3/8/8/8/8/8/8/4KQ2 w - - 0 1")),"basic checkmate material")
        self.assertIn("signature",endgame_report(Board()))

class TestPersistenceReportingUCI(unittest.TestCase):
    def test_game_save_load(self):
        with tempfile.TemporaryDirectory() as d:
            path=os.path.join(d,"g.json"); g=parse_pgn(PGN)
            save_game(path,g); loaded=load_game(path)
            self.assertEqual(loaded.moves_uci,g.moves_uci)
    def test_position_store(self):
        with tempfile.TemporaryDirectory() as d:
            store=PositionStore(os.path.join(d,"pos.json"))
            store.put("start",Board().fen(),tags=["opening"])
            self.assertEqual(store.list(tag="opening"),["start"])
            self.assertEqual(store.search("sta"),["start"]); self.assertEqual(len(store),1)
            store.delete("start"); self.assertEqual(len(store),0)
    def test_collection_and_fingerprint(self):
        with tempfile.TemporaryDirectory() as d:
            path=os.path.join(d,"c.json"); export_collection(path,[parse_pgn(PGN)])
            self.assertEqual(len(import_collection(path)),1)
        self.assertEqual(len(fingerprint(Board().fen())),16)
    def test_reports(self):
        md=position_markdown(Board()); self.assertIn("# Position report",md); self.assertIn("Evaluation",md)
        self.assertIn("<html",position_html(Board()))
        analysis=analyse_game(["e2e4","e7e5"],depth=1)
        self.assertIn("Game analysis",analysis_markdown(analysis))
        tourney=round_robin([Player("A",1),Player("B",1)],max_plies=16)
        self.assertIn("Tournament",tournament_markdown(tourney))
    def test_uci_flow(self):
        h=UCIHandler()
        self.assertIn("uciok",h.handle("uci")); self.assertEqual(h.handle("isready"),["readyok"])
        h.handle("position startpos moves e2e4 e7e5")
        out=h.handle("go depth 1"); self.assertTrue(out[-1].startswith("bestmove "))
        self.assertEqual(h.handle("quit"),["quit"])
    def test_uci_fen_position(self):
        h=UCIHandler(); h.handle("position fen 6k1/5ppp/8/8/8/8/5PPP/4R1K1 w - - 0 1")
        out=h.handle("go depth 2"); self.assertEqual(out[-1],"bestmove e1e8")
if __name__=="__main__": unittest.main()
