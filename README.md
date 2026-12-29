<!--    
    ================================================================================================
    
    Copyright (c) 2026 Ilya Snegov
    
    Dedicated to the public domain under the Creative Commons
    CC0 1.0 Universal Public Domain Dedication (the "Dedication").
    You may obtain a copy of the Dedication at
    
    https://creativecommons.org/publicdomain/zero/1.0/legalcode.en

    ================================================================================================
    README.md
    ================================================================================================
-->

# Erpeton

> *A production-oriented Python chess engine module based on Stockfish 11, focused on providing 
low-latency move validation and classical search-based best-move selection.*

[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-blue.svg)](#license)
[![License: CC0-1.0](https://img.shields.io/badge/License-CC0--1.0-blue.svg)](#license)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/License-GPL--3.0--or--later-orange.svg)](#license)
[![License: BSD-3-Clause](https://img.shields.io/badge/License-BSD--3--Clause-blue.svg)](#license)

<!--    
    ================================================================================================
-->

## Performance

**Configuration**

| | |
| :-------------------------- | :--------------------------------------- |
| **CPU**                     | `AMD Ryzen 7 5800H with Radeon Graphics` |
| **Operating system**        | `Ubuntu 26.04`                           |
| **Kernel**                  | `Linux 7.0.0`                            |
| **C standard library**      | `Glibc 2.43`                             |
| **Python implementation**   | `CPython 3.15.2`                         |
| **C++ compiler**            | `GCC 15.3.0`                             |
| **Search threads**          | `1`                                      |
| **Transposition table**     | `16 MB`                                  |

**Results**

| | |
| :-------------------------------------------------- | :-------------------- |
| **Move validation and execution**                   | $0.64\ \mu\text{s}$   |
| **Legal moves generation**                          | $1.29\ \mu\text{s}$   |
| **Search to depth 10 (middlegame)**                 | $28.8\ \text{ms}$     |
| **Depth reached within a $100\ \text{ms}$ budget**  | 13                    |
| **Depth reached within a $1000\ \text{ms}$ budget** | 17                    |

> **Want more details?**  
> For the full technical documentation — dependencies, detailed project structure, and performance 
> benchmarks with methodology — see [the documentation](./docs/README.md).

<!--    
    ================================================================================================
-->

## Project Structure at a Glance

```sh
erpeton/
├── README.md           # General project overview (you are here).
│
├── LICENSE.txt         # Licensing overview: states which license applies
│                       # to which files and to the conda package.
│
├── LICENSES/           # Full texts of all licenses used in the project.
│
├── recipes/erpeton/    # Conda recipe for building and installing the project
│                       # as a dependency via `pixi build`.
│
├── tests/              # Comprehensive test suite.
│
├── docs/               # Comprehensive technical documentation.
│
├── pixi.toml           # Pixi environment configuration for installing the project
│                       # for development.
│
└── pixi.lock           # Fully resolved and reproducible dependency lockfile for
                        # installing the project for development.
```

<!--    
    ================================================================================================
-->

## Installation as a Dependency

### I. Prerequisites

| **Parameter**               | **Value**                                |
| :-------------------------- | :--------------------------------------- |
| **Operating system**        | `GNU/Linux`-based                        |
| **Package management tool** | `Pixi` with `pixi-build` feature enabled |

> **Note on supported platforms:**  
> The package contains a C++ extension that is compiled on your machine during installation. 
> The development and testing were carried out on the environment described in 
> [Installation for Development](#installation-for-development), i.e. on `x86_64` `GNU/Linux`; 
> this is the only platform where the build is verified.  
> As a consequence:
> - **The built package is machine-specific.**  
> It is compiled with `-march=native`, so it may use any instruction set available on the CPU 
> of the build machine. It is also tied to the operating system and Python version it was built for.
> - **Building on Windows is not supported.**  
> The build configuration uses flags specific to the GCC and Clang toolchains that the MSVC toolchain 
> does not understand, and POSIX threads are not natively available there.
> - **Building on `GNU/Linux` on ARM and on macOS is untested.**  
> Since these are POSIX systems with GCC or Clang toolchains, the package should compile there in 
> principle, but no tests have been carried out, and manual changes to the build configuration may be required.

<!--    
    ================================================================================================
-->

### II. Runtime Dependencies

The following dependencies are automatically installed when installing the package. Manual installation is not required. However, the versions available in the project environment must satisfy the specified constraints.

| **Dependency** | **Version requirement** |
| :------------- | :---------------------- |
| **`CPython`**  | >= 3.15.2, < 3.16.0     |

<!--    
    ================================================================================================
-->

### III. Adding the package

To install `erpeton`, run:

```sh
pixi add \
    --git https://github.com/snegoviol/erpeton \
    --subdirectory recipes/erpeton \
    erpeton
```

<!--    
    ================================================================================================
-->

### IV. Usage

Once the package is installed, you can start using it in your project. Basic usage examples are provided in the module's built-in documentation, which you can view in one of two ways:

- To view it directly in the terminal, run:

    ```sh
    pixi run python -c "import erpeton; help(erpeton)"
    ```

- To view it directly in the source code, refer to the [`recipes/erpeton/src/erpeton/__init__.py`](recipes/erpeton/src/erpeton/__init__.py).

<!--    
    ================================================================================================
-->

## Installation for Development

### I. Prerequisites

| **Parameter**               | **Value**      |
| :-------------------------- | :------------- |
| **CPU architecture**        | `x86_64`       |
| **Operating system**        | `Ubuntu 26.04` |
| **Kernel**                  | `Linux 7.0.0`  |
| **C standard library**      | `Glibc 2.43`   |
| **Package management tool** | `Pixi 0.87.0`  |

> **Note on the strictness of the prerequisites:**  
> These are not strict requirements for running the code in general, but rather the requirements 
> for reproducing the environment in which the code was developed and, as a consequence, in which 
> it is guaranteed to run out of the box. Alternative setups are possible but may require manual 
> configuration.

> **Note on obtaining the baseline environment:**  
> - **CPU architecture:** this is a hardware requirement, so it can not be satisfied by downloading 
> or installing anything. Just use a computer whose processor supports the `x86_64` 
> (a.k.a. `amd64`) architecture.  
> - **Operating system, Kernel, C standard library:** these are software requirements, so they 
> can be satisfied simply by installing [Ubuntu 26.04](https://releases.ubuntu.com/resolute/), which 
> ships `Glibc 2.43` and `Linux`. The kernel version on your machine may differ, since it changes 
> with system updates. This is generally not a concern: `Linux` strives to keep its system call 
> interface backward compatible, and this package and its dependencies are user-space code that 
> talks to the kernel through `Glibc`.
> - **Package management tool:** this is a software requirement, so it can be satisfied simply by 
> installing [Pixi](https://pixi.prefix.dev/latest/installation/). The default installer fetches the 
> latest release. To get the exact version from the table, either pass it to the installer:
>
>   ```sh
>   curl -fsSL https://pixi.sh/install.sh | PIXI_VERSION=v0.87.0 bash
>   ```
>
>   or, if Pixi is already installed, update (or downgrade) it to that exact version:
>
>   ```sh
>   pixi self-update --version 0.87.0
>   ```

<!--    
    ================================================================================================
-->

### II. Setup

1. **Clone the repository**

    ```sh
    git clone https://github.com/snegoviol/erpeton.git
    cd erpeton
    ```

2. **Install dependencies**

    ```sh
    pixi install
    ```

3. **Activate environment**

    ```sh
    pixi shell
    ```

<!--    
    ================================================================================================
-->

### III. Next Steps

Once the environment is activated, you are ready to develop. You can:

- Import and use the high-level `ChessBoard` and `ChessEngine` classes in Python applications.
- Modify the C++ core or `pybind11` bindings to extend functionality.
- Run logical tests, performance benchmarks, and ASan sanitizer checks via `pixi run`.
- Integrate the engine into chess UIs, analysis backends, or training pipelines.

<!--    
    ================================================================================================
-->

## Why «Erpeton»?

The name refers to the [tentacled snake (*Erpeton tentaculatum*)](https://en.wikipedia.org/wiki/Tentacled_snake), an aquatic Southeast Asian snake whose diet consists exclusively of fish. It hunts by ambush: it triggers a fish’s escape reflex and strikes where it expects the fish’s head to be, rather than where the fish currently is.

- **A snake-themed Python project.**  
Python projects are often named after snakes — for example, [Anaconda](https://github.com/conda/conda), [Mamba](https://github.com/mamba-org/mamba), and [Rattler](https://github.com/prefix-dev/rattler-build). *Erpeton* follows that tradition.

- **Fast by design.**  
Like the tentacled snake, *Erpeton* is built for a rapid strike. Its engine is implemented entirely in C++ and exposed to Python through pybind11, keeping move validation and best-move selection low-latency.

- **It hunts Stockfish.**  
*Erpeton* is based on Stockfish 11. In the spirit of the tentacled snake’s fish-based diet, the module can be said to "eat Stockfish": it builds on the engine and adapts it into a production-oriented Python chess engine module.

<!--    
    ================================================================================================
-->

## License

Each file in this repository is licensed under one of the following licenses:

- [Apache License, Version 2.0](LICENSES/Apache-2.0.txt),
- [Creative Commons CC0 1.0 Universal](LICENSES/CC0-1.0.txt),
- [GNU General Public License v3.0 or later](LICENSES/GPL-3.0-or-later.txt).

The applicable license is stated in the header comment of each file. 

The `erpeton` conda package, built from the [corresponding recipe](recipes/erpeton), is licensed 
under all of the licenses above, as well as [pybind11's BSD 3-Clause License](LICENSES/pybind11-BSD-3-Clause.txt).
See [LICENSE.txt](LICENSE.txt) for details.

<!--    
    ================================================================================================
-->
