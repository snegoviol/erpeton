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
# recipes/erpeton/setup.py
# ==================================================================================================

from pathlib import Path
from setuptools import setup, Extension
import pybind11

# ==================================================================================================

PACKAGE_ROOT = Path("src/erpeton")
STOCKFISH = PACKAGE_ROOT / "stockfish11"
SYZYGY = STOCKFISH / "syzygy"

sources = [
    str(PACKAGE_ROOT / "_core.cpp"),
    *[str(p) for p in STOCKFISH.glob("*.cpp")],
    str(SYZYGY / "tbprobe.cpp"),
]

# ==================================================================================================

extensions = [
    Extension(
        name="erpeton._core",
        sources=sources,
        include_dirs=[
            str(PACKAGE_ROOT),
            str(STOCKFISH),
            str(SYZYGY),
            pybind11.get_include(),
        ],
        language="c++",

        # --------------------------------------------------------------------------------------
        # Configuration 1: RELEASE BUILD (for production and benchmarking)
        # --------------------------------------------------------------------------------------
        extra_compile_args=[
            "-O3",                      # Maximum optimization level
            "-march=native",            # Use all CPU instructions available on the build machine
            "-DNDEBUG",                 # Disable assert() calls in C++ code
            "-DUSE_POPCNT",             # Use hardware POPCNT instruction for fast bit counting (bitboards)
            "-pthread",                 # POSIX threads support (Stockfish uses std::thread / std::mutex)
            "-fvisibility=hidden",      # Hide internal symbols from the shared library (reduces binary size)
            "-std=c++14",               # Enforce C++14 standard (compatible with SF11 and pybind11)
        ],
        extra_link_args=[
            "-pthread",                 # Link pthread library
        ],

        # # --------------------------------------------------------------------------------------
        # # Configuration 2: ASAN BUILD (for memory error detection)
        # # --------------------------------------------------------------------------------------
        # extra_compile_args=[
        #     "-O0",                      # Disable optimizations to preserve accurate stack traces
        #     "-g",                       # Include debug symbols
        #     "-fsanitize=address",       # Enable AddressSanitizer (heap/stack overflow, use-after-free)
        #     "-fno-omit-frame-pointer",  # Keep frame pointers for readable ASan reports
        #     "-pthread",                 # POSIX threads support
        #     "-std=c++14",               # Enforce C++14 standard
        # ],
        # extra_link_args=[
        #     "-fsanitize=address",       # Link ASan runtime
        #     "-g",                       # Include debug symbols in the binary
        #     "-pthread",                 # Link pthread library
        # ],
    )
]

# ==================================================================================================

setup(
    ext_modules=extensions,
)

# ==================================================================================================
