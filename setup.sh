#!/bin/bash
# Builds the baker and painter on a Mac or on Linux. Linux needs clang, and python3 with numpy, Pillow and manifold3d.
set -e; cd "$(dirname "$0")"; mkdir -p build
python3 -c "import numpy,PIL,manifold3d" || pip install numpy pillow manifold3d
F="-O3 -ffast-math -std=c++17 -pthread $EXTRA"
clang++ $F -fno-finite-math-only -include array -include string src/bake.cpp -o build/bake
clang++ $F src/paint.cpp -o build/paint
echo ready
