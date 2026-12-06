#!/usr/bin/env bash
set -euo pipefail

cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
mkdir -p sandbox

emcc metrics.c -std=c11 -O2 -Wall -Wextra -Werror --no-entry \
  -sWASM=1 -sMODULARIZE=1 -sEXPORT_ES6=1 -sENVIRONMENT=web \
  -sEXPORTED_FUNCTIONS=_malloc,_free \
  -sEXPORTED_RUNTIME_METHODS=ccall,cwrap,HEAP32 \
  -o metrics.js

emcc metrics.c -std=c11 -O2 -Wall -Wextra -Werror -DMETRICS_SANDBOX \
  -sWASM=1 -o sandbox/metrics.html

printf 'Built metrics.js, metrics.wasm, and the Emscripten sandbox.\n'
