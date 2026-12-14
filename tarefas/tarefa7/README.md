# Task 7 — CI/CD, build tools and DevSecOps

**Eduardo Nascimento do Monte · Jala University · Programming Languages**

[Read the report (DOCX)](relatorio.docx) · [Open the Markdown version](relatorio.md)

I used the name processor from Lab 7 to follow one change through review, testing, bundling, release and recovery. The GitLab workflow and incidents are design examples. Section 1 separates the local checks from the proposed pipeline.

## Read the diagrams

| Cycle | View in a browser | Edit the source |
|---|---|---|
| CI/CD with build tools | [ci-cd.svg](diagramas/ci-cd.svg) | [ci-cd.mmd](diagramas/ci-cd.mmd) |
| DevSecOps | [devsecops.svg](diagramas/devsecops.svg) | [devsecops.mmd](diagramas/devsecops.mmd) |

Open either SVG directly in a browser. Start at 01 in the upper left. Read down to 06, cross to 07 and follow the right column up to 11. Rectangles show work, diamonds show decisions and dashed arrows show returns. **SEC** identifies the added security checks. Both drawings work in grayscale.

- **Successful release** — Follow 01–11. The same minified bundle moves from publication through staging to production.
- **Blocked change** — At the first diamond, follow the failure arrow to the author. In the security example, update the dependency and lockfile, then restart at 02.
- **Recovery** — At the health check after 10, follow the negative branch. Restore the previous approved version, retest and bring the result to 11.

## Edit or export

The report and both SVGs open offline. To edit a diagram, open the corresponding UTF-8 `.mmd` file in a text editor. Copy the full flowchart into a Mermaid preview or the [Mermaid Live Editor](https://mermaid.live/). See the [flowchart syntax guide](https://mermaid.js.org/syntax/flowchart.html) for shapes and links.

I validated the sources with Mermaid 11.12.0 and used the parsed nodes and links to place the two diagrams on the same grid for print. A standard Mermaid export arranges the same graph automatically and may move the blocks. After an edit, export as SVG with the original filename, check the three paths above and update the Word report. Keep the `diagramas/` directory beside `relatorio.md`.

## Local example

The report includes the entire input and expected result. To repeat the local check in the course repository, use Node.js 24.18.0 and npm 11.16.0, starting at the repository root.

```bash
cd laboratorios/lab7/activity2
npm ci
npm test
npm run build
node src/index.js
node dist/bundle.js
node dist/bundle.min.js
sha256sum dist/bundle.min.js
```

The lab uses esbuild 0.28.2. Each program prints `ana` and then `bruno` on separate lines. The digest in the report identifies the file I checked locally. The diagrams require no GitLab credentials or running server.
