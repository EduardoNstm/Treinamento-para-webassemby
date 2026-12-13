# Lab 7 — Build Tools and Bundlers

**Eduardo Nascimento do Monte · Programming Languages · Jala University**

[Technical report (DOCX)](report.docx) · [Report source](report.md)

The two activities are independent. Activity 1 turns a greeting into an npm package. Activity 2 bundles a name list processor and its Lodash dependency into one JavaScript file.

## Environment

I used Linux, Node.js 24.18.0, npm 11.16.0 and GNU tar 1.35. Use Node.js 24 for the test runner options below. The shell examples use Bash. Each activity has its own manifest and lockfile. The first installation of Activity 2 needs registry access or a populated npm cache.

Start each example in `laboratorios/lab7/`. Stop if a command fails.

## Activity 1 — Prepare, test and pack

```bash
cd activity1
npm ci
npm run build
node dist/index.js
npm test
npm pack
tar -tzf hello-build-tools-1.0.0.tgz
package_dir=$(mktemp -d)
tar -xzf hello-build-tools-1.0.0.tgz -C "$package_dir"
(cd "$package_dir" && node package/dist/index.js)
```

Both runs print `Hello Build Tools`. The two tests check the required greeting and a second name. The [build script](activity1/scripts/build.js) checks syntax before replacing its own `dist/` directory. Run the build before `npm pack` so the archive contains current files.

- [Source](activity1/src/) · [Tests](activity1/test/) · [Configuration](activity1/package.json)
- [Submitted package](activity1/hello-build-tools-1.0.0.tgz) · [Terminal evidence](activity1/evidences/)

## Activity 2 — Bundle and compare

```bash
cd activity2
npm ci
npm test
npm run build
node src/index.js
node dist/bundle.js
node dist/bundle.min.js
npm run compare
wc -c src/*.js
wc -c dist/*.js
```

The four tests cover normalization, first occurrence order, composition and empty input. The comparison runs each file as a separate Node.js process and checks the complete output, including the trailing newline.

```text
ana
bruno
```

To check that each bundle runs without the project, start in `activity2/` and copy each file to a separate temporary directory.

```bash
for file in bundle.js bundle.min.js; do
    isolated=$(mktemp -d)
    cp "dist/$file" "$isolated/"
    (cd "$isolated" && node "$file")
done
```

| Output | Size | Purpose |
|---|---:|---|
| [bundle.js](activity2/dist/bundle.js) | 26,000 bytes | Inspect the CommonJS modules that esbuild combined |
| [bundle.min.js](activity2/dist/bundle.min.js) | 8,084 bytes | Run the same example with minification enabled |
| [metafile.json](activity2/evidences/metafile.json) | 57 inputs | Trace the three project files and 54 Lodash files in the regular bundle |

- [Source](activity2/src/) · [Tests](activity2/test/) · [Manifest](activity2/package.json) · [esbuild configuration](activity2/esbuild.config.mjs)
- [Comparison script](activity2/scripts/compare.js) · [Terminal evidence](activity2/evidences/) · [Lodash license](activity2/dist/LODASH-LICENSE.txt)

## Directory guide

```text
lab7/
├── README.md
├── report.md
├── report.docx
├── activity1/
│   ├── package.json, package-lock.json
│   ├── src/               index.js, greet.js
│   ├── scripts/           build.js
│   ├── test/              greet.test.js
│   ├── evidences/         six terminal captures
│   └── hello-build-tools-1.0.0.tgz
└── activity2/
    ├── package.json, package-lock.json
    ├── esbuild.config.mjs
    ├── src/               index.js, normalize-names.js, unique-names.js
    ├── scripts/           compare.js
    ├── test/              names.test.js
    ├── evidences/         six terminal captures and metafile.json
    └── dist/              both bundles and the Lodash license
```

The twelve screenshots show the commands and their output directly in GNOME Terminal 3.56.2 on Linux. Figure 7 shows a clean installation from the lockfile. npm reported an install-script warning for esbuild. Both the original build and the clean rebuild completed with the locked platform binary.
