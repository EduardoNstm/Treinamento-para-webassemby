#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"

em++ metrics.cpp -std=c++17 -O2 -Wall -Wextra -Werror --no-entry \
  -sMODULARIZE=1 -sEXPORT_ES6=1 -sENVIRONMENT=web -sABORTING_MALLOC=0 \
  -sEXPORTED_FUNCTIONS=_average,_max_value,_min_value,_count_greater_than,_malloc,_free \
  -sEXPORTED_RUNTIME_METHODS=cwrap,HEAP32 \
  -o metrics.js

printf 'Built metrics.js and metrics.wasm from metrics.cpp.\n'
