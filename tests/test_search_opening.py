import unittest
from chess_engine_lab import Board, ChessLabAPI
from chess_engine_lab.search import Searcher, find_best_move, mate_search
from chess_engine_lab.config import EngineConfig, get_preset
from chess_engine_lab.opening_book import DEFAULT_BOOK, identify_opening
from chess_engine_lab.time_manager import TimeManager

class TestSearch(unittest.TestCase):
    def test_best_move_legal(self):
        r=find_best_move(Board(),depth=2); self.assertIsNotNone(r.best_move)
        self.assertIn(r.best_uci,[m.uci() for m in __import__("chess_engine_lab.moves",fromlist=["legal_moves"]).legal_moves(Board())])
    def test_finds_mate_in_one(self):
        b=Board("6k1/5ppp/8/8/8/8/5PPP/4R1K1 w - - 0 1")
        r=find_best_move(b,depth=2); self.assertEqual(r.best_uci,"e1e8"); self.assertEqual(r.mate_in,1)
    def test_wins_free_queen(self):
        b=Board("4k3/8/8/3q4/4P3/8/8/4K3 w - - 0 1")  # exd5
        r=find_best_move(b,depth=2); self.assertEqual(r.best_uci,"e4d5")
    def test_mate_search(self):
        mate,result=mate_search(Board("r1bqkb1r/pppp1ppp/2n2n2/4p2Q/2B1P3/8/PPPP1PPP/RNB1K1NR w KQkq - 4 4"),2)
        self.assertEqual(mate,1); self.assertEqual(result.best_uci,"h5f7")
    def test_search_result_dict(self):
        d=find_best_move(Board(),depth=1).to_dict()
        for k in ("best_move","score_cp","depth","nodes","pv","nps"): self.assertIn(k,d)
    def test_analyse_moves_sorted(self):
        scored=Searcher(EngineConfig(depth=1)).analyse_moves(Board(),depth=1)
        self.assertEqual(len(scored),20)
        self.assertTrue(all(scored[i][1]>=scored[i+1][1] for i in range(len(scored)-1)))
    def test_config_validation_and_presets(self):
        self.assertTrue(EngineConfig(depth=3).is_valid())
        self.assertFalse(EngineConfig(depth=99).is_valid())
        self.assertEqual(get_preset("beginner").depth,1)
        with self.assertRaises(KeyError): get_preset("nope")
        cfg=EngineConfig.from_json(EngineConfig(depth=4).to_json()); self.assertEqual(cfg.depth,4)
    def test_time_allocation(self):
        self.assertGreater(TimeManager.allocate(60000,1000),0)
        self.assertLessEqual(TimeManager.allocate(1000,0),400)

class TestOpening(unittest.TestCase):
    def test_book_first_moves(self):
        self.assertIn("e2e4",DEFAULT_BOOK.lookup([]))
    def test_book_reply(self):
        self.assertIn("e7e5",DEFAULT_BOOK.lookup(["e2e4"]))
        self.assertIn("c7c5",DEFAULT_BOOK.lookup(["e2e4"]))
    def test_identify_sicilian(self):
        info=identify_opening(["e2e4","c7c5","g1f3","d7d6"])
        self.assertEqual(info["name"],"Sicilian Defence")
    def test_identify_ruy_lopez(self):
        info=identify_opening(["e2e4","e7e5","g1f3","b8c6","f1b5"])
        self.assertEqual(info["eco"],"C60")
    def test_search_openings(self):
        self.assertTrue(DEFAULT_BOOK.search("london"))
        self.assertEqual(len(DEFAULT_BOOK.list_openings()),15)
    def test_api_book_move(self):
        api=ChessLabAPI(); out=api.best_move(history_uci=["e2e4","e7e5"])
        self.assertEqual(out["source"],"opening_book")
if __name__=="__main__": unittest.main()
