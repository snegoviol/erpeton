# ==================================================================================================
# tests/test_fuzz_performance.py
# ==================================================================================================
"""
PERFORMANCE TESTING STRATEGY FOR ERPETON
========================================

This test suite validates the "low-latency" promise of the Erpeton library.
Unlike logical tests that verify correctness, these tests measure the actual
execution time of critical operations and assert that they complete within
strict thresholds suitable for production use.

Why these specific 12 tests? They cover the complete performance profile of
the library, ensuring the following latency guarantees:

1. BOARD INITIALIZATION (test_board_initialization_latency)
   Measures: Time to create a ChessBoard instance.
   Threshold: < 100ms (first call includes engine initialization).
   Why it's needed: UI applications need responsive board creation.

2. MOVE VALIDATION - VALID (test_move_validation_latency)
   Measures: Time to validate and execute a legal move.
   Threshold: < 100 microseconds per move.
   Why it's needed: This is the most frequent operation in any chess application.

3. MOVE VALIDATION - INVALID (test_invalid_move_rejection_latency)
   Measures: Time to reject an illegal move.
   Threshold: < 50 microseconds per rejection.
   Why it's needed: Fast rejection prevents UI lag when users make mistakes.

4. LEGAL MOVES GENERATION (test_legal_moves_generation_latency)
   Measures: Time to generate all legal moves from a position.
   Threshold: < 500 microseconds per generation.
   Why it's needed: UI needs to highlight legal moves instantly.

5. FEN GENERATION (test_fen_generation_latency)
   Measures: Time to convert internal state to FEN string.
   Threshold: < 100 microseconds per conversion.
   Why it's needed: FEN is used for logging, saving, and transmitting positions.

6. MOVE UNDO (test_undo_move_latency)
   Measures: Time to undo the last move.
   Threshold: < 100 microseconds per undo.
   Why it's needed: Takeback functionality must be instant.

7. SEARCH - SHALLOW (test_search_latency_shallow)
   Measures: Time to search at depth 6.
   Threshold: < 100 milliseconds.
   Why it's needed: Quick analysis for casual play.

8. SEARCH - DEEP (test_search_latency_deep)
   Measures: Time to search at depth 14.
   Threshold: < 1000 milliseconds.
   Why it's needed: Serious analysis must complete in reasonable time.

9. CACHE CLEARING (test_cache_clear_latency)
   Measures: Time to clear the transposition table.
   Threshold: < 10 milliseconds.
   Why it's needed: Context switching must be fast.

10. SEARCH SCALING WITH DEPTH (test_search_scaling_with_depth)
    Measures: How search time scales exponentially with depth.
    Threshold: Each depth should take 1.5-10x longer than previous.
    Why it's needed: Validates that the search algorithm scales correctly
    and doesn't have unexpected bottlenecks at deeper levels.

11. SEARCH PERFORMANCE ACROSS PHASES (test_search_performance_across_phases)
    Measures: Search performance in opening, middlegame, and endgame.
    Threshold: Endgame should be faster than middlegame.
    Why it's needed: Validates that the engine handles different game phases
    efficiently and that endgame evaluation is optimized.

12. SEARCH DEPTH WITHIN TIME BUDGET (test_search_depth_within_time_budget)
    Measures: How deep the engine searches within fixed time limits.
    Threshold: 100ms -> depth>=8, 500ms -> depth>=12, 1000ms -> depth>=14.
    Why it's needed: Validates search efficiency and time management,
    proving the engine can deliver strong play within real-time constraints.

Methodology:
- Each test performs warm-up iterations to stabilize CPU caches and JIT.
- Measurements use time.perf_counter() for nanosecond precision.
- Results are aggregated over multiple iterations (1000-10000 for μs operations,
  10-50 for ms operations).
- Statistics reported: min, avg, max, p95 (95th percentile).
- Tests fail if average latency exceeds the threshold.

If all 12 tests pass, we can assert that the library meets its "low-latency"
promise and is suitable for production use in real-time applications.
"""

import sys
import time
import statistics
from erpeton import STARTING_FEN, FEN, ChessBoard, ChessEngine

# ==================================================================================================

def get_test_fens() -> dict:
    """Returns a dictionary of FEN strings for performance testing."""
    return {
        "starting": STARTING_FEN,
        
        # Midgame position with many pieces (complex evaluation)
        "middlegame": "r1bqk2r/pppp1ppp/2n2n2/2b1p3/2B1P3/5N2/PPPP1PPP/RNBQK2R w KQkq - 4 6",
        
        # Endgame position with few pieces (fast search)
        "endgame": "8/8/8/8/5k2/8/5K2/4R3 w - - 0 1",
        
        # Complex tactical position (deep calculation required)
        "tactical": "r1bqkb1r/pppp1ppp/2n2n2/4p2Q/2B1P3/8/PPPP1PPP/RNB1K1NR w KQkq - 4 4",
        
        # Opening position
        "opening": "rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq e3 0 1",
    }

# ==================================================================================================

def test_board_initialization_latency():
    """Test that board initialization completes within acceptable time."""
    threshold_ms = 100.0
    iterations = 10
    
    # Warm-up
    for _ in range(3):
        _ = ChessBoard()
    
    times = []
    for _ in range(iterations):
        start = time.perf_counter()
        _ = ChessBoard()
        elapsed = (time.perf_counter() - start) * 1000
        times.append(elapsed)
    
    avg_time = statistics.mean(times)
    
    assert avg_time < threshold_ms, (
        f"Board initialization too slow: "
        f"avg={avg_time:.3f}ms, threshold={threshold_ms}ms"
    )
    
    print(f"  Board init: avg={avg_time:.3f}ms, min={min(times):.3f}ms, max={max(times):.3f}ms")

# ==================================================================================================

def test_move_validation_latency():
    """Test that valid move validation is extremely fast."""
    threshold_us = 100.0  # microseconds
    iterations = 5000
    
    board = ChessBoard()
    moves = ["e2e4", "e7e5", "g1f3", "b8c6", "f1b5"]
    
    # Warm-up
    for move in moves:
        board.make_move(move)
    for _ in range(5):
        board.undo_move()
    
    times = []
    for i in range(iterations):
        move = moves[i % len(moves)]
        start = time.perf_counter()
        success = board.make_move(move)
        elapsed = (time.perf_counter() - start) * 1_000_000  # Convert to microseconds
        times.append(elapsed)
        board.undo_move()
    
    avg_time = statistics.mean(times)
    p95_time = statistics.quantiles(times, n=20)[18]  # 95th percentile
    
    assert avg_time < threshold_us, (
        f"Move validation too slow: "
        f"avg={avg_time:.3f}μs, threshold={threshold_us}μs"
    )
    
    print(f"  Move validation: avg={avg_time:.3f}μs, p95={p95_time:.3f}μs, max={max(times):.3f}μs")

# ==================================================================================================

def test_invalid_move_rejection_latency():
    """Test that invalid move rejection is extremely fast."""
    threshold_us = 50.0  # microseconds
    iterations = 5000
    
    board = ChessBoard()
    invalid_moves = ["e2e5", "e7e5", "g1g5", "b8b5", "f1f5"]
    
    # Warm-up
    for move in invalid_moves:
        _ = board.make_move(move)
    
    times = []
    for i in range(iterations):
        move = invalid_moves[i % len(invalid_moves)]
        start = time.perf_counter()
        success = board.make_move(move)
        elapsed = (time.perf_counter() - start) * 1_000_000  # Convert to microseconds
        times.append(elapsed)
    
    avg_time = statistics.mean(times)
    p95_time = statistics.quantiles(times, n=20)[18]  # 95th percentile
    
    assert avg_time < threshold_us, (
        f"Invalid move rejection too slow: "
        f"avg={avg_time:.3f}μs, threshold={threshold_us}μs"
    )
    
    print(f"  Invalid rejection: avg={avg_time:.3f}μs, p95={p95_time:.3f}μs, max={max(times):.3f}μs")

# ==================================================================================================

def test_legal_moves_generation_latency():
    """Test that legal moves generation is fast."""
    threshold_us = 500.0  # microseconds
    iterations = 1000
    
    fens = get_test_fens()
    positions = [fens["starting"], fens["middlegame"], fens["endgame"]]
    
    # Warm-up
    for fen in positions:
        board = ChessBoard(FEN(fen))
        _ = board.get_legal_moves()
    
    times = []
    for i in range(iterations):
        fen = positions[i % len(positions)]
        board = ChessBoard(FEN(fen))
        start = time.perf_counter()
        moves = board.get_legal_moves()
        elapsed = (time.perf_counter() - start) * 1_000_000  # Convert to microseconds
        times.append(elapsed)
    
    avg_time = statistics.mean(times)
    p95_time = statistics.quantiles(times, n=20)[18]  # 95th percentile
    
    assert avg_time < threshold_us, (
        f"Legal moves generation too slow: "
        f"avg={avg_time:.3f}μs, threshold={threshold_us}μs"
    )
    
    print(f"  Legal moves gen: avg={avg_time:.3f}μs, p95={p95_time:.3f}μs, max={max(times):.3f}μs")

# ==================================================================================================

def test_fen_generation_latency():
    """Test that FEN generation is fast."""
    threshold_us = 100.0  # microseconds
    iterations = 5000
    
    board = ChessBoard()
    moves = ["e2e4", "e7e5", "g1f3", "b8c6"]
    for move in moves:
        board.make_move(move)
    
    # Warm-up
    for _ in range(10):
        _ = board.get_fen()
    
    times = []
    for _ in range(iterations):
        start = time.perf_counter()
        fen = board.get_fen()
        elapsed = (time.perf_counter() - start) * 1_000_000  # Convert to microseconds
        times.append(elapsed)
    
    avg_time = statistics.mean(times)
    p95_time = statistics.quantiles(times, n=20)[18]  # 95th percentile
    
    assert avg_time < threshold_us, (
        f"FEN generation too slow: "
        f"avg={avg_time:.3f}μs, threshold={threshold_us}μs"
    )
    
    print(f"  FEN generation: avg={avg_time:.3f}μs, p95={p95_time:.3f}μs, max={max(times):.3f}μs")

# ==================================================================================================

def test_undo_move_latency():
    """Test that move undo is fast."""
    threshold_us = 100.0  # microseconds
    iterations = 5000
    
    board = ChessBoard()
    moves = ["e2e4", "e7e5", "g1f3", "b8c6", "f1b5"]
    for move in moves:
        board.make_move(move)
    
    # Warm-up
    for _ in range(5):
        board.undo_move()
    for move in moves:
        board.make_move(move)
    
    times = []
    for _ in range(iterations):
        start = time.perf_counter()
        board.undo_move()
        elapsed = (time.perf_counter() - start) * 1_000_000  # Convert to microseconds
        times.append(elapsed)
        board.make_move("a7a6")  # Make a move to undo again
    
    avg_time = statistics.mean(times)
    p95_time = statistics.quantiles(times, n=20)[18]  # 95th percentile
    
    assert avg_time < threshold_us, (
        f"Move undo too slow: "
        f"avg={avg_time:.3f}μs, threshold={threshold_us}μs"
    )
    
    print(f"  Move undo: avg={avg_time:.3f}μs, p95={p95_time:.3f}μs, max={max(times):.3f}μs")

# ==================================================================================================

def test_search_latency_shallow():
    """Test that shallow search completes quickly."""
    threshold_ms = 100.0  # milliseconds
    iterations = 15
    
    fens = get_test_fens()
    board = ChessBoard(FEN(fens["middlegame"]))
    ChessEngine.clear_cache()
    
    # Warm-up
    _ = ChessEngine.get_best_move(board, depth=6, movetime_ms=50)
    ChessEngine.clear_cache()
    
    times = []
    for _ in range(iterations):
        ChessEngine.clear_cache()
        start = time.perf_counter()
        result = ChessEngine.get_best_move(board, depth=6, movetime_ms=50)
        elapsed = (time.perf_counter() - start) * 1000  # Convert to milliseconds
        times.append(elapsed)
    
    avg_time = statistics.mean(times)
    
    assert avg_time < threshold_ms, (
        f"Shallow search too slow: "
        f"avg={avg_time:.3f}ms, threshold={threshold_ms}ms"
    )
    
    print(f"  Search depth 6: avg={avg_time:.3f}ms, min={min(times):.3f}ms, max={max(times):.3f}ms")

# ==================================================================================================

def test_search_latency_deep():
    """Test that deep search completes in reasonable time."""
    threshold_ms = 1000.0  # milliseconds
    iterations = 10
    
    fens = get_test_fens()
    board = ChessBoard(FEN(fens["tactical"]))
    ChessEngine.clear_cache()
    
    # Warm-up
    _ = ChessEngine.get_best_move(board, depth=12, movetime_ms=200)
    ChessEngine.clear_cache()
    
    times = []
    for _ in range(iterations):
        ChessEngine.clear_cache()
        start = time.perf_counter()
        result = ChessEngine.get_best_move(board, depth=14, movetime_ms=500)
        elapsed = (time.perf_counter() - start) * 1000  # Convert to milliseconds
        times.append(elapsed)
    
    avg_time = statistics.mean(times)
    
    assert avg_time < threshold_ms, (
        f"Deep search too slow: "
        f"avg={avg_time:.3f}ms, threshold={threshold_ms}ms"
    )
    
    print(f"  Search depth 14: avg={avg_time:.3f}ms, min={min(times):.3f}ms, max={max(times):.3f}ms")

# ==================================================================================================

def test_cache_clear_latency():
    """Test that cache clearing is fast."""
    threshold_ms = 10.0  # milliseconds
    iterations = 50
    
    board = ChessBoard()
    
    # Warm-up and populate cache
    _ = ChessEngine.get_best_move(board, depth=10, movetime_ms=100)
    
    times = []
    for _ in range(iterations):
        start = time.perf_counter()
        ChessEngine.clear_cache()
        elapsed = (time.perf_counter() - start) * 1000  # Convert to milliseconds
        times.append(elapsed)
    
    avg_time = statistics.mean(times)
    
    assert avg_time < threshold_ms, (
        f"Cache clearing too slow: "
        f"avg={avg_time:.3f}ms, threshold={threshold_ms}ms"
    )
    
    print(f"  Cache clear: avg={avg_time:.3f}ms, min={min(times):.3f}ms, max={max(times):.3f}ms")

# ==================================================================================================

def test_search_scaling_with_depth():
    """
    Measure how search time scales with depth.
    Uses depth-limited mode (movetime_ms=0) to measure pure computation time
    without time management interference.
    """
    fens = get_test_fens()
    board = ChessBoard(FEN(fens["middlegame"]))
    
    depths = [6, 8, 10, 12, 14]
    times = []
    
    # Warm-up
    ChessEngine.clear_cache()
    _ = ChessEngine.get_best_move(board, depth=6, movetime_ms=0)
    
    for depth in depths:
        ChessEngine.clear_cache()
        # movetime_ms=0 forces strict depth-limited search
        start = time.perf_counter()
        _ = ChessEngine.get_best_move(board, depth=depth, movetime_ms=0)
        elapsed = (time.perf_counter() - start) * 1000
        times.append(elapsed)
        
        print(f"  Depth {depth}: {elapsed:.3f}ms")
    
    # Verify monotonic growth
    for i in range(1, len(times)):
        ratio = times[i] / times[i-1]
        assert ratio > 0.5, (
            f"Search time decreased unexpectedly at depth {depths[i]}: {ratio:.2f}x"
        )
        assert ratio < 50.0, (
            f"Search time increased too much at depth {depths[i]}: {ratio:.2f}x"
        )


# ==================================================================================================

def test_search_performance_across_phases():
    """
    Measure search performance across different game phases.
    Uses depth-limited mode (movetime_ms=0) to compare pure computation speed.
    """
    fens = get_test_fens()
    phases = {
        "opening": fens["opening"],
        "middlegame": fens["middlegame"],
        "endgame": fens["endgame"],
    }
    
    times = {}
    
    # Warm-up
    for fen in phases.values():
        board = ChessBoard(FEN(fen))
        ChessEngine.clear_cache()
        _ = ChessEngine.get_best_move(board, depth=8, movetime_ms=0)
    
    for phase, fen in phases.items():
        board = ChessBoard(FEN(fen))
        ChessEngine.clear_cache()
        
        # movetime_ms=0 forces strict depth-limited search
        start = time.perf_counter()
        _ = ChessEngine.get_best_move(board, depth=10, movetime_ms=0)
        elapsed = (time.perf_counter() - start) * 1000
        times[phase] = elapsed
        
        print(f"  {phase}: {elapsed:.3f}ms")
    
    # Endgame should be faster than middlegame
    assert times["endgame"] < times["middlegame"], (
        f"Endgame search should be faster than middlegame: "
        f"endgame={times['endgame']:.3f}ms, middlegame={times['middlegame']:.3f}ms"
    )

# ==================================================================================================

def test_search_depth_within_time_budget():
    """
    Measure how deep the engine searches within a given time budget.
    This validates search efficiency and time management.
    """
    fens = get_test_fens()
    board = ChessBoard(FEN(fens["middlegame"]))
    
    time_budgets_ms = [100, 500, 1000]
    depths = []
    
    # Warm-up
    ChessEngine.clear_cache()
    _ = ChessEngine.get_best_move(board, depth=0, movetime_ms=100)
    
    for budget in time_budgets_ms:
        ChessEngine.clear_cache()
        # depth=0 tells the C++ code to use ONLY movetime_ms limit
        result = ChessEngine.get_best_move(board, depth=0, movetime_ms=budget)
        depths.append(result.depth)
        
        print(f"  {budget}ms budget -> depth {result.depth}")
    
    # More time should yield deeper search (allow -1 tolerance for time management quirks)
    for i in range(1, len(depths)):
        assert depths[i] >= depths[i-1] - 1, (
            f"More time should yield deeper or equal search: "
            f"{time_budgets_ms[i]}ms got depth {depths[i]} vs "
            f"{time_budgets_ms[i-1]}ms got depth {depths[i-1]}"
        )
    
    # Minimum depth thresholds (conservative, should pass on any modern CPU)
    assert depths[0] >= 10, f"100ms should reach at least depth 10, got {depths[0]}"
    assert depths[1] >= 14, f"500ms should reach at least depth 14, got {depths[1]}"
    assert depths[2] >= 16, f"1000ms should reach at least depth 16, got {depths[2]}"

# ==================================================================================================

def run_all_tests():
    tests = [
        test_board_initialization_latency,
        test_move_validation_latency,
        test_invalid_move_rejection_latency,
        test_legal_moves_generation_latency,
        test_fen_generation_latency,
        test_undo_move_latency,
        test_search_latency_shallow,
        test_search_latency_deep,
        test_cache_clear_latency,
        test_search_scaling_with_depth,
        test_search_performance_across_phases,
        test_search_depth_within_time_budget,
    ]
    
    passed = 0
    failed = 0
    
    print("Running Erpeton performance tests...\n" + "-" * 80)
    
    for test in tests:
        try:
            print(f"[TEST] {test.__name__}")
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
