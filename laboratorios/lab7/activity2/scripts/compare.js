const assert = require("node:assert/strict");
const { execFileSync } = require("node:child_process");

const expected = "ana\nbruno\n";
for (const file of ["src/index.js", "dist/bundle.js", "dist/bundle.min.js"]) {
    const output = execFileSync(process.execPath, [file], { encoding: "utf8" });
    assert.equal(output, expected, `Unexpected output from ${file}`);
    console.log(`PASS  ${file}  ${JSON.stringify(output)}`);
}
