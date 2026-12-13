const test = require("node:test");
const assert = require("node:assert/strict");
const { normalizeNames } = require("../src/normalize-names");
const { uniqueNames } = require("../src/unique-names");

test("trims whitespace and folds case", () => {
    assert.deepEqual(normalizeNames([" Ana ", "BRUNO"]), ["ana", "bruno"]);
});

test("keeps the first occurrence of each name in input order", () => {
    assert.deepEqual(uniqueNames(["zoe", "ana", "zoe"]), ["zoe", "ana"]);
});

test("normalizes before removing duplicates", () => {
    const names = [" Ana ", "ANA", "Bruno", "bruno"];
    assert.deepEqual(uniqueNames(normalizeNames(names)), ["ana", "bruno"]);
});

test("accepts an empty list", () => {
    assert.deepEqual(uniqueNames(normalizeNames([])), []);
});
