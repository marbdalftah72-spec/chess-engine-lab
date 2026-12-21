import unittest
from chess_engine_lab import Board
from chess_engine_lab.notation import to_san, parse_san, san_line, numbered_san, uci_to_san, san_to_uci
from chess_engine_lab.moves import find_move
from chess_engine_lab.evaluation import evaluate, evaluate_white, evaluate_breakdown, win_probability, pawn_structure
from chess_engine_lab.pieces import Colour

class TestNotation(unittest.TestCase):
    def test_basic_san(self):
        b=Board(); self.assertEqual(uci_to_san(b,"e2e4"),"e4")
        self.assertEqual(uci_to_san(b,"g1f3"),"Nf3")
    def test_capture_and_check_san(self):
        b=Board()
        for u in ["e2e4","e7e5","g1f3","b8c6","f1c4","f8c5"]: b.push_uci(u)
        self.assertEqual(uci_to_san(b,"c4f7"),"Bxf7+")  # wait: bishop c4xf7 check
    def test_castling_san(self):
        b=Board("r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1")
        self.assertEqual(uci_to_san(b,"e1g1"),"O-O"); self.assertEqual(uci_to_san(b,"e1c1"),"O-O-O")
        self.assertEqual(san_to_uci(b,"O-O"),"e1g1")
    def test_mate_san(self):
        b=Board()
        for u in ["f2f3","e7e5","g2g4"]: b.push_uci(u)
        self.assertEqual(uci_to_san(b,"d8h4"),"Qh4#")
    def test_promotion_san(self):
        b=Board("8/P7/8/8/8/8/k6K/8 w - - 0 1")
        self.assertEqual(uci_to_san(b,"a7a8q"),"a8=Q+")
    def test_disambiguation(self):
        b=Board("k7/8/8/8/8/2N3N1/8/4K3 w - - 0 1")  # Nc3 and Ng3 both -> e4? Nc3-e4, Ng3-e4? Ng3-e4 yes file disambig; also e2
        self.assertEqual(uci_to_san(b,"c3e4"),"Nce4"); self.assertEqual(uci_to_san(b,"g3e4"),"Nge4")
    def test_parse_san_roundtrip_line(self):
        b=Board(); sans=san_line(b,["e2e4","e7e5","g1f3","b8c6","f1b5","a7a6"])
        self.assertEqual(sans,["e4","e5","Nf3","Nc6","Bb5","a6"])
        b2=Board()
        for s in sans: b2.push(parse_san(b2,s))
        self.assertIn("r1bqkbnr/1ppp1ppp/p1n5/1B2p3",b2.fen())
    def test_numbered_san(self):
        self.assertEqual(numbered_san(Board(),["e2e4","e7e5","g1f3"]),"1. e4 e5 2. Nf3")
    def test_bad_san_raises(self):
        with self.assertRaises(ValueError): parse_san(Board(),"Qh5")

class TestEvaluation(unittest.TestCase):
    def test_start_near_zero(self): self.assertLess(abs(evaluate_white(Board())),60)
    def test_up_queen_is_winning(self):
        b=Board("4k3/8/8/8/8/8/8/4KQ2 w - - 0 1"); self.assertGreater(evaluate(b),800)
    def test_black_up_queen_negative_white(self):
        b=Board("4kq2/8/8/8/8/8/8/4K3 w - - 0 1"); self.assertLess(evaluate_white(b),-800)
    def test_breakdown_terms(self):
        d=evaluate_breakdown(Board())
        for k in ("material","pst","mobility","pawn_structure","bishop_pair","tempo","total_white"):
            self.assertIn(k,d)
        self.assertEqual(d["material"],0)
    def test_win_probability(self):
        self.assertAlmostEqual(win_probability(0),0.5,places=6)
        self.assertGreater(win_probability(400),0.7); self.assertLess(win_probability(-400),0.3)
    def test_passed_pawn_detected(self):
        b=Board("4k3/8/8/3P4/8/8/8/4K3 w - - 0 1")
        self.assertEqual(pawn_structure(b,Colour.WHITE)[2],1)
    def test_doubled_pawns(self):
        b=Board("4k3/8/8/8/3P4/3P4/8/4K3 w - - 0 1")
        self.assertEqual(pawn_structure(b,Colour.WHITE)[0],1)
if __name__=="__main__": unittest.main()
