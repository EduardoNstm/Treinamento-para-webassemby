# Task 6 — Numeric processing with WebAssembly

**Jala University · Software Engineering · Programming Languages**

**Eduardo Nascimento do Monte**  
December 2026

I built a measurement analyzer to follow six integers from a browser form into C++ and back. The example gave me two things to verify separately. Did the browser actually load the compiled module? Did the module return the right numbers?

### Contents

1. [Building the module](#1-building-the-module)
2. [Running the assignment example](#2-running-the-assignment-example)
3. [From the form to linear memory](#3-from-the-form-to-linear-memory)
4. [Checking the implementation](#4-checking-the-implementation)
5. [Errors and recovery](#5-errors-and-recovery)
6. [Four questions about the design](#6-four-questions-about-the-design)
7. [Appendix A — Application source](#appendix-a--application-source)
8. [Appendix B — Emscripten output](#appendix-b--emscripten-output)

## 1. Building the module

The C++ module accepts a pointer and the number of measurements. The counting function takes a third argument for the threshold. I used `extern "C"` to give the four exports predictable names for JavaScript.

![GNOME Terminal showing Emscripten, Python, Chrome and the terminal version](evidencias/01-environment.png)

*Figure 1. I used Emscripten 4.0.23, Python 3.13.5, Chrome 158.0.8127.107 and GNOME Terminal 3.56.2 on Linux.*

After activating the SDK, I ran `bash build.sh` in `tarefas/tarefa6/`. The browser calls the exported functions directly, so I used `--no-entry`. The build creates a JavaScript module that initializes the Wasm binary when the page opens.

![The build script and the two generated files in GNOME Terminal](evidencias/02-compilation.png)

*Figure 2. The compiler generated metrics.js (9,794 bytes) and metrics.wasm (8,067 bytes). The file utility recognized the Wasm binary.*

I kept the generated loader alongside the binary and wrote my own HTML form. That allowed me to choose when users could calculate and how to report errors.

## 2. Running the assignment example

I served the directory over HTTP and opened `http://127.0.0.1:8000/` in Chrome.

```bash
python3 -m http.server 8000 --bind 127.0.0.1
```

![Measurement analyzer with the six readings and four calculated results](evidencias/03-application.png)

*Figure 3. The dashed line marks the threshold of 8. The three dark bars show the measurements that exceeded it.*

| Metric | Observed | Independent check |
|---|---:|---|
| Average | 9.83 | 4 + 10 + 7 + 20 + 3 + 15 = 59. Dividing by 6 gives 9.833… |
| Maximum | 20 | The fourth measurement is the largest. |
| Minimum | 3 | The fifth measurement is the smallest. |
| Greater than 8 | 3 | Only 10, 20 and 15 qualify. |

I also tried `8, 8, 9` with the same threshold. The count dropped to one. That case distinguishes a strict comparison from one that also counts equal values.

## 3. From the form to linear memory

I reloaded the page with the cache disabled and checked the Network panel. The request chain starts with `app.js`, which imports the generated loader. The loader then requests the binary.

![Chrome DevTools Network tab with the successful metrics.wasm request](evidencias/04-wasm-network.png)

*Figure 4. Chrome identified metrics.wasm as Wasm and listed metrics.js as the initiator. The server returned HTTP 200. The response body contained 8,067 bytes with the application/wasm media type.*

### The six readings occupy 24 bytes

1. JavaScript checks the comma-separated entries before converting them. An out-of-range integer could otherwise change value when stored in an `Int32Array`.
2. Each of the six integers needs four bytes. JavaScript requests 24 bytes with `_malloc` and checks the returned pointer before writing.
3. The pointer is a byte address. The `HEAP32` view uses integer indices. For example, a byte address of 128 corresponds to index 32. The copy starts at that index.
4. All four functions receive the original byte address and the length **6**. Only the count also receives the threshold **8**. The same buffer serves all four calls.
5. The `finally` block releases the buffer even if a call throws. JavaScript formats the average to two decimal places for display.

The C++ sum starts with a 64-bit integer. I checked this choice with two readings of 2,147,483,647. Their sum exceeds a signed 32-bit integer, but their mean should still be exactly 2,147,483,647.

## 4. Checking the implementation

I opened `/tests/metrics.html` on the same server. The page shows each input next to its expected and observed results. All **24 checks passed**.

![Browser verification table with all 24 expected and observed results](evidencias/06-verification.png)

*Figure 5. The browser checked nine lists, three invalid pointer or length combinations, eight rejected inputs and four memory-handling cases.*

The first twelve checks called the compiled module. Eight more exercised the input validator. For the last four I used a test double to observe buffer offsets and releases, force allocation failure and interrupt a calculation without exhausting the browser’s memory.

I also rebuilt the project in a clean folder using only the source and build script. Both generated files matched the originals byte for byte. I repeated the checks with the rebuilt files in a fresh browser context.

## 5. Errors and recovery

When I replaced the second reading with `abc`, the form hid the previous results and pointed to the invalid item. I corrected the list and ran the example again without reloading.

![Browser form identifying the second item as invalid](evidencias/05-input-validation.png)

*Figure 6. The field accepts signed 32-bit integers. The same validation rejects empty items, decimals and numbers outside that range.*

I then blocked the request for `metrics.wasm` in a separate browser run. The form remained visible, but the calculation button stayed disabled.

![Browser reporting an unavailable WebAssembly module](evidencias/07-load-failure.png)

*Figure 7. Removing the block and reloading restored the example. A delayed response kept the button disabled until the module was ready.*

I accepted 10,000 zeros and rejected 10,001. The chart limits its preview to the first 24 readings, while the numerical results cover the full list.

## 6. Four questions about the design

### What runs in JavaScript?

JavaScript handles the form, validates the list and threshold, loads the module and transfers the data. It calls the exports through `cwrap`, releases the buffer and updates the results. It also draws the chart using the returned minimum and maximum to set its scale.

### What runs in WebAssembly?

The compiled C++ reads the integers from linear memory. It sums the readings and divides by their count, finds both extremes and counts values strictly above the threshold. For a null pointer or a nonpositive length, it returns NaN for the three measurements and zero for the count.

### Why is this more representative than a simple calculator?

With two scalar operands I could pass each number directly to a function. Here the list can grow from one reading to 10,000. The example shows what has to happen before a compiled routine can process a whole data set. It also shows how several operations can share one copy of the input.

### What makes the transfer difficult?

The JavaScript array and the module’s memory are separate. I needed to keep track of three quantities with different units. For the example those were 24 bytes of storage, six elements and a pointer expressed in bytes. Confusing the byte count with the element count would make C++ read beyond the list.

### Conclusion

The most useful check was blocking the Wasm request. The form still loaded, but the calculation stopped. Together with the successful browser checks, that showed where the work took place. I would measure initialization and copying costs before making a speed claim for a list this small.

### References

- [Emscripten — Calling compiled C and C++ from JavaScript](https://emscripten.org/docs/porting/connecting_cpp_and_javascript/Interacting-with-code.html)
- [Emscripten — Module and memory settings](https://emscripten.org/docs/tools_reference/settings_reference.html)
- [MDN — Int32Array](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Int32Array)

## Appendix A — Application source

I wrote the C++ functions, build script and browser interface below. The [verification page](tests/metrics.html) and its [test cases](tests/metrics.test.js) are included in the tests directory.

### metrics.cpp

```cpp
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <numeric>

extern "C" {

double average(const int32_t* values, int length) {
    if (!values || length <= 0) return NAN;

    // The initial value sets the accumulator width, even on wasm32.
    const auto sum = std::accumulate(values, values + length, int64_t{0});
    return static_cast<double>(sum) / length;
}

double max_value(const int32_t* values, int length) {
    if (!values || length <= 0) return NAN;
    return *std::max_element(values, values + length);
}

double min_value(const int32_t* values, int length) {
    if (!values || length <= 0) return NAN;
    return *std::min_element(values, values + length);
}

int count_greater_than(const int32_t* values, int length, int32_t threshold) {
    if (!values || length <= 0) return 0;
    return std::count_if(values, values + length, [threshold](int32_t value) {
        return value > threshold;
    });
}

}  // extern "C"
```

### build.sh

```bash
#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"

em++ metrics.cpp -std=c++17 -O2 -Wall -Wextra -Werror --no-entry \
  -sMODULARIZE=1 -sEXPORT_ES6=1 -sENVIRONMENT=web -sABORTING_MALLOC=0 \
  -sEXPORTED_FUNCTIONS=_average,_max_value,_min_value,_count_greater_than,_malloc,_free \
  -sEXPORTED_RUNTIME_METHODS=cwrap,HEAP32 \
  -o metrics.js

printf 'Built metrics.js and metrics.wasm from metrics.cpp.\n'
```

### index.html

```html
<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Measurement analyzer · Task 6</title>
    <link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 28 28'%3E%3Crect width='28' height='28' rx='7' fill='%23096859'/%3E%3Cpath d='M7 20v-6m7 6V7m7 13V11' stroke='white' stroke-width='3'/%3E%3C/svg%3E">
    <link rel="stylesheet" href="./styles.css">
    <script type="module" src="./app.js"></script>
</head>
<body>
    <header><div class="wrap">
        <strong><svg width="28" height="28" viewBox="0 0 28 28" aria-hidden="true">
            <rect width="28" height="28" rx="7" fill="#096859"/>
            <path d="M7 20v-6m7 6V7m7 13V11" stroke="white" stroke-width="3" stroke-linecap="round"/>
        </svg>Programming Languages</strong>
        <span id="status" role="status">Loading WebAssembly…</span>
    </div></header>
    <main class="wrap">
        <p class="eyebrow">Task 06 &nbsp; / &nbsp; Numeric processing</p>
        <h1>Measurement analyzer</h1>
        <form id="measurements-form">
            <label>Measurements
                <input name="measurements" value="4, 10, 7, 20, 3, 15" aria-describedby="hint" autocomplete="off">
            </label>
            <label>Threshold
                <input name="threshold" value="8" aria-describedby="hint" autocomplete="off">
            </label>
            <button disabled>Calculate <span aria-hidden="true">→</span></button>
            <p id="hint">Separate up to 10,000 measurements with commas. Use signed 32-bit integers for both fields.</p>
            <p id="error" role="alert"></p>
        </form>
        <section id="results" hidden aria-label="Results" aria-live="polite">
            <dl>
                <div><dt>Average</dt><dd id="average"></dd></div>
                <div><dt>Maximum</dt><dd id="maximum"></dd></div>
                <div><dt>Minimum</dt><dd id="minimum"></dd></div>
                <div><dt>Above <span id="limit"></span></dt>
                    <dd><span id="above"></span> <small>of <span id="total"></span></small></dd>
                </div>
            </dl>
            <figure>
                <figcaption><strong id="range"></strong><span>Threshold</span></figcaption>
                <ol id="chart" aria-label="Measurements in input order"></ol>
            </figure>
        </section>
        <footer>Jala University &nbsp; / &nbsp; Eduardo Nascimento do Monte</footer>
    </main>
</body>
</html>
```

### app.js

```javascript
const MAX_COUNT = 10_000;

function integer(text, label) {
    const value = Number(text);
    if (!/^[+-]?\d+$/.test(text.trim()) || value < -2147483648 || value > 2147483647) {
        throw new Error(`${label} must be an integer from −2,147,483,648 to 2,147,483,647.`);
    }
    return value;
}

export function readInput(list, limit) {
    if (!list.trim()) throw new Error("Enter at least one measurement.");
    const items = list.split(",", MAX_COUNT + 1);
    if (items.length > MAX_COUNT) throw new Error("Enter at most 10,000 measurements.");
    const threshold = integer(limit, "Threshold");
    const values = Int32Array.from(items, (item, i) => integer(item, `Value ${i + 1}`));
    return { values, threshold };
}

export function connect(module) {
    const args = ["number", "number"];
    const average = module.cwrap("average", "number", args);
    const maximum = module.cwrap("max_value", "number", args);
    const minimum = module.cwrap("min_value", "number", args);
    const count = module.cwrap("count_greater_than", "number", [...args, "number"]);

    return ({ values, threshold }) => {
        const pointer = module._malloc(values.byteLength);
        if (!pointer) throw new Error("Could not allocate memory. Try a shorter list.");
        try {
            // Wasm pointers count bytes. HEAP32 indexes four-byte integers.
            module.HEAP32.set(values, pointer / Int32Array.BYTES_PER_ELEMENT);
            return {
                average: average(pointer, values.length),
                maximum: maximum(pointer, values.length),
                minimum: minimum(pointer, values.length),
                above: count(pointer, values.length, threshold),
            };
        } finally {
            module._free(pointer);
        }
    };
}

function showResults({ values, threshold }, metrics) {
    document.querySelector("#average").textContent = metrics.average.toFixed(2);
    for (const name of ["maximum", "minimum", "above"]) {
        document.getElementById(name).textContent = metrics[name];
    }
    document.querySelector("#limit").textContent = threshold;
    document.querySelector("#total").textContent = values.length;

    // The chart uses the extrema returned by C++ to scale the first 24 readings.
    const low = Math.min(0, metrics.minimum, threshold);
    const span = Math.max(0, metrics.maximum, threshold) - low || 1;
    const position = value => 100 * (value - low) / span + "%";
    const chart = document.querySelector("#chart");
    chart.style.setProperty("--threshold", position(threshold));
    chart.style.setProperty("--zero", position(0));
    chart.replaceChildren();
    const sample = values.subarray(0, 24);
    document.querySelector("#range").textContent = values.length > sample.length
        ? "First 24 of " + values.length
        : values.length === 1 ? "1 measurement" : values.length + " measurements";
    for (const [index, value] of sample.entries()) {
        const item = document.createElement("li");
        item.title = `Measurement ${index + 1}: ${value}`;
        item.setAttribute("aria-label", item.title);
        const bar = document.createElement("span");
        bar.style.bottom = position(Math.min(0, value));
        bar.style.height = 100 * Math.abs(value) / span + "%";
        if (value > threshold) bar.className = "over";
        if (sample.length <= 8 && Math.abs(value) < 1000) {
            bar.dataset.label = value;
            bar.classList.toggle("negative", value < 0);
        }
        item.append(bar);
        chart.append(item);
    }
    document.querySelector("#results").hidden = false;
}

async function start(form) {
    const status = document.querySelector("#status");
    const button = form.querySelector("button");
    const error = document.querySelector("#error");
    const results = document.querySelector("#results");
    try {
        const { default: createModule } = await import("./metrics.js");
        const calculate = connect(await createModule());
        status.textContent = "WebAssembly ready";
        status.dataset.state = "ready";
        button.disabled = false;

        form.addEventListener("input", () => {
            error.textContent = "";
            results.hidden = true;
        });
        form.addEventListener("submit", event => {
            event.preventDefault();
            error.textContent = "";
            results.hidden = true;
            try {
                const input = readInput(form.elements.measurements.value, form.elements.threshold.value);
                showResults(input, calculate(input));
            } catch (reason) {
                error.textContent = reason.message;
            }
        });
        form.requestSubmit();
    } catch {
        status.textContent = "WebAssembly unavailable";
        status.dataset.state = "failed";
        button.disabled = true;
        error.textContent = "The calculation module could not load. Check the local server and reload this page.";
    }
}

const form = document.querySelector("#measurements-form");
if (form) start(form);
```

### styles.css

```css
* { box-sizing: border-box; }
:root {
    font: 16px/1.5 "Lato", system-ui, sans-serif;
    color: #172e39;
    background: #f4f7f6;
    --green: #096859;
    --muted: #506873;
    --line: #d6e1df;
}
body, p, h1, dd, figure, ol { margin: 0; }
.wrap { width: min(960px, 92%); margin: auto; }
header { background: white; border-bottom: 1px solid var(--line); }
header .wrap, figcaption { display: flex; align-items: center; justify-content: space-between; gap: 10px; }
header .wrap { min-height: 66px; flex-wrap: wrap; padding: 12px 0; }
header strong, #status, figcaption span { display: flex; align-items: center; gap: 9px; }
#status, figcaption span, #hint, footer { color: var(--muted); font-size: .88rem; }
#status::before { content: ""; width: 8px; height: 8px; border-radius: 50%; background: currentColor; }
#status[data-state="ready"], .eyebrow { color: var(--green); }
#status[data-state="failed"], #error { color: #a02b16; }
.eyebrow { text-transform: uppercase; font-size: .76rem; font-weight: 800; letter-spacing: .14em; margin: 36px 0 5px; }
h1 { font-size: clamp(2rem, 5vw, 2.85rem); letter-spacing: -.04em; line-height: 1.15; }
form, section { background: white; border: 1px solid var(--line); border-radius: 15px; margin: 22px 0; }
form {
    padding: 22px 26px;
    display: grid;
    grid-template-columns: minmax(0, 1fr) 155px 160px;
    gap: 12px 16px;
    align-items: end;
}
label { font-weight: 700; font-size: .95rem; }
input, button { border-radius: 8px; height: 48px; width: 100%; font: inherit; }
input {
    display: block;
    margin-top: 6px;
    border: 1px solid #aebfbe;
    padding: 0 12px;
    font: 1rem "DejaVu Sans Mono", monospace;
    color: inherit;
}
button { background: var(--green); color: white; border: none; cursor: pointer; font-weight: bold; }
button span { margin-left: 12px; }
button:hover { background: #074f44; }
button:disabled { background: #62777e; cursor: default; }
:focus-visible { outline: 3px solid #368ac2; outline-offset: 2px; }
form p { grid-column: 1 / -1; }
#error:empty { display: none; }
#error { padding: 12px 14px; background: #fff1eb; border-radius: 6px; }
dl { display: grid; grid-template-columns: repeat(4, 1fr); margin: 24px 0; }
dl div { padding: 0 24px; overflow-wrap: anywhere; }
dl div + div { border-left: 1px solid var(--line); }
dt { font-size: .94rem; color: var(--muted); }
dd { font-weight: 800; font-size: clamp(1.4rem, 3vw, 2rem); font-variant-numeric: tabular-nums; }
dd small { font-size: 1rem; font-weight: 400; color: var(--muted); }
dl div:last-child dd { color: var(--green); }
figure { border-top: 1px solid var(--line); padding: 20px 26px 38px; }
figcaption span::before { content: ""; width: 25px; border-top: 2px dashed #bd591f; }
#chart { position: relative; display: flex; list-style: none; padding: 0; height: 125px; margin-top: 34px; }
#chart::before, #chart::after { content: ""; position: absolute; width: 100%; bottom: var(--zero); border-top: 1px solid #adc0bc; }
#chart::after { bottom: var(--threshold); border-top: 2px dashed #bd591f; pointer-events: none; }
li { flex: 1; position: relative; }
li span { position: absolute; background: #b5d2cf; width: min(64%, 60px); left: 50%; transform: translateX(-50%); border-radius: 4px; }
li .over { background: #147b6a; }
li span::before {
    content: attr(data-label);
    position: absolute;
    bottom: 100%;
    left: 50%;
    transform: translateX(-50%);
    font-size: .86rem;
    font-weight: 700;
    background: white;
    padding: 0 3px;
    z-index: 1;
}
li span.negative::before { bottom: auto; top: 100%; }
footer { padding-bottom: 24px; }
@media (max-width: 800px) {
    form { grid-template-columns: 1fr 1fr; }
    label:first-child { grid-column: 1 / -1; }
    dl { grid-template-columns: 1fr 1fr; gap: 20px 0; }
    dl div:nth-child(3) { border: none; }
    form, figure, dl div { padding-inline: 16px; }
    dd { font-size: clamp(1rem, 4.2vw, 1.5rem); }
}
@media (max-width: 490px) {
    header strong { font-size: .9rem; }
    .eyebrow { margin-top: 22px; }
    form { grid-template-columns: minmax(0, 1fr); }
    figcaption, figcaption span { font-size: .8rem; }
}
```

## Appendix B — Emscripten output

Emscripten generated this loader and the accompanying [metrics.wasm](metrics.wasm) binary. The Word document wraps long lines for readability. The original [metrics.js](metrics.js) is included alongside the binary.

### metrics.js

```javascript
async function Module(moduleArg={}){var moduleRtn;var Module=moduleArg;var ENVIRONMENT_IS_WEB=true;var ENVIRONMENT_IS_WORKER=false;var arguments_=[];var thisProgram="./this.program";var _scriptName=import.meta.url;var scriptDirectory="";function locateFile(path){if(Module["locateFile"]){return Module["locateFile"](path,scriptDirectory)}return scriptDirectory+path}var readAsync,readBinary;if(ENVIRONMENT_IS_WEB||ENVIRONMENT_IS_WORKER){try{scriptDirectory=new URL(".",_scriptName).href}catch{}{readAsync=async url=>{var response=await fetch(url,{credentials:"same-origin"});if(response.ok){return response.arrayBuffer()}throw new Error(response.status+" : "+response.url)}}}else{}var out=console.log.bind(console);var err=console.error.bind(console);var wasmBinary;var ABORT=false;var readyPromiseResolve,readyPromiseReject;var HEAP8,HEAPU8,HEAP16,HEAPU16,HEAP32,HEAPU32,HEAPF32,HEAPF64;var HEAP64,HEAPU64;var runtimeInitialized=false;function updateMemoryViews(){var b=wasmMemory.buffer;HEAP8=new Int8Array(b);HEAP16=new Int16Array(b);HEAPU8=new Uint8Array(b);HEAPU16=new Uint16Array(b);Module["HEAP32"]=HEAP32=new Int32Array(b);HEAPU32=new Uint32Array(b);HEAPF32=new Float32Array(b);HEAPF64=new Float64Array(b);HEAP64=new BigInt64Array(b);HEAPU64=new BigUint64Array(b)}function preRun(){if(Module["preRun"]){if(typeof Module["preRun"]=="function")Module["preRun"]=[Module["preRun"]];while(Module["preRun"].length){addOnPreRun(Module["preRun"].shift())}}callRuntimeCallbacks(onPreRuns)}function initRuntime(){runtimeInitialized=true;wasmExports["__wasm_call_ctors"]()}function postRun(){if(Module["postRun"]){if(typeof Module["postRun"]=="function")Module["postRun"]=[Module["postRun"]];while(Module["postRun"].length){addOnPostRun(Module["postRun"].shift())}}callRuntimeCallbacks(onPostRuns)}function abort(what){Module["onAbort"]?.(what);what="Aborted("+what+")";err(what);ABORT=true;what+=". Build with -sASSERTIONS for more info.";var e=new WebAssembly.RuntimeError(what);readyPromiseReject?.(e);throw e}var wasmBinaryFile;function findWasmBinary(){if(Module["locateFile"]){return locateFile("metrics.wasm")}return new URL("metrics.wasm",import.meta.url).href}function getBinarySync(file){if(file==wasmBinaryFile&&wasmBinary){return new Uint8Array(wasmBinary)}if(readBinary){return readBinary(file)}throw"both async and sync fetching of the wasm failed"}async function getWasmBinary(binaryFile){if(!wasmBinary){try{var response=await readAsync(binaryFile);return new Uint8Array(response)}catch{}}return getBinarySync(binaryFile)}async function instantiateArrayBuffer(binaryFile,imports){try{var binary=await getWasmBinary(binaryFile);var instance=await WebAssembly.instantiate(binary,imports);return instance}catch(reason){err(`failed to asynchronously prepare wasm: ${reason}`);abort(reason)}}async function instantiateAsync(binary,binaryFile,imports){if(!binary){try{var response=fetch(binaryFile,{credentials:"same-origin"});var instantiationResult=await WebAssembly.instantiateStreaming(response,imports);return instantiationResult}catch(reason){err(`wasm streaming compile failed: ${reason}`);err("falling back to ArrayBuffer instantiation")}}return instantiateArrayBuffer(binaryFile,imports)}function getWasmImports(){var imports={env:wasmImports,wasi_snapshot_preview1:wasmImports};return imports}async function createWasm(){function receiveInstance(instance,module){wasmExports=instance.exports;assignWasmExports(wasmExports);updateMemoryViews();return wasmExports}function receiveInstantiationResult(result){return receiveInstance(result["instance"])}var info=getWasmImports();if(Module["instantiateWasm"]){return new Promise((resolve,reject)=>{Module["instantiateWasm"](info,(inst,mod)=>{resolve(receiveInstance(inst,mod))})})}wasmBinaryFile??=findWasmBinary();var result=await instantiateAsync(wasmBinary,wasmBinaryFile,info);var exports=receiveInstantiationResult(result);return exports}class ExitStatus{name="ExitStatus";constructor(status){this.message=`Program terminated with exit(${status})`;this.status=status}}var callRuntimeCallbacks=callbacks=>{while(callbacks.length>0){callbacks.shift()(Module)}};var onPostRuns=[];var addOnPostRun=cb=>onPostRuns.push(cb);var onPreRuns=[];var addOnPreRun=cb=>onPreRuns.push(cb);var noExitRuntime=true;var stackRestore=val=>__emscripten_stack_restore(val);var stackSave=()=>_emscripten_stack_get_current();var _emscripten_resize_heap=requestedSize=>{var oldSize=HEAPU8.length;requestedSize>>>=0;return false};var getCFunc=ident=>{var func=Module["_"+ident];return func};var writeArrayToMemory=(array,buffer)=>{HEAP8.set(array,buffer)};var lengthBytesUTF8=str=>{var len=0;for(var i=0;i<str.length;++i){var c=str.charCodeAt(i);if(c<=127){len++}else if(c<=2047){len+=2}else if(c>=55296&&c<=57343){len+=4;++i}else{len+=3}}return len};var stringToUTF8Array=(str,heap,outIdx,maxBytesToWrite)=>{if(!(maxBytesToWrite>0))return 0;var startIdx=outIdx;var endIdx=outIdx+maxBytesToWrite-1;for(var i=0;i<str.length;++i){var u=str.codePointAt(i);if(u<=127){if(outIdx>=endIdx)break;heap[outIdx++]=u}else if(u<=2047){if(outIdx+1>=endIdx)break;heap[outIdx++]=192|u>>6;heap[outIdx++]=128|u&63}else if(u<=65535){if(outIdx+2>=endIdx)break;heap[outIdx++]=224|u>>12;heap[outIdx++]=128|u>>6&63;heap[outIdx++]=128|u&63}else{if(outIdx+3>=endIdx)break;heap[outIdx++]=240|u>>18;heap[outIdx++]=128|u>>12&63;heap[outIdx++]=128|u>>6&63;heap[outIdx++]=128|u&63;i++}}heap[outIdx]=0;return outIdx-startIdx};var stringToUTF8=(str,outPtr,maxBytesToWrite)=>stringToUTF8Array(str,HEAPU8,outPtr,maxBytesToWrite);var stackAlloc=sz=>__emscripten_stack_alloc(sz);var stringToUTF8OnStack=str=>{var size=lengthBytesUTF8(str)+1;var ret=stackAlloc(size);stringToUTF8(str,ret,size);return ret};var UTF8Decoder=globalThis.TextDecoder&&new TextDecoder;var findStringEnd=(heapOrArray,idx,maxBytesToRead,ignoreNul)=>{var maxIdx=idx+maxBytesToRead;if(ignoreNul)return maxIdx;while(heapOrArray[idx]&&!(idx>=maxIdx))++idx;return idx};var UTF8ArrayToString=(heapOrArray,idx=0,maxBytesToRead,ignoreNul)=>{var endPtr=findStringEnd(heapOrArray,idx,maxBytesToRead,ignoreNul);if(endPtr-idx>16&&heapOrArray.buffer&&UTF8Decoder){return UTF8Decoder.decode(heapOrArray.subarray(idx,endPtr))}var str="";while(idx<endPtr){var u0=heapOrArray[idx++];if(!(u0&128)){str+=String.fromCharCode(u0);continue}var u1=heapOrArray[idx++]&63;if((u0&224)==192){str+=String.fromCharCode((u0&31)<<6|u1);continue}var u2=heapOrArray[idx++]&63;if((u0&240)==224){u0=(u0&15)<<12|u1<<6|u2}else{u0=(u0&7)<<18|u1<<12|u2<<6|heapOrArray[idx++]&63}if(u0<65536){str+=String.fromCharCode(u0)}else{var ch=u0-65536;str+=String.fromCharCode(55296|ch>>10,56320|ch&1023)}}return str};var UTF8ToString=(ptr,maxBytesToRead,ignoreNul)=>ptr?UTF8ArrayToString(HEAPU8,ptr,maxBytesToRead,ignoreNul):"";var ccall=(ident,returnType,argTypes,args,opts)=>{var toC={string:str=>{var ret=0;if(str!==null&&str!==undefined&&str!==0){ret=stringToUTF8OnStack(str)}return ret},array:arr=>{var ret=stackAlloc(arr.length);writeArrayToMemory(arr,ret);return ret}};function convertReturnValue(ret){if(returnType==="string"){return UTF8ToString(ret)}if(returnType==="boolean")return Boolean(ret);return ret}var func=getCFunc(ident);var cArgs=[];var stack=0;if(args){for(var i=0;i<args.length;i++){var converter=toC[argTypes[i]];if(converter){if(stack===0)stack=stackSave();cArgs[i]=converter(args[i])}else{cArgs[i]=args[i]}}}var ret=func(...cArgs);function onDone(ret){if(stack!==0)stackRestore(stack);return convertReturnValue(ret)}ret=onDone(ret);return ret};var cwrap=(ident,returnType,argTypes,opts)=>{var numericArgs=!argTypes||argTypes.every(type=>type==="number"||type==="boolean");var numericRet=returnType!=="string";if(numericRet&&numericArgs&&!opts){return getCFunc(ident)}return(...args)=>ccall(ident,returnType,argTypes,args,opts)};{if(Module["noExitRuntime"])noExitRuntime=Module["noExitRuntime"];if(Module["print"])out=Module["print"];if(Module["printErr"])err=Module["printErr"];if(Module["wasmBinary"])wasmBinary=Module["wasmBinary"];if(Module["arguments"])arguments_=Module["arguments"];if(Module["thisProgram"])thisProgram=Module["thisProgram"];if(Module["preInit"]){if(typeof Module["preInit"]=="function")Module["preInit"]=[Module["preInit"]];while(Module["preInit"].length>0){Module["preInit"].shift()()}}}Module["cwrap"]=cwrap;var _average,_max_value,_min_value,_count_greater_than,_malloc,_free,__emscripten_stack_restore,__emscripten_stack_alloc,_emscripten_stack_get_current,memory,__indirect_function_table,wasmMemory;function assignWasmExports(wasmExports){_average=Module["_average"]=wasmExports["average"];_max_value=Module["_max_value"]=wasmExports["max_value"];_min_value=Module["_min_value"]=wasmExports["min_value"];_count_greater_than=Module["_count_greater_than"]=wasmExports["count_greater_than"];_malloc=Module["_malloc"]=wasmExports["malloc"];_free=Module["_free"]=wasmExports["free"];__emscripten_stack_restore=wasmExports["_emscripten_stack_restore"];__emscripten_stack_alloc=wasmExports["_emscripten_stack_alloc"];_emscripten_stack_get_current=wasmExports["emscripten_stack_get_current"];memory=wasmMemory=wasmExports["memory"];__indirect_function_table=wasmExports["__indirect_function_table"]}var wasmImports={emscripten_resize_heap:_emscripten_resize_heap};function run(){preRun();function doRun(){Module["calledRun"]=true;if(ABORT)return;initRuntime();readyPromiseResolve?.(Module);Module["onRuntimeInitialized"]?.();postRun()}if(Module["setStatus"]){Module["setStatus"]("Running...");setTimeout(()=>{setTimeout(()=>Module["setStatus"](""),1);doRun()},1)}else{doRun()}}var wasmExports;wasmExports=await (createWasm());run();if(runtimeInitialized){moduleRtn=Module}else{moduleRtn=new Promise((resolve,reject)=>{readyPromiseResolve=resolve;readyPromiseReject=reject})}
;return moduleRtn}export default Module;
```
