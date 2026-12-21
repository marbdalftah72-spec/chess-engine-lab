import unittest
from chess_engine_lab import Board, perft, START_FEN
from chess_engine_lab.moves import legal_moves, divide, moves_from, find_move
from chess_engine_lab.move import Move

class TestBoard(unittest.TestCase):
    def test_start_fen_roundtrip(self): self.assertEqual(Board().fen(), START_FEN)
    def test_custom_fen_roundtrip(self):
        fen="r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq - 0 1"
        self.assertEqual(Board(fen).fen(), fen)
    def test_bad_fen_raises(self):
        with self.assertRaises(ValueError): Board("not a fen")
        with self.assertRaises(ValueError): Board("8/8/8/8/8/8/8/8 x - - 0 1")
    def test_push_pop_restores(self):
        b=Board(); b.push_uci("e2e4"); b.push_uci("e7e5"); b.pop(); b.pop()
        self.assertEqual(b.fen(), START_FEN)
    def test_en_passant_square_set_and_capture(self):
        b=Board(); b.push_uci("e2e4"); b.push_uci("a7a6"); b.push_uci("e4e5"); b.push_uci("d7d5")
        self.assertIn("d6", b.fen())
        b.push_uci("e5d6"); self.assertEqual(b.piece_at("d6"), "P"); self.assertEqual(b.piece_at("d5"), ".")
    def test_castling_both_sides(self):
        b=Board("r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1")
        b.push_uci("e1g1"); self.assertEqual(b.piece_at("g1"),"K"); self.assertEqual(b.piece_at("f1"),"R")
        b.push_uci("e8c8"); self.assertEqual(b.piece_at("c8"),"k"); self.assertEqual(b.piece_at("d8"),"r")
    def test_castling_through_check_illegal(self):
        b=Board("r3k2r/8/8/8/8/8/5r2/R3K2R w KQkq - 0 1")  # Rf2 attacks f1
        self.assertIsNone(find_move(b,"e1g1")); self.assertIsNotNone(find_move(b,"e1c1"))
    def test_promotion(self):
        b=Board("8/P7/8/8/8/8/k6K/8 w - - 0 1"); b.push_uci("a7a8q")
        self.assertEqual(b.piece_at("a8"),"Q")
    def test_checkmate_and_stalemate(self):
        mate=Board("7k/5Q2/6K1/8/8/8/8/8 b - - 0 1")
        # Qf7/Kg6 vs Kh8: not mate (Kg8?) -> use fool's mate instead
        b=Board()
        for u in ["f2f3","e7e5","g2g4","d8h4"]: b.push_uci(u)
        self.assertTrue(b.is_checkmate()); self.assertEqual(b.result(),"0-1")
        stale=Board("7k/5Q2/7K/8/8/8/8/8 b - - 0 1")
        self.assertTrue(stale.is_stalemate()); self.assertEqual(stale.result(),"1/2-1/2")
    def test_insufficient_material(self):
        self.assertTrue(Board("8/8/4k3/8/8/4K3/8/8 w - - 0 1").is_insufficient_material())
        self.assertTrue(Board("8/8/4k3/8/8/4KB2/8/8 w - - 0 1").is_insufficient_material())
        self.assertFalse(Board("8/8/4k3/8/8/4KR2/8/8 w - - 0 1").is_insufficient_material())
    def test_material_and_phase(self):
        b=Board(); self.assertEqual(b.material(b.turn), 4000); self.assertEqual(b.phase(),24)
    def test_illegal_move_raises(self):
        with self.assertRaises(ValueError): Board().push_uci("e2e5")
    def test_unicode_board(self): self.assertIn("♔", Board().unicode())
    def test_copy_is_independent(self):
        b=Board(); c=b.copy(); c.push_uci("e2e4"); self.assertEqual(b.fen(),START_FEN)

class TestMoves(unittest.TestCase):
    def test_perft_start(self):
        b=Board(); self.assertEqual([perft(b,d) for d in (1,2,3)],[20,400,8902])
    def test_perft_kiwipete(self):
        b=Board("r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq - 0 1")
        self.assertEqual(perft(b,1),48); self.assertEqual(perft(b,2),2039)
    def test_perft_en_passant_position(self):
        b=Board("8/2p5/3p4/KP5r/1R3p1k/8/4P1P1/8 w - - 0 1")
        self.assertEqual(perft(b,1),14); self.assertEqual(perft(b,2),191)
    def test_divide_sums_to_perft(self):
        b=Board(); self.assertEqual(sum(divide(b,2).values()),400)
    def test_moves_from(self):
        self.assertEqual({m.uci() for m in moves_from(Board(),"e2")},{"e2e3","e2e4"})
        self.assertEqual(len(moves_from(Board(),"g1")),2)
    def test_pinned_piece_cannot_move(self):
        b=Board("4r3/8/8/8/8/8/4N3/4K2k w - - 0 1")  # Ne2 pinned by Re8
        self.assertEqual(moves_from(b,"e2"),[])
    def test_move_uci_roundtrip(self):
        self.assertEqual(Move.from_uci("e7e8q").uci(),"e7e8q")
        with self.assertRaises(ValueError): Move.from_uci("e9e4")
    def test_legal_move_count_after_e4(self):
        b=Board(); b.push_uci("e2e4"); self.assertEqual(len(legal_moves(b)),20)
if __name__=="__main__": unittest.main()
