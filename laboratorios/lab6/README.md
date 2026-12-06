# Lab 6 — WebAssembly Numeric Metrics

This directory contains Activity 1 of Week 6 of the Programming Languages course. The browser form takes a list of integers and a threshold. A C module compiled to WebAssembly calculates the average, maximum, count above the threshold, minimum, and range.

The technical report covers the build, the JavaScript and WebAssembly integration, the verified results, and the comparison with JavaScript. The assignment also requires a PDF for submission. [Technical report](report.md) · [PDF report](REPORT.pdf)

## Requirements

- **Python 3** to serve the application over HTTP.
- **A browser with WebAssembly and JavaScript module support.** The application was verified with Chrome 158.0.8127.36.
- **Bash and Emscripten** to rebuild the included files. The verified build used Emscripten 4.0.23.

## Project Structure

```text
lab6/
├── README.md
├── report.md
├── REPORT.pdf
├── build.sh
├── metrics.c
├── metrics.js
├── metrics.wasm
├── app.js
├── index.html
├── styles.css
├── sandbox/
│   ├── metrics.html
│   ├── metrics.js
│   └── metrics.wasm
└── evidence/
    ├── build.png
    ├── application.png
    ├── wasm-network.png
    ├── sandbox.png
    └── verification.png
```

## How to Run

### Browser Application

From `laboratorios/lab6`, start the local HTTP server:

```bash
python3 -m http.server 8000 --bind 127.0.0.1
```

Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/). Wait for **WebAssembly ready** and click **Calculate metrics** to run the example. You can edit the form to test up to 10,000 comma-separated signed 32-bit integers and a threshold in the same range.

### Emscripten Sandbox

With the same server running, open [http://127.0.0.1:8000/sandbox/metrics.html](http://127.0.0.1:8000/sandbox/metrics.html). The generated HTML shell runs the fixed C example and prints its five results.

### Rebuild with Emscripten

Install Emscripten through emsdk and activate the SDK in your terminal. [Emscripten installation guide](https://emscripten.org/docs/getting_started/downloads.html)

Run the following commands from `laboratorios/lab6`.

```bash
emcc -v
./build.sh
```

The script builds the JavaScript loader and Wasm binary for the application and the HTML, JavaScript, and Wasm files for the sandbox.

## Summary of Results

| Input | Threshold | Average | Maximum | Above threshold | Minimum | Range |
|---|---:|---:|---:|---:|---:|---:|
| `4, 12, -3, 8, 15, 6` | 7 | 7 | 15 | 3 | -3 | 18 |

All **19 browser checks passed**, covering module loading, calculation and threshold semantics, input validation, the sandbox, and the error shown when the Wasm request is blocked. The report includes both terminal captures. [Build](evidence/build.png) · [Verification](evidence/verification.png)
