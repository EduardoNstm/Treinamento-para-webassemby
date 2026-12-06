# Technical Report — Lab 6: WebAssembly Numeric Metrics

## Activity 1 — Basic WebAssembly Tutorial

### 1. Objective

I built a browser application to understand how JavaScript calls C functions compiled to WebAssembly (Wasm). The application accepts a list of integers and a threshold. It calculates the three metrics required by the activity (average, maximum, and count above the threshold), plus minimum and range. I used an Emscripten-generated HTML sandbox to run the same C functions against a fixed example.

### 2. Environment and Compilation

I verified the compiler with `emcc -v` and used Emscripten 4.0.23. From the lab directory, I ran these commands after activating the SDK:

```bash
emcc -v
./build.sh
file metrics.wasm sandbox/metrics.wasm
```

The build script contains the two compiler invocations below. The first produces the application's `metrics.js` and `metrics.wasm`. The second defines `METRICS_SANDBOX` to include the C entry point and produces `sandbox/metrics.html` along with its JavaScript loader and Wasm binary. [Build script](build.sh)

```bash
emcc metrics.c -std=c11 -O2 -Wall -Wextra -Werror --no-entry \
  -sWASM=1 -sMODULARIZE=1 -sEXPORT_ES6=1 -sENVIRONMENT=web \
  -sEXPORTED_FUNCTIONS=_malloc,_free \
  -sEXPORTED_RUNTIME_METHODS=ccall,cwrap,HEAP32 \
  -o metrics.js

emcc metrics.c -std=c11 -O2 -Wall -Wextra -Werror -DMETRICS_SANDBOX \
  -sWASM=1 -o sandbox/metrics.html
```

![Terminal capture from eduardo@Eduardo showing the compiler version, the build, and both WebAssembly binaries](evidence/build.png)

### 3. Architecture and Implementation

| Layer | Responsibility |
|---|---|
| Browser form | Collects the list and threshold and displays the five results. |
| JavaScript | Validates input, initializes the Wasm module, transfers the values, calls the exported functions, and updates the page. |
| C compiled to Wasm | Reads the integers from linear memory and computes the five metrics. |

`EMSCRIPTEN_KEEPALIVE` exposes each C calculation. The average uses a 64-bit accumulator so that sums beyond the signed 32-bit range remain representable. The range subtracts the minimum from the maximum using `double` results, which can represent the full difference of `4,294,967,295`. The count uses a strict comparison, so values equal to the threshold are excluded. [C source](metrics.c)

```c
EMSCRIPTEN_KEEPALIVE
int count_above(const int32_t *values, int length, int32_t threshold) {
    if (!values || length <= 0) {
        return 0;
    }

    int count = 0;
    for (int i = 0; i < length; i++) {
        if (values[i] > threshold) {
            count++;
        }
    }
    return count;
}
```

JavaScript validates each signed 32-bit integer before creating an `Int32Array`. For each calculation, it allocates one buffer with `_malloc` and copies the list into `HEAP32`. The C functions receive a byte pointer and an element count. The `HEAP32` view indexes 32-bit elements, so the copy divides the byte pointer by `Int32Array.BYTES_PER_ELEMENT`. JavaScript calls the functions through `cwrap` and releases the buffer in a `finally` block. [JavaScript source](app.js)

```javascript
try {
    // C receives a byte pointer. HEAP32 indexes signed 32-bit elements.
    module.HEAP32.set(values, pointer / Int32Array.BYTES_PER_ELEMENT);
    return {
        average: average(pointer, length),
        maximum: maximum(pointer, length),
        above: countAbove(pointer, length, threshold),
        minimum: minimum(pointer, length),
        range: range(pointer, length),
    };
} finally {
    module._free(pointer);
}
```

### 4. Execution Evidence and Validation

I ran the application over HTTP with `python3 -m http.server 8000 --bind 127.0.0.1` and opened [the local application](http://127.0.0.1:8000/) in Chrome 158.0.8127.36. I waited for **WebAssembly ready** and clicked **Calculate metrics** with the default values `4, 12, -3, 8, 15, 6` and threshold `7`.

| Metric | Observed result | Explanation |
|---|---:|---|
| Average | 7 | The sum is 42 across six values. |
| Maximum | 15 | The largest value is 15. |
| Above threshold | 3 | The values `12`, `8`, and `15` are greater than 7. |
| Minimum | -3 | The smallest value is -3. |
| Range | 18 | Subtracting -3 from 15 gives 18. |

![Browser application showing the sample inputs and all five calculated metrics](evidence/application.png)

The Network tab in Chrome DevTools showed that `metrics.wasm` loaded with HTTP 200 and the `application/wasm` media type. The form enabled calculation once the module was ready.

![Chrome DevTools showing the successful metrics.wasm request](evidence/wasm-network.png)

I also opened [the generated sandbox](http://127.0.0.1:8000/sandbox/metrics.html). Its output showed the same five results from the fixed example in the C entry point.

![Emscripten HTML sandbox printing the five results for the fixed example](evidence/sandbox.png)

The verification run passed **19 checks**. It covered the example, repeated values equal to the threshold, all-negative and single-value inputs, signed 32-bit boundaries, invalid inputs, recovery after validation errors, a 390-pixel viewport, and both browser entry points. With the Wasm request blocked, the page reported the load failure and kept the **Calculate metrics** button disabled.

![Terminal capture from eduardo@Eduardo showing 19 passing browser checks](evidence/verification.png)

### 5. Reflection on JavaScript and WebAssembly

**What does JavaScript execute?** It handles browser events and form validation, prepares the memory buffer, calls the Wasm exports, and displays the results or errors.

**What does WebAssembly execute?** It runs the compiled C loops that compute the five metrics from the integers in linear memory.

**What complexity does WebAssembly add?** The project needs Emscripten to rebuild the binary and loader. The page waits for the module to initialize, and the JavaScript bridge must copy input into linear memory and free the buffer. Debugging a failure can involve both the browser code and the compiled module.

**What advantages does it offer?** It lets me reuse C code inside a browser application. For compute-heavy work, I would measure the cost of loading the module and transferring data before drawing a performance conclusion. This lab verified correctness and integration.

**When would I use WebAssembly?** I would consider it for an existing C library or a workload such as image processing, compression, or simulation. For a small form that calculates a few metrics, I would start with JavaScript because the setup and debugging are simpler.

## 6. Conclusion

The browser loaded the Wasm binary and used the C exports to calculate the expected metrics. The same calculations ran in the Emscripten sandbox, and the validation run showed how the interface behaved with invalid input and a failed module load.
