# JALA UNIVERSITY

## SOFTWARE ENGINEERING

### PROGRAMMING LANGUAGES

**EDUARDO NASCIMENTO DO MONTE**

**TASK 5 — JAVASCRIPT CALCULATOR AND BABEL**

---

## Contents

1. [Objective and methodology](#1-objective-and-methodology)
2. [Modeling and implementation](#2-modeling-and-implementation)
3. [Execution results](#3-execution-results)
4. [Analysis of the transpiled code](#4-analysis-of-the-transpiled-code)
5. [Reflection](#5-reflection)
6. [Conclusion](#6-conclusion)

---

# JavaScript Calculator and Babel

## 1. Objective and methodology

I used a calculator to see how Babel changes JavaScript and to check that the results stay the same. A transpiler takes source code and produces another source file. In this case both files are JavaScript, and the generated one uses syntax that older engines can parse.

## 2. Modeling and implementation

The four operations are arrow functions. I used `const`, destructured the array `[10, 5]` to get the operands, and printed the results with template literals. I set IE 11 as the target in `@babel/preset-env` so Babel would rewrite the newer syntax. [Babel preset documentation](https://babeljs.io/docs/babel-preset-env)

## 3. Execution results

I ran both files in Node.js 24.18.0. The console output matched byte for byte, and the generated file passed an ECMAScript 5 syntax check.

```text
Sum: 15
Difference: 5
Product: 50
Quotient: 2
```

### Terminal evidence

#### Transpilation and file sizes

![Babel command and file sizes in the terminal](evidencias/print-terminal-babel.png)

Babel generated a 481-byte file from the 365-byte source.

#### Calculator output

![Both calculator runs and the ES5 check in the terminal](evidencias/print-terminal-output.png)

Both runs printed the same four results. The generated file also passed the ES5 check.

## 4. Analysis of the transpiled code

| Original | Babel output |
|---|---|
| Arrow functions | Named function expressions with `return` |
| `const` | `var` |
| Array destructuring | Direct assignments of `10` and `5` |
| Template literals | Strings joined with `.concat()` |

The file grew by **116 bytes (31.8%)**. The longer function bodies and the calls to `.concat()` accounted for most of the increase measured with `wc -c`.

## 5. Reflection

I can keep the newer syntax in the file I edit and generate a version for older engines. That adds a build step and made the file larger in this exercise. If the target lacks an API the program uses, I would check whether it needs a polyfill.

## 6. Conclusion

The calculator runs directly on the Node.js version I used. If the project had to support an older engine, I would keep the Babel target in the configuration and repeat the output check on that engine.

## Activity files

- [Original calculator](calculator.js)
- [Transpiled calculator](calculator.transpiled.js)
- [Babel configuration](babel.config.json)
- [Execution instructions](README.md)
