const { normalizeNames } = require("./normalize-names");
const { uniqueNames } = require("./unique-names");

const names = [" Ana ", "ANA", "Bruno", "bruno"];
const result = uniqueNames(normalizeNames(names));
console.log(result.join("\n"));
