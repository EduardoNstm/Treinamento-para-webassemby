const add = (a, b) => a + b;
const subtract = (a, b) => a - b;
const multiply = (a, b) => a * b;
const divide = (a, b) => a / b;

const [first, second] = [10, 5];

console.log(`Sum: ${add(first, second)}`);
console.log(`Difference: ${subtract(first, second)}`);
console.log(`Product: ${multiply(first, second)}`);
console.log(`Quotient: ${divide(first, second)}`);
