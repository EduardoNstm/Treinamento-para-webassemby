# Task 6 — Numeric processing with WebAssembly

**Eduardo Nascimento do Monte · Jala University · Programming Languages**

[Report with source code (DOCX)](relatorio.docx) · [Markdown report](relatorio.md) · [Execution evidence](evidencias/)

## Run the application

The compiled module and its JavaScript loader are included. From `tarefas/tarefa6/`, start a local HTTP server.

```bash
python3 -m http.server 8000 --bind 127.0.0.1
```

Open [the measurement analyzer](http://127.0.0.1:8000/). Once WebAssembly is ready, the form runs the assignment example. Edit the list or threshold and select **Calculate** to run another case. Opening the HTML directly from disk can prevent module loading.

| Measurements | Threshold | Average | Maximum | Minimum | Above threshold |
|---|---:|---:|---:|---:|---:|
| `4, 10, 7, 20, 3, 15` | 8 | 9.83 | 20 | 3 | 3 |

Both fields accept signed 32-bit integers. Enter 1 to 10,000 measurements, separated by commas. All four metrics use the entire list. The chart shows at most the first 24 readings and highlights the ones above the threshold.

## Verify the results

With the same server running, open [the browser checks](http://127.0.0.1:8000/tests/metrics.html). The page compares expected and observed values. The submitted run passed all 24 checks. Only the allocation and cleanup checks use a test double.

For a manual check, enter `4, abc, 7` and select **Calculate**. The form should identify the second value and hide the previous results. Correct the list and calculate again. In Chrome DevTools, open **Network**, reload and inspect the response for `metrics.wasm` (HTTP 200, `application/wasm`). Blocking that request and reloading should disable the button. Remove the block and reload to restore the application.

## Rebuild from C++

Use Bash and an activated [Emscripten SDK](https://emscripten.org/docs/getting_started/downloads.html). On Linux, set `EMSDK_DIR` to your SDK checkout and run the following from this directory.

```bash
source "$EMSDK_DIR/emsdk_env.sh"
em++ --version
bash build.sh
wc -c metrics.js metrics.wasm
```

I used Emscripten 4.0.23, Python 3.13.5 and Chrome 158.0.8127.107 on Linux. With this SDK, the build produced a 9,794-byte loader and an 8,067-byte binary. Keep both outputs together and reload the page after rebuilding.

## Project files

| Files | Purpose |
|---|---|
| [metrics.cpp](metrics.cpp) · [build.sh](build.sh) | Four C++ functions and the Emscripten build command |
| [metrics.js](metrics.js) · [metrics.wasm](metrics.wasm) | Generated ES module and compiled code |
| [index.html](index.html) · [styles.css](styles.css) | Form, results and chart layout |
| [app.js](app.js) | Input validation, memory transfer, function calls and rendering |
| [tests/metrics.html](tests/metrics.html) · [tests/metrics.test.js](tests/metrics.test.js) | Browser checks with expected and observed values |
| [evidencias/](evidencias/) | Two GNOME Terminal screenshots and five Chrome screenshots, including DevTools |
