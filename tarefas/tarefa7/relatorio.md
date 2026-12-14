# Task 7 — CI/CD, build tools and DevSecOps

**Jala University · Software Engineering · Programming Languages**

**Eduardo Nascimento do Monte**  
December 2026

When I ran the name processor from Lab 7, four entries became two lines. I wanted to know how a team could preserve that behavior from the first commit to the file a user actually runs.

### Contents

1. [One change, two lines of output](#1-one-change-two-lines-of-output)
2. [The CI/CD cycle](#2-the-cicd-cycle)
3. [From a change to a bundle](#3-from-a-change-to-a-bundle)
4. [From publication to feedback](#4-from-publication-to-feedback)
5. [The DevSecOps cycle](#5-the-devsecops-cycle)
6. [Who acts on a security finding?](#6-who-acts-on-a-security-finding)
7. [Following a blocked release](#7-following-a-blocked-release)

## 1. One change, two lines of output

Imagine a roster where someone entered the same person twice, once as `" Ana "` and once as `"ANA"`. Comparing the original strings would keep both entries. If the program removes duplicates first and cleans up the names afterwards, it can still print `ana` twice.

I chose a small change for both cycles. The program should trim the names and convert them to lowercase **before** removing duplicates. It should keep the order of the first occurrences.

### What I checked locally

Activity 2 of Lab 7 already implements that rule. I used its fixed input and reran the four tests with Node.js 24.18.0. All four passed. I then ran the source and both existing bundles separately.

```js
const names = [" Ana ", "ANA", "Bruno", "bruno"];
const result = uniqueNames(normalizeNames(names));
```

| Program | First line | Second line | Exit status |
|---|---|---|---|
| `node src/index.js` | ana | bruno | 0 |
| `node dist/bundle.js` | ana | bruno | 0 |
| `node dist/bundle.min.js` | ana | bruno | 0 |

### Which file would reach the user?

I chose the smaller bundle, `dist/bundle.min.js`, as the release candidate. Its local SHA-256 digest gives me a concrete value to compare if I copy this particular file.

```text
2f4926928515a564a5fa614e201d2a5e05574c0a0730e4400db0db71d58fe80e
```

### Scope of the exercise

The two diagrams describe a proposed GitLab workflow. The release, security findings and incidents are hypothetical. I ran the local program and tests. I did not deploy a service or run a GitLab pipeline.

## 2. The CI/CD cycle

![CI/CD cycle for the Node.js name processor](diagramas/ci-cd.svg)

*Figure 1. Start at 01, read down the left side and follow the published file up the right side. The middle column shows how the team handles a failed check, a denied release or a rollback.*

## 3. From a change to a bundle

Continuous integration (CI) gives the team feedback whenever code changes. In this design, a branch check protects the merge, and a second run checks the code that actually landed on `main`.

### 01 · Plan

The duplicate entry becomes an issue with an example and an expected result. I would ask the team whether the output should be sorted. Keeping the first occurrence matters because sorting would change the order requested by the user. Once that rule is clear, the developer has a testable requirement.

### 02 · Develop and review

The developer changes the order of the two calls, adds a regression test, commits with Git and pushes the branch. A reviewer checks the diff in a GitLab merge request (MR). I would configure [merge request pipelines](https://docs.gitlab.com/ci/pipelines/merge_request_pipelines/) to run on each update. Both the review and the required jobs must pass before merging.

### 03 · Install

A clean runner checks out the commit. [npm ci](https://docs.npmjs.com/cli/v11/commands/npm-ci/) installs the dependencies recorded in `package-lock.json`. A mismatch with the manifest stops the job. The author corrects the files together and submits a new commit.

### 04 · Test

In Lab 7, `npm test` starts the [Node.js test runner](https://nodejs.org/api/test.html). The unit test checks that `" Ana "` becomes `"ana"`. The integration test passes the normalized list to Lodash’s `uniq` and expects exactly two names.

Reversing the calls would let the normalization test pass while the combined result still contained duplicates. That failure sends the change back to 02. Once the branch passes and the reviewer approves, the team merges it. The runner repeats 03 and 04 on `main`. A failure there blocks the build and opens a corrective change.

### 05 · Build on main

After a successful run, `npm run build` invokes `esbuild.config.mjs`. [esbuild](https://esbuild.github.io/api/#bundle) follows the imports from `src/index.js` and includes the code needed by the program. The build writes a readable bundle, a minified bundle, a dependency report and the Lodash license. A build error stops publication.

## 4. From publication to feedback

### 06 · Publish

The runner stores the minified bundle and its license as [job artifacts](https://docs.gitlab.com/ci/jobs/job_artifacts/). The release record links the version, commit and SHA-256 digest. I would verify the stored file against that record and retain the last approved version for recovery. A mismatch stops the release while the team investigates.

### 07 · Stage and accept

In a clean staging directory, the tester downloads the published file, checks its digest and runs `node bundle.min.js`. This acceptance test uses the full four-entry example from section 1. It requires exit status zero and exactly two lines, `ana` followed by `bruno`. A third line or a reversed order sends the change back to 02.

### 08 · Decide when to release

**Continuous delivery** leaves the tested file ready for a person to approve. I would use this option for the first release. If approval is withheld, users keep their current version. The release owner can reconsider the request after the concern is resolved.

**Continuous deployment** promotes the file automatically once all required checks pass. In both cases, changing the code means starting another review and producing a new candidate.

### 09 · Production

For this utility, production means making the approved file available to users. The release job checks the digest again, promotes the same file used in staging and records the version. Rebuilding here would introduce a file that had never passed the acceptance test.

### 10 · Monitor and recover

An operator downloads the current release and runs the short example as a smoke test. Suppose the download points to an older file that prints four lines. The operator restores the previous approved release, checks its digest and repeats the test. If the output is still wrong, the team keeps the incident open, stops further releases and investigates the distribution path.

### 11 · Feed the result back into planning

The team records the affected version, user reports and the retest result. In this incident I would add a check of the actual download link to the next release plan. That brings the team back to 01.

## 5. The DevSecOps cycle

![DevSecOps cycle with security controls for the same name processor](diagramas/devsecops.svg)

*Figure 2. SEC marks security checks. The same numbered stages now ask for more evidence before proceeding. A blocking dependency finding takes the central correction path back to 02.*

## 6. Who acts on a security finding?

In my DevSecOps design, the person who can fix a problem sees the evidence at the stage where it appears. A functional test can pass even if a program copies personal data into a diagnostic log.

| Stage | What the team checks | Evidence and response |
|---|---|---|
| 01 | The team considers malformed input and accidental disclosure of names. | The issue specifies the output and limits diagnostic logs to version, status and counts. |
| 02 | [Secret detection](https://docs.gitlab.com/user/application_security/secret_detection/pipeline/) looks for exposed credentials. [Static application security testing (SAST)](https://docs.gitlab.com/user/application_security/sast/) inspects source code. | The author reviews the MR findings, reports exposed credentials for revocation, removes them and fixes blocking code issues before review resumes. |
| 03–04 | [Software composition analysis (SCA)](https://docs.gitlab.com/user/application_security/dependency_scanning/) checks the versions in the lockfile for known vulnerabilities. | A reviewer checks applicability. In this example an applicable critical finding blocks the change even if all functional tests pass. |
| 05–06 | The build job records the digest. The publication job compares the stored file with that trusted record. | CI reports both values on a mismatch and stops promotion. The maintainer investigates before accepting a replacement. |
| 07 | QA supplies a malformed entry in a test fixture and checks diagnostic output for names. | QA records the result with synthetic data. Unexpected disclosure or invalid handling sends the change back to the author. |
| 08–09 | A [protected production environment](https://docs.gitlab.com/ci/environments/protected_environments/) limits who can release the file. | The job records the identity, decision and version. A denied request leaves the current release in place. |
| 10–11 | Operations reviews errors, alerts and the deployed version. | The operator assesses impact, rolls back an unhealthy version and attaches the retest result to the incident. The team updates the next issue. |

### Where I would test the input

The lab program has a fixed array. I would test malformed values at the function boundary with a separate fixture, then check the unchanged bundle with its built-in example. The names printed for the user belong on standard output. Diagnostic logs should omit them.

Dynamic application security testing (DAST) of HTTP routes would make sense if a web application exposed this logic. The command-line utility has no HTTP routes to exercise.

## 7. Following a blocked release

### A dependency fails review

Suppose the output is correct but the dependency report flags a critical issue in a locked package. The finding is hypothetical. My local tests checked the behavior of the program and did not scan dependencies.

1. **Detect at 03.** The reviewer checks the affected version and confirms that the application uses the affected functionality. The report identifies the dependency and the commit.
2. **Stop at 04.** Even with four passing tests, the security condition fails. The merge stays blocked and the runner publishes no candidate.
3. **Return to 02.** The author selects a corrected version, updates the dependency declaration and regenerates the lockfile. A new push starts review again.
4. **Repeat 03–05.** The runner installs from the new lockfile and repeats the scans and tests. After review and a successful run on the merged commit, it builds a fresh candidate.
5. **Continue at 06.** The release owner checks the new artifact against its own digest. Staging repeats the acceptance and privacy checks before the normal release decision.

### What changes for the team?

| Decision | CI/CD in Figure 1 | DevSecOps in Figure 2 |
|---|---|---|
| Can we merge? | Review and tests pass. | Blocking source and dependency findings must also be resolved. |
| Can we release? | The tested file matches the release record and meets the output rule. | QA also checks logs and input handling. The release identity must be authorized. |
| What triggers action? | The distributed file fails a smoke test. | A security alert can require action even with correct output. |

### Reflection

I would keep the dependency check early. A reviewer spends time deciding whether an alert applies, but the team avoids preparing and approving a file it already knows it must replace.

The most useful distinction for me was between a file’s identity and its behavior. A matching digest tells me I have the file described by a trusted record. Only running that file tells me whether it still prints the two lines the user expects.
