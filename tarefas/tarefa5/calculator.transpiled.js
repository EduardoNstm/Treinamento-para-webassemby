var add = function add(a, b) {
  return a + b;
};
var subtract = function subtract(a, b) {
  return a - b;
};
var multiply = function multiply(a, b) {
  return a * b;
};
var divide = function divide(a, b) {
  return a / b;
};
var first = 10,
  second = 5;
console.log("Sum: ".concat(add(first, second)));
console.log("Difference: ".concat(subtract(first, second)));
console.log("Product: ".concat(multiply(first, second)));
console.log("Quotient: ".concat(divide(first, second)));
