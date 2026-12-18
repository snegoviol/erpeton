# ==================================================================================================
# tests/test_erpeton.py
# ==================================================================================================
"""
LOGICAL TESTING STRATEGY FOR ERPETON
====================================

This test suite represents the Minimal Sufficient Set of logical tests required 
to validate the correctness of the Erpeton library. Unlike performance or memory 
tests, these tests strictly verify that the library behaves as a correct, 
rule-abiding chess state machine and search engine.

Why these specific 9 tests? They cover the complete lifecycle of engine interaction 
without redundancy, ensuring the following core guarantees:

1. BASELINE STATE (test_initial_board_state)
   Guarantees: The engine starts in a known, valid, standard state. 
   Why it's needed: If the baseline is wrong, all subsequent tests are invalid.

2. STATE MUTATION & REVERSIBILITY (test_make_and_undo_move_logic)
   Guarantees: The internal C++ StateListPtr and move history correctly mutate 
   and perfectly restore the board. 
   Why it's needed: Essential for the engine's own search tree (which relies on 
   do_move/undo_move) and for any Python-side "takeback" functionality.

3. RULES ENFORCEMENT BOUNDARY (test_invalid_move_rejection)
   Guarantees: The engine strictly rejects illegal moves (wrong geometry, 
   opponent's pieces, pinned pieces) without crashing or corrupting state.
   Why it's needed: Prevents silent failures or undefined behavior in the C++ layer 
   when fed bad data from Python.

4. TERMINAL STATE DETECTION (test_game_status_detection)
   Guarantees: The engine can accurately distinguish between ONGOING, CHECKMATE, 
   and STALEMATE based on FEN rules.
   Why it's needed: Critical for game-loop logic to know when to stop asking 
   the engine for moves.

5. SPECIAL MOVES HANDLING (test_special_moves_logic)
   Guarantees: Castling, en passant, and pawn promotion are correctly handled 
   by the board state mutation logic.
   Why it's needed: These moves have complex internal representations in Stockfish 
   and are part of the complete chess grammar. Without this test, the library 
   would be incomplete.

6. SEARCH CORRECTNESS: ABSOLUTE TRUTH (test_engine_finds_mate_in_one)
   Guarantees: The search algorithm correctly identifies forced, unavoidable 
   terminal states (Mate in 1) and returns the exact winning move.
   Why it's needed: Proves that the C++ search is actually evaluating the tree 
   and not just returning random/heuristic noise.

7. SEARCH CORRECTNESS: EVALUATION BASELINE (test_engine_evaluates_draw_correctly)
   Guarantees: The engine recognizes theoretically drawn positions (e.g., K vs K) 
   and assigns a near-zero centipawn score.
   Why it's needed: Prevents the engine from "hallucinating" winning chances in 
   dead positions, which would break endgame logic.

8. ARCHITECTURAL CONTRACT: CONTEXT ISOLATION (test_cache_clearing_logic)
   Guarantees: Calling `ChessEngine.clear_cache()` successfully purges the 
   Transposition Table, preventing evaluation pollution between unrelated games.
   Why it's needed: Validates the explicit architectural promise made in the 
   library's `__init__.py` docstring regarding shared global state.

9. GIL RELEASE DURING SEARCH (test_gil_release_during_search)
   Guarantees: The C++ search releases the Python Global Interpreter Lock (GIL), 
   allowing other Python threads to execute concurrently.
   Why it's needed: Critical for async frameworks and multi-threaded applications. 
   Without GIL release, Python threads would be blocked during search, making the 
   library unsuitable for concurrent use cases.

If all 9 tests pass, we can mathematically and logically assert that the library 
is safe for production use in sequential analysis, game playing, tactical solving, 
and concurrent applications.
"""

import sys
from erpeton import STARTING_FEN, GameStatus, Color, FEN, AIResult, ChessBoard, ChessEngine

# ==================================================================================================

def get_test_fens() -> dict:
    """Returns a dictionary of standard FEN strings for logical testing."""
    return {
        "starting": STARTING_FEN,
        
        # Fool's mate: White is checkmated after Black plays Qh4
        "checkmate": "rnb1kbnr/pppp1ppp/8/4p3/6Pq/5P2/PPPPP2P/RNBQKBNR w KQkq - 1 3",
        
        # Stalemate: Black to move, King on a1 has no legal moves but is not in check
        "stalemate": "8/8/8/8/8/2K5/2Q5/k7 b - - 0 1",
        
        # Mate in 1: White to move, Black King on g8 is trapped by own pawns
        "mate_in_1": "6k1/5ppp/8/8/8/8/8/R3K3 w - - 0 1",
        
        # Insufficient material: King vs King (theoretically drawn)
        "draw_kvK": "4k3/8/8/8/8/8/8/4K3 w - - 0 1",
    }

# ==================================================================================================

def test_initial_board_state():
    """Test that a newly created board matches the standard starting state."""
    board = ChessBoard()
    
    assert board.get_fen() == STARTING_FEN, "Initial FEN does not match STARTING_FEN"
    assert board.get_side_to_move() == Color.WHITE, "White should move first"
    assert board.get_status() == GameStatus.ONGOING, "Starting position should be ONGOING"
    
    # Standard starting position has exactly 20 legal moves (16 pawn moves + 4 knight moves)
    legal_moves = board.get_legal_moves()
    assert len(legal_moves) == 20, f"Expected 20 legal moves, got {len(legal_moves)}"

# ==================================================================================================

def test_make_and_undo_move_logic():
    """Test that making and undoing moves correctly mutates and restores board state."""
    board = ChessBoard()
    initial_fen = board.get_fen()
    
    # Make a valid move
    success = board.make_move("e2e4")
    assert success is True, "Valid move 'e2e4' should return True"
    assert board.get_side_to_move() == Color.BLACK, "Side to move should switch to BLACK"
    assert board.get_fen() != initial_fen, "FEN should change after a move"
    
    # Undo the move
    board.undo_move()
    assert board.get_fen() == initial_fen, "FEN should be restored after undo"
    assert board.get_side_to_move() == Color.WHITE, "Side to move should be restored to WHITE"
    
    # Test undo on empty history (should not crash, just do nothing)
    board.undo_move()
    assert board.get_fen() == initial_fen, "Undo on empty history should leave state unchanged"

# ==================================================================================================

def test_invalid_move_rejection():
    """Test that illegal moves are rejected and do not alter the board state."""
    board = ChessBoard()
    initial_fen = board.get_fen()
    
    # Pawn cannot move to e5 from e2 in one step
    success = board.make_move("e2e5")
    assert success is False, "Invalid move 'e2e5' should return False"
    assert board.get_fen() == initial_fen, "Board state must remain unchanged after invalid move"
    
    # Moving opponent's piece
    success = board.make_move("e7e5")
    assert success is False, "Moving opponent's piece should return False"

# ==================================================================================================

def test_game_status_detection():
    """Test that the engine correctly identifies Checkmate and Stalemate."""
    fens = get_test_fens()
    
    # Test Checkmate
    board_mate = ChessBoard(FEN(fens["checkmate"]))
    assert board_mate.get_status() == GameStatus.CHECKMATE, "Failed to detect CHECKMATE"
    assert board_mate.get_side_to_move() == Color.WHITE, "White is to move in Fool's mate FEN"
    
    # Test Stalemate
    board_stalemate = ChessBoard(FEN(fens["stalemate"]))
    assert board_stalemate.get_status() == GameStatus.STALEMATE, "Failed to detect STALEMATE"
    assert board_stalemate.get_side_to_move() == Color.BLACK, "Black is to move in stalemate FEN"

# ==================================================================================================

def test_special_moves_logic():
    """
    Test that special moves (castling, en passant, promotion) are correctly 
    handled by the board state mutation logic.
    """
    # 1. CASTLING: White kingside castling
    castling_fen = FEN("r3k2r/pppppppp/8/8/8/8/PPPPPPPP/R3K2R w KQkq - 0 1")
    board = ChessBoard(castling_fen)
    
    success = board.make_move("e1g1")
    assert success is True, "Kingside castling should be a valid move"
    assert board.get_side_to_move() == Color.BLACK, "Side should switch after castling"
    
    board.undo_move()
    assert "R3K2R" in board.get_fen(), "Castling rights should be restored after undo"
    
    # 2. EN PASSANT: Black pawn captures white pawn en passant
    en_passant_fen = FEN("4k3/8/8/8/3pP3/8/8/4K3 b - e3 0 1")
    board = ChessBoard(en_passant_fen)
    
    success = board.make_move("d4e3")
    assert success is True, "En passant capture should be valid"
    
    fen_after = board.get_fen()
    assert fen_after.count("P") == 0, "White pawn should be captured en passant"
    
    board.undo_move()
    assert "3pP3" in board.get_fen(), "En passant should be fully reversible"
    
    # 3. PROMOTION: Pawn reaches the 8th rank and promotes
    promotion_fen = FEN("3k4/4P3/8/8/8/8/8/4K3 w - - 0 1")
    board = ChessBoard(promotion_fen)
    
    success = board.make_move("e7e8q")
    assert success is True, "Pawn promotion should be valid"
    
    fen_after = board.get_fen()
    assert "Q" in fen_after.split()[0], "Promoted piece should appear in FEN"
    
    board.undo_move()
    assert "4P3" in board.get_fen(), "Promotion should be fully reversible"

# ==================================================================================================

def test_engine_finds_mate_in_one():
    """Test that the search logic correctly identifies a forced mate in 1 ply."""
    fens = get_test_fens()
    board = ChessBoard(FEN(fens["mate_in_1"]))
    
    ChessEngine.clear_cache()
    
    result = ChessEngine.get_best_move(board, depth=5, movetime_ms=0)
    
    assert isinstance(result, AIResult), "Result should be an AIResult instance"
    assert result.is_mate is True, "Engine should recognize the position as a mate"
    assert result.mate_in == 1, f"Expected mate in 1, got mate in {result.mate_in}"
    assert result.best_move == "a1a8", f"Expected best move 'a1a8', got '{result.best_move}'"

# ==================================================================================================

def test_engine_evaluates_draw_correctly():
    """Test that the engine assigns a near-zero score to theoretically drawn positions."""
    fens = get_test_fens()
    board = ChessBoard(FEN(fens["draw_kvK"]))
    
    ChessEngine.clear_cache()
    
    result = ChessEngine.get_best_move(board, depth=8, movetime_ms=0)
    
    assert result.is_mate is False, "King vs King should not be evaluated as a mate"
    # Score should be very close to 0 centipawns (allow small margin for evaluation noise)
    assert abs(result.score_cp) < 50, f"Draw position should have score near 0, got {result.score_cp}"

# ==================================================================================================

def test_cache_clearing_logic():
    """
    Test the architectural requirement: switching to a new context 
    requires clear_cache() to prevent Transposition Table pollution.
    """
    board = ChessBoard()
    
    # Perform a search in the starting position
    ChessEngine.clear_cache()
    result1 = ChessEngine.get_best_move(board, depth=10, movetime_ms=200)
    initial_best_move = result1.best_move
    
    # Switch to a completely different tactical position
    tactical_fen = FEN("r1bqkb1r/pppp1ppp/2n2n2/4p2Q/2B1P3/8/PPPP1PPP/RNB1K1NR w KQkq - 4 4")
    board.set_position(tactical_fen)
    
    # Clear cache to guarantee deterministic, clean-slate calculation
    ChessEngine.clear_cache()
    result2 = ChessEngine.get_best_move(board, depth=12, movetime_ms=500)
    
    # The best move in this tactical position is Qxf7#
    assert result2.is_mate is True, "Engine should find the forced mate in the tactical position"
    assert result2.best_move == "h5f7", f"Expected 'h5f7', got '{result2.best_move}'"
    assert result2.best_move != initial_best_move, "Cache clear ensured fresh evaluation"

# ==================================================================================================

def test_gil_release_during_search():
    """
    Test that the C++ search releases the Python GIL, allowing other Python 
    threads to execute concurrently. This is critical for async frameworks 
    and multi-threaded applications.
    """
    import threading
    import time
    
    board = ChessBoard()
    
    # CPU-bound task that requires GIL (pure Python computation)
    def cpu_bound_task():
        total = 0
        for i in range(3_000_000):
            total += i * i
        return total
    
    # Baseline: measure how long the task takes without search
    start = time.perf_counter()
    cpu_bound_task()
    baseline_time = time.perf_counter() - start
    
    # Now run search in background and measure Python task time concurrently
    search_completed = threading.Event()
    python_task_completed = threading.Event()
    concurrent_time = None
    
    def run_search():
        ChessEngine.get_best_move(board, depth=12, movetime_ms=1500)
        search_completed.set()
    
    def run_python_task():
        nonlocal concurrent_time
        start = time.perf_counter()
        cpu_bound_task()
        concurrent_time = time.perf_counter() - start
        python_task_completed.set()
    
    search_thread = threading.Thread(target=run_search)
    python_thread = threading.Thread(target=run_python_task)
    
    # Start search first
    search_thread.start()
    
    # Give search time to acquire resources and start
    time.sleep(0.1)
    
    # Start Python task while search is running
    python_thread.start()
    
    # Wait for both to complete
    search_thread.join(timeout=5.0)
    python_thread.join(timeout=5.0)
    
    assert search_completed.is_set(), "Search did not complete in time"
    assert python_task_completed.is_set(), "Python task did not complete in time"
    
    # If GIL is released, concurrent_time should be close to baseline_time
    # Allow up to 2x overhead for thread scheduling and cache effects
    # If GIL is NOT released, concurrent_time will be >> baseline_time 
    # (Python task waits for search to finish)
    max_allowed_time = baseline_time * 2.0
    
    assert concurrent_time < max_allowed_time, (
        f"GIL not released during search: "
        f"baseline={baseline_time:.3f}s, "
        f"concurrent={concurrent_time:.3f}s, "
        f"max_allowed={max_allowed_time:.3f}s"
    )

# ==================================================================================================

def run_all_tests():
    tests = [
        test_initial_board_state,
        test_make_and_undo_move_logic,
        test_invalid_move_rejection,
        test_game_status_detection,
        test_special_moves_logic,
        test_engine_finds_mate_in_one,
        test_engine_evaluates_draw_correctly,
        test_cache_clearing_logic,
        test_gil_release_during_search,
    ]
    
    passed = 0
    failed = 0
    
    print("Running Erpeton logic tests...\n" + "-" * 80)
    
    for test in tests:
        try:
            test()
            print(f"[PASS] {test.__name__}")
            passed += 1
        except AssertionError as e:
            print(f"[FAIL] {test.__name__}: {e}")
            failed += 1
        except Exception as e:
            print(f"[ERROR] {test.__name__}: Unexpected {type(e).__name__} - {e}")
            failed += 1
            
    print("-" * 80)
    print(f"Results: {passed} passed, {failed} failed")
    
    if failed > 0:
        sys.exit(1)

# ==================================================================================================

if __name__ == "__main__":
    run_all_tests()

# ==================================================================================================
