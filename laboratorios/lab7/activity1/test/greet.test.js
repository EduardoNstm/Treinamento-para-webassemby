const test = require("node:test");
const assert = require("node:assert/strict");
const { greet } = require("../src/greet");

test("prints the greeting required by the lab", () => {
    assert.equal(greet("Build Tools"), "Hello Build Tools");
});

test("uses the name supplied by the caller", () => {
    assert.equal(greet("Eduardo"), "Hello Eduardo");
});
