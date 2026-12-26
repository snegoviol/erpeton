<!--    
    ================================================================================================
    
    Copyright (c) 2026 Ilya Snegov
    
    Dedicated to the public domain under the Creative Commons
    CC0 1.0 Universal Public Domain Dedication (the "Dedication").
    You may obtain a copy of the Dedication at
    
    https://creativecommons.org/publicdomain/zero/1.0/legalcode.en

    ================================================================================================
    docs/01-dependencies.md
    ================================================================================================
-->

# I. Dependencies Overview

> *This document describes the runtime and build dependencies required by the Erpeton project.*

<!--    
    ================================================================================================
-->

## System Dependencies

| Dependency | Source | What it is | Role in the project |
| :--------- | :----- | :--------- | :------------------ |
| `Pixi`     | [prefix‑dev/pixi](https://github.com/prefix-dev/pixi) | Package and environment manager | 1. Resolves and installs both conda and PyPI dependencies. <br>2. Manages the project's virtual environment and lockfile. |

<!--    
    ================================================================================================
-->

## Pixi Dependencies

| Dependency | Source | What it is | Role in the project |
| :--------- | :----- | :--------- | :------------------ |
| `CPython`  | [conda‑forge/python](https://prefix.dev/channels/conda-forge/packages/python) | The reference implementation of the Python programming language | Executes the high-level Python API and provides the native C-API required to load and execute the compiled C++ `.so` extension. |
| `pybind11` | [conda‑forge/pybind11](https://prefix.dev/channels/conda-forge/packages/pybind11) | A lightweight header-only library that exposes C++ types and functions to Python | Provides the headers used to write the Python bindings in `_core.cpp`, which connect the Stockfish-based C++ engine code to the Python API. |
| C++ compiler | [conda‑forge/cxx-compiler](https://prefix.dev/channels/conda-forge/packages/cxx-compiler) | A generic way to obtain the system C++ compiler used by conda-forge to compile its ecosystem, guaranteeing ABI compatibility with installed conda packages. | Compiles the C++ code (the pybind11 bindings, the Stockfish 11 sources and the Syzygy tablebase probing code) into a native shared library (`.so`). |
| `Setuptools` | [conda‑forge/setuptools](https://prefix.dev/channels/conda-forge/packages/setuptools) | The standard build system for Python packages, particularly optimized for compiling and distributing C/C++ extensions. | Orchestrates the compilation of the C++ source code into the native shared library (`.so`) and handles its correct installation into the Python environment, ensuring seamless integration and execution out of the box. |

<!--    
    ================================================================================================
-->
