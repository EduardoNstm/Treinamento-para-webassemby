import { build } from "esbuild";
import { copyFile, mkdir, writeFile } from "node:fs/promises";

const options = {
    entryPoints: ["src/index.js"],
    platform: "node",
    format: "cjs",
    bundle: true,
    logLevel: "info",
};

const { metafile } = await build({
    ...options,
    outfile: "dist/bundle.js",
    metafile: true,
});
await mkdir("evidences", { recursive: true });
const metadata = JSON.stringify(metafile, null, 2) + "\n";
await writeFile("evidences/metafile.json", metadata);

await build({ ...options, outfile: "dist/bundle.min.js", minify: true });
await copyFile("node_modules/lodash/LICENSE", "dist/LODASH-LICENSE.txt");
