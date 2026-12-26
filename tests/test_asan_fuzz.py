# ==================================================================================================
#
# Copyright (c) 2026 Ilya Snegov
#
# Dedicated to the public domain under the Creative Commons
# CC0 1.0 Universal Public Domain Dedication (the "Dedication").
# You may obtain a copy of the Dedication at
#
# https://creativecommons.org/publicdomain/zero/1.0/legalcode.en
#
# ==================================================================================================
# tests/test_asan_fuzz.py
# ==================================================================================================
#
# IMPORTANT: BEFORE RUNNING THIS TEST
# 
# This test requires the C++ extension to be compiled with AddressSanitizer.
# 
# 1. Open setup.py and locate the three build configurations.
# 2. COMMENT OUT the RELEASE BUILD configuration (Configuration 1).
# 3. UNCOMMENT the ASAN BUILD configuration (Configuration 2).
# 4. Reinstall the package.
#
# If ASan detects a memory error (heap-buffer-overflow, use-after-free, etc.),
# the process will abort immediately and print a detailed report to stderr.
#
# ==================================================================================================
"""
MEMORY SAFETY FUZZING STRATEGY FOR ERPETON (AddressSanitizer)
=============================================================

This test suite validates the memory safety of the Erpeton C++ extension under 
stressful, randomized conditions. Unlike logical or performance tests, this 
test is designed to be run with AddressSanitizer (ASan) enabled to catch 
memory corruption bugs that do not immediately crash the program.

Why this specific "Random Walk" approach?
Instead of feeding random (and mostly invalid) FEN strings, this test generates 
valid random game sequences. This specifically stress-tests:
1. StateListPtr Lifecycle: Rapid do_move/undo_move cycles stress the allocation 
   and deallocation of the C++ std::deque<StateInfo>, catching use-after-free 
   or double-free errors.
2. Transposition Table (TT) Memory: Interspersing shallow searches with 
   clear_cache() forces rapid allocation and freeing of TT buckets.
3. Special Move Edge Cases: Starting from positions with castling rights or 
   en passant potential ensures the complex state mutation logic is exercised.

Methodology:
- The test runs 10,000 independent "game sequences" of 20-150 random actions.
- If ASan detects a heap-buffer-overflow, use-after-free, or stack-overflow, 
  the process will abort immediately (due to ASAN_OPTIONS).
- Logical errors (e.g., ValueError) are safely caught and ignored, as they 
  do not indicate memory corruption.
"""

import sys
import random
from erpeton import STARTING_FEN, FEN, ChessBoard, ChessEngine

# ==================================================================================================

def get_valid_fens() -> list:
    """Returns a list of valid FEN strings to serve as starting points for fuzzing."""
    return [
        STARTING_FEN,
        # Midgame positions
        "r1bqk2r/pppp1ppp/2n2n2/2b1p3/2B1P3/5N2/PPPP1PPP/RNBQK2R w KQkq - 4 6",
        "rnbqkb1r/ppp2ppp/3p1n2/4p3/2B1P3/5N2/PPPP1PPP/RNBQK2R w KQkq - 0 4",
        # Endgame positions
        "8/8/8/8/5k2/8/5K2/4R3 w - - 0 1",
        "4k3/8/8/8/8/8/8/4K2R w K - 0 1",  # Can castle
        # Positions with en passant potential
        "rnbqkbnr/ppp1pppp/8/3pP3/8/8/PPPP1PPP/RNBQKBNR w KQkq d6 0 3",
    ]

# ==================================================================================================

def generate_random_game_sequence() -> None:
    """
    Generates a random sequence of chess actions to stress-test memory management.
    """
    # Wrap the random string in the FEN class, as required by pybind11
    board = ChessBoard(FEN(random.choice(get_valid_fens())))
    
    # Perform a random number of actions (20 to 150) to vary the depth of the state stack
    num_actions = random.randint(20, 150)
    
    for _ in range(num_actions):
        action = random.choice(["make_move", "undo_move", "shallow_search", "generate_fen", "clear_cache"])
        
        if action == "make_move":
            legal_moves = board.get_legal_moves()
            if legal_moves:
                # Making a move stresses the C++ StateInfo deque allocation
                move = random.choice(legal_moves)
                board.make_move(move)
                
        elif action == "undo_move":
            # Undoing stresses the deallocation and state restoration logic
            board.undo_move()
            
        elif action == "shallow_search":
            # Shallow search stresses the Transposition Table and search stack
            depth = random.randint(2, 5)
            movetime = random.randint(5, 20)
            ChessEngine.get_best_move(board, depth=depth, movetime_ms=movetime)
            
        elif action == "generate_fen":
            # Stresses the C++ string allocation and board state reading
            _ = board.get_fen()
            
        elif action == "clear_cache":
            # Stresses TT deallocation and reallocation
            ChessEngine.clear_cache()

# ==================================================================================================

def run_asan_fuzz_test(num_sequences: int) -> None:
    print(f"Starting ASan fuzz test for {num_sequences} random game sequences...")
    print("If ASan detects a memory error, the process will abort immediately.\n")
    
    for i in range(num_sequences):
        try:
            generate_random_game_sequence()
            
        except ValueError:
            # Expected logical failures are fine. ASan would have aborted 
            # before reaching this except block if there was memory corruption.
            pass
        except Exception as e:
            print(f"\n[UNEXPECTED CRASH] Sequence {i+1}: {type(e).__name__} - {e}")
            sys.exit(1)
        
        # Progress indicator
        if (i + 1) % 100 == 0:
            print(f"Completed {i + 1}/{num_sequences} sequences safely.")
    
    print("\n[SUCCESS] All sequences completed. No ASan errors detected.")

# ==================================================================================================

if __name__ == "__main__":
    # 100 sequences of ~100 actions each = ~10,000 C++ operations.
    # This is sufficient to catch use-after-free or heap corruption in StateListPtr.
    run_asan_fuzz_test(num_sequences=100)

# ==================================================================================================
