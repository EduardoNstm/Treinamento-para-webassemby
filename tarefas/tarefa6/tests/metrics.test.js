import { connect, readInput } from "../app.js";
import createModule from "../metrics.js";

const summary = document.querySelector("#summary");
let total = 0;
let passed = 0;

function check(label, threshold, expected, action) {
    let observed;
    try {
        observed = action();
    } catch (error) {
        observed = error.message;
    }
    const ok = observed === expected;
    total++;
    if (ok) passed++;
    const row = document.querySelector("tbody").insertRow();
    if (!ok) row.className = "failed";
    for (const field of [label, threshold, expected, observed, ok ? "PASS" : "FAIL"]) {
        row.insertCell().textContent = field;
    }
}

function format({ average, maximum, minimum, above }) {
    return [average.toFixed(2), maximum, minimum, above].join(", ");
}

function verifyMetrics(module) {
    const calculate = connect(module);
    const cases = [
        ["4, 10, 7, 20, 3, 15", "8", "9.83, 20, 3, 3"],
        ["8, 8, 9", "8", "8.33, 9, 8, 1"],
        ["-5, -2, -8", "-5", "-5.00, -2, -8, 1"],
        ["7", "7", "7.00, 7, 7, 0"],
        ["8, 8, 8", "8", "8.00, 8, 8, 0"],
        [" 0, 2, 2, 0 ", "0", "1.00, 2, 0, 2"],
        ["-2147483648, 2147483647", "0", "-0.50, 2147483647, -2147483648, 1"],
        ["2147483647, 2147483647", "0", "2147483647.00, 2147483647, 2147483647, 2"],
    ];
    for (const [list, limit, expected] of cases) {
        check(list, limit, expected, () => format(calculate(readInput(list, limit))));
    }
    const zeros = Array(10000).fill("0").join(",");
    check("10,000 zeros", "0", "0.00, 0, 0, 0", () => format(calculate(readInput(zeros, "0"))));

    for (const [label, pointer, length] of [["Null pointer", 0, 1], ["Zero length", 4, 0],
                                           ["Negative length", 4, -1]]) {
        check(label, "0", "NaN, NaN, NaN, 0", () => [
            module._average(pointer, length), module._max_value(pointer, length),
            module._min_value(pointer, length), module._count_greater_than(pointer, length, 0),
        ].join(", "));
    }

    for (const [input, limit, label, reason] of [
        ["", "8", "Empty list", "Enter at least"],
        ["4,,7", "8", "4,,7", "Value 2"],
        ["4, abc, 7", "8", "4, abc, 7", "Value 2"],
        ["2.5", "8", "2.5", "Value 1"],
        ["4", "", "4", "Threshold"],
        ["2147483648", "0", "2147483648", "Value 1"],
        ["4", "-2147483649", "4", "Threshold"],
        [zeros + ",0", "0", "10,001 zeros", "Enter at most"],
    ]) {
        check(label, limit || "Blank", "Rejected", () => {
            try {
                readInput(input, limit);
                return "Accepted";
            } catch (error) {
                if (!error.message.startsWith(reason)) throw error;
                return "Rejected";
            }
        });
    }
}

function verifyCleanup() {
    // Count allocations and releases without exhausting the browser's real memory.
    const input = readInput("1,2", "1");
    const fake = {
        HEAP32: new Int32Array(8),
        _malloc: bytes => bytes === 8 ? 4 : 0,
        _free: pointer => releases.push(pointer),
        cwrap: () => () => 1,
    };
    const releases = [];
    check("Two allocations", "1", "4, 4", () => {
        const run = connect(fake);
        run(input);
        run(input);
        return releases.join(", ");
    });
    check("Buffer starts at byte 4", "1", "0, 1, 2", () => fake.HEAP32.slice(0, 3).join(", "));
    releases.length = 0;
    check("Allocation refused", "1", "No access or free", () => {
        try {
            connect({ ...fake, _malloc: () => 0, HEAP32: null })(input);
        } catch (error) {
            if (error.message.startsWith("Could not allocate") && !releases.length) {
                return "No access or free";
            }
            throw error;
        }
        return "Failure ignored";
    });
    check("Calculation throws", "1", "Freed once", () => {
        const broken = { ...fake, cwrap: () => () => { throw new Error("Interrupted"); } };
        try {
            connect(broken)(input);
        } catch (error) {
            if (error.message === "Interrupted" && releases.join() === "4") return "Freed once";
            throw error;
        }
        return "Failure ignored";
    });
}

try {
    verifyMetrics(await createModule());
    verifyCleanup();
    summary.textContent = `${passed} of ${total} checks passed`;
} catch (error) {
    summary.textContent = "Checks stopped. " + error.message;
}
