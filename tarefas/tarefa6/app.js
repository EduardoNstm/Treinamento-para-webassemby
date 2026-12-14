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
