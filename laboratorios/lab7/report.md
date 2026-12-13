# Lab 7 — Build Tools and Bundlers

**Jala University · Software Engineering · Programming Languages**

**Eduardo Nascimento do Monte**  
December 2026

I followed two small JavaScript programs from their source files to the files I could hand to someone else. My final check in each activity was to leave the project directory and run only what I had prepared for delivery.

### Contents

1. [Activity 1 — Preparing a Node.js project](#1-preparing-a-nodejs-project)
2. [Build and unit tests](#2-build-and-unit-tests)
3. [Inspecting the npm package](#3-inspecting-the-npm-package)
4. [Repeating the work by hand](#4-repeating-the-work-by-hand)
5. [Activity 2 — A list of names](#5-a-list-of-names)
6. [Configuring esbuild](#6-configuring-esbuild)
7. [Checking the three outputs](#7-checking-the-three-outputs)
8. [Running outside the project](#8-running-outside-the-project)
9. [Where the bytes came from](#9-where-the-bytes-came-from)
10. [Choosing a tool](#10-choosing-a-tool)

## 1. Preparing a Node.js project

**Activity 1 · Build tools workshop**

The first program had to print `Hello Build Tools`. I put the greeting in [greet.js](activity1/src/greet.js) and the call in [index.js](activity1/src/index.js). That let me test the same function with a different name without capturing the console or changing the example.

```js
function greet(name) {
    return `Hello ${name}`;
}

module.exports = { greet };
```

I worked in `laboratorios/lab7/activity1/` on Linux. I used `npm install --package-lock-only` to create the lockfile. From then on I used `npm ci` to set up a clean copy. Node already provides the test runner and the file operations I needed.

![Node and npm versions, project manifest and clean installation](activity1/evidences/01-setup.png)

*Figure 1. Node.js 24.18.0 and npm 11.16.0. The manifest points to the prepared entry file and limits the package contents to the runtime directory and npm’s required metadata.*

The [manifest](activity1/package.json) gave the two recurring operations short names. The build script prepares the files, and the test script runs the checks in one Node process. I used npm’s built-in `pack` command for the final archive.

## 2. Build and unit tests

I ran `npm run build` twice. The [script](activity1/scripts/build.js) calls `node --check` on both files before it replaces `dist/`. Node can already execute this JavaScript, so the preparation step copies the files unchanged.

![Two builds with an obsolete file added between runs](activity1/evidences/02-build.png)

*Figure 2. I placed obsolete.txt in the first build. The second left only greet.js and index.js, and the program printed the requested greeting.*

I ran `npm test` next. A function that always returned the required text would have passed the first assertion. The [second test](activity1/test/greet.test.js) calls `greet("Eduardo")` and expects `Hello Eduardo`, which catches that mistake.

![Two passing greeting tests](activity1/evidences/03-tests.png)

*Figure 3. Both tests passed. Each assertion exercised the function imported by the program.*

## 3. Inspecting the npm package

After the tests passed, I ran `npm pack`. The resulting [hello-build-tools-1.0.0.tgz](activity1/hello-build-tools-1.0.0.tgz) sits in `laboratorios/lab7/activity1/`. It contains three separate files. The entry point still loads the greeting with `require("./greet")`.

![npm pack showing the archive name, contents and measured sizes](activity1/evidences/04-pack.png)

*Figure 4. npm packed 407 bytes of file contents into a 393-byte archive. The tests and preparation script stayed in the project.*

I listed the archive, created a temporary directory and ran the extracted entry point there. This check would have caught a missing greeting module even if the source tests had passed.

```bash
tar -tzf hello-build-tools-1.0.0.tgz
package_dir=$(mktemp -d)
tar -xzf hello-build-tools-1.0.0.tgz -C "$package_dir"
(cd "$package_dir" && node package/dist/index.js)
```

![Running the extracted package in a temporary directory](activity1/evidences/05-extracted.png)

*Figure 5. The extracted package printed Hello Build Tools with no source directory alongside it.*

## 4. Repeating the work by hand

I copied the sources, test and manifest to a fresh directory and ran each preparation command myself. I kept `npm pack` in both runs so the archive would follow the same inclusion rules.

![Manual syntax checks, copy, test, packaging and file listing](activity1/evidences/06-manual.png)

*Figure 6. The manual run produced the same greeting, two passing tests and the same three archive entries.*

| Step | Manual run | With npm scripts |
|---|---|---|
| Prepare | Two syntax checks, create the folder, copy both files | `npm run build` |
| Test | `node --test --test-isolation=none test/greet.test.js` | `npm test` |
| Package | `npm pack --silent` | `npm pack` |

Counting only these three stages, I typed six commands by hand and three with npm. The bigger advantage was that the script removed stale files on a second run. My manual sequence assumed an empty directory.

The script has a maintenance cost. If I add a third module, I have to update its file list. I would keep the extraction check because it catches an omitted file at the point where it matters to the person receiving the package.

## 5. A list of names

**Activity 2 · Exploring bundlers**

A bundler follows the imports from an entry file and combines the modules the program needs. I wanted to see what a single library call would add to a small script, so I chose a list with two people who each appear twice.

```js
const names = [" Ana ", "ANA", "Bruno", "bruno"];
const result = uniqueNames(normalizeNames(names));
console.log(result.join("\n"));
```

[normalize-names.js](activity2/src/normalize-names.js) trims spaces and converts each name to lowercase. [unique-names.js](activity2/src/unique-names.js) uses `lodash/uniq` to keep the first occurrence. The order matters. If I removed duplicates first, all four original strings would count as distinct.

I created a separate project in `laboratorios/lab7/activity2/`. I installed Lodash for the source program and esbuild for development.

```bash
npm install --save-exact lodash@4.18.1
npm install --save-dev --save-exact esbuild@0.28.2
```

I then used the [lockfile](activity2/package-lock.json) in a fresh copy of the project and ran the original entry file to establish the expected output.

```bash
npm ci
npm ls --depth=0
node src/index.js
```

![Dependency installation and original output](activity2/evidences/01-install.png)

*Figure 7. The clean install supplied the pinned versions of Lodash and esbuild. The original program printed ana and bruno on separate lines.*

## 6. Configuring esbuild

I made `npm run build` run [esbuild.config.mjs](activity2/esbuild.config.mjs). The configuration uses ES module imports, while the application files and the generated Node.js bundle use CommonJS. I kept both builds in the same script to make the comparison repeatable.

![npm scripts and the complete esbuild configuration](activity2/evidences/02-config.png)

*Figure 8. Both calls start at src/index.js. The second writes to a different file so the readable bundle remains available for inspection.*

1. Set `bundle` to true so esbuild follows the two local imports and the library code they use.
2. Write `dist/bundle.js` and save the input and output records in [metafile.json](activity2/evidences/metafile.json).
3. Enable minification for `dist/bundle.min.js` with the same entry point and platform. Copy the [Lodash license](activity2/dist/LODASH-LICENSE.txt) alongside the two files for distribution.

## 7. Checking the three outputs

I ran `npm test` and then `npm run build`. The [four tests](activity2/test/names.test.js) cover whitespace and case, first occurrence order, both functions together and an empty list.

![Four passing tests and both esbuild outputs](activity2/evidences/03-build.png)

*Figure 9. The build produced both files after all four tests passed.*

I ran the source and each bundle directly, then used `npm run compare`. The [comparison script](activity2/scripts/compare.js) checks each process against the expected text, including the final newline. That also catches a mistake shared by all three versions.

![Source, bundle and minified bundle with their exact outputs](activity2/evidences/04-comparison.png)

*Figure 10. All three processes exited successfully and produced the same two lines.*

## 8. Running outside the project

An installed copy of Lodash could hide a missing dependency while I was working in the project directory. I copied each bundle to its own empty directory and ran it there with Node.js.

```bash
for file in bundle.js bundle.min.js; do
    isolated=$(mktemp -d)
    cp "dist/$file" "$isolated/"
    (cd "$isolated" && node "$file")
done
```

![Running the regular and minified bundles in separate temporary directories](activity2/evidences/05-isolated.png)

*Figure 11. Each directory contained one JavaScript file. Both runs printed ana followed by bruno.*

| Version | Bytes | Files needed by Node.js | Local node_modules |
|---|---:|---|---|
| Original | 501 | Three local files plus Lodash | Required |
| [Bundle](activity2/dist/bundle.js) | 26,000 | One JavaScript file | Unnecessary |
| [Minified bundle](activity2/dist/bundle.min.js) | 8,084 | One JavaScript file | Unnecessary |

The 501 bytes count only the code I wrote for the application. That figure excludes the installed library. To measure the effect of minification, I compared the two bundles, which include the same dependency.

**Minification saved 17,916 bytes (68.9%).** This measures file size. I did not time startup or execution.

## 9. Where the bytes came from

I used `wc -c src/*.js` and `wc -c dist/*.js` for exact byte counts. Then I opened the regular bundle and followed the call from `uniqueNames` through `lodash/uniq.js` to its helper `_baseUniq.js`.

![Byte counts and the import recorded for unique-names.js](activity2/evidences/06-size.png)

*Figure 12. The metadata lists 57 inputs. The record for unique-names.js resolves the short import to node_modules/lodash/uniq.js.*

| Contribution to bundle.js | Files | Bytes in output |
|---|---:|---:|
| Application modules | 3 | 738 |
| Lodash modules | 54 | 22,859 |
| Remaining generated code and separators | — | 2,403 |
| **Total** | **57** | **26,000** |

I grouped the entries under `outputs["dist/bundle.js"].inputs` by path and added their `bytesInOutput` values. The remainder is the file size minus those two sums. The bundle begins with a CommonJS helper, wraps the modules in functions and ends with the entry code. Its external import list is empty.

The largest Lodash contribution was `_baseUniq.js` at 1,772 bytes. Seeing 54 library files behind one import explained why even the smaller bundle was much larger than my three source files combined.

## 10. Choosing a tool

For the greeting, I would keep the npm scripts. They take care of the repeated checks and produce a package whose contents are easy to inspect. Anyone editing the project can still open the greeting and its caller as separate files.

For the name list, I would run `node src/index.js` while developing. If I needed to send the program to someone who already had Node.js, I would send the bundle with the license. The isolated runs showed that the recipient could skip installing Lodash.

| Tool | What it did here | Trade-off |
|---|---|---|
| npm scripts | Gave a short name to a repeatable sequence | I have to maintain the steps as the project changes. |
| npm pack | Archived the files selected in the manifest | The receiver has to extract the package and keep its file layout. |
| esbuild | Followed imports and wrote a self-contained JavaScript file | A library change requires another build. Minified code is harder to read. |

### Reproducibility

I rebuilt both projects in fresh directories using the manifests, lockfiles, scripts, tests and sources. The archive, bundles, license and metadata matched the submitted files byte for byte. In temporary copies, a syntax error stopped preparation before the previous output was replaced, and a deliberately incorrect bundle failed the output comparison.

I captured each of the twelve figures directly from a GNOME Terminal window on Linux after running the commands shown. The [README](README.md) lists the steps to repeat both activities.

### References

- [Node.js test runner](https://nodejs.org/docs/latest-v24.x/api/test.html)
- [npm scripts](https://docs.npmjs.com/cli/v11/using-npm/scripts/) and [npm pack](https://docs.npmjs.com/cli/v11/commands/npm-pack/)
- [esbuild build API and metadata](https://esbuild.github.io/api/#metafile)
- [Lodash uniq](https://lodash.com/docs/#uniq)
