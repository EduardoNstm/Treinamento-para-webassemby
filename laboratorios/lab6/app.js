const INT32_MIN = -2147483648;
const INT32_MAX = 2147483647;
const MAX_VALUES = 10000;

const form = document.querySelector("#metrics-form");
const valuesInput = document.querySelector("#numbers");
const thresholdInput = document.querySelector("#threshold");
const button = document.querySelector("#calculate");
const status = document.querySelector("#runtime-status");
const message = document.querySelector("#message");
const results = document.querySelector("#results");
const summary = document.querySelector("#result-summary");

const formatter = new Intl.NumberFormat("en-US", {
    maximumFractionDigits: 4,
});
const outputs = {
    average: document.querySelector("#average"),
    maximum: document.querySelector("#maximum"),
    above: document.querySelector("#above"),
    minimum: document.querySelector("#minimum"),
    range: document.querySelector("#range"),
};

function parseInteger(input, label) {
    const text = input.trim();
    const value = Number(text);
    if (!/^[+-]?\d+$/.test(text) || !Number.isInteger(value) ||
            value < INT32_MIN || value > INT32_MAX) {
        throw new Error(`${label} must be an integer from ${INT32_MIN} to ${INT32_MAX}.`);
    }
    return value;
}

function readInputs() {
    if (!valuesInput.value.trim()) {
        throw new Error("Enter at least one integer.");
    }

    const parts = valuesInput.value.split(",");
    if (parts.length > MAX_VALUES) {
        throw new Error(`Enter at most ${MAX_VALUES.toLocaleString("en-US")} integers.`);
    }

    return {
        values: Int32Array.from(parts, (part, index) =>
            parseInteger(part, `Value ${index + 1}`)),
        threshold: parseInteger(thresholdInput.value, "Threshold"),
    };
}

function connectMetrics(module) {
    const average = module.cwrap("average", "number", ["number", "number"]);
    const maximum = module.cwrap("maximum", "number", ["number", "number"]);
    const countAbove = module.cwrap("count_above", "number", ["number", "number", "number"]);
    const minimum = module.cwrap("minimum", "number", ["number", "number"]);
    const range = module.cwrap("value_range", "number", ["number", "number"]);

    return (values, threshold) => {
        const length = values.length;
        const pointer = module._malloc(values.byteLength);
        if (pointer === 0) {
            throw new Error("WebAssembly could not allocate memory for this list.");
        }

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
    };
}

function reportError(error) {
    results.hidden = true;
    message.textContent = error.message;
    message.hidden = false;
}

form.addEventListener("input", () => {
    results.hidden = true;
    message.hidden = true;
});

try {
    const { default: createMetricsModule } = await import("./metrics.js");
    const calculate = connectMetrics(await createMetricsModule());
    status.textContent = "WebAssembly ready";
    status.dataset.state = "ready";
    button.disabled = false;

    form.addEventListener("submit", (event) => {
        event.preventDefault();
        message.hidden = true;

        try {
            const { values, threshold } = readInputs();
            const metrics = calculate(values, threshold);
            for (const [key, value] of Object.entries(metrics)) {
                outputs[key].textContent = formatter.format(value);
            }
            const noun = values.length === 1 ? "value" : "values";
            summary.textContent = `${formatter.format(values.length)} ${noun} · threshold ${formatter.format(threshold)}`;
            results.hidden = false;
        } catch (error) {
            reportError(error);
        }
    });
} catch {
    status.textContent = "WebAssembly unavailable";
    status.dataset.state = "error";
    reportError(new Error("The module could not load. Build the project and open it through the local HTTP server."));
}
