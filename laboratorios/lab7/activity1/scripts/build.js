const { execFileSync } = require("node:child_process");
const { copyFileSync, mkdirSync, rmSync } = require("node:fs");
const { join } = require("node:path");

const source = join(__dirname, "..", "src");
const output = join(__dirname, "..", "dist");
const files = ["index.js", "greet.js"];

// Keep the last build intact if either source file fails the syntax check.
for (const file of files) {
    execFileSync(process.execPath, ["--check", join(source, file)], { stdio: "inherit" });
}

rmSync(output, { recursive: true, force: true });
mkdirSync(output);
for (const file of files) {
    copyFileSync(join(source, file), join(output, file));
    console.log(`Checked and copied src/${file} to dist/${file}`);
}
