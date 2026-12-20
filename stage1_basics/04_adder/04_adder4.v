// Exercise 4: 4-bit adder (design)
// Task: add two 4-bit numbers; output a 4-bit sum and a carry.
//
// How to:
//   1. Inputs a and b are 4 bits wide: use [3:0]. Output sum is [3:0], carry is 1 bit.
//   2. One `assign` with concatenation: put {carry, sum} on the left, a + b on the right.
//   3. Think: why does the left side need 5 bits?

module adder_4bit (
    input wire [3:0] a, b,
    output wire [3:0] sum,
    output wire carry
);

assign {carry, sum} = a + b;

endmodule