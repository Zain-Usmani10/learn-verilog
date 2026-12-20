// Exercise 2: Logic gates (design)
// Task: inputs a, b. Outputs for a AND b, a OR b, a XOR b, and NOT a.
//
// How to:
//   1. Declare 2 inputs and 4 outputs (e.g. and_out, or_out, xor_out, not_a).
//   2. Write one `assign` per output using &, |, ^, ~.

module gates (
    input a, b,
    output and_out, or_out, xor_out, not_a
);

assign and_out = a & b;
assign or_out = a | b;
assign xor_out = a ^ b;
assign not_a = ~a; 

endmodule