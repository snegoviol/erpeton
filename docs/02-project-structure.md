<!--    
    ================================================================================================
    
    Copyright (c) 2026 Ilya Snegov
    
    Dedicated to the public domain under the Creative Commons
    CC0 1.0 Universal Public Domain Dedication (the "Dedication").
    You may obtain a copy of the Dedication at
    
    https://creativecommons.org/publicdomain/zero/1.0/legalcode.en

    ================================================================================================
    docs/02-project-structure.md
    ================================================================================================
-->

# II. Detailed Project Structure

> *This document describes the logical organization of the Erpeton project.*

<!--    
    ================================================================================================
-->

## Repository Layout

```sh
erpeton/
├── README.md               # General project overview.
│
├── LICENSE.txt             # Licensing overview: states which license applies
│                           # to which files and to the conda package.
│
├── LICENSES/               # Full texts of all licenses used in the project.
│   │
│   ├── Apache-2.0.txt              # Apache License, Version 2.0.
│   │
│   ├── CC0-1.0.txt                 # Creative Commons CC0 1.0 Universal Public Domain Dedication.
│   │
│   ├── GPL-3.0-or-later.txt        # GNU General Public License v3.0 or later.
│   │
│   └── pybind11-BSD-3-Clause.txt   # pybind11's BSD 3-Clause License.
│
├── recipes/erpeton/        # Conda recipe for building and installing the project
│   │                       # as a dependency via `pixi build`.
│   │
│   ├── LICENSE.txt                 # Licensing notice shipped with the conda package.
│   │
│   ├── LICENSES/                   # License texts shipped with the conda package.
│   │   │
│   │   ├── Apache-2.0.txt              # Apache License, Version 2.0.
│   │   │
│   │   ├── CC0-1.0.txt                 # Creative Commons CC0 1.0 Universal Public Domain Dedication.
│   │   │
│   │   ├── GPL-3.0-or-later.txt        # GNU General Public License v3.0 or later.
│   │   │
│   │   └── pybind11-BSD-3-Clause.txt   # pybind11's BSD 3-Clause License.
│   │
│   ├── pyproject.toml              # Configuration for the Python package metadata.
│   │
│   ├── setup.py                    # Configuration for building the C++ extension.
│   │
│   ├── pixi.toml                   # Configuration for building this Python package
│   │                               # as a Conda package.
│   │
│   └── src/erpeton/                # All the source code of the `erpeton` library.
│       │
│       ├── __init__.py                 # Public Python API of the package.
│       │
│       ├── _core.cpp                   # Wrapper classes around Stockfish 11 and their
│       │                               # pybind11 bindings (the `erpeton._core` module).
│       │
│       ├── _core.pyi                   # Type stubs with signatures and docstrings for the
│       │                               # compiled `_core` module, so that IDEs and type
│       │                               # checkers can show hints and autocompletion.
│       │
│       ├── py.typed                    # Marker file (PEP 561) telling type checkers
│       │                               # that the package ships type information.
│       │
│       └── stockfish11/                # Bundled Stockfish 11 sources, including the Syzygy
│                                       # tablebase probing code. This is third-party code
│                                       # that was modified only minimally, so its internal
│                                       # structure is not described here; see the upstream
│                                       # Stockfish repository (commit of Stockfish 11):
│                                       # https://github.com/official-stockfish/Stockfish/tree/c3483fa9a7d7c0ffa9fcc32b467ca844cfb63790
│
├── tests/                  # Comprehensive test suite.
│   │
│   ├── test_erpeton.py             # Unit tests for the library.
│   │
│   ├── test_fuzz_performance.py    # Fuzzing performance tests.
│   │
│   └── test_asan_fuzz.py           # AddressSanitizer integration tests.
│
├── docs/                   # Technical documentation.
│   │
│   ├── README.md                   # Entry point: high-level overview and links
│   │                               # to all detailed documentation files.
│   │
│   ├── 01-dependencies.md          # Build-time and runtime environment requirements.
│   │
│   └── 02-project-structure.md     # Logical organization of the repository (you are here).
│
├── pixi.toml               # Pixi environment configuration for installing 
│                           # the project for development.
│
└── pixi.lock               # Fully resolved and reproducible dependency lockfile 
                            # for installing the project for development.
```

<!--    
    ================================================================================================
-->
